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
