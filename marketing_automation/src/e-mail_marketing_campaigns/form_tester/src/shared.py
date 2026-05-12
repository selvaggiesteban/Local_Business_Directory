import csv, os, re, time, asyncio, smtplib
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple, Any
from urllib.parse import urljoin, urlparse
import click, httpx
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# 1. CONFIGURACIÓN Y CONSTANTES (Globales para Excelencia)
load_dotenv()
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
REQUEST_TIMEOUT = 30
MAX_PAGES_PER_DOMAIN = 10

SMTP_HOST = os.getenv("FORM_TESTER_SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("FORM_TESTER_SMTP_PORT", 587))
SMTP_USER = os.getenv("FORM_TESTER_SMTP_USER", "")
SMTP_PASSWORD = os.getenv("FORM_TESTER_SMTP_PASSWORD", "")
SMTP_FROM_EMAIL = os.getenv("FORM_TESTER_FROM_EMAIL", SMTP_USER)

TEST_DATA = {
    "name": "Esteban Selvaggi",
    "email": os.getenv("TEST_RECIPIENT", "selvaggiesteban9@gmail.com"),
    "subject": os.getenv("SUBJECT", "Hola"),
    "message": os.getenv("MESSAGE_BODY", "Hola envié un mensaje desde el formulario web."),
    "phone": "+54-9-11-5332-3937",
    "company": os.getenv("CAMPAIGN_NAME", "Esteban Selvaggi"),
}

EVIDENCE_DIR, RESULTS_FILE, DOMAINS_FILE, SUPPRESSION_FILE = "evidence", "results.csv", "domains.csv", "suppression_list.csv"
BLACKLISTED_DOMAINS = ["ejemplo.com", "doctoralia.com", "facebook.com", "instagram.com", "linkedin.com"]
REASON_CODES = {"FORM_SUBMITTED_SUCCESS": "Exito", "EMAIL_SENT": "Fallback SMTP", "UNKNOWN_ERROR": "Error"}

# 2. CLASES DE DATOS Y COLA
class DomainTask:
    def __init__(self, domain: str, target_email: str = ""):
        self.domain, self.target_email = domain, target_email
        self.visited_urls, self.forms_found, self.emails_found, self.results = set(), [], set(), []

class FormData:
    def __init__(self, url: str, html: str, fields: Dict, submit_button: Optional[str] = None):
        self.url, self.html, self.fields, self.submit_button = url, html, fields, submit_button
        self.has_captcha, self.has_honeypot = False, False

class PipelineItem:
    def __init__(self, task: DomainTask, forms: List[FormData] = None, emails: Set[str] = None, error: str = None, crawl_results: Dict = None):
        self.task, self.forms, self.emails, self.error, self.crawl_results = task, forms or [], emails or set(), error, crawl_results or {}

class PipelineQueue(asyncio.Queue):
    def __init__(self): super().__init__(); self._crawler_done = False
    def set_crawler_done(self): self._crawler_done = True
    def all_done(self): return self._crawler_done and self.empty()

# 3. UTILIDADES COMPARTIDAS
class EvidenceLogger:
    def __init__(self, browser=None): self.browser, self.log_file = browser, None
    def set_log_file(self, domain: str):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_path = Path(EVIDENCE_DIR) / f"{domain.replace('.','_')}_{timestamp}.log"
        Path(EVIDENCE_DIR).mkdir(exist_ok=True)
        self.log_file = open(self.log_path, "w", encoding="utf-8")
    def log(self, message: str):
        click.echo(message)
        if self.log_file: self.log_file.write(f"[{datetime.now()}] {message}\n"); self.log_file.flush()
    def get_log_path(self): return str(self.log_path) if hasattr(self, 'log_path') else None

evidence_logger = EvidenceLogger()

def log(message: str): evidence_logger.log(message)

def is_domain_blacklisted(domain: str) -> bool:
    domain_lower = domain.lower()
    for blacklisted in BLACKLISTED_DOMAINS:
        if blacklisted in domain_lower: return True
    return False

def load_suppression_list(filename: str = SUPPRESSION_FILE) -> Set[str]:
    suppressed = set()
    path = Path(filename)
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            for row in reader:
                if row and not row[0].startswith("#"): suppressed.add(row[0].strip().lower())
    return suppressed

def add_to_suppression_list(email: str, reason: str, filename: str = SUPPRESSION_FILE):
    path = Path(filename)
    file_exists = path.exists()
    with open(path, "a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        if not file_exists: writer.writerow(["email", "reason", "date_added"])
        writer.writerow([email.lower(), reason, datetime.now().isoformat()])

def log_result(domain, action, status, reason, details="", evidence_path=""):
    exists = os.path.exists(RESULTS_FILE)
    with open(RESULTS_FILE, "a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        if not exists: writer.writerow(["timestamp", "domain", "action", "status", "reason", "details", "evidence_path"])
        writer.writerow([datetime.now().isoformat(), domain, action, status, reason, details, evidence_path])

def load_domains(filename: str = DOMAINS_FILE) -> List[DomainTask]:
    tasks = []
    path = Path(filename)
    if not path.exists(): return []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            if not row or row[0].startswith("#"): continue
            domain = row[0].strip()
            if domain and not is_domain_blacklisted(domain): tasks.append(DomainTask(domain))
    return tasks

# 4. MOTORES DE EJECUCIÓN (ADN ORIGINAL)
class SMTPSender:
    def __init__(self, browser=None): self.browser = browser
    async def send_email(self, to_email: str) -> Tuple[bool, str]:
        if not all([SMTP_HOST, SMTP_USER, SMTP_PASSWORD]): return False, "SMTP no configurado"
        try:
            msg = MIMEMultipart()
            msg["From"], msg["To"], msg["Subject"] = SMTP_FROM_EMAIL, to_email, TEST_DATA["subject"]
            msg.attach(MIMEText(TEST_DATA["message"], "plain"))
            with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
                server.starttls(); server.login(SMTP_USER, SMTP_PASSWORD); server.send_message(msg)
            return True, "Enviado"
        except Exception as e: return False, str(e)

class FormSubmitter:
    def __init__(self, browser=None): self.browser = browser
    async def submit_form(self, form: FormData) -> Tuple[bool, str, str]:
        try:
            page = await self.browser.new_page()
            await page.goto(form.url, wait_until="networkidle", timeout=30000)
            for f_type, info in form.fields.items():
                val = TEST_DATA.get(f_type, "")
                if val: 
                    try: await page.fill(f"[name='{info['name']}']", val, timeout=5000)
                    except: continue
            try:
                await page.click("button[type='submit'], input[type='submit']", timeout=5000)
                await asyncio.sleep(3)
                return True, "FORM_SUBMITTED_SUCCESS", ""
            except: return False, "NO_SUBMIT_BUTTON", ""
        except Exception as e: return False, str(e), ""

class WebCrawler:
    def __init__(self, task: DomainTask):
        self.task = task
        self.base_url = f"https://{task.domain}" if not task.domain.startswith("http") else task.domain
    async def crawl(self) -> Tuple[List[FormData], Set[str]]:
        forms_found, emails_found = [], set()
        headers = {"User-Agent": USER_AGENT}
        async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=REQUEST_TIMEOUT) as client:
            urls = [self.base_url, urljoin(self.base_url, "/contacto"), urljoin(self.base_url, "/contact")]
            for url in urls:
                if url in self.task.visited_urls: continue
                self.task.visited_urls.add(url)
                try:
                    res = await client.get(url)
                    if res.status_code == 200:
                        soup = BeautifulSoup(res.text, 'html.parser')
                        for f in soup.find_all("form"):
                            fields = {}
                            for i in f.find_all(["input", "textarea"]):
                                n = i.get("name", "").lower()
                                if any(k in n for k in ["email", "name", "message", "subject", "phone"]):
                                    fields[n] = {"name": n}
                            if fields: forms_found.append(FormData(url, str(f), fields))
                        emails_found.update(re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', res.text))
                except: continue
        return forms_found, emails_found

# 5. ESTADÍSTICAS COMPLETAS
class Statistics:
    def __init__(self, browser=None):
        self.processed = 0; self.successful = 0; self.failed = 0; self.emails_extracted = set()
        self.domains_total = 0; self.domains_processed = 0; self.messages_sent = 0; self.messages_failed = 0
        self.forms_submitted = 0; self.forms_failed = 0; self.urls_analyzed = 0
        self.start_time = None
    def start(self): self.start_time = datetime.now()
    def set_total_domains(self, total): self.domains_total = total
    def increment_domain(self): self.domains_processed += 1
    def add_urls_analyzed(self, count, valid=True): self.urls_analyzed += count
    def increment_message_sent(self, success=True):
        if success: self.messages_sent += 1
        else: self.messages_failed += 1
    def increment_form_submitted(self, success=True):
        if success: self.forms_submitted += 1
        else: self.forms_failed += 1
    def increment(self, success=True):
        self.processed += 1
        if success: self.successful += 1
        else: self.failed += 1
    def add_emails_found(self, emails, domain): self.emails_extracted.update(emails)
    def get_progress(self): return f"Procesados: {self.domains_processed}/{self.domains_total} | Exitos: {self.successful}"

stats = Statistics()
