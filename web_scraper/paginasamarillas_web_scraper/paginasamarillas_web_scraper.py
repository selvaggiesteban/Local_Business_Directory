import requests
from bs4 import BeautifulSoup
import csv
import time
import random
import json
from typing import List, Dict, Any, Optional

# Centralización de selectores y configuraciones
CONFIG: Dict[str, Any] = {
    'url_base': "https://www.paginasamarillas.es/search/profesionales/all-ma/all-pr/all-is/all-ci/all-ba/all-pu/all-nc/",
    'search_parameter': "profesionales",
    'max_failed_attempts': 5,
    'headers': {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    },
    'selectors': {
        'listing_item': 'div.listado-item',
        'web': 'a.web',
        'address': {
            'container': 'div.adress-row',
            'street': 'span[itemprop="streetAddress"]',
            'postal_code': 'span[itemprop="postalCode"]',
            'city': 'span[itemprop="addressLocality"]'
        },
        'phone': 'span[itemprop="telephone"]',
        'no_results_message': 'div.text-center'
    }
}

def scrape_paginas_amarillas(num_pages: int = 1) -> List[Dict[str, str]]:
    """
    Raspa los datos de empresas de PáginasAmarillas.es.
    
    :param num_pages: Número de páginas a raspar (por defecto 1).
    :return: Lista de diccionarios con la información de las empresas.
    """
    results = []
    consecutive_failed_attempts = 0

    for page in range(1, num_pages + 1):
        url = f"{CONFIG['url_base']}{page}?what={CONFIG['search_parameter']}"
        print(f"Raspando página {page}: {url}")
        
        try:
            time.sleep(random.uniform(2, 5))  # Pausa aleatoria para evitar sobrecarga del servidor
            
            response = requests.get(url, headers=CONFIG['headers'])
            response.raise_for_status()
            response.encoding = 'utf-8'
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            listings = soup.select(CONFIG['selectors']['listing_item'])
            print(f"Encontrados {len(listings)} listados en la página {page}")
            
            if not listings:
                consecutive_failed_attempts = handle_no_results_page(soup, consecutive_failed_attempts)
                if consecutive_failed_attempts >= CONFIG['max_failed_attempts']:
                    break
            else:
                consecutive_failed_attempts = 0  # Reiniciar el contador si se encuentran resultados
                for item in listings:
                    results.append(extract_company_data(item))
                
        except requests.RequestException as e:
            print(f"Error al hacer la solicitud a la página {page}: {e}")
            consecutive_failed_attempts = handle_error(consecutive_failed_attempts)
            if consecutive_failed_attempts >= CONFIG['max_failed_attempts']:
                break
        
        except Exception as e:
            print(f"Error inesperado al procesar la página {page}: {e}")
            consecutive_failed_attempts = handle_error(consecutive_failed_attempts)
            if consecutive_failed_attempts >= CONFIG['max_failed_attempts']:
                break
    
    return results

def handle_no_results_page(soup: BeautifulSoup, failed_attempts: int) -> int:
    """
    Maneja el caso cuando no se encuentran listados en una página.
    
    :param soup: Objeto BeautifulSoup de la página
    :param failed_attempts: Número actual de intentos fallidos consecutivos
    :return: Número actualizado de intentos fallidos consecutivos
    """
    print("No se encontraron listados. Verificando si hay un mensaje de no resultados...")
    no_results_message = soup.select_one(CONFIG['selectors']['no_results_message'])
    if no_results_message:
        print(f"Mensaje encontrado: {no_results_message.text.strip()}")
    else:
        print("No se encontró un mensaje de 'no resultados'. La estructura de la página podría haber cambiado.")
    
    return failed_attempts + 1

def handle_error(failed_attempts: int) -> int:
    """
    Maneja errores incrementando el contador de intentos fallidos.
    
    :param failed_attempts: Número actual de intentos fallidos consecutivos
    :return: Número actualizado de intentos fallidos consecutivos
    """
    failed_attempts += 1
    if failed_attempts >= CONFIG['max_failed_attempts']:
        print("Se alcanzó el máximo de intentos fallidos consecutivos. Finalizando el proceso.")
    return failed_attempts

def extract_company_data(item: Any) -> Dict[str, str]:
    """
    Extrae los datos relevantes de un listado de empresa.
    
    :param item: Elemento BeautifulSoup que contiene los datos de la empresa
    :return: Diccionario con los datos extraídos de la empresa
    """
    # Extraer datos de data-analytics
    data_analytics = json.loads(item.get('data-analytics', '{}'))
    activity = data_analytics.get('activity', 'N/A')
    name = data_analytics.get('name', 'N/A')
    province = data_analytics.get('province', 'N/A')
    
    # Extraer sitio web
    web_tag = item.select_one(CONFIG['selectors']['web'])
    website = web_tag['href'] if web_tag else 'N/A'
    
    # Extraer dirección, código postal y ciudad
    address_row = item.select_one(CONFIG['selectors']['address']['container'])
    if address_row:
        street_tag = address_row.select_one(CONFIG['selectors']['address']['street'])
        street = street_tag.text.strip() if street_tag else 'N/A'
        
        postal_code_tag = address_row.select_one(CONFIG['selectors']['address']['postal_code'])
        postal_code = postal_code_tag.text.strip() if postal_code_tag else 'N/A'
        
        city_tag = address_row.select_one(CONFIG['selectors']['address']['city'])
        city = city_tag.text.strip() if city_tag else 'N/A'
    else:
        street = postal_code = city = 'N/A'
    
    # Extraer teléfono
    phone_span = item.select_one(CONFIG['selectors']['phone'])
    phone = phone_span.text.strip() if phone_span else 'N/A'
    
    return {
        'Nombre': name,
        'Actividad': activity,
        'Provincia': province,
        'Dirección': street,
        'Código Postal': postal_code,
        'Ciudad': city,
        'Teléfono': phone,
        'Sitio Web': website
    }

def save_to_csv(data: List[Dict[str, str]], filename: str) -> None:
    """
    Guarda los datos raspados en un archivo CSV.
    
    :param data: Lista de diccionarios con la información de las empresas.
    :param filename: Nombre del archivo CSV donde se guardarán los datos.
    """
    if not data:
        print("No hay datos para guardar en el CSV.")
        return
    
    keys = data[0].keys()
    with open(filename, 'w', newline='', encoding='utf-8-sig') as output_file:
        dict_writer = csv.DictWriter(output_file, keys)
        dict_writer.writeheader()
        dict_writer.writerows(data)

# Ejemplo de uso del script
if __name__ == "__main__":
    total_pages = 2  # Ajustado para pruebas, originalmente 6000
    results = scrape_paginas_amarillas(total_pages)

    if results:
        save_to_csv(results, 'resultados_profesionales_paginas_amarillas.csv')
        print(f"Se han extraído {len(results)} resultados y guardado en 'resultados_profesionales_paginas_amarillas.csv' con codificación UTF-8")
    else:
        print("No se encontraron resultados para guardar.")
