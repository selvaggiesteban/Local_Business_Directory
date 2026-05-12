import shutil
import os
from datetime import datetime

DB_PATH = r"C:\Users\Esteban Selvaggi\Desktop\subagent-driven_development\marketing_automation\src\e-mail_marketing_campaigns\data\contacts\contactos.db"
BACKUP_DIR = r"C:\Users\Esteban Selvaggi\Desktop\subagent-driven_development\marketing_automation\src\backups"

def create_backup():
    if not os.path.exists(DB_PATH):
        print(f"Error: Database not found at {DB_PATH}")
        return None
    
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR)
        
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"contactos_backup_{timestamp}.db"
    backup_path = os.path.join(BACKUP_DIR, backup_name)
    
    try:
        shutil.copy2(DB_PATH, backup_path)
        print(f"Backup created successfully: {backup_path}")
        return backup_path
    except Exception as e:
        print(f"Error creating backup: {e}")
        return None

if __name__ == "__main__":
    create_backup()
