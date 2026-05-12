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
