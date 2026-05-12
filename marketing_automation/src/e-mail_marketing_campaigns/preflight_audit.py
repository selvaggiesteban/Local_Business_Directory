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
