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
