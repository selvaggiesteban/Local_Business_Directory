import os
import smtplib
import imaplib
import socket
from dotenv import load_dotenv

def test_connections():
    load_dotenv()
    
    # El orquestador usa SMTP_ACCOUNTS con formato email|password,email|password
    smtp_data = os.getenv("SMTP_ACCOUNTS", "")
    
    if not smtp_data:
        print("[CRÍTICO] No se encontró la variable SMTP_ACCOUNTS en el .env")
        return

    accounts_data = smtp_data.split(",")
    print(f"=== Auditoría Pre-flight: {len(accounts_data)} cuentas ===\n")
    
    for entry in accounts_data:
        if "|" not in entry:
            print(f"[Aviso] Formato inválido en entrada: {entry}")
            continue
            
        acc, pwd = entry.split("|")
        acc = acc.strip()
        pwd = pwd.strip()
        if not acc: continue
        
        print(f"[*] Verificando: {acc}")
        
        # Test SMTP (Salida)
        smtp_status = "❌ FALLÓ"
        try:
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=10) as server:
                server.login(acc, pwd)
                smtp_status = "✅ OK"
        except Exception as e:
            smtp_status = f"❌ ERROR SMTP: {str(e)}"

        # Test IMAP (Entrada/Auditoría)
        imap_status = "❌ FALLÓ"
        try:
            with imaplib.IMAP4_SSL("imap.gmail.com", 993) as mail:
                mail.login(acc, pwd)
                imap_status = "✅ OK"
        except Exception as e:
            imap_status = f"❌ ERROR IMAP: {str(e)}"
            
        print(f"    SMTP: {smtp_status}")
        print(f"    IMAP: {imap_status}\n")

if __name__ == "__main__":
    test_connections()
