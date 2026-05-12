import sqlite3
import os
import sys

# Ensure local modules can be imported
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scrubber_base import *
from db_backup import create_backup

DB_PATH = r"C:\Users\Esteban Selvaggi\Desktop\subagent-driven_development\marketing_automation\src\e-mail_marketing_campaigns\data\contacts\contactos.db"

def scrub_database():
    print("Starting database scrubbing...")
    
    # 1. Backup
    backup_path = create_backup()
    if not backup_path:
        print("Scrubbing aborted: Could not create backup.")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Get all records
    cursor.execute("SELECT rowid, * FROM main")
    rows = cursor.fetchall()
    
    # Get column names to know indices
    cursor.execute("PRAGMA table_info(main)")
    cols = cursor.fetchall()
    col_names = [c[1] for c in cols]
    
    def get_idx(name):
        return col_names.index(name) + 1 # +1 because of rowid

    updates = []
    total_processed = 0
    
    for row in rows:
        rowid = row[0]
        
        # Extract fields
        titulo = row[get_idx('Título')]
        empresa = row[get_idx('Empresa')]
        email = row[get_idx('Email_Principal')]
        telefono = row[get_idx('Teléfono')]
        direccion = row[get_idx('Direccion')]
        ciudad = row[get_idx('Ciudad')]
        provincia = row[get_idx('Provincia')]
        pais = row[get_idx('Pais')]
        urls = row[get_idx('URLs')]
        
        # Clean fields (ONLY APPROVED ONES)
        new_titulo = titulo # NOT APPROVED: clean_repeated_string(titulo)
        new_empresa = empresa # NOT APPROVED: clean_repeated_string(empresa)
        new_email = clean_email(email) # APPROVED: prefixes and files
        new_telefono = telefono # NOT APPROVED: clean_phone(telefono)
        
        # Fix Geography (APPROVED)
        new_direccion = fix_json_artefacts(direccion)
        new_ciudad = fix_json_artefacts(ciudad)
        new_provincia = fix_json_artefacts(provincia)
        new_pais = fix_json_artefacts(pais)
        
        # Detect if geography is shifted (APPROVED)
        if direccion and '{"borough":""' in direccion:
            new_direccion = ""
            new_ciudad = ""
            new_provincia = ""
            new_pais = ""

        # Normalize Country (APPROVED)
        new_pais = normalize_country(new_pais)
        
        # Clean URLs
        unique_urls = []
        if urls:
            url_list = urls.split()
            seen_urls = set()
            for u in url_list:
                if u not in seen_urls and not any(u.endswith(ext) for ext in [".png", ".jpg", ".jpeg", ".gif"]):
                    unique_urls.append(u)
                    seen_urls.add(u)
        new_urls = " ".join(unique_urls)

        # Check if anything changed
        if (new_titulo != titulo or new_empresa != empresa or new_email != email or 
            new_telefono != telefono or new_direccion != direccion or new_ciudad != ciudad or 
            new_provincia != provincia or new_pais != pais or new_urls != urls):
            
            updates.append((
                new_titulo, new_empresa, new_email, new_telefono, 
                new_direccion, new_ciudad, new_provincia, new_pais, new_urls,
                rowid
            ))
        
        total_processed += 1
        if total_processed % 10000 == 0:
            print(f"Processed {total_processed} records...")

    # Execute updates
    if updates:
        print(f"Applying {len(updates)} updates...")
        cursor.executemany("""
            UPDATE main SET 
                Título = ?, 
                Empresa = ?, 
                Email_Principal = ?, 
                Teléfono = ?, 
                Direccion = ?, 
                Ciudad = ?, 
                Provincia = ?, 
                Pais = ?, 
                URLs = ?,
                "Actualizado el día" = CURRENT_TIMESTAMP
            WHERE rowid = ?
        """, updates)
        conn.commit()
        print("Update complete.")
    else:
        print("No updates needed.")

    conn.close()

if __name__ == "__main__":
    scrub_database()
