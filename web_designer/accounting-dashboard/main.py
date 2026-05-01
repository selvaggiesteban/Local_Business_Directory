import os
import sys
from typing import Dict, List

# Agregar ruta local para importaciones
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src import extractors, processors, generator

# Configuración de rutas
BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))
DATA_DIR: str = os.path.join(BASE_DIR, 'data')

DIRS: Dict[str, str] = {
    'arca': os.path.join(DATA_DIR, 'arca_invoices'),
    'santander': os.path.join(DATA_DIR, 'santander_statements'),
    'mercadopago': os.path.join(DATA_DIR, 'mercadopago_statements'),
    'credicoop': os.path.join(DATA_DIR, 'credicoop_statements')
}

TEMPLATE_PATH: str = os.path.join(BASE_DIR, 'templates', 'index.html')
OUTPUT_PATH: str = os.path.join(BASE_DIR, 'index.html')

def ensure_directories() -> None:
    """Asegura que los directorios de datos existan."""
    for directory in DIRS.values():
        os.makedirs(directory, exist_ok=True)
    os.makedirs(os.path.join(DATA_DIR, 'western_union'), exist_ok=True)

def main() -> None:
    """Función principal para la generación del Dashboard Contable."""
    print("Iniciando generación del Dashboard Contable...")
    
    ensure_directories()
    
    # 1. Fase de Extracción
    print("--- Fase 1: Extracción de Datos ---")
    arca_data: List[Dict] = extractors.process_arca_files(DIRS['arca'])
    
    # Bancos (Se pueden agregar más extractores aquí)
    santander_data: List[Dict] = extractors.process_santander(DIRS['santander'])
    mp_data: List[Dict] = extractors.process_mercadopago(DIRS['mercadopago'])
    credicoop_data: List[Dict] = extractors.process_credicoop(DIRS['credicoop'])
    
    # Western Union
    # Asumiendo que los PDFs de Western Union se guardan en 'data/western_union'
    wu_dir: str = os.path.join(DATA_DIR, 'western_union')
    wu_data: List[Dict] = []
    if os.path.exists(wu_dir):
        for file in os.listdir(wu_dir):
            if file.endswith('.pdf'):
                wu_data.extend(extractors.process_western_union(os.path.join(wu_dir, file)))
    
    all_bank_data: List[Dict] = santander_data + mp_data + credicoop_data
    
    print(f"Registros extraídos: ARCA={len(arca_data)}, Bancos={len(all_bank_data)}, WU={len(wu_data)}")
    
    # DEBUG: Verificar montos
    if arca_data:
        print(f"Muestra ARCA: {arca_data[0]}")
    if all_bank_data:
        print(f"Muestra Banco: {all_bank_data[0]}")
    if wu_data:
        print(f"Muestra WU: {wu_data[0]}")

    # 2. Fase de Procesamiento
    print("--- Fase 2: Procesamiento y Unificación ---")
    processed_data: Dict = processors.aggregate_data(arca_data, all_bank_data, wu_data)
    
    # 3. Fase de Generación
    print("--- Fase 3: Generación de Reporte HTML ---")
    generator.generate_html_report(processed_data, TEMPLATE_PATH, OUTPUT_PATH)
    
    print("\n¡Proceso completado con éxito!")
    print(f"Abra el siguiente archivo en su navegador: {OUTPUT_PATH}")

if __name__ == "__main__":
    main()
