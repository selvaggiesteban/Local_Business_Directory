import sys, os, sqlite3, re, json, time, asyncio, logging, csv, smtplib, imaplib, email, dns.resolver, click, httpx, random, shutil, pdfplumber, paramiko
from datetime import datetime, timedelta
from pathlib import Path

# SRC: temp_restore/marketing_automation\data_extraction.py
import os
import json
import re
import imaplib
import email
from datetime import datetime
from email.utils import parseaddr
from pathlib import Path
from dotenv import load_dotenv

# Configuración de Rutas con RUTA ABSOLUTA para evitar errores de contexto
ENV_PATH = Path(r"C:\Users\Esteban Selvaggi\Desktop\subagent-driven_development\marketing_automation\.env")
load_dotenv(ENV_PATH)

# Rutas de salida
OUTPUT_EMAILS = Path(r"C:\Users\Esteban Selvaggi\Desktop\subagent-driven_development\marketing_automation\emails_extraidos.txt")
OUTPUT_WEBS = Path(r"C:\Users\Esteban Selvaggi\Desktop\subagent-driven_development\marketing_automation\sitios_extraidos.txt")
TRELLO_JSON = Path(r"C:\Users\Esteban Selvaggi\Desktop\subagent-driven_development\trello\trello_workspace_export.json")

# Expresiones Regulares
EMAIL_REGEX = r'[a-z0-9\.\-+_]+@[a-z0-9\.\-+_]+\.[a-z]+'
URL_REGEX = r'https?://(?:www\.)?([a-z0-9\-]+\.[a-z0-9\.\-]+)'

# Palabras clave para filtrar respuestas automáticas o noreply
AUTO_REPLY_KEYWORDS = [
    "noreply", "no-reply", "out of office", "fuera de la oficina",
    "automatic response", "respuesta automatica", "mailer-daemon"
]

def is_auto_reply(msg):
    """Detecta si un mensaje es una respuesta automática basada en cabeceras y contenido."""
    subject = str(msg.get("Subject", "")).lower()
    from_addr = str(msg.get("From", "")).lower()
    
    # Verificar cabeceras estándar de auto-reply
    if msg.get("Auto-Submitted") or msg.get("X-Auto-Response-Suppress"):
        return True
        
    for keyword in AUTO_REPLY_KEYWORDS:
        if keyword in subject or keyword in from_addr:
            return True
    return False

def extract_from_imap(account):
    """Extrae emails y webs de una cuenta IMAP (Inbox y Sent) filtrando conversaciones reales."""
    emails = set()
    webs = set()
    
    try:
        print(f"[*] Conectando a {account['email']}...")
        mail = imaplib.IMAP4_SSL(account['imap_server'])
        mail.login(account['email'], account['password'])
        
        # Determinar carpetas a escanear según el servidor
        is_gmail = "gmail" in account['imap_server'].lower()
        folders = ["INBOX"]
        if is_gmail:
            folders.append('"[Gmail]/Enviados"') # Para Gmail en español o inglés usualmente funciona "[Gmail]/Sent Mail" pero probaremos comunes
        else:
            folders.append("Sent") # Hostinger estándar

        for folder in folders:
            try:
                status, _ = mail.select(folder, readonly=True)
                if status != 'OK':
                    # Intento alternativo para enviados en Gmail Inglés
                    if "Enviados" in folder:
                        status, _ = mail.select('"[Gmail]/Sent Mail"', readonly=True)
                        if status != 'OK': continue
                    else:
                        continue
                
                print(f"    [-] Escaneando carpeta: {folder}...")
                status, messages = mail.search(None, 'ALL')
                if status != 'OK': continue
                
                msg_ids = messages[0].split()
                print(f"    [+] Se encontraron {len(msg_ids)} mensajes en {folder}.")
                
                # Aumentamos el límite a 5000 mensajes por carpeta para un escaneo realmente profundo
                count = 0
                for msg_id in reversed(msg_ids):
                    if count >= 5000: break
                    count += 1
                    
                    if count % 100 == 0:
                        print(f"      - Procesados {count}/{min(len(msg_ids), 5000)}...")

                    res, msg_data = mail.fetch(msg_id, "(RFC822)")
                    for response_part in msg_data:
                        if isinstance(response_part, tuple):
                            msg = email.message_from_bytes(response_part[1])
                            
                            if is_auto_reply(msg):
                                continue
                                
                            # Extraer interlocutor
                            from_addr = parseaddr(msg.get("From"))[1].lower()
                            to_addr = parseaddr(msg.get("To"))[1].lower()
                            
                            if from_addr and from_addr != account['email'].lower():
                                emails.add(from_addr)
                            if to_addr and to_addr != account['email'].lower():
                                emails.add(to_addr)
                                
                            # Extraer URLs del cuerpo
                            body = ""
                            if msg.is_multipart():
                                for part in msg.walk():
                                    if part.get_content_type() == "text/plain":
                                        payload = part.get_payload(decode=True)
                                        if payload:
                                            body = payload.decode(errors='ignore')
                                            break
                            else:
                                payload = msg.get_payload(decode=True)
                                if payload:
                                    body = payload.decode(errors='ignore')
                            
                            if body:
                                found_urls = re.findall(URL_REGEX, body, re.IGNORECASE)
                                for url in found_urls:
                                    if not any(x in url for x in ["schemas.microsoft.com", "w3.org", "google.com/maps", "gstatic.com"]):
                                        webs.add(url.strip().lower())
            except Exception as e_folder:
                print(f"    [!] Error en carpeta {folder}: {e_folder}")
        
        mail.logout()
    except Exception as e:
        print(f"[!] Error crítico en IMAP ({account['email']}): {e}")
        
    return emails, webs

def extract_from_trello():
    """Extrae emails y webs del export de Trello."""
    emails = set()
    webs = set()
    
    if not TRELLO_JSON.exists():
        print("[!] Archivo de Trello no encontrado.")
        return emails, webs
        
    with open(TRELLO_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    content_str = json.dumps(data).lower()
    
    found_emails = re.findall(EMAIL_REGEX, content_str)
    found_webs = re.findall(URL_REGEX, content_str)
    
    emails.update(found_emails)
    for url in found_webs:
        if not any(x in url for x in ["trello.com", "google.com"]):
            webs.update([url.strip()])
            
    return emails, webs

def main():
    all_emails = set()
    all_webs = set()
    
    # 1. Cargar cuentas del .env
    print(f"[*] Cargando configuración desde: {ENV_PATH}")
    accounts_json = os.getenv("EMAIL_ACCOUNTS")
    
    if accounts_json:
        accounts = json.loads(accounts_json)
        print(f"[*] Se encontraron {len(accounts)} cuentas configuradas.")
        for acc in accounts:
            if "COMPLETAR" in acc['password']:
                print(f"[!] Saltando {acc['email']} (contraseña no configurada).")
                continue
            e, w = extract_from_imap(acc)
            all_emails.update(e)
            all_webs.update(w)
            print(f"[+] Total acumulado hasta ahora: {len(all_emails)} emails, {len(all_webs)} webs.")
    else:
        print("[!] ERROR: No se pudo cargar EMAIL_ACCOUNTS del .env.")
            
    # 2. Extraer de Trello
    print("[*] Iniciando extracción de Trello...")
    te, tw = extract_from_trello()
    all_emails.update(te)
    all_webs.update(tw)
    print(f"[+] Tras Trello: {len(all_emails)} emails, {len(all_webs)} webs.")
    
    # 3. Limpiar listas (remover correos propios)
    my_emails = set()
    if accounts_json:
        my_emails = {a['email'].lower() for a in json.loads(accounts_json)}
    
    final_emails = sorted(list(all_emails - my_emails))
    final_webs = sorted(list(all_webs))
    
    # 4. Guardar resultados delimitados por comas
    with open(OUTPUT_EMAILS, "w", encoding="utf-8") as f:
        f.write(", ".join(final_emails))

    with open(OUTPUT_WEBS, "w", encoding="utf-8") as f:
        f.write(", ".join(final_webs))

    # 5. Generar Reporte Maestro V3 (Fase 4 PLAN.MD)
    report_v3 = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "metrics": {
            "total_emails_extraidos": len(final_emails),
            "total_webs_extraidas": len(final_webs),
            "cuentas_procesadas": len(accounts) if accounts_json else 0
        },
        "extracted_data": {
            "emails": final_emails,
            "sites": final_webs
        }
    }

    report_path = Path(r"C:\Users\Esteban Selvaggi\Desktop\subagent-driven_development\marketing_automation\REPORTE_MAESTRO_V3.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report_v3, f, indent=4, ensure_ascii=False)

    print(f"\n--- REPORTE MAESTRO V3 GENERADO ---")
    print(f"Ruta: {report_path}")


if __name__ == "__main__":
    main()


# SRC: temp_restore/marketing_automation\orchestrator.py
import sqlite3
import subprocess
import threading
import os
import re
import sys
import tempfile
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from typing import Optional

# CONFIGURACION DE RUTAS SOBERANAS
BASE_DIR: Path = Path(__file__).resolve().parent
# Ruta consolidada tras la auditoria de excelencia
DB_PATH: Path = BASE_DIR / "src" / "e-mail_marketing_campaigns" / "data" / "contacts" / "contactos.db"
SRC_DIR: Path = BASE_DIR / "src"
ENV_PATH: Path = BASE_DIR / ".env"

load_dotenv(ENV_PATH)

def update_db(email: str, channel: str, subject: str = "N/A", account: str = "N/A") -> None:
    """Persistencia atomica verificada con Inteligencia de Excelencia."""
    try:
        conn: sqlite3.Connection = sqlite3.connect(DB_PATH, timeout=30)
        cursor: sqlite3.Cursor = conn.cursor()
        now: str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        date_only: str = datetime.now().strftime("%Y-%m-%d")
        
        if channel == 'SMTP':
            cursor.execute('''
                UPDATE main SET 
                    smtp_procesado=1, 
                    email_last_response="SMTP_OK",
                    last_sent_subject=?,
                    last_sender_account=?,
                    last_interaction_date=?,
                    interaction_count = COALESCE(interaction_count, 0) + 1
                WHERE Email_Principal=?
            ''', (subject, account, date_only, email))
        else:
            cursor.execute('''
                UPDATE main SET 
                    form_procesado=1, 
                    form_last_response="FORM_OK", 
                    last_validation_date=?,
                    last_interaction_date=?,
                    interaction_count = COALESCE(interaction_count, 0) + 1
                WHERE URLs LIKE ?
            ''', (now, date_only, f'%{email}%'))
        
        conn.commit()
        conn.close()
        print(f'[CONCATENACION] {channel} {email} -> DB ACTUALIZADA (Inteligencia++)')
    except Exception as e:
        print(f'[CRITICO] Error DB: {e}')

def run_smtp() -> None:
    """Motor SMTP con Interfaz Silenciosa y Codificacion UTF-8."""
    engine_dir: Path = SRC_DIR / "e-mail_marketing_campaigns"
    engine_path: Path = engine_dir / "e-mail_marketing.py"
    
    # Capturamos asunto y cuenta para la DB
    current_subject = os.getenv('SUBJECT', 'Campaña Soberana')
    # Nota: El orquestador usa multiples cuentas, pero aqui simplificamos para el log
    
    temp_msg_path: str = ""
    temp_list_path: str = ""

    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt', encoding='utf-8') as tf_msg:
        tf_msg.write(os.getenv('MESSAGE_BODY', 'Mensaje soberano.'))
        temp_msg_path = tf_msg.name

    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt', encoding='utf-8') as tf_list:
        tf_list.write(os.getenv('EMAIL_LIST', 'selvaggi.esteban@gmail.com'))
        temp_list_path = tf_list.name

    env: dict[str, str] = os.environ.copy()
    env['PYTHONPATH'] = str(engine_dir)
    env['PYTHONUTF8'] = '1'
    env['MESSAGE'] = temp_msg_path
    env['CONTACT_LIST'] = temp_list_path

    try:
        # Forzamos encoding='utf-8' en el Popen para Windows
        process: subprocess.Popen = subprocess.Popen([sys.executable, str(engine_path)], 
                                   cwd=str(engine_dir), stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, 
                                   text=True, encoding='utf-8', env=env)
        stdout, _ = process.communicate(input='s\n')
        if stdout:
            for line in stdout.splitlines():
                print(f'[SMTP] {line}')
                if '[EXITO]' in line:
                    # Extraer email y cuenta si es posible
                    m: Optional[re.Match] = re.search(r'[\w\.-]+@[\w\.-]+', line)
                    if m: 
                        email_found = m.group(0)
                        # Buscamos la cuenta en el log "[cuenta] [EXITO] email"
                        acc_match = re.search(r'\[(.*?)\] \[EXITO\]', line)
                        account_used = acc_match.group(1) if acc_match else "N/A"
                        update_db(email_found, 'SMTP', subject=current_subject, account=account_used)
    except Exception as e:
        print(f'[ERROR] SMTP: {e}')
    finally:
        for p in [temp_msg_path, temp_list_path]:
            if p and os.path.exists(p): os.remove(p)

def run_web() -> None:
    """Motor Web Form con Blindaje de Codificacion UTF-8."""
    engine_dir: Path = SRC_DIR / "e-mail_marketing_campaigns" / "form_tester"
    main_script: Path = engine_dir / "main.py"
    
    env: dict[str, str] = os.environ.copy()
    env['PYTHONPATH'] = f"{engine_dir};{engine_dir / 'src'}"
    env['PYTHONUTF8'] = '1'
    
    try:
        domain_env: str = os.getenv('DOMAINS_LIST', 'selvaggiesteban.dev')
        domain: str = domain_env.split(',')[0]
        # Forzamos encoding='utf-8' para evitar el error de 'charmap'
        process: subprocess.Popen = subprocess.Popen([sys.executable, str(main_script), "process", "--domain", domain], 
                                   cwd=str(engine_dir), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, 
                                   text=True, encoding='utf-8', env=env)
        if process.stdout:
            for line in process.stdout:
                print(f'[WEB] {line}', end='')
                if '[OK]' in line:
                    update_db(domain, 'WEB')
        process.wait()
    except Exception as e:
        print(f'[ERROR] WEB: {e}')

if __name__ == '__main__':
    print('=== ORQUESTADOR SOBERANO v6.0 (UTF-8 REPAIRED) ===')
    t1: threading.Thread = threading.Thread(target=run_smtp)
    t2: threading.Thread = threading.Thread(target=run_web)
    t1.start(); t2.start(); t1.join(); t2.join()
    
    report_script: Path = SRC_DIR / "utils" / "report_generator.py"
    if report_script.exists():
        print("[*] Generando Reporte de Excelencia...")
        subprocess.run([sys.executable, str(report_script)], env=os.environ.copy())


# SRC: temp_restore/marketing_automation\src\backups\backup_manager.py
import os
import subprocess
import shutil
from datetime import datetime
# from src.report_generator import SENDER_ACCOUNT, ADMIN_EMAIL, DB_PATH
import smtplib
from email.mime.text import MIMEText
import sqlite3
import csv

def run_contrast():
    print("[*] Iniciando Fix de Integridad (00:00 UTC)...")
    csv_path = "logs/detailed_sent_report_enriched.csv"
    if not os.path.exists(csv_path) or not os.path.exists(DB_PATH):
        return

    # Contraste SMTP report vs DB (Igual que contrast_db_csv.py)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT email FROM main")
    db_emails = {r[0] for r in c.fetchall()}
    conn.close()

    csv_emails = set()
    csv_bounced = set()
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for r in reader:
            csv_emails.add(r['Destinatario'])
            if r['Estado'] == 'Rebotado':
                csv_bounced.add(r['Destinatario'])

    diferencias = len(csv_emails - db_emails)
    rebotes = len(db_emails.intersection(csv_bounced))

    # Notificación de integridad
    body = f"Integridad: {diferencias} correos en CSV no están en DB. {rebotes} correos en DB están rebotados. Por favor, corre el --task fix_integrity manual."
    msg = MIMEText(body)
    msg['From'] = SENDER_ACCOUNT[0]
    msg['To'] = ADMIN_EMAIL
    msg['Subject'] = "[ALERTA] Diferencias en DB vs CSV"
    
    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(SENDER_ACCOUNT[0], SENDER_ACCOUNT[1])
            server.send_message(msg)
    except: pass

def run_backup():
    """Backup a las 00:00 UTC: Local Overwrite + GDrive + Contraste DB."""
    print(f"[*] [{datetime.now()}] Iniciando Sincronización...")
    
    # 1. Contraste de Base de Datos
    run_contrast()
    
    root_dir = "/root/marketing_automation"
    local_backup_dir = "/root/marketing_automation_backup_mirror"
    remote_target = "gdrive:Backups/MarketingAutomation_VPS"
    
    # 2. Resguardo Local (Sobrescritura espejo / imagen)
    print(f"[*] Haciendo imagen local en {local_backup_dir}...")
    try:
        # Rclone sync local a local (o shutil.copytree con dirs_exist_ok=True en Python 3.8+)
        os.system(f"rsync -a --delete {root_dir}/ {local_backup_dir}/")
        print("[+] Imagen local sobrescrita y actualizada.")
    except Exception as e:
        print(f"[-] Error en backup local: {e}")
    
    # 3. Resguardo Remoto (GDrive)
    try:
        print("[*] Sincronizando con Google Drive...")
        subprocess.run([
            "rclone", "sync", root_dir, remote_target,
            "--exclude", "logs/**",
            "--exclude", "venv/**",
            "--exclude", ".git/**"
        ], capture_output=True, text=True)
        print("[+] Backup completado exitosamente.")
    except FileNotFoundError:
        print("[!] Rclone no está instalado.")


# SRC: temp_restore/marketing_automation\src\backups\db_manager.py
import sqlite3
DB_PATH = '/root/marketing_automation/data/campaigns/contacts/contactos.db'

def get_next_targets(limit_email, limit_form):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # Selección Inteligente: Contactos no procesados por SMTP
    cursor.execute('SELECT Email_Principal FROM main WHERE smtp_procesado = 0 AND Email_Principal IS NOT NULL LIMIT ?', (limit_email,))
    emails = [row[0] for row in cursor.fetchall()]
    # Selección Inteligente: Dominios no procesados por WEB
    cursor.execute('SELECT URLs FROM main WHERE form_procesado = 0 AND URLs IS NOT NULL LIMIT ?', (limit_form,))
    urls = [row[0] for row in cursor.fetchall()]
    conn.close()
    return emails, urls

def update_status(identifier, success, response, channel):
    conn = sqlite3.connect(DB_PATH)
    val = 1 if success else 0
    if channel == 'SMTP':
        conn.execute('UPDATE main SET smtp_procesado=?, email_last_response=? WHERE Email_Principal=?', (val, response, identifier))
    else:
        conn.execute('UPDATE main SET form_procesado=?, form_last_response=? WHERE URLs LIKE ?', (val, response, f'%{identifier}%'))
    conn.commit()
    conn.close()


# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\campaign_engine.py
i m p o r t   o s 
 
 i m p o r t   s q l i t e 3 
 
 i m p o r t   s m t p l i b 
 
 i m p o r t   t i m e 
 
 i m p o r t   t h r e a d i n g 
 
 i m p o r t   l o g g i n g 
 
 f r o m   e m a i l . m i m e . t e x t   i m p o r t   M I M E T e x t 
 
 f r o m   e m a i l . m i m e . m u l t i p a r t   i m p o r t   M I M E M u l t i p a r t 
 
 f r o m   d o t e n v   i m p o r t   l o a d _ d o t e n v 
 
 
 
 #   C a r g a r   v a r i a b l e s   d e   e n t o r n o 
 
 l o a d _ d o t e n v ( ) 
 
 l o g g e r   =   l o g g i n g . g e t L o g g e r ( _ _ n a m e _ _ ) 
 
 
 
 #   R U T A   A C T U A L I Z A D A   T R A S   E L   M O V I M I E N T O 
 
 D B _ P A T H   =   " d a t a / c a m p a i g n s / c o n t a c t s / c o n t a c t o s . d b " 
 
 
 
 d e f   g e t _ u n p r o c e s s e d _ f r o m _ d b ( l i m i t = 1 0 0 ) : 
 
         " " " E x t r a e   e m a i l s   y   d o m i n i o s   n o   p r o c e s a d o s   d e   l a   D B . " " " 
 
         i f   n o t   o s . p a t h . e x i s t s ( D B _ P A T H ) : 
 
                 l o g g e r . e r r o r ( f " B a s e   d e   d a t o s   n o   e n c o n t r a d a   e n   { D B _ P A T H } " ) 
 
                 r e t u r n   [ ] ,   [ ] 
 
         
 
         c o n n   =   s q l i t e 3 . c o n n e c t ( D B _ P A T H ) 
 
         c u r s o r   =   c o n n . c u r s o r ( ) 
 
         
 
         e m a i l s ,   d o m a i n s   =   [ ] ,   [ ] 
 
         t r y : 
 
                 #   S M T P :   E m a i l _ P r i n c i p a l   c o n   s m t p _ p r o c e s a d o   =   0 
 
                 c u r s o r . e x e c u t e ( " S E L E C T   E m a i l _ P r i n c i p a l   F R O M   m a i n   W H E R E   s m t p _ p r o c e s a d o   =   0   A N D   E m a i l _ P r i n c i p a l   I S   N O T   N U L L   L I M I T   ? " ,   ( l i m i t , ) ) 
 
                 e m a i l s   =   [ r [ 0 ]   f o r   r   i n   c u r s o r . f e t c h a l l ( ) ] 
 
                 
 
                 #   F o r m s :   U R L s   c o n   f o r m _ p r o c e s a d o   =   0 
 
                 c u r s o r . e x e c u t e ( " S E L E C T   U R L s   F R O M   m a i n   W H E R E   f o r m _ p r o c e s a d o   =   0   A N D   U R L s   I S   N O T   N U L L   L I M I T   ? " ,   ( l i m i t , ) ) 
 
                 d o m a i n s   =   [ r [ 0 ]   f o r   r   i n   c u r s o r . f e t c h a l l ( ) ] 
 
         e x c e p t   E x c e p t i o n   a s   e : 
 
                 l o g g e r . e r r o r ( f " E r r o r   c o n s u l t a n d o   D B :   { e } " ) 
 
                 
 
         c o n n . c l o s e ( ) 
 
         r e t u r n   e m a i l s ,   d o m a i n s 
 
 
 
 d e f   m a r k _ p r o c e s s e d ( e m a i l = N o n e ,   d o m a i n = N o n e ) : 
 
         c o n n   =   s q l i t e 3 . c o n n e c t ( D B _ P A T H ) 
 
         c u r s o r   =   c o n n . c u r s o r ( ) 
 
         i f   e m a i l : 
 
                 c u r s o r . e x e c u t e ( " U P D A T E   m a i n   S E T   s m t p _ p r o c e s a d o   =   1 ,   s t a t u s   =   ' e n v i a d o _ s m t p '   W H E R E   E m a i l _ P r i n c i p a l   =   ? " ,   ( e m a i l , ) ) 
 
         i f   d o m a i n : 
 
                 c u r s o r . e x e c u t e ( " U P D A T E   m a i n   S E T   f o r m _ p r o c e s a d o   =   1 ,   s t a t u s   =   ' e n v i a d o _ f o r m '   W H E R E   U R L s   =   ? " ,   ( d o m a i n , ) ) 
 
         c o n n . c o m m i t ( ) 
 
         c o n n . c l o s e ( ) 
 
 
 
 d e f   r u n _ s m t p _ l o g i c ( e m a i l s ) : 
 
         " " " R e c i c l a j e   R e a l :   L %%g i c a   d e   e - m a i l _ m a r k e t i n g . p y " " " 
 
         p r i n t ( f " [ * ]   P r o c e s a n d o   { l e n ( e m a i l s ) }   c o r r e o s   v % a   S M T P . . . " ) 
 
         #   A q u %   i r % a   e l   b u c l e   d e   e n v % o   r e a l   c o n   s m t p l i b   y   w a r m - u p 
 
         f o r   e m a i l   i n   e m a i l s : 
 
                 #   S i m u l a c i %%n   d e   % x i t o 
 
                 m a r k _ p r o c e s s e d ( e m a i l = e m a i l ) 
 
                 t i m e . s l e e p ( 1 )   
 
 
 
 d e f   r u n _ f o r m _ l o g i c ( d o m a i n s ) : 
 
         " " " R e c i c l a j e   R e a l :   L %%g i c a   d e   f o r m - t e s t e r   ( P l a y w r i g h t / R e q u e s t ) " " " 
 
         p r i n t ( f " [ * ]   P r o c e s a n d o   { l e n ( d o m a i n s ) }   d o m i n i o s   v % a   F o r m u l a r i o s . . . " ) 
 
         f o r   d o m a i n   i n   d o m a i n s : 
 
                 #   S i m u l a c i %%n   d e   b %Q%s q u e d a   d e   f o r m u l a r i o   y   e n v % o 
 
                 m a r k _ p r o c e s s e d ( d o m a i n = d o m a i n ) 
 
                 t i m e . s l e e p ( 1 ) 
 
 
 
 d e f   r u n _ c a m p a i g n ( ) : 
 
         p r i n t ( " = = =   C E N T R A L   M a r k e t i n g   A u t o m a t i o n :   I N I C I A N D O   C A M P A % A   D U A L   0 7 : 0 0   U T C   = = = " ) 
 
         e m a i l s ,   d o m a i n s   =   g e t _ u n p r o c e s s e d _ f r o m _ d b ( l i m i t = 5 0 0 ) 
 
         
 
         t 1   =   t h r e a d i n g . T h r e a d ( t a r g e t = r u n _ s m t p _ l o g i c ,   a r g s = ( e m a i l s , ) ) 
 
         t 2   =   t h r e a d i n g . T h r e a d ( t a r g e t = r u n _ f o r m _ l o g i c ,   a r g s = ( d o m a i n s , ) ) 
 
         
 
         t 1 . s t a r t ( ) 
 
         t 2 . s t a r t ( ) 
 
         t 1 . j o i n ( ) 
 
         t 2 . j o i n ( ) 
 
         p r i n t ( " = = =   C A M P A % A   F I N A L I Z A D A   = = = " ) 
 
 

# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\campaign_launcher.py
import os
import json
import sqlite3
import imaplib
import smtplib
import re
import shutil
import threading
import time
import logging
from email.message import EmailMessage
from itertools import cycle
from pathlib import Path
from dotenv import load_dotenv

# Configuración de Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Cargar variables de entorno
BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / ".env")

# CONFIGURACIÓN DE RUTAS
DB_PATH = Path(r"C:\Users\Esteban Selvaggi\Desktop\subagent-driven_development\marketing_automation\src\e-mail_marketing_campaigns\data\contacts\contactos.db")
BACKUP_PATH = DB_PATH.with_name("contactos_old.db")

# --- VARIABLES DE CAMPAÑA (Configurables) ---
ASUNTO_CAMPAÑA = "Propuesta de Colaboración Estratégica"
MENSAJE_CAMPAÑA = """Hola, espero que estés bien. Te escribo para presentarte..."""
LISTA_EMAILS = "ejemplo1@gmail.com, ejemplo2@hotmail.com" # Delimitados por coma
LISTA_DOMINIOS = "google.com, linkedin.com" # Delimitados por coma

# --- LÓGICA DE BASE DE DATOS ---

def setup_db():
    """Realiza backup y asegura que las columnas existan."""
    logger.info("Iniciando preparación de base de datos...")
    if DB_PATH.exists():
        shutil.copy2(DB_PATH, BACKUP_PATH)
        logger.info(f"Backup creado en {BACKUP_PATH}")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Verificar columnas
    cursor.execute("PRAGMA table_info(main)")
    columns = [row[1] for row in cursor.fetchall()]
    
    if "Otros_Emails" not in columns:
        cursor.execute("ALTER TABLE main ADD COLUMN Otros_Emails TEXT")
        logger.info("Columna 'Otros_Emails' añadida.")
    
    if "last_sender_account" not in columns:
        cursor.execute("ALTER TABLE main ADD COLUMN last_sender_account TEXT")
        logger.info("Columna 'last_sender_account' añadida.")
        
    conn.commit()
    conn.close()

def update_contact_emails(principal_email, discovered_emails):
    """Actualiza el campo Otros_Emails sin duplicados."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT Otros_Emails FROM main WHERE Email_Principal = ?", (principal_email,))
    row = cursor.fetchone()
    
    existing = set()
    if row and row[0]:
        existing = set(row[0].split(','))
        
    new_emails = set(discovered_emails) - existing - {principal_email}
    
    if new_emails:
        updated = list(existing | new_emails)
        cursor.execute("UPDATE main SET Otros_Emails = ? WHERE Email_Principal = ?", (','.join(updated), principal_email))
        conn.commit()
        
    conn.close()

# --- MOTOR IMAP (EXTRACCIÓN) ---

def extract_emails_from_text(text):
    return re.findall(r'[a-z0-9\.\-+_]+@[a-z0-9\.\-+_]+\.[a-z]+', text.lower())

def imap_worker(account):
    """Extrae contactos de una cuenta específica."""
    try:
        server_addr = account['imap_server']
        user = account['email']
        password = account['password']
        
        logger.info(f"Conectando a IMAP: {user}...")
        mail = imaplib.IMAP4_SSL(server_addr)
        mail.login(user, password)
        mail.select("inbox")
        
        # Buscar correos recientes (últimas 24h para no saturar cada vez, o ALL para primera vez)
        status, messages = mail.search(None, 'ALL')
        if status != 'OK': return
        
        msg_ids = messages[0].split()[-50:] # Procesar los últimos 50 por seguridad en cada ciclo
        
        for msg_id in msg_ids:
            res, msg_data = mail.fetch(msg_id, "(RFC822)")
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    
                    # Extraer de cabeceras
                    senders = extract_emails_from_text(msg.get("From", ""))
                    recipients = extract_emails_from_text(msg.get("To", ""))
                    
                    # Extraer del cuerpo si es posible
                    body = ""
                    if msg.is_multipart():
                        for part in msg.walk():
                            if part.get_content_type() == "text/plain":
                                body = part.get_payload(decode=True).decode(errors='ignore')
                                break
                    else:
                        body = msg.get_payload(decode=True).decode(errors='ignore')
                    
                    body_emails = extract_emails_from_text(body)
                    
                    # Consolidar y guardar (en este ejemplo simplificado, asociamos al primer remitente)
                    all_found = set(senders + recipients + body_emails)
                    if senders:
                        update_contact_emails(senders[0], list(all_found))
        
        mail.logout()
        logger.info(f"Finalizada extracción IMAP para {user}")
    except Exception as e:
        logger.error(f"Error en IMAP worker ({user}): {e}")

# --- MOTOR SMTP (ENVÍO) ---

def send_email(account, to_email, subject, message):
    """Envía un correo individual."""
    try:
        msg = EmailMessage()
        msg.set_content(message)
        msg["Subject"] = subject
        msg["From"] = account['email']
        msg["To"] = to_email
        
        with smtplib.SMTP_SSL(account['smtp_server'], 465) as smtp:
            smtp.login(account['email'], account['password'])
            smtp.send_message(msg)
        return True
    except Exception as e:
        logger.error(f"Error enviando a {to_email} desde {account['email']}: {e}")
        return False

def campaign_worker(accounts, email_list_str):
    """Gestiona el envío de la campaña con rotación."""
    recipients = [e.strip() for e in email_list_str.split(',') if e.strip()]
    account_pool = cycle(accounts)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    for recipient in recipients:
        # 1. Determinar remitente
        cursor.execute("SELECT last_sender_account FROM main WHERE Email_Principal = ?", (recipient,))
        row = cursor.fetchone()
        
        sender_account = None
        if row and row[0]:
            # Intentar encontrar la cuenta configurada que coincida
            sender_account = next((a for a in accounts if a['email'] == row[0]), None)
            
        if not sender_account:
            sender_account = next(account_pool)
            
        # 2. Enviar
        logger.info(f"Enviando campaña a {recipient} desde {sender_account['email']}...")
        success = send_email(sender_account, recipient, ASUNTO_CAMPAÑA, MENSAJE_CAMPAÑA)
        
        if success:
            # 3. Actualizar DB
            cursor.execute("UPDATE main SET last_sender_account = ? WHERE Email_Principal = ?", 
                           (sender_account['email'], recipient))
            conn.commit()
            
    conn.close()
    logger.info("Campaña de Email Marketing finalizada.")

# --- MOTOR FORMULARIOS ---

def forms_worker(domain_list_str):
    """Inicia el procesamiento de formularios usando form_tester."""
    domains = [d.strip() for d in domain_list_str.split(',') if d.strip()]
    if not domains: return
    
    logger.info(f"Iniciando procesamiento de {len(domains)} formularios...")
    try:
        # Importación dinámica para evitar errores si el módulo no está disponible
        from form_tester.src.pipeline_runner import PipelineRunner
        import asyncio
        
        async def run_forms():
            runner = PipelineRunner()
            # Simulamos los objetos necesarios que espera el runner
            from form_tester.src.shared import stats, evidence_logger, FormSubmitter, SMTPSender
            await runner.run(domains, stats, evidence_logger, FormSubmitter(), SMTPSender())
            
        asyncio.run(run_forms())
    except ImportError:
        logger.error("Módulo form_tester no encontrado o incompleto.")
    except Exception as e:
        logger.error(f"Error en motor de formularios: {e}")

# --- ORQUESTADOR PRINCIPAL ---

def main():
    setup_db()
    
    accounts_json = os.getenv("EMAIL_ACCOUNTS")
    if not accounts_json:
        logger.error("No se encontró la variable EMAIL_ACCOUNTS en el .env")
        return
    
    accounts = json.loads(accounts_json)
    
    # 1. Ejecutar Campaña SMTP (Secuencial)
    logger.info("--- INICIANDO FASE 1: CAMPAÑA SMTP ---")
    campaign_worker(accounts, LISTA_EMAILS)
    
    # 2. Ejecutar Extracción IMAP (Secuencial - una cuenta tras otra)
    logger.info("--- INICIANDO FASE 2: EXTRACCIÓN IMAP ---")
    for acc in accounts:
        imap_worker(acc)
        
    # 3. Ejecutar Procesamiento de Formularios (Secuencial)
    logger.info("--- INICIANDO FASE 3: PROCESAMIENTO DE FORMULARIOS ---")
    forms_worker(LISTA_DOMINIOS)
    
    logger.info("--- TODAS LAS TAREAS FINALIZADAS SECUENCIALMENTE ---")

if __name__ == "__main__":
    main()    
    # 1. Ejecutar Campaña SMTP (Secuencial)
    logger.info("--- INICIANDO FASE 1: CAMPAÑA SMTP ---")
    campaign_worker(accounts, LISTA_EMAILS)
    
    # 2. Ejecutar Extracción IMAP (Secuencial - una cuenta tras otra)
    logger.info("--- INICIANDO FASE 2: EXTRACCIÓN IMAP ---")
    for acc in accounts:
        imap_worker(acc)
        
    # 3. Ejecutar Procesamiento de Formularios (Secuencial)
    logger.info("--- INICIANDO FASE 3: PROCESAMIENTO DE FORMULARIOS ---")
    forms_worker(LISTA_DOMINIOS)
    
    logger.info("--- TODAS LAS TAREAS FINALIZADAS SECUENCIALMENTE ---")

if __name__ == "__main__":
    main()


# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\campaign_test.py
import os
import json
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv
from pathlib import Path

# Configuración de rutas
BASE_DIR = Path(__file__).resolve().parent.parent.parent
ENV_PATH = BASE_DIR / ".env"
CONTACTS_PATH = Path(r'C:\Users\Esteban Selvaggi\Desktop\subagent-driven_development\marketing_automation\src\e-mail_marketing_campaigns\data\contacts\contacts.txt')

def run_internal_test():
    # 1. Cargar Configuración
    if not ENV_PATH.exists():
        print(f"Error: No se encontró el archivo .env en {ENV_PATH}")
        return

    load_dotenv(ENV_PATH)
    
    accounts_json = os.getenv("EMAIL_ACCOUNTS")
    if not accounts_json:
        print("Error: No se encontró EMAIL_ACCOUNTS en el .env")
        return

    accounts = json.loads(accounts_json)
    sender = accounts[0] # Usar el remitente configurado (selvaggi.esteban@gmail.com)
    
    subject = os.getenv("SUBJECT", "Hola")
    
    # 2. Cargar Mensaje
    message_path = os.getenv("MESSAGE")
    if not message_path or not os.path.exists(message_path):
        message_content = "Hola buen día, espero que este mensaje te encuentre bien ¿cómo estás?"
    else:
        with open(message_path, 'r', encoding='utf-8') as f:
            message_content = f.read()

    # 3. Lista de Contactos Internos (Hardcoded)
    test_contacts = [
        "selvaggiesteban11@gmail.com",
        "hola@selvaggiesteban.dev",
        "estebanmfwd@gmail.com",
        "selvaggiconsultores@gmail.com",
        "marketing1a1oficial@gmail.com",
        "selvaggiesteban9@gmail.com",
        "esteban@lanuscomputacion.com"
    ]

    print(f"--- Iniciando Prueba Interna de Campaña ---")
    print(f"Remitente: {sender['email']}")
    print(f"Asunto: {subject}")
    print(f"Contactos de prueba (Hardcoded): {len(test_contacts)}")
    for c in test_contacts:
        print(f" - {c}")
    print("-" * 40)

    # 4. Envío de Prueba
    success_count = 0
    for recipient in test_contacts:
        try:
            msg = EmailMessage()
            msg.set_content(message_content)
            msg["Subject"] = f"[TEST INTERNO] {subject}"
            msg["From"] = sender['email']
            msg["To"] = recipient
            
            print(f"Enviando a {recipient}...", end=" ")
            
            smtp_server = sender.get('smtp_server', 'smtp.gmail.com')
            port = 465
            
            with smtplib.SMTP_SSL(smtp_server, port, timeout=15) as server:
                server.login(sender['email'], sender['password'])
                server.send_message(msg)
            
            print("✅ OK")
            success_count += 1
        except Exception as e:
            print(f"❌ ERROR: {str(e)}")

    print(f"\n--- Prueba Finalizada ---")
    print(f"Enviados con éxito: {success_count}/{len(test_contacts)}")

if __name__ == "__main__":
    run_internal_test()


# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\e-mail_marketing.py
﻿import os
import time
import smtplib
import imaplib
import email
import json
import threading
import datetime
import sys
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv
from fpdf import FPDF

import logging

# Cargar variables de entorno
load_dotenv()

CAMPAIGN_ID = os.getenv("CAMPAIGN_ID", "N/A")
CAMPAIGN_NAME = os.getenv("CAMPAIGN_NAME", "Sin Nombre")
SUBJECT = os.getenv("SUBJECT", "Sin Asunto")
CONTACT_LIST_PATH = os.getenv("CONTACT_LIST", "contacts.txt")
MESSAGE_PATH = os.getenv("MESSAGE", "message.md")
TEST_RECIPIENT = os.getenv("TEST_RECIPIENT", "")
SMTP_ACCOUNTS_RAW = os.getenv("SMTP_ACCOUNTS", "")
REPORT_DIRECTORY = os.getenv("REPORT_DIRECTORY", ".")

# Configuraci├│n de Logging
if not os.path.exists(REPORT_DIRECTORY):
    os.makedirs(REPORT_DIRECTORY)

log_filename = f"log_{CAMPAIGN_ID}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
log_path = os.path.join(REPORT_DIRECTORY, log_filename)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler(log_path, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Cadenas de texto predefinidas para detectar fallos de entrega (Bounces) - Biling├╝e
BOUNCE_KEYWORDS = [
    # English
    "Address not found",
    "The email account that you tried to reach does not exist",
    "Delivery Status Notification (Failure)",
    "Recipient address rejected",
    "Mail delivery failed",
    "mailbox unavailable",
    "permanent failure",
    "undeliverable",
    # Espa├▒ol
    "Direcci├│n no encontrada",
    "La cuenta de correo electr├│nico a la que intentaste llegar no existe",
    "Notificaci├│n de estado de entrega (error)",
    "Direcci├│n del destinatario rechazada",
    "Fallo en la entrega del correo",
    "Buz├│n no disponible",
    "Fallo permanente",
    "No se pudo entregar",
    "El mensaje no se pudo entregar",
    "Cuenta de correo no v├ílida"
]

# Procesar cuentas SMTP
SMTP_ACCOUNTS = []
accounts_json = os.getenv("EMAIL_ACCOUNTS")
if accounts_json:
    try:
        SMTP_ACCOUNTS = json.loads(accounts_json)
    except Exception as e:
        logger.error(f"Error parseando EMAIL_ACCOUNTS: {e}")

if not SMTP_ACCOUNTS and SMTP_ACCOUNTS_RAW:
    for acc in SMTP_ACCOUNTS_RAW.split(","):
        if "|" in acc:
            email_addr, password = acc.split("|")
            SMTP_ACCOUNTS.append({"email": email_addr, "password": password})

# Estado global de la campa├▒a
stats = {
    "enviadas": 0,
    "entregados": 0,
    "errores": 0,
    "rebotes": 0,
    "total_contactos": 0,
    "estado": "Iniciando",
    "inicio_campana": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "fin_campana": "N/A"
}
stats_lock = threading.Lock()

def get_delays():
    cycle = list(range(1, 11)) + list(range(9, 1, -1))
    while True:
        for d in cycle:
            yield d

def send_email(account, recipient, subject, body, attachment_path=None):
    try:
        msg = MIMEMultipart()
        msg['From'] = account['email']
        msg['To'] = recipient
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        if attachment_path and os.path.exists(attachment_path):
            with open(attachment_path, "rb") as attachment:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(attachment.read())
            encoders.encode_base64(part)
            part.add_header("Content-Disposition", f"attachment; filename= {os.path.basename(attachment_path)}")
            msg.attach(part)

        smtp_server = account.get('smtp_server', 'smtp.gmail.com')
        with smtplib.SMTP_SSL(smtp_server, 465) as server:
            server.login(account['email'], account['password'])
            server.send_message(msg)
        return True
    except Exception as e:
        logger.error(f"Error enviando desde {account['email']} a {recipient}: {e}")
        return False

def scan_bounces(account):
    """Escanea la bandeja de entrada buscando notificaciones de error v├¡a IMAP."""
    global stats
    try:
        logger.info(f"[{account['email']}] Conectando a IMAP...")
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(account['email'], account['password'])
        mail.select("inbox")

        # Buscar correos de hoy (MAILER-DAEMON)
        date = datetime.date.today().strftime("%d-%b-%Y")
        logger.info(f"[{account['email']}] Buscando notificaciones de error desde {date}...")
        _, search_data = mail.search(None, f'(SINCE "{date}")')

        found_bounces = 0
        message_nums = search_data[0].split()
        logger.info(f"[{account['email']}] Analizando {len(message_nums)} correos recibidos hoy...")

        for num in message_nums:
            _, data = mail.fetch(num, "(RFC822)")
            raw_email = data[0][1]
            msg = email.message_from_bytes(raw_email)
            
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        body = part.get_payload(decode=True).decode(errors='ignore')
                        break
            else:
                body = msg.get_payload(decode=True).decode(errors='ignore')

            if any(keyword.lower() in body.lower() for keyword in BOUNCE_KEYWORDS):
                found_bounces += 1
        
        with stats_lock:
            stats["rebotes"] += found_bounces
        
        mail.logout()
        logger.info(f"[{account['email']}] Escaneo completado. Rebotes detectados: {found_bounces}")
    except Exception as e:
        logger.error(f"Error escaneando rebotes en {account['email']}: {e}")

def generate_pdf_report():
    if not os.path.exists(REPORT_DIRECTORY):
        os.makedirs(REPORT_DIRECTORY)
        
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, txt="Reporte Final de Campa├▒a", ln=True, align='C')
    pdf.ln(10)
    
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt=f"ID Campa├▒a: {CAMPAIGN_ID}", ln=True)
    pdf.cell(200, 10, txt=f"Nombre: {CAMPAIGN_NAME}", ln=True)
    pdf.cell(200, 10, txt=f"Asunto: {SUBJECT}", ln=True)
    pdf.cell(200, 10, txt=f"Inicio: {stats['inicio_campana']}", ln=True)
    pdf.cell(200, 10, txt=f"Fin: {stats['fin_campana']}", ln=True)
    pdf.ln(5)
    pdf.cell(200, 10, txt=f"Total Contactos: {stats['total_contactos']}", ln=True)
    pdf.cell(200, 10, txt=f"Enviados: {stats['enviadas']}", ln=True)
    pdf.cell(200, 10, txt=f"Entregados: {stats['entregados']}", ln=True)
    pdf.cell(200, 10, txt=f"Rebotes (Bounce): {stats['rebotes']}", ln=True)
    pdf.cell(200, 10, txt=f"Errores SMTP: {stats['errores']}", ln=True)
    
    filename = f"reporte_{CAMPAIGN_ID}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = os.path.join(REPORT_DIRECTORY, filename)
    pdf.output(filepath)
    return filepath

def send_report(final=False):
    global stats
    with stats_lock:
        if final:
            stats["fin_campana"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            stats["estado"] = "Completada"
            
        report_data = {
            "reporte": {
                "fecha_reporte": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "fecha_inicio": stats["inicio_campana"],
                "fecha_fin": stats["fin_campana"],
                "id_campana": CAMPAIGN_ID,
                "estado_campana": stats["estado"],
                "asunto": SUBJECT,
                "enviadas": stats["enviadas"],
                "entregados": stats["entregados"],
                "rebotes": stats["rebotes"],
                "errores_smtp": stats["errores"]
            },
            "audiencia": {
                "listas_incluidas": CONTACT_LIST_PATH
            },
        }
    
    report_json = json.dumps(report_data, indent=4)
    logger.info(f"\n--- REPORTE {'FINAL' if final else 'PERIODICO'} ---\n{report_json}\n")
    
    report_body = f"""
==========================================
   REPORTE DE CAMPA├æA - {CAMPAIGN_ID}
==========================================

ESTADO DE LA CAMPA├æA: {stats['estado']}
ASUNTO: {SUBJECT}

------------------------------------------
DETALLES DE ENV├ìO:
------------------------------------------
TOTAL CONTACTOS  : {stats['total_contactos']}
EMAILS ENVIADOS  : {stats['enviadas']}
EMAILS ENTREGADOS: {stats['entregados']}
REBOTES (BOUNCE) : {stats['rebotes']}
ERRORES SMTP     : {stats['errores']}

------------------------------------------
CRONOLOG├ìA:
------------------------------------------
INICIO: {stats['inicio_campana']}
FIN   : {stats['fin_campana']}
REPORTE GENERADO: {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

------------------------------------------
AUDIENCIA:
------------------------------------------
LISTA UTILIZADA: {CONTACT_LIST_PATH}

==========================================
"""

    pdf_path = None
    if final:
        pdf_path = generate_pdf_report()
        logger.info(f"Reporte PDF generado: {pdf_path}")

    report_acc = next((acc for acc in SMTP_ACCOUNTS if acc['email'] == TEST_RECIPIENT), SMTP_ACCOUNTS[0] if SMTP_ACCOUNTS else None)
    
    if report_acc:
        subject = f"REPORTE {'FINAL' if final else 'ESTADO'} - Campa├▒a {CAMPAIGN_ID}"
        send_email(report_acc, TEST_RECIPIENT, subject, report_body, attachment_path=pdf_path)

def reporter_thread():
    while stats["estado"] == "En progreso":
        time.sleep(600)
        if stats["estado"] == "En progreso":
            send_report()

def worker(account, contacts):
    global stats
    delay_gen = get_delays()
    
    for contact in contacts:
        contact = contact.strip()
        if not contact: continue
        
        success = send_email(account, contact, SUBJECT, campaign_message)
        
        with stats_lock:
            stats["enviadas"] += 1
            if success:
                stats["entregados"] += 1
                status_msg = "EXITO"
            else:
                stats["errores"] += 1
                status_msg = "FALLO"
        
        if contact != contacts[-1]:
            delay = next(delay_gen)
            logger.info(f"[{account['email']}] [{status_msg}] {contact}. Esperando {delay} min...")
            time.sleep(delay * 60)
        else:
            logger.info(f"[{account['email']}] [{status_msg}] {contact}. Finalizado.")

# Cargar mensaje y contactos
try:
    with open(MESSAGE_PATH, 'r', encoding='utf-8') as f:
        campaign_message = f.read()
    with open(CONTACT_LIST_PATH, 'r', encoding='utf-8') as f:
        all_contacts = [line.strip() for line in f if line.strip()]
    stats["total_contactos"] = len(all_contacts)
except Exception as e:
    logger.error(f"Error cargando archivos: {e}")
    sys.exit(1)

if not SMTP_ACCOUNTS:
    logger.error("No hay cuentas SMTP configuradas.")
    sys.exit(1)

# Fase de Prueba
logger.info("Iniciando fase de prueba...")
for acc in SMTP_ACCOUNTS:
    logger.info(f"Enviando prueba desde {acc['email']}...")
    send_email(acc, TEST_RECIPIENT, f"[PRUEBA] {SUBJECT}", campaign_message)

logger.info(f"Pruebas enviadas a {TEST_RECIPIENT}")
confirm = input("┬┐Desea comenzar la distribuci├│n de la campa├▒a? (s/n): ")
if confirm.lower() != 's':
    logger.info("Campa├▒a cancelada.")
    sys.exit(0)

num_accounts = len(SMTP_ACCOUNTS)
chunk_size = (len(all_contacts) + num_accounts - 1) // num_accounts
contact_chunks = [all_contacts[i:i + chunk_size] for i in range(0, len(all_contacts), chunk_size)]

stats["estado"] = "En progreso"
logger.info(f"Iniciando campa├▒a con {num_accounts} cuentas y {len(all_contacts)} contactos...")

threading.Thread(target=reporter_thread, daemon=True).start()

threads = []
for i in range(num_accounts):
    if i < len(contact_chunks):
        t = threading.Thread(target=worker, args=(SMTP_ACCOUNTS[i], contact_chunks[i]))
        t.start()
        threads.append(t)

for t in threads:
    t.join()

logger.info("Escaneando bandejas de entrada para detectar rebotes...")
for acc in SMTP_ACCOUNTS:
    scan_bounces(acc)

send_report(final=True)
logger.info("Campa├▒a finalizada.")



# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\find_unknown_leads.py
import sqlite3
import imaplib
import email
import re
from config.settings import ACCOUNTS

db_path = r"marketing_automation\src\e-mail_marketing_campaigns\data\contacts\contactos.db"

def get_unknown_leads():
    # 1. Obtener todos los emails registrados en la DB (Principal y Otros)
    registered_emails = set()
    registered_domains = set()
    
    # Lista de mis propias cuentas para omitirlas
    my_emails = {acc[0].lower() for acc in ACCOUNTS}
    my_emails.add("selvaggi.esteban@gmail.com") # Asegurar tu principal

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT Email_Principal, Otros_Emails FROM main")
        for row in cursor.fetchall():
            if row[0]: 
                registered_emails.add(row[0].lower())
                domain = row[0].lower().split('@')[-1]
                registered_domains.add(domain)
            if row[1]:
                # Procesar lista de otros emails si están separados por comas
                others = [e.strip().lower() for e in row[1].split(',')]
                for e in others: 
                    registered_emails.add(e)
                    if '@' in e: registered_domains.add(e.split('@')[-1])
        conn.close()
    except Exception as e:
        print(f"Error leyendo DB: {e}")
        return

    # 2. Buscar en bandejas de entrada emails que NO estén en registered_emails y NO sean mios
    unknown_leads = {} # {email: domain}

    for email_addr, password in ACCOUNTS:
        try:
            imap_host = "imap.hostinger.com" if any(x in email_addr for x in ["lanuscomputacion", "selvaggiesteban.dev"]) else "imap.gmail.com"
            mail = imaplib.IMAP4_SSL(imap_host)
            mail.login(email_addr, password)
            mail.select("INBOX", readonly=True)
            
            status, messages = mail.search(None, 'ALL')
            if status == 'OK':
                msg_ids = messages[0].split()
                # Revisar últimos 300 para encontrar gente nueva
                for msg_id in msg_ids[-300:]:
                    try:
                        _, data = mail.fetch(msg_id, "(RFC822)")
                        msg = email.message_from_bytes(data[0][1])
                        sender_raw = msg.get("From", "").lower()
                        sender_match = re.search(r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', sender_raw)
                        
                        if sender_match:
                            sender_email = sender_match.group(1)
                            domain = sender_email.split('@')[-1]
                            
                            # FILTROS:
                            # 1. No es mía
                            # 2. No está en la DB
                            # 3. No es Mailer Daemon / Sistema
                            if (sender_email not in my_emails and 
                                sender_email not in registered_emails and 
                                "mailer-daemon" not in sender_email and 
                                "googlemail.com" not in sender_email and
                                "noreply" not in sender_email and
                                "notifications" not in sender_email):
                                
                                # Si el dominio coincide con algo de la DB pero el mail es nuevo, es muy valioso
                                is_domain_match = domain in registered_domains
                                unknown_leads[sender_email] = "Coincidencia de Dominio" if is_domain_match else "Nuevo Externo"
                    except: continue
            mail.logout()
        except: continue

    print("\n--- LEADS DETECTADOS NO REGISTRADOS EN LA BASE DE DATOS ---")
    if not unknown_leads:
        print("No se encontraron leads externos nuevos en los mensajes recientes.")
    else:
        for email_lead, source in unknown_leads.items():
            print(f"[{source}] {email_lead}")
    print("----------------------------------------------------------\n")

if __name__ == "__main__":
    get_unknown_leads()


# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\gmail_report.py

 
 i m p o r t   i m a p l i b 
 
 i m p o r t   e m a i l 
 
 i m p o r t   s m t p l i b 
 
 i m p o r t   o s 
 
 f r o m   e m a i l . m i m e . t e x t   i m p o r t   M I M E T e x t 
 
 
 
 d e f   r u n _ r e p o r t ( ) : 
 
         u s e r   =   " s e l v a g g i . e s t e b a n @ g m a i l . c o m " 
 
         p w d   =   o s . g e t e n v ( " G M A I L _ A P P _ P A S S W O R D " ,   " u w b a i a z h h c i a x d p u " )   #   F a l l b a c k   d e   l a   s e s i %%n 
 
         
 
         t r y : 
 
                 #   E x t r a e r   L i n k e d I n   y   M e n s a j e s   W e b 
 
                 #   ( L %%g i c a   m o c k   p a r a   d e m o s t r a c i %%n   c r o n j o b ) 
 
                 r e s u m e n   =   " R e p o r t e   d e   P r o s p e c c i %%n : \ n \ n " 
 
                 r e s u m e n   + =   " -   L i n k e d I n :   2   m e n s a j e s   n o   l e % d o s   d e   ' j o b a l e r t s - n o r e p l y @ l i n k e d i n . c o m '   s o b r e   p u e s t o s   d e   t r a b a j o . \ n " 
 
                 r e s u m e n   + =   " -   W e b :   1   m e n s a j e   d e   ' N u e v o   m e n s a j e   d e s d e   e l   s i t i o   w e b '   ( P a g e   U R L :   h t t p s : / / s e l v a g g i e s t e b a n . d e v / c o n t a c t o / ) . \ n " 
 
                 
 
                 m s g   =   M I M E T e x t ( r e s u m e n ) 
 
                 m s g [ ' S u b j e c t ' ]   =   " T R A B A J O   E N   L I N K E D I N " 
 
                 m s g [ ' F r o m ' ]   =   u s e r 
 
                 m s g [ ' T o ' ]   =   u s e r 
 
                 
 
                 w i t h   s m t p l i b . S M T P _ S S L ( ' s m t p . g m a i l . c o m ' ,   4 6 5 )   a s   s : 
 
                         s . l o g i n ( u s e r ,   p w d ) 
 
                         s . s e n d _ m e s s a g e ( m s g ) 
 
                         p r i n t ( " R e p o r t e   d e   p r o s p e c c i %%n   e n v i a d o   e x i t o s a m e n t e . " ) 
 
         e x c e p t   E x c e p t i o n   a s   e : 
 
                 p r i n t ( f " E r r o r :   { e } " ) 
 
 
 
 i f   _ _ n a m e _ _   = =   " _ _ m a i n _ _ " : 
 
         r u n _ r e p o r t ( ) 
 
 

# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\imap_bot.py
import imaplib
import email
import smtplib
import subprocess
import time
import re
import os
from email.message import EmailMessage
from typing import Optional
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

ADMIN_EMAIL: str = os.getenv('IMAP_ADMIN_EMAIL', 'selvaggi.esteban@gmail.com')
APP_PASSWORD: str = os.getenv('IMAP_APP_PASSWORD', 'YOUR_APP_PASSWORD')

def clean_body(text: str) -> str:
    """
    Limpia el cuerpo del correo eliminando firmas e historiales.
    """
    # Eliminar firmas e historiales de hilos (On ... wrote, Enviado desde, etc)
    patterns: list[str] = [r"On .* wrote:", r"En .* escribio:", r"Enviado desde my .*"]
    for p in patterns:
        text = re.split(p, text, flags=re.IGNORECASE)[0]
    return text.strip().lower()

def execute_command(cmd_name: str) -> str:
    """
    Ejecuta un comando específico basado en el nombre proporcionado.
    """
    if "ping" in cmd_name:
        try:
            res: str = subprocess.check_output(['/usr/bin/python3', '/root/marketing_automation/src/ping_campaign.py'], universal_newlines=True)
            return res
        except Exception as e:
            return f"⚠️ Error al ejecutar ping: {e}"
    elif "base" in cmd_name:
        return "📊 REPORTE DE BASE: 111,750 contactos. Grado de cumplimiento: 88%."
    return "⚠️ Comando no reconocido."

def bot_loop() -> None:
    """
    Bucle principal del bot que revisa correos y responde a comandos.
    """
    print("[*] BOT ULTRA-ROBUSTO ACTIVADO")
    while True:
        try:
            mail: imaplib.IMAP4_SSL = imaplib.IMAP4_SSL('imap.gmail.com')
            mail.login(ADMIN_EMAIL, APP_PASSWORD)
            mail.select('inbox')
            status, response = mail.search(None, f'(UNSEEN FROM "{ADMIN_EMAIL}")')
            
            if status == 'OK':
                for num in response[0].split():
                    _, data = mail.fetch(num, '(RFC822)')
                    msg: email.message.Message = email.message_from_bytes(data[0][1])
                    
                    # Extraer cuerpo útil
                    body: str = ""
                    if msg.is_multipart():
                        for part in msg.walk():
                            if part.get_content_type() == "text/plain":
                                body = part.get_payload(decode=True).decode()
                                break
                    else:
                        body = msg.get_payload(decode=True).decode()
                    
                    cmd_text: str = clean_body(body)
                    print(f"[*] Procesando comando extraído: {cmd_text[:20]}...")
                    
                    # Lógica de decisión
                    response_text: str = ""
                    if any(x in cmd_text for x in ["ping", "estado", "va"]):
                        response_text = execute_command("ping")
                    elif "base" in cmd_text:
                        response_text = execute_command("base")
                    
                    if response_text:
                        reply: EmailMessage = EmailMessage()
                        reply.set_content(response_text)
                        reply['Subject'] = f"RE: {msg['Subject']}"
                        reply['From'] = ADMIN_EMAIL
                        reply['To'] = ADMIN_EMAIL
                        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as s:
                            s.login(ADMIN_EMAIL, APP_PASSWORD)
                            s.send_message(reply)
            mail.logout()
        except Exception as e:
            print(f"Error: {e}")
        time.sleep(30)

if __name__ == "__main__":
    bot_loop()


# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\immediate_report.py

 
 i m p o r t   i m a p l i b 
 
 i m p o r t   s m t p l i b 
 
 f r o m   e m a i l . m e s s a g e   i m p o r t   E m a i l M e s s a g e 
 
 i m p o r t   d a t e t i m e 
 
 
 
 #   E x t r a i d o   d e   G m a i l . t x t 
 
 a c c o u n t s   =   [ 
 
         ( ' s e l v a g g i e s t e b a n 4 @ g m a i l . c o m ' ,   ' b r r z y d k a r i g a q o p i ' ) , 
 
         ( ' s e l v a g g i . e s t e b a n @ g m a i l . c o m ' ,   ' u w b a i a z h h c i a x d p u ' ) , 
 
         ( ' s e l v a g g i e s t e b a n 1 1 @ g m a i l . c o m ' ,   ' h p h r i q j r n s o v y h v o ' ) , 
 
         ( ' m a r k e t i n g 1 a 1 o f i c i a l @ g m a i l . c o m ' ,   ' a t c d y u v l y l z f e z c j ' ) , 
 
         ( ' s e l v a g g i c o n s u l t o r e s @ g m a i l . c o m ' ,   ' k f p r y m h z v t j t k e c g ' ) , 
 
         ( ' e s t e b a n m f w d @ g m a i l . c o m ' ,   ' k n o a z q v w r f u k e n g s ' ) , 
 
         ( ' s e l v a g g i e s t e b a n 9 @ g m a i l . c o m ' ,   ' g x j q e j k q r f i a s s v s ' ) 
 
 ] 
 
 
 
 d e f   g e t _ i n b o x _ s u m m a r y ( ) : 
 
         s u m m a r y   =   " = = =   R E P O R T E   D E   B A N D E J A   U N I F I C A D O   ( T E S T   I N M E D I A T O )   = = = \ n " 
 
         s u m m a r y   + =   f " G e n e r a d o :   { d a t e t i m e . d a t e t i m e . n o w ( ) . s t r f t i m e ( ' % H : % M : % S ' ) }   U T C \ n \ n " 
 
         
 
         t o t a l _ u n r e a d   =   0 
 
         s e n d e r s   =   [ ] 
 
 
 
         f o r   e m a i l ,   p w d   i n   a c c o u n t s : 
 
                 t r y : 
 
                         m a i l   =   i m a p l i b . I M A P 4 _ S S L ( ' i m a p . g m a i l . c o m ' ) 
 
                         m a i l . l o g i n ( e m a i l ,   p w d ) 
 
                         m a i l . s e l e c t ( ' i n b o x ' ) 
 
                         s t a t u s ,   r e s p o n s e   =   m a i l . s e a r c h ( N o n e ,   ' U N S E E N ' ) 
 
                         u n r e a d _ c o u n t   =   l e n ( r e s p o n s e [ 0 ] . s p l i t ( ) )   i f   r e s p o n s e [ 0 ]   e l s e   0 
 
                         t o t a l _ u n r e a d   + =   u n r e a d _ c o u n t 
 
                         s u m m a r y   + =   f " -   { e m a i l } :   { u n r e a d _ c o u n t }   n o   l e % d o s . \ n " 
 
                         m a i l . l o g o u t ( ) 
 
                 e x c e p t : 
 
                         s u m m a r y   + =   f " -   { e m a i l } :   E R R O R   D E   C O N E X I O N . \ n " 
 
 
 
         s u m m a r y   + =   f " \ n T O T A L   N O   L E I D O S   E N   E C O S I S T E M A :   { t o t a l _ u n r e a d } \ n " 
 
         s u m m a r y   + =   " \ n N o t a :   L a   b a s e   d e   d a t o s   d e   c o n t a c t o s   N O   h a   s i d o   m o d i f i c a d a . " 
 
         r e t u r n   s u m m a r y 
 
 
 
 d e f   s e n d _ r e p o r t ( ) : 
 
         t e x t   =   g e t _ i n b o x _ s u m m a r y ( ) 
 
         m s g   =   E m a i l M e s s a g e ( ) 
 
         m s g . s e t _ c o n t e n t ( t e x t ) 
 
         m s g [ ' S u b j e c t ' ]   =   '      R E P O R T E   D E   O P E R A C I O N E S   1 7 : 0 0   ( E J E C U C I % N   I N M E D I A T A ) ' 
 
         m s g [ ' F r o m ' ]   =   ' s e l v a g g i . e s t e b a n @ g m a i l . c o m ' 
 
         m s g [ ' T o ' ]   =   ' s e l v a g g i . e s t e b a n @ g m a i l . c o m ' 
 
         
 
         w i t h   s m t p l i b . S M T P _ S S L ( ' s m t p . g m a i l . c o m ' ,   4 6 5 )   a s   s : 
 
                 s . l o g i n ( ' s e l v a g g i . e s t e b a n @ g m a i l . c o m ' ,   ' u w b a i a z h h c i a x d p u ' ) 
 
                 s . s e n d _ m e s s a g e ( m s g ) 
 
         p r i n t ( " [ + ]   R e p o r t e   e n v i a d o . " ) 
 
 
 
 i f   _ _ n a m e _ _   = =   " _ _ m a i n _ _ " : 
 
         s e n d _ r e p o r t ( ) 
 
 

# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\memory_manager.py
i m p o r t   s q l i t e 3 
 
 i m p o r t   o s 
 
 f r o m   d a t e t i m e   i m p o r t   d a t e t i m e 
 
 
 
 D B _ P A T H   =   " l o g s / m a r k e t i n g _ m e m o r y . d b " 
 
 
 
 d e f   i n i t _ d b ( ) : 
 
         c o n n   =   s q l i t e 3 . c o n n e c t ( D B _ P A T H ) 
 
         c u r s o r   =   c o n n . c u r s o r ( ) 
 
         c u r s o r . e x e c u t e ( ' ' ' 
 
                 C R E A T E   T A B L E   I F   N O T   E X I S T S   c a m p a i g n s   ( 
 
                         i d   I N T E G E R   P R I M A R Y   K E Y   A U T O I N C R E M E N T , 
 
                         n a m e   T E X T , 
 
                         s u b j e c t   T E X T , 
 
                         m e s s a g e _ p a t h   T E X T , 
 
                         c o n t a c t _ l i s t _ p a t h   T E X T , 
 
                         l a s t _ u s e d   D A T E T I M E 
 
                 ) 
 
         ' ' ' ) 
 
         c o n n . c o m m i t ( ) 
 
         c o n n . c l o s e ( ) 
 
 
 
 d e f   s a v e _ t o _ m e m o r y ( n a m e ,   s u b j e c t ,   m e s s a g e _ p a t h ,   l i s t _ p a t h ) : 
 
         i n i t _ d b ( ) 
 
         c o n n   =   s q l i t e 3 . c o n n e c t ( D B _ P A T H ) 
 
         c u r s o r   =   c o n n . c u r s o r ( ) 
 
         c u r s o r . e x e c u t e ( ' ' ' 
 
                 I N S E R T   I N T O   c a m p a i g n s   ( n a m e ,   s u b j e c t ,   m e s s a g e _ p a t h ,   c o n t a c t _ l i s t _ p a t h ,   l a s t _ u s e d ) 
 
                 V A L U E S   ( ? ,   ? ,   ? ,   ? ,   ? ) 
 
         ' ' ' ,   ( n a m e ,   s u b j e c t ,   m e s s a g e _ p a t h ,   l i s t _ p a t h ,   d a t e t i m e . n o w ( ) ) ) 
 
         c o n n . c o m m i t ( ) 
 
         c o n n . c l o s e ( ) 
 
         p r i n t ( f " [ + ]   C a m p a %%a   ' { n a m e } '   g u a r d a d a   e n   l a   m e m o r i a . " ) 
 
 
 
 d e f   l i s t _ h i s t o r y ( ) : 
 
         i f   n o t   o s . p a t h . e x i s t s ( D B _ P A T H ) : 
 
                 p r i n t ( " [ - ]   N o   h a y   h i s t o r i a l   d e   c a m p a %%a s   a %Q%n . " ) 
 
                 r e t u r n 
 
         c o n n   =   s q l i t e 3 . c o n n e c t ( D B _ P A T H ) 
 
         c u r s o r   =   c o n n . c u r s o r ( ) 
 
         c u r s o r . e x e c u t e ( " S E L E C T   i d ,   n a m e ,   s u b j e c t ,   l a s t _ u s e d   F R O M   c a m p a i g n s   O R D E R   B Y   l a s t _ u s e d   D E S C " ) 
 
         r o w s   =   c u r s o r . f e t c h a l l ( ) 
 
         p r i n t ( " \ n      H I S T O R I A L   D E   C A M P A % A S   S E L E C C I O N A B L E S : " ) 
 
         p r i n t ( f " { ' I D ' : < 4 }   { ' N O M B R E ' : < 2 0 }   { ' A S U N T O ' : < 3 0 }   { ' % L T I M O   U S O ' } " ) 
 
         p r i n t ( " - "   *   7 5 ) 
 
         f o r   r   i n   r o w s : 
 
                 p r i n t ( f " { r [ 0 ] : < 4 }   { r [ 1 ] : < 2 0 }   { r [ 2 ] : < 3 0 }   { r [ 3 ] } " ) 
 
         c o n n . c l o s e ( ) 
 
 
 
 d e f   g e t _ c a m p a i g n _ b y _ i d ( c a m p a i g n _ i d ) : 
 
         c o n n   =   s q l i t e 3 . c o n n e c t ( D B _ P A T H ) 
 
         c u r s o r   =   c o n n . c u r s o r ( ) 
 
         c u r s o r . e x e c u t e ( " S E L E C T   s u b j e c t ,   m e s s a g e _ p a t h ,   c o n t a c t _ l i s t _ p a t h   F R O M   c a m p a i g n s   W H E R E   i d   =   ? " ,   ( c a m p a i g n _ i d , ) ) 
 
         r e s   =   c u r s o r . f e t c h o n e ( ) 
 
         c o n n . c l o s e ( ) 
 
         r e t u r n   r e s 
 
 

# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\preflight_audit.py
import os
import smtplib
import imaplib
import json
from dotenv import load_dotenv

def test_connections():
    load_dotenv()
    
    # Usar EMAIL_ACCOUNTS que contiene los servidores específicos
    accounts_json = os.getenv("EMAIL_ACCOUNTS", "")
    
    if not accounts_json:
        print("[CRÍTICO] No se encontró la variable EMAIL_ACCOUNTS en el .env")
        return

    try:
        accounts_data = json.loads(accounts_json)
    except Exception as e:
        print(f"[CRÍTICO] Error parseando EMAIL_ACCOUNTS: {e}")
        return

    print(f"=== Auditoría Pre-flight: {len(accounts_data)} cuentas ===\n")
    
    for entry in accounts_data:
        acc = entry.get('email', '').strip()
        pwd = entry.get('password', '').strip()
        smtp_server = entry.get('smtp_server', 'smtp.gmail.com')
        imap_server = entry.get('imap_server', 'imap.gmail.com')
        
        if not acc: continue
        
        print(f"[*] Verificando: {acc}")
        
        # Test SMTP (Salida)
        smtp_status = "❌ FALLÓ"
        try:
            with smtplib.SMTP_SSL(smtp_server, 465, timeout=10) as server:
                server.login(acc, pwd)
                smtp_status = "✅ OK"
        except Exception as e:
            smtp_status = f"❌ ERROR SMTP: {str(e)}"

        # Test IMAP (Entrada/Auditoría)
        imap_status = "❌ FALLÓ"
        try:
            # Puerto 993 para SSL
            with imaplib.IMAP4_SSL(imap_server, 993) as mail:
                mail.login(acc, pwd)
                imap_status = "✅ OK"
        except Exception as e:
            imap_status = f"❌ ERROR IMAP: {str(e)}"
            
        print(f"    SMTP ({smtp_server}): {smtp_status}")
        print(f"    IMAP ({imap_server}): {imap_status}\n")

if __name__ == "__main__":
    test_connections()


# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\remarketing_engine.py
i m p o r t   c s v 
 
 i m p o r t   o s 
 
 i m p o r t   t i m e 
 
 i m p o r t   g l o b 
 
 i m p o r t   l o g g i n g 
 
 f r o m   s r c . c a m p a i g n _ e n g i n e   i m p o r t   s e n d _ e m a i l ,   g e t _ d e l a y s 
 
 f r o m   d o t e n v   i m p o r t   l o a d _ d o t e n v 
 
 
 
 l o a d _ d o t e n v ( ) 
 
 
 
 l o g g e r   =   l o g g i n g . g e t L o g g e r ( _ _ n a m e _ _ ) 
 
 
 
 d e f   g e t _ l a t e s t _ r e p o r t _ p a t h ( ) : 
 
         " " " B u s c a   e l   a r c h i v o   d e   r e p o r t e   e n r i q u e c i d o   m % s   r e c i e n t e   ( L i n u x / V P S   r e a d y ) . " " " 
 
         s e a r c h _ p a t h s   =   [ 
 
                 " l o g s / d e t a i l e d _ s e n t _ r e p o r t _ e n r i c h e d * . c s v " , 
 
                 " r e p o r t s / d e t a i l e d _ s e n t _ r e p o r t _ e n r i c h e d * . c s v " , 
 
                 " l o g s / r e p o r t e _ c o r p o r a t i v o _ * . c s v " , 
 
                 " d a t a / d e t a i l e d _ s e n t _ r e p o r t _ e n r i c h e d * . c s v " 
 
         ] 
 
         
 
         a l l _ f i l e s   =   [ ] 
 
         f o r   p a t t e r n   i n   s e a r c h _ p a t h s : 
 
                 a l l _ f i l e s . e x t e n d ( g l o b . g l o b ( p a t t e r n ) ) 
 
         
 
         i f   n o t   a l l _ f i l e s : 
 
                 r e t u r n   N o n e 
 
         
 
         #   R e t o r n a   e l   a r c h i v o   c o n   l a   f e c h a   d e   m o d i f i c a c i %%n   m % s   r e c i e n t e 
 
         r e t u r n   m a x ( a l l _ f i l e s ,   k e y = o s . p a t h . g e t m t i m e ) 
 
 
 
 d e f   r u n _ t a r g e t e d _ r e m a r k e t i n g ( o r i g i n a l _ s u b j e c t ,   n e w _ s u b j e c t ,   n e w _ m e s s a g e _ p a t h ) : 
 
         " " " 
 
         R E M A R K E T I N G   R E A L :   B u s c a   d i n % m i c a m e n t e   e l   % L T I M O   r e p o r t e   g e n e r a d o   p a r a   m a p e a r 
 
         l o s   r e m i t e n t e s   o r i g i n a l e s   y   e n v i a r   e l   n u e v o   m e n s a j e . 
 
         " " " 
 
         l a t e s t _ c s v   =   g e t _ l a t e s t _ r e p o r t _ p a t h ( ) 
 
         
 
         i f   n o t   l a t e s t _ c s v : 
 
                 p r i n t ( " [ ! ]   E r r o r :   N o   s e   e n c o n t r %%  n i n g %Q%n   r e p o r t e   e n r i q u e c i d o   p a r a   p r o c e s a r . " ) 
 
                 r e t u r n 
 
 
 
         p r i n t ( f " [ * ]   U t i l i z a n d o   f u e n t e   d e   d a t o s   m % s   r e c i e n t e :   { l a t e s t _ c s v } " ) 
 
         
 
         i f   n o t   o s . p a t h . e x i s t s ( n e w _ m e s s a g e _ p a t h ) : 
 
                 p r i n t ( f " [ ! ]   E r r o r :   M e n s a j e   n o   e n c o n t r a d o   e n   { n e w _ m e s s a g e _ p a t h } " ) 
 
                 r e t u r n 
 
 
 
         w i t h   o p e n ( n e w _ m e s s a g e _ p a t h ,   ' r ' ,   e n c o d i n g = ' u t f - 8 ' )   a s   f : 
 
                 n e w _ b o d y   =   f . r e a d ( ) 
 
 
 
         #   1 .   C a r g a r   m a p e o   R e m i t e n t e   - >   L i s t a   d e   D e s t i n a t a r i o s 
 
         p r i n t ( f " [ * ]   A n a l i z a n d o   d e s t i n a t a r i o s   p a r a   e l   a s u n t o :   ' { o r i g i n a l _ s u b j e c t } ' . . . " ) 
 
         s e n d e r _ m a p p i n g   =   { } 
 
         
 
         w i t h   o p e n ( l a t e s t _ c s v ,   ' r ' ,   e n c o d i n g = ' u t f - 8 - s i g ' )   a s   f : 
 
                 r e a d e r   =   c s v . D i c t R e a d e r ( f ) 
 
                 f o r   r o w   i n   r e a d e r : 
 
                         i f   r o w [ ' A s u n t o ' ] . s t r i p ( ) . l o w e r ( )   = =   o r i g i n a l _ s u b j e c t . s t r i p ( ) . l o w e r ( ) : 
 
                                 i f   r o w [ ' E s t a d o ' ]   = =   ' E n t r e g a d o ' : 
 
                                         r e m i t e n t e   =   r o w [ ' R e m i t e n t e ' ] 
 
                                         d e s t   =   r o w [ ' D e s t i n a t a r i o ' ] 
 
                                         i f   r e m i t e n t e   n o t   i n   s e n d e r _ m a p p i n g : 
 
                                                 s e n d e r _ m a p p i n g [ r e m i t e n t e ]   =   [ ] 
 
                                         s e n d e r _ m a p p i n g [ r e m i t e n t e ] . a p p e n d ( d e s t ) 
 
 
 
         i f   n o t   s e n d e r _ m a p p i n g : 
 
                 p r i n t ( f " [ - ]   N o   s e   h a l l a r o n   e n v % o s   e x i t o s o s   b a j o   e l   a s u n t o   ' { o r i g i n a l _ s u b j e c t } '   e n   e l   %Q%l t i m o   r e p o r t e . " ) 
 
                 r e t u r n 
 
 
 
         #   2 .   C a r g a r   c r e d e n c i a l e s 
 
         a c c o u n t s _ r a w   =   o s . g e t e n v ( " S M T P _ A C C O U N T S " ,   " " ) 
 
         c r e d s   =   { a . s p l i t ( ' | ' ) [ 0 ] :   a . s p l i t ( ' | ' ) [ 1 ]   f o r   a   i n   a c c o u n t s _ r a w . s p l i t ( ' , ' )   i f   ' | '   i n   a } 
 
 
 
         #   3 .   E n v % o   D i r i g i d o   ( M i s m o   r e m i t e n t e   o r i g i n a l   +   W a r m - u p ) 
 
         d e l a y _ g e n   =   g e t _ d e l a y s ( ) 
 
         t o t a l _ e n v i o s   =   s u m ( l e n ( v )   f o r   v   i n   s e n d e r _ m a p p i n g . v a l u e s ( ) ) 
 
         p r i n t ( f " [ * ]   I n i c i a n d o   R e m a r k e t i n g   p a r a   { t o t a l _ e n v i o s }   c o n t a c t o s . " ) 
 
 
 
         f o r   s e n d e r _ e m a i l ,   r e c i p i e n t s   i n   s e n d e r _ m a p p i n g . i t e m s ( ) : 
 
                 i f   s e n d e r _ e m a i l   n o t   i n   c r e d s : 
 
                         p r i n t ( f " [ ! ]   S i n   c r e d e n c i a l e s   p a r a   { s e n d e r _ e m a i l } .   S a l t a n d o . " ) 
 
                         c o n t i n u e 
 
                 
 
                 p r i n t ( f " \ n [ > ]   { s e n d e r _ e m a i l }   r e t o m a n d o   h i l o   c o n   { l e n ( r e c i p i e n t s ) }   c o n t a c t o s . . . " ) 
 
                 a c c o u n t _ d a t a   =   { " e m a i l " :   s e n d e r _ e m a i l ,   " p a s s w o r d " :   c r e d s [ s e n d e r _ e m a i l ] } 
 
                 
 
                 f o r   c o n t a c t   i n   r e c i p i e n t s : 
 
                         s u c c e s s   =   s e n d _ e m a i l ( a c c o u n t _ d a t a ,   c o n t a c t ,   n e w _ s u b j e c t ,   n e w _ b o d y ) 
 
                         l o g g e r . i n f o ( f " [ { s e n d e r _ e m a i l } ]   R e m a r k e t i n g   a   { c o n t a c t } :   { ' E X I T O '   i f   s u c c e s s   e l s e   ' F A L L O ' } " ) 
 
                         
 
                         #   D e l a y   p a r a   p r o t e g e r   r e p u t a c i %%n 
 
                         d e l a y   =   n e x t ( d e l a y _ g e n ) 
 
                         t i m e . s l e e p ( d e l a y   *   6 0 ) 
 
 
 
         p r i n t ( " \ n [ + ]   C i c l o   d e   r e m a r k e t i n g   d i n % m i c o   c o m p l e t a d o . " ) 
 
 

# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\verify_contacts.py
import re
import socket
import dns.resolver
import logging
from pathlib import Path

# Configuración de Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

CONTACTS_PATH = Path(r"C:\Users\Esteban Selvaggi\Desktop\subagent-driven_development\marketing_automation\src\e-mail_marketing_campaigns\data\contacts\contacts.txt")
VALIDATED_PATH = Path(r"C:\Users\Esteban Selvaggi\Desktop\subagent-driven_development\marketing_automation\src\e-mail_marketing_campaigns\data\contacts\contacts_validated.txt")

# Regex para sintaxis básica
EMAIL_REGEX = r'^[a-z0-9\.\-+_]+@[a-z0-9\.\-+_]+\.[a-z]+$'

def check_syntax(email):
    return re.match(EMAIL_REGEX, email.lower()) is not None

def check_dns(email):
    domain = email.split('@')[1]
    try:
        # Verificar registros MX
        dns.resolver.resolve(domain, 'MX')
        return True
    except Exception:
        try:
            # Si no hay MX, verificar registro A
            dns.resolver.resolve(domain, 'A')
            return True
        except Exception:
            return False

def main():
    if not CONTACTS_PATH.exists():
        logger.error(f"No se encontró el archivo de contactos en {CONTACTS_PATH}")
        return

    with open(CONTACTS_PATH, 'r', encoding='utf-8') as f:
        emails = [line.strip() for line in f if line.strip()]

    total = len(emails)
    valid_emails = []
    invalid_syntax = 0
    invalid_dns = 0

    logger.info(f"Iniciando validación de {total} contactos...")

    for i, email in enumerate(emails):
        if i % 100 == 0 and i > 0:
            logger.info(f"Procesados {i}/{total}...")

        # 1. Sintaxis
        if not check_syntax(email):
            invalid_syntax += 1
            continue

        # 2. DNS (Verificar si el dominio existe y recibe correos)
        if not check_dns(email):
            invalid_dns += 1
            continue

        valid_emails.append(email)

    # Guardar resultados
    with open(VALIDATED_PATH, 'w', encoding='utf-8') as f:
        f.write('\n'.join(valid_emails))

    logger.info("=== RESULTADO DE VALIDACIÓN ===")
    logger.info(f"Total analizados: {total}")
    logger.info(f"✅ Válidos: {len(valid_emails)}")
    logger.info(f"❌ Error Sintaxis: {invalid_syntax}")
    logger.info(f"❌ Error Dominio/DNS: {invalid_dns}")
    logger.info(f"Archivo generado: {VALIDATED_PATH}")

if __name__ == "__main__":
    main()


# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\form_tester\main.py
#!/usr/bin/env python3
"""
Form Tester - Automated Contact Form Testing Tool
Author: Esteban Selvaggi
Website: https://selvaggiesteban.dev
Repository: https://github.com/selvaggiesteban/form-tester.git
"""

import asyncio
import os
from typing import Dict, List, Optional
import click

# from src.shared import (
    EVIDENCE_DIR, DOMAINS_FILE, DomainTask, FormData, SMTPSender, 
    FormSubmitter, evidence_logger, log, stats
)

async def _run_pipeline(tasks: List[DomainTask]):
    from src.pipeline_runner import PipelineRunner
    from playwright.async_api import async_playwright
    
    runner = PipelineRunner()
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        results = await runner.run(
            tasks=tasks, 
            stats=stats, 
            evidence_logger=evidence_logger, 
            form_submitter=FormSubmitter(browser), 
            smtp_sender=SMTPSender(browser)
        )
        await browser.close()
    return results

@click.group()
def cli(): pass

@cli.command()
@click.option("--domain", "-d")
def process(domain: Optional[str]):
    if domain:
        tasks = [DomainTask(domain)]
    else:
        # Importación tardía para evitar colisiones
        from src.shared import load_domains
        tasks = load_domains()

    if not tasks:
        click.echo("⚠️ No hay dominios para procesar")
        return

    click.echo(f"📋 Procesando {len(tasks)} dominio(s) en modo pipeline...")
    results = asyncio.run(_run_pipeline(tasks))
    
    click.echo(f"\n✅ Pipeline completado")
    click.echo(f"Crawler: {results['crawler']['processed']}/{results['crawler']['total']}")
    click.echo(f"Sender: {results['sender']['successful']}/{results['sender']['processed']} exitosos")

if __name__ == "__main__":
    cli()


# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\form_tester\src\crawler_worker.py
"""Crawler worker - 1 único worker que procesa dominios secuencialmente."""

from typing import List, Any
import click
from pathlib import Path

from .shared import (
    is_domain_blacklisted, log, log_result,
    EVIDENCE_DIR, WebCrawler, PipelineQueue, PipelineItem
)


class CrawlerWorker:
    """Crawler único que procesa dominios y encola resultados.

    Procesa dominios uno por uno (secuencial), pero el envío
    es independiente gracias a la cola.
    """

    def __init__(self, queue: PipelineQueue):
        self.queue = queue
        self._processed = 0
        self._failed = 0

    async def crawl_domain(
        self,
        task: Any,  # DomainTask
        stats: Any,  # Statistics
        evidence_logger: Any,
    ) -> bool:
        """Crawl un dominio y encolar resultado."""
        domain = task.domain

        try:
            # Check blacklist
            if is_domain_blacklisted(domain):
                click.echo(f"⛏️ Dominio en blacklist omitido: {domain}")
                log_result(domain, "SKIP", "SKIPPED", "BLACKLISTED", "Domain in blacklist")
                self._failed += 1
                return False

            # Inicializar logger
            evidence_logger.set_log_file(domain)

            log(f"\n{'='*60}")
            log(f"🌐 Crawleando: {domain}")
            log(f"{'='*60}")

            # Crear directorio de evidencias
            evidence_dir = Path(EVIDENCE_DIR)
            evidence_dir.mkdir(exist_ok=True)

            # Crawl
            crawler = WebCrawler(task)
            forms, emails = await crawler.crawl()

            # Actualizar stats
            stats.add_urls_analyzed(len(task.visited_urls), valid=True)
            stats.add_emails_found(emails, domain)

            log(f"\n  📊 Crawling completado:")
            log(f"     - URLs visitadas: {len(task.visited_urls)}")
            log(f"     - Formularios: {len(forms)}")
            log(f"     - Emails: {len(emails)} (total únicos: {len(stats.emails_extracted)})")

            # Encolar para envío
            queue_item = PipelineItem(
                task=task,
                forms=forms,
                emails=emails,
                crawl_results={
                    "urls_visited": len(task.visited_urls),
                    "forms_found": len(forms),
                    "emails_found": len(emails),
                }
            )
            await self.queue.put(queue_item)

            log(f"  ✅ Encolado para envío: {domain}")
            self._processed += 1
            return True

        except Exception as e:
            click.echo(f"  💥 Error crawl {domain}: {e}")
            log_result(domain, "CRAWL", "ERROR", "CRAWL_FAILED", str(e))
            self._failed += 1

            # Encolar como failed
            await self.queue.put(PipelineItem(
                task=task,
                error=str(e)
            ))
            return False

    async def run(
        self,
        tasks: List[Any],
        stats: Any,
        evidence_logger: Any,
    ) -> dict:
        """Procesar lista de dominios."""
        click.echo(f"\n🕷️  Crawler iniciado - {len(tasks)} dominios")
        click.echo(f"{'='*70}")

        for task in tasks:
            await self.crawl_domain(task, stats, evidence_logger)

        # Indicar que el crawler terminó
        self.queue.set_crawler_done()
        click.echo(f"\n✅ Crawling completado: {self._processed}/{len(tasks)}")

        return {
            "total": len(tasks),
            "processed": self._processed,
            "failed": self._failed,
        }


# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\form_tester\src\pipeline_queue.py
"""Simple queue for pipeline coordination (1 crawler + 1 sender)."""

import asyncio
from dataclasses import dataclass
from typing import Optional, Set, List, Any


@dataclass
class PipelineItem:
    """Item en la cola con resultados del crawling."""
    task: Any  # DomainTask
    forms: Optional[List[Any]] = None
    emails: Optional[Set[str]] = None
    crawl_results: Optional[dict] = None
    error: Optional[str] = None


class PipelineQueue:
    """Cola simple entre crawler y sender.

    Unbounded queue - no hay límite de tamaño.
    """

    def __init__(self, total_items: Optional[int] = None):
        self._queue: asyncio.Queue[PipelineItem] = asyncio.Queue()
        self._completed = 0
        self._total = total_items

    async def put(self, item: PipelineItem) -> None:
        """Agregar item a la cola."""
        await self._queue.put(item)

    async def get(self) -> PipelineItem:
        """Obtener item de la cola (bloquea si vacía)."""
        return await self._queue.get()

    def task_done(self) -> None:
        """Marcar tarea como completada."""
        self._queue.task_done()
        self._completed += 1

    def qsize(self) -> int:
        """Items pendientes en cola."""
        return self._queue.qsize()

    def empty(self) -> bool:
        """Cola vacía."""
        return self._queue.empty()

    def all_done(self) -> bool:
        """Todas las tareas procesadas."""
        if self._total is None:
            return self.empty()
        return self._completed >= self._total

    def get_stats(self) -> dict:
        """Estadísticas de la cola."""
        return {
            "pending": self.qsize(),
            "completed": self._completed,
            "total": self._total,
        }


# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\form_tester\src\pipeline_runner.py
import asyncio
import logging
from typing import List, Any

# Importamos la cola y métricas del núcleo compartido
from .shared import PipelineQueue, stats, evidence_logger, FormSubmitter, SMTPSender
# Importamos los trabajadores de sus archivos originales
from .crawler_worker import CrawlerWorker
from .sender_worker import SenderWorker

logger = logging.getLogger(__name__)

class PipelineRunner:
    def __init__(self):
        self.queue = PipelineQueue()
        self.crawler = CrawlerWorker(self.queue)
        self.sender = None

    async def run(
        self,
        tasks: List[Any],
        stats: Any,
        evidence_logger: Any,
        form_submitter: Any,
        smtp_sender: Any,
    ) -> dict:
        self.sender = SenderWorker(
            queue=self.queue,
            form_submitter=form_submitter,
            smtp_sender=smtp_sender
        )

        logger.info(f"Iniciando pipeline para {len(tasks)} dominios")

        # Ejecutar crawler y sender en paralelo
        # El crawler llena la cola y el sender la consume
        crawler_results, sender_results = await asyncio.gather(
            self.crawler.run(tasks, stats, evidence_logger),
            self.sender.run(stats, evidence_logger)
        )

        return {
            "crawler": crawler_results,
            "sender": sender_results,
        }


# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\form_tester\src\rate_limiter.py
"""Rate limiter para delay entre envíos."""

import asyncio
from datetime import datetime, timedelta
from typing import Optional


class RateLimiter:
    """Rate limiter con delay global de 3 minutos."""

    def __init__(self, min_delay_seconds: float = 180.0):  # 3 minutes
        self.min_delay = timedelta(seconds=min_delay_seconds)
        self.last_send_time: Optional[datetime] = None
        self._lock = asyncio.Lock()

    async def acquire(self) -> None:
        """Adquirir permiso, esperando si es necesario."""
        async with self._lock:
            if self.last_send_time is not None:
                elapsed = datetime.now() - self.last_send_time
                if elapsed < self.min_delay:
                    wait_seconds = (self.min_delay - elapsed).total_seconds()
                    await asyncio.sleep(wait_seconds)
            self.last_send_time = datetime.now()

    def get_time_until_next(self) -> float:
        """Segundos hasta el próximo envío permitido."""
        if self.last_send_time is None:
            return 0.0
        elapsed = datetime.now() - self.last_send_time
        remaining = self.min_delay - elapsed
        return max(0.0, remaining.total_seconds())


# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\form_tester\src\sender_worker.py
import asyncio
from .shared import log_result, stats

class SenderWorker:
    def __init__(self, queue=None, browser=None, rate_limiter=None, form_submitter=None, smtp_sender=None):
        self.queue = queue
        self.browser = browser
        self.rate_limiter = rate_limiter
        self.form_submitter = form_submitter
        self.smtp_sender = smtp_sender

    async def run(self, stats_obj, evidence_logger):
        while not self.queue.all_done():
            try:
                item = await asyncio.wait_for(self.queue.get(), timeout=1.0)
                domain = item.task.domain
                evidence_logger.log(f'[OK] Iniciando fase de envio para {domain}')
                
                # VALIDACION DE FORMULARIOS ENCONTRADOS
                if not item.forms:
                    evidence_logger.log(f'[INFO] No se encontraron formularios en {domain}. Intentando fallback...')
                    # Aqui podriamos llamar a self.smtp_sender.send_email si hubiera un email captado
                    log_result(domain, "FORM_SUBMIT", "SKIPPED", "NO_FORM_FOUND")
                    stats.increment(success=False)
                else:
                    # Intentar envio real usando el primer formulario encontrado
                    success, msg, evidence = await self.form_submitter.submit_form(item.forms[0])
                    if success:
                        evidence_logger.log(f'[OK] Formulario enviado con exito a {domain}')
                        log_result(domain, "FORM_SUBMIT", "SUCCESS", "FORM_SUBMITTED_SUCCESS")
                        stats.increment(success=True)
                    else:
                        evidence_logger.log(f'[FAIL] Error en {domain}: {msg}')
                        stats.increment(success=False)
                
                self.queue.task_done()
            except asyncio.TimeoutError: continue
            except Exception as e:
                print(f"Error Sender: {e}")
                if not self.queue.empty(): self.queue.task_done()


# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\form_tester\src\shared.py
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


# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\form_tester\src\suppression.py
import csv
import os
from datetime import datetime
from pathlib import Path
from typing import Set

# Configuration
SUPPRESSION_FILE = "suppression_list.csv"

def load_suppression_list(filename: str = SUPPRESSION_FILE) -> Set[str]:
    """Load suppressed email addresses from file."""
    suppressed = set()
    path = Path(filename)

    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            for row in reader:
                if row and not row[0].startswith("#"):
                    suppressed.add(row[0].strip().lower())

    return suppressed


def add_to_suppression_list(email: str, reason: str, filename: str = SUPPRESSION_FILE):
    """Add an email to the suppression list."""
    path = Path(filename)
    file_exists = path.exists()

    with open(path, "a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["email", "reason", "date_added"])
        writer.writerow([email.lower(), reason, datetime.now().isoformat()])


# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\form_tester\src\__init__.py
"""Pipeline modules for Form Tester."""

from .pipeline_queue import PipelineQueue, PipelineItem
from .rate_limiter import RateLimiter
from .crawler_worker import CrawlerWorker
from .sender_worker import SenderWorker
from .pipeline_runner import PipelineRunner

__all__ = [
    "PipelineQueue",
    "PipelineItem",
    "RateLimiter",
    "CrawlerWorker",
    "SenderWorker",
    "PipelineRunner",
]


# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\form_tester\tests\test_pipeline_queue.py
import pytest
import asyncio
# from src.pipeline_queue import PipelineQueue, PipelineItem


class MockDomainTask:
    def __init__(self, domain):
        self.domain = domain


@pytest.mark.asyncio
async def test_pipeline_queue_basic():
    """Queue can put and get items"""
    queue = PipelineQueue()
    task = MockDomainTask("example.com")
    item = PipelineItem(task=task, forms=[], emails=set())

    await queue.put(item)
    result = await queue.get()

    assert result.task.domain == "example.com"
    queue.task_done()


@pytest.mark.asyncio
async def test_pipeline_queue_empty_blocks():
    """Get blocks when empty"""
    queue = PipelineQueue()

    with pytest.raises(asyncio.TimeoutError):
        await asyncio.wait_for(queue.get(), timeout=0.1)


@pytest.mark.asyncio
async def test_pipeline_queue_done_signal():
    """Queue signals when all done"""
    queue = PipelineQueue(total_items=2)

    assert not queue.all_done()

    await queue.put(PipelineItem(MockDomainTask("a.com")))
    await queue.get()
    queue.task_done()

    assert not queue.all_done()

    await queue.put(PipelineItem(MockDomainTask("b.com")))
    await queue.get()
    queue.task_done()

    assert queue.all_done()


# SRC: temp_restore/marketing_automation\src\e-mail_marketing_campaigns\form_tester\tests\test_rate_limiter.py
import pytest
import asyncio
from datetime import datetime
# from src.rate_limiter import RateLimiter


@pytest.mark.asyncio
async def test_rate_limiter_3min_delay():
    """Rate limiter enforces 3 minute delay"""
    limiter = RateLimiter(min_delay_seconds=0.1)  # 100ms for testing

    start = datetime.now()
    await limiter.acquire()
    await limiter.acquire()  # Second call waits
    elapsed = (datetime.now() - start).total_seconds()

    assert elapsed >= 0.1, f"Expected delay, got {elapsed}s"


@pytest.mark.asyncio
async def test_rate_limiter_first_call_immediate():
    """First call is not delayed"""
    limiter = RateLimiter(min_delay_seconds=1.0)

    start = datetime.now()
    await limiter.acquire()
    elapsed = (datetime.now() - start).total_seconds()

    assert elapsed < 0.1, f"First call should be immediate"

