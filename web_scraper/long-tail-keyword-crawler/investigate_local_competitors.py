import openpyxl
import os
from typing import List, Dict, Optional

def find_all_potential_local_competitors(filename: str, domains_to_exclude: List[str]) -> List[Dict[str, str]]:
    """
    Lee un archivo Excel, excluye plataformas grandes conocidas y extrae una lista de posibles competidores locales.
    """
    try:
        workbook = openpyxl.load_workbook(filename)
        sheet = workbook.active
        
        potential_competitors = []
        # Iterar a través de un conjunto de filas para asegurar que capturamos todas las posibilidades
        for row in sheet.iter_rows(min_row=2, max_row=100, values_only=True):
            if row and len(row) > 0:
                domain = row[0]
                if domain and isinstance(domain, str) and domain.lower() not in domains_to_exclude:
                    # Encontrar la URL correspondiente en la fila, asegurando que sea una URL completa
                    url = next((cell for cell in row[1:] if cell and isinstance(cell, str) and cell.startswith('http')), None)
                    if not url and domain:
                        # Si no se encuentra una URL completa, construir una
                        url = f"https://{domain}"
                    
                    if url:
                        potential_competitors.append({"domain": domain, "url": url})
        
        return potential_competitors

    except FileNotFoundError:
        print(f"Error: Archivo no encontrado en {filename}")
        return []
    except Exception as e:
        print(f"Ocurrió un error: {e}")
        return []

if __name__ == "__main__":
    # Lista ampliada de plataformas grandes no locales para excluir
    non_local_domains: List[str] = [
        "facebook.com", "fresha.com", "milanuncios.com", 
        "wallapop.com", "booksy.com", "youtube.com",
        "instagram.com", "linkedin.com", "twitter.com",
        "pinterest.com", "google.com", "doctoralia.es",
        "topdoctors.es", "emagister.com", "indeed.com",
        "glassdoor.com", "jobtoday.com", "amazon.com",
        "ebay.com", "aliexpress.com", "paginasamarillas.es", "trabeja.com", "cronoshare.com", "prontopro.es", "saludterapia.com"
    ]

    # Buscar el archivo de competidores
    xlsx_files: List[str] = [f for f in os.listdir('.') if f.endswith('.xlsx') and 'quirojac.es-organic.Competitors' in f]
    if not xlsx_files:
        print("No se encontró ningún archivo XLSX de competidores.")
    else:
        competitors_file: str = xlsx_files[0]
        competitors_list: List[Dict[str, str]] = find_all_potential_local_competitors(competitors_file, non_local_domains)
        
        if competitors_list:
            print("Lista de posibles competidores locales a investigar:")
            for competitor in competitors_list:
                print(f"Dominio: {competitor['domain']}, URL: {competitor['url']}")
        else:
            print("No se encontraron posibles competidores locales en el archivo.")
