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
