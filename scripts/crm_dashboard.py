import sys, os, sqlite3, re, json, time, asyncio, logging, csv, smtplib, imaplib, email, dns.resolver, click, httpx, random, shutil, pdfplumber, paramiko
from datetime import datetime, timedelta
from pathlib import Path

# SRC: temp_restore/web_designer\accounting-dashboard\main.py
import os
import sys
from typing import Dict, List

# Agregar ruta local para importaciones
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# from src import extractors, processors, generator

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


# SRC: temp_restore/web_designer\accounting-dashboard\src\extractors.py
import pdfplumber
import re
import os
from datetime import datetime
from typing import List, Dict, Optional, Union

def parse_money(text: str) -> float:
    """Convierte texto de moneda ($ 1.234,56 o 1.234,56) a float."""
    if not text: return 0.0
    clean = text.replace('$', '').replace(' ', '')
    clean = clean.replace('.', '').replace(',', '.')
    if clean.endswith('-'):
        clean = '-' + clean[:-1]
    try:
        return float(clean)
    except ValueError:
        return 0.0

def process_arca_files(directory: str) -> List[Dict]:
    """Procesa archivos PDF de facturas ARCA."""
    data: List[Dict] = []
    print(f"Procesando ARCA en: {directory}")
    if not os.path.exists(directory): return []

    files = [f for f in os.listdir(directory) if f.endswith('.pdf')]
    for filename in files:
        path = os.path.join(directory, filename)
        try:
            with pdfplumber.open(path) as pdf:
                text = ""
                for page in pdf.pages: text += (page.extract_text() or "") + "\n"
                
                date_match = re.search(r'Fecha de Emisión:\s*(\d{2}/\d{2}/\d{4})', text)
                amount_match = re.search(r'Importe Total:\s*\$\s*([\d\.,]+)', text)
                
                # Extracción de Receptor (CUIT/Nombre)
                recipient_cuit = re.search(r'CUIT:\s*(\d{2}-\d{8}-\d)', text)
                recipient_name = re.search(r'Apellido y Nombre / Razón Social:\s*(.+)', text)
                
                if date_match and amount_match:
                    date = datetime.strptime(date_match.group(1), '%d/%m/%Y')
                    amount = parse_money(amount_match.group(1))
                    is_nc = "NOTA DE CRÉDITO" in text.upper() or "_013_" in filename
                    if is_nc: amount = -abs(amount)
                    
                    data.append({
                        'date': date,
                        'month_key': date.strftime('%Y-%m'),
                        'description': f"ARCA {'NC' if is_nc else 'FC'} {filename}",
                        'amount': amount,
                        'source': 'ARCA',
                        'recipient_cuit': recipient_cuit.group(1) if recipient_cuit else None,
                        'recipient_name': recipient_name.group(1).strip() if recipient_name else None
                    })
        except Exception as e:
            print(f"Error ARCA {filename}: {e}")
    return data

def process_santander(directory: str) -> List[Dict]:
    """Procesa archivos PDF de resúmenes Santander."""
    movements: List[Dict] = []
    print(f"Procesando Santander (Multilínea) en: {directory}")
    if not os.path.exists(directory): return []

    files = [f for f in os.listdir(directory) if f.endswith('.pdf')]
    for filename in files:
        path = os.path.join(directory, filename)
        try:
            with pdfplumber.open(path) as pdf:
                capturing = True 
                
                for page in pdf.pages:
                    text = page.extract_text() or ""
                    lines = text.split('\n')
                    
                    current_tx: Optional[Dict] = None
                    
                    for line in lines:
                        clean_line = line.strip()
                        
                        # Detección de sección
                        if "Movimientos en pesos" in clean_line or "Movimientos en dólares" in clean_line:
                            capturing = True
                            continue
                        
                        if any(header in clean_line for header in ["Tarjeta Santander", "Consumos del mes", "Tarjeta de débito", "Tarjeta de crédito"]):
                            capturing = False
                            continue
                            
                        if not capturing:
                            continue

                        # Filtro de líneas informativas
                        if "Saldo Inicial" in clean_line:
                            continue

                        # Parseo de transacciones
                        date_match = re.match(r'^(\d{2}/\d{2}/\d{2})\s+(.*)', line)
                        
                        if date_match:
                            if current_tx:
                                movements.append(finalize_santander_tx(current_tx))
                            
                            raw_date, text_part = date_match.groups()
                            day, month, year = raw_date.split('/')
                            try:
                                date_obj = datetime.strptime(f"{day}/{month}/20{year}", "%d/%m/%Y")
                                current_tx = {
                                    'date': date_obj,
                                    'desc_parts': [],
                                    'amount': None
                                }
                                parse_santander_line(line, text_part, current_tx)
                            except:
                                current_tx = None
                        
                        elif current_tx:
                            parse_santander_line(line, line, current_tx)

                    if current_tx:
                        movements.append(finalize_santander_tx(current_tx))

        except Exception as e:
            print(f"Error Santander {filename}: {e}")
            
    return movements

def parse_santander_line(full_line: str, text_content: str, tx_obj: Dict) -> None:
    """Analiza una línea para buscar montos y texto."""
    clean_line = re.sub(r'^\d{2}/\d{2}/\d{2}', '', full_line).strip()
    
    money_matches = re.findall(r'(-?\$\s?[\d\.,]+)', clean_line)
    
    if not money_matches:
        money_matches = re.findall(r'(-?[\d\.,]+)', clean_line)

    clean_text = text_content.strip()
    
    for amt in money_matches:
        clean_text = clean_text.replace(amt, "").strip()
        
    if tx_obj['amount'] is None and money_matches:
        for m in money_matches:
            if '$' in m:
                try:
                    val = parse_money(m)
                    if val != 0 or len(money_matches) == 1:
                        tx_obj['amount'] = val
                        break
                except: continue
        
        if tx_obj['amount'] is None:
             try:
                tx_obj['amount'] = parse_money(money_matches[0])
             except: pass

    clean_text = re.sub(r'^\d{6,}\s+', '', clean_text)
    
    if clean_text:
        tx_obj['desc_parts'].append(clean_text)

def finalize_santander_tx(tx: Dict) -> Dict:
    """Finaliza el objeto de transacción de Santander."""
    return {
        'date': tx['date'],
        'month_key': tx['date'].strftime('%Y-%m'),
        'description': " ".join(tx['desc_parts']),
        'amount': tx['amount'] if tx['amount'] is not None else 0.0,
        'source': 'Santander'
    }

def process_mercadopago(directory: str) -> List[Dict]:
    """Procesa archivos PDF de resúmenes de MercadoPago."""
    movements: List[Dict] = []
    print(f"Procesando MP en: {directory}")
    if not os.path.exists(directory): return []

    files = [f for f in os.listdir(directory) if f.endswith('.pdf')]
    for filename in files:
        path = os.path.join(directory, filename)
        try:
            with pdfplumber.open(path) as pdf:
                for page in pdf.pages:
                    lines = (page.extract_text() or "").split('\n')
                    
                    i = 0
                    while i < len(lines):
                        line = lines[i]
                        
                        if "Pago cancelado" in line:
                            i += 1
                            continue

                        match_date = re.match(r'^(\d{2}-\d{2}-\d{4})', line)
                        match_amount = re.search(r'(-?\$?\s?[\d\.,]+)\s+(-?\$?\s?[\d\.,]+)$', line)
                        
                        if match_date and match_amount:
                            try:
                                date_obj = datetime.strptime(match_date.group(1), "%d-%m-%Y")
                                amount = parse_money(match_amount.group(1))
                                
                                desc = line[len(match_date.group(1)):].replace(match_amount.group(0), "").strip()
                                desc = re.sub(r'^\s*\d+\s+', '', desc)
                                
                                # Lógica multilínea
                                if i + 1 < len(lines):
                                    next_line = lines[i+1]
                                    if not re.match(r'^(\d{2}-\d{2}-\d{4})', next_line):
                                        if len(next_line.strip()) > 2 and "Página" not in next_line:
                                            desc += " " + next_line.strip()
                                            i += 1
                                
                                movements.append({
                                    'date': date_obj,
                                    'month_key': date_obj.strftime('%Y-%m'),
                                    'description': desc,
                                    'amount': amount,
                                    'source': 'MercadoPago'
                                })
                            except:
                                pass
                        
                        i += 1
                        
        except Exception as e:
            print(f"Error MP {filename}: {e}")
            
    return movements

def process_credicoop(directory: str) -> List[Dict]:
    """Procesa archivos PDF de resúmenes de Credicoop."""
    movements: List[Dict] = []
    print(f"Procesando Credicoop en: {directory}")
    if not os.path.exists(directory): return []

    files = [f for f in os.listdir(directory) if f.endswith('.pdf')]
    for filename in files:
        path = os.path.join(directory, filename)
        
        file_year = "2020"
        ym = re.search(r'Del (\d{4})', filename)
        if ym: file_year = ym.group(1)

        try:
            with pdfplumber.open(path) as pdf:
                for page in pdf.pages:
                    lines = (page.extract_text() or "").split('\n')
                    
                    i = 0
                    while i < len(lines):
                        line = lines[i]
                        match = re.match(r'^(\d{2}/\d{2})\s+(.+?)\s+(-?[\d\.,]+)\s+(-?[\d\.,]+)$', line)
                        
                        if match:
                            dm, desc, amt_str, _ = match.groups()
                            
                            if "SALDO" in desc.upper() or "TRANSPORTE" in desc.upper(): 
                                i += 1
                                continue
                                
                            try:
                                date_obj = datetime.strptime(f"{dm}/{file_year}", "%d/%m/%Y")
                                desc = desc.strip()
                                
                                if i + 1 < len(lines):
                                    next_line = lines[i+1]
                                    if not re.match(r'^(\d{2}/\d{2})', next_line):
                                        if len(next_line.strip()) > 2 and "Hoja" not in next_line:
                                            desc += " " + next_line.strip()
                                            i += 1
                                
                                movements.append({
                                    'date': date_obj,
                                    'month_key': date_obj.strftime('%Y-%m'),
                                    'description': desc,
                                    'amount': parse_money(amt_str),
                                    'source': 'Credicoop'
                                })
                            except: pass
                        
                        i += 1
                        
        except Exception as e:
            pass
    return movements

def process_western_union(file_path: str) -> List[Dict]:
    """Procesa archivos PDF de recibos de Western Union."""
    movements: List[Dict] = []
    print(f"Procesando Western Union: {file_path}")
    if not os.path.exists(file_path): return []

    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                rows = page.extract_table()
                if not rows: continue
                
                for row in rows:
                    if not row: continue
                    
                    clean_row = [x for x in row if x and str(x).strip()]
                    
                    if len(clean_row) < 6: continue
                    if clean_row[0] == "MTCN": continue
                    
                    try:
                        mtcn = clean_row[0]
                        sender = clean_row[3]
                        date_str = clean_row[4] # MM/DD/YYYY
                        amount_str = clean_row[5] # ARS 108,010.00
                        
                        date_obj = datetime.strptime(date_str, "%m/%d/%Y")
                        
                        clean_amt = amount_str.replace("ARS", "").strip().replace(",", "")
                        amount = float(clean_amt)
                        
                        movements.append({
                            'date': date_obj,
                            'month_key': date_obj.strftime('%Y-%m'),
                            'description': f"WU {mtcn} - {sender}",
                            'amount': amount,
                            'source': 'Western Union'
                        })
                    except:
                        pass
                        
    except Exception as e:
        print(f"Error Western Union {file_path}: {e}")
            
    return movements


# SRC: temp_restore/web_designer\accounting-dashboard\src\generator.py
import json
import os
from typing import Dict

def generate_html_report(data: Dict, template_path: str, output_path: str) -> bool:
    """Inyecta el JSON de datos en la plantilla HTML."""
    
    # Convertir datos a JSON string y escapar comillas para evitar romper el script JS
    # ensure_ascii=False para mantener tildes y ñ
    json_data = json.dumps(data, default=str, ensure_ascii=False)
    
    # Escapar caracteres que rompen HTML script tags
    json_data = json_data.replace('<', '\u003c').replace('>', '\u003e')
    
    try:
        with open(template_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        # Inyección exacta
        target = '{{ data_json | safe }}'
        if target not in html_content:
            print(f"ADVERTENCIA: No se encontró la marca '{target}' en el template.")
        
        final_html = html_content.replace(target, json_data)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(final_html)
            
        print(f"Reporte generado exitosamente en: {output_path}")
        return True
    except Exception as e:
        print(f"Error generando HTML: {e}")
        return False


# SRC: temp_restore/web_designer\accounting-dashboard\src\processors.py
from collections import defaultdict
import re
from datetime import datetime
from typing import List, Dict, Tuple, Optional

def classify_movement(description: str, amount: float, source: str) -> Tuple[str, bool]:
    """
    Clasifica el movimiento basándose en reglas semánticas estrictas.
    Retorna: (Categoría, EsTransferenciaPropia)
    """
    desc_upper = description.upper()
    
    # 1. Detectar transferencia propia
    is_own_transfer = False
    own_keywords = ['JOHN DOE', 'JANE DOE', 'OWN ACCOUNT', '12345678901']
    if any(k in desc_upper for k in own_keywords):
        is_own_transfer = True

    category = 'Otro'
    
    if amount > 0:
        # --- INGRESOS ---
        category = 'Ingreso (Transf. Propia)' if is_own_transfer else 'Ingreso (Ventas/Terceros)'
    else:
        # --- EGRESOS ---
        # Lógica estricta para diferenciar Gasto vs Pago de Deuda
        
        # Caso A: Pago del resumen de la tarjeta (Deuda)
        if "PAGO" in desc_upper and "TARJETA" in desc_upper and "DEBITO" not in desc_upper:
             category = 'Pago Tarjeta / Crédito'
        elif "PAGO" in desc_upper and ("VISA" in desc_upper or "MASTER" in desc_upper or "AMEX" in desc_upper) and "DEBITO" not in desc_upper:
             category = 'Pago Tarjeta / Crédito'
             
        # Caso B: Consumo con débito o gasto directo (Gasto Corriente)
        else:
             category = 'Egreso (Gasto)'

    return category, is_own_transfer

def normalize_concept_text(text: str) -> str:
    """Limpia el nombre para la visualización, pero retiene la esencia."""
    if not text: return "DESCONOCIDO"
    clean = text.upper().strip()
    
    # Prefijos que indican el TIPO de transacción
    prefixes = [
        "COMPRA CON TARJETA DE DEBITO", "DEBITO AUTOMATICO", "DEBITO DIRECTO", 
        "COMPRA", "PAGO", "DEBITO", "CONSUMO", "TRANSFERENCIA REALIZADA"
    ]
    
    for p in prefixes:
        clean = clean.replace(p, "")
    
    # Limpieza de basura técnica
    clean = clean.replace("S.A.", "").replace("S.R.L.", "").replace("SRL", "").replace("SA", "")
    clean = clean.replace(".COM.AR", "").replace(".COM", "").replace(".NET", "")
    
    # Quitar IDs numéricos largos
    clean = re.sub(r'\d{6,}', '', clean) 
    clean = clean.strip()
    
    # Separar Pasarelas
    parts = re.split(r'[\*\-]', clean)
    parts = [p.strip() for p in parts if p.strip()]
    if not parts: return "OTROS"
    
    candidate = parts[0]
    aggregators = ["MERCADOPAGO", "MERPAGO", "MP", "PAYU", "PAGOS360", "DLO", "FISERV", "DEBIN", "CREDIN"]
    
    if len(parts) > 1 and any(agg in candidate for agg in aggregators):
        candidate = parts[1]

    # Diccionario Canónico
    canonical_rules = {
        "NETFLIX": "NETFLIX", "SPOTIFY": "SPOTIFY", "YOUTUBE": "YOUTUBE",
        "UBER": "UBER", "DID": "DIDI", "CABIFY": "CABIFY",
        "PEDIDOS": "PEDIDOSYA", "RAPPI": "RAPPI",
        "CARREFOUR": "CARREFOUR", "COTO": "COTO", "DIA ": "DIA", "VEA": "VEA", "DISCO": "DISCO", "JUMBO": "JUMBO",
        "FARMACITY": "FARMACITY", "OPENFARMA": "OPENFARMA",
        "MC DONALD": "MCDONALDS", "MCDONALD": "MCDONALDS", "BURGER": "BURGER KING", "MOSTAZA": "MOSTAZA", "STARBUCKS": "STARBUCKS",
        "SHELL": "SHELL", "YPF": "YPF", "AXION": "AXION",
        "TELECENTRO": "TELECENTRO", "PERSONAL": "PERSONAL", "MOVISTAR": "MOVISTAR", "CLARO": "CLARO",
        "EDESUR": "EDESUR", "METROGAS": "METROGAS", "AYSA": "AYSA",
        "AFIP": "IMPUESTOS AFIP", "MONOTRIBUTO": "MONOTRIBUTO", "ARBA": "IMPUESTOS ARBA", "AGIP": "IMPUESTOS AGIP",
        "HOSTINGER": "HOSTINGER", "AWS": "AMAZON AWS", "MERCADOLIBRE": "MERCADOLIBRE"
    }
    
    for key, unified in canonical_rules.items():
        if key in candidate: return unified
            
    # Limpieza final de caracteres no alfanuméricos
    candidate = re.sub(r'[^A-Z0-9 ]', '', candidate).strip() 
    return candidate if len(candidate) > 2 else "VARIOS"

def extract_sender_name(description: str) -> Optional[str]:
    """Intenta extraer el nombre del remitente de una descripción de transferencia."""
    desc = description.upper().strip()
    
    if "TRANSFERENCIA RECIBIDA" in desc and "DE " in desc:
        match = re.search(r" DE (.*?)(?:/|$)", desc)
        if match:
            name = match.group(1).strip()
            name = name.split(" - ")[0] 
            return clean_name(name)

    if "PAGO A PROVEEDORES RECIBIDO" in desc:
        clean = desc.replace("PAGO A PROVEEDORES RECIBIDO", "").strip()
        match = re.search(r"^([A-Z\s\.]+)(?=\d)", clean)
        if match:
            return clean_name(match.group(1))
        else:
            return clean_name(clean)

    patterns = [
        r"TRANSFERENCIA DE (.*)",
        r"TRANSFERENCIA RECIBIDA DE (.*)",
        r"CREDITO POR TRANSFERENCIA DE (.*)",
        r"CREDITO TRANSFERENCIA DE (.*)",
        r"^DE (.*)", 
        r"TRANSF. DE (.*)"
    ]
    
    for pat in patterns:
        match = re.search(pat, desc)
        if match:
            return clean_name(match.group(1))
            
    return None

def clean_name(name: str) -> Optional[str]:
    """Limpieza auxiliar de nombres extraídos."""
    if not name: return None
    name = name.strip()
    
    name = re.sub(r'\d{2}-\d{8}-\d', '', name)
    name = re.sub(r'\d{10,}', '', name)
    
    trash = [" - BANCO", " BANCO", " S.A.", " SA", " CUIT", " CUIL", " VARIOS", "- VAR"]
    for t in trash:
        name = name.replace(t, "")
        
    name = re.sub(r'[^A-Z ]', '', name).strip()
    return name if len(name) > 3 else None

def aggregate_data(arca_data: List[Dict], bank_data: List[Dict], wu_data: List[Dict]) -> Dict:
    """Agrega y unifica los datos de todas las fuentes."""
    monthly_map = defaultdict(lambda: {
        'arca': 0.0, 'income': 0.0, 'expenses': 0.0, 
        'own_transfers': 0.0, 'credit_card_payments': 0.0, 'result': 0.0
    })
    
    potential_clients_map = defaultdict(lambda: {'count': 0, 'total': 0.0, 'details': []})

    # ARCA
    for item in arca_data:
        monthly_map[item['month_key']]['arca'] += item['amount']

    # WESTERN UNION
    for item in wu_data:
        m = item['month_key']
        amt = item['amount']
        monthly_map[m]['income'] += amt
        monthly_map[m]['result'] += amt
        
        sender = item['description']
        potential_clients_map[sender]['count'] += 1
        potential_clients_map[sender]['total'] += amt
        potential_clients_map[sender]['details'].append({
            'date': item['date'].strftime('%d/%m/%Y'),
            'original_desc': sender,
            'amount': amt,
            'source': item['source']
        })

    # BANCOS
    for item in bank_data:
        m = item['month_key']
        desc = item['description']
        amt = item['amount']
        
        category, is_own = classify_movement(desc, amt, item['source'])
        
        if amt > 0:
            if is_own: 
                monthly_map[m]['own_transfers'] += amt
            else:
                monthly_map[m]['income'] += amt
                monthly_map[m]['result'] += amt
                
                sender = desc
                potential_clients_map[sender]['count'] += 1
                potential_clients_map[sender]['total'] += amt
                potential_clients_map[sender]['details'].append({
                    'date': item['date'].strftime('%d/%m/%Y'),
                    'original_desc': desc,
                    'amount': amt,
                    'source': item['source']
                })

        else:
            abs_amt = abs(amt)
            monthly_map[m]['result'] += amt
            
            if category == 'Pago Tarjeta / Crédito':
                monthly_map[m]['credit_card_payments'] += abs_amt
            else:
                monthly_map[m]['expenses'] += abs_amt

    # Generar salidas ordenadas
    sorted_months = sorted(monthly_map.keys())
    history = [{'month': m, **monthly_map[m]} for m in sorted_months]
    
    totals = {'arca': 0, 'income': 0, 'expenses': 0, 'result': 0}
    for h in history:
        totals['arca'] += h['arca']
        totals['income'] += h['income']
        totals['expenses'] += h['expenses']
        totals['result'] += h['result']

    potential_clients = []
    
    available_invoices = []
    for inv in arca_data:
        available_invoices.append({
            'amount': abs(inv['amount']), 
            'date': inv['date'],
            'recipient_name': inv.get('recipient_name'),
            'recipient_cuit': inv.get('recipient_cuit'),
            'matched': False 
        })

    for name, data in potential_clients_map.items():
        data['details'].sort(key=lambda x: datetime.strptime(x['date'], '%d/%m/%Y'), reverse=True)
        
        for tx in data['details']:
            tx_amount = tx['amount']
            tx_date = datetime.strptime(tx['date'], '%d/%m/%Y')
            tx_name_clean = name.upper().replace(" ", "")
            
            is_invoiced = False
            
            for inv in available_invoices:
                if inv['matched']: continue
                
                match_amount = abs(inv['amount'] - tx_amount) < 1.0
                delta_days = (inv['date'] - tx_date).days
                match_date = -5 <= delta_days <= 45
                
                match_identity = False
                if inv['recipient_cuit']:
                    cuit_clean = inv['recipient_cuit'].replace("-", "")
                    if inv['recipient_cuit'] in tx_name_clean or cuit_clean in tx_name_clean:
                        match_identity = True
                
                if not match_identity and inv['recipient_name']:
                    inv_name_norm = inv['recipient_name'].upper().strip()
                    tx_desc_norm = name.upper().strip()
                    inv_tokens = [t for t in inv_name_norm.split() if len(t) > 2]
                    matches = sum(1 for t in inv_tokens if t in tx_desc_norm)
                    if len(inv_tokens) > 0 and matches >= len(inv_tokens) * 0.6:
                        match_identity = True

                if (match_amount and match_date and match_identity) or \
                   (match_amount and match_identity) or \
                   (match_amount and match_date and not inv['recipient_name'] and not inv['recipient_cuit']):
                    is_invoiced = True
                    inv['matched'] = True
                    break
            
            tx['is_invoiced'] = is_invoiced

        potential_clients.append({'name': name, **data})
        
    potential_clients.sort(key=lambda x: x['name'])

    return {
        'monthly_history': history,
        'potential_clients': potential_clients,
        'totals': totals
    }


# SRC: temp_restore/web_designer\accountly\main.py
import os
import sys
from typing import Dict, List

# Agregar path local para imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# from src import extractors, processors, generator

# Configuración de rutas (Ajustar a tus carpetas reales)
BASE_DIR: str = os.path.dirname(os.path.abspath(__file__)) # contabilidad_dashboard
ROOT_DIR: str = os.path.dirname(BASE_DIR) # contabilidad

DIRS: Dict[str, str] = {
    'arca': os.path.join(ROOT_DIR, "facturas emitidas de ARCA", "Punto de venta 00004"),
    'santander': os.path.join(ROOT_DIR, "resúmenes de cuenta Banco Santander Argentina"),
    'mercadopago': os.path.join(ROOT_DIR, "resúmenes de cuenta Mercado Pago"),
    'credicoop': os.path.join(ROOT_DIR, "resúmenes de cuenta Banco Credicoop")
}

TEMPLATE_PATH: str = os.path.join(BASE_DIR, 'templates', 'index.html')
OUTPUT_PATH: str = os.path.join(BASE_DIR, 'index.html')

def main() -> None:
    """Función principal para la generación del Dashboard Contable Accountly."""
    print("Iniciando generación del Dashboard Contable...")
    
    # 1. Fase de Extracción
    print("--- Fase 1: Extracción de Datos ---")
    arca_data: List[Dict] = extractors.process_arca_files(DIRS['arca'])
    
    # Bancos (Se pueden agregar más extractores aquí)
    santander_data: List[Dict] = extractors.process_santander(DIRS['santander'])
    mp_data: List[Dict] = extractors.process_mercadopago(DIRS['mercadopago'])
    credicoop_data: List[Dict] = extractors.process_credicoop(DIRS['credicoop'])
    
    # Western Union
    wu_file: str = os.path.join(ROOT_DIR, "resúmen de recibos Western Union.pdf")
    wu_data: List[Dict] = []
    if os.path.exists(wu_file):
        wu_data = extractors.process_western_union(wu_file)
    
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
    
    print("\n¡Proceso completado!")
    print(f"Abre el siguiente archivo en tu navegador: {OUTPUT_PATH}")

if __name__ == "__main__":
    main()


# SRC: temp_restore/web_designer\accountly\src\extractors.py
import pdfplumber
import re
import os
from datetime import datetime
from typing import List, Dict, Optional, Union

def parse_money(text: str) -> float:
    """Convierte texto de moneda ($ 1.234,56 o 1.234,56) a float."""
    if not text: return 0.0
    clean = text.replace('$', '').replace(' ', '')
    clean = clean.replace('.', '').replace(',', '.')
    if clean.endswith('-'):
        clean = '-' + clean[:-1]
    try:
        return float(clean)
    except ValueError:
        return 0.0

def process_arca_files(directory: str) -> List[Dict]:
    """Procesa archivos PDF de facturas ARCA."""
    data: List[Dict] = []
    print(f"Procesando ARCA en: {directory}")
    if not os.path.exists(directory): return []

    files = [f for f in os.listdir(directory) if f.endswith('.pdf')]
    for filename in files:
        path = os.path.join(directory, filename)
        try:
            with pdfplumber.open(path) as pdf:
                text = ""
                for page in pdf.pages: text += (page.extract_text() or "") + "\n"
                
                date_match = re.search(r'Fecha de Emisión:\s*(\d{2}/\d{2}/\d{4})', text)
                amount_match = re.search(r'Importe Total:\s*\$\s*([\d\.,]+)', text)
                
                # Extracción de Receptor (CUIT/Nombre)
                recipient_cuit = re.search(r'CUIT:\s*(\d{2}-\d{8}-\d)', text)
                recipient_name = re.search(r'Apellido y Nombre / Razón Social:\s*(.+)', text)
                
                if date_match and amount_match:
                    date = datetime.strptime(date_match.group(1), '%d/%m/%Y')
                    amount = parse_money(amount_match.group(1))
                    is_nc = "NOTA DE CRÉDITO" in text.upper() or "_013_" in filename
                    if is_nc: amount = -abs(amount)
                    
                    data.append({
                        'date': date,
                        'month_key': date.strftime('%Y-%m'),
                        'description': f"ARCA {'NC' if is_nc else 'FC'} {filename}",
                        'amount': amount,
                        'source': 'ARCA',
                        'recipient_cuit': recipient_cuit.group(1) if recipient_cuit else None,
                        'recipient_name': recipient_name.group(1).strip() if recipient_name else None
                    })
        except Exception as e:
            print(f"Error ARCA {filename}: {e}")
    return data

def process_santander(directory: str) -> List[Dict]:
    """Procesa archivos PDF de resúmenes Santander."""
    movements: List[Dict] = []
    print(f"Procesando Santander (Multilínea) en: {directory}")
    if not os.path.exists(directory): return []

    files = [f for f in os.listdir(directory) if f.endswith('.pdf')]
    for filename in files:
        path = os.path.join(directory, filename)
        try:
            with pdfplumber.open(path) as pdf:
                capturing = True 
                
                for page in pdf.pages:
                    text = page.extract_text() or ""
                    lines = text.split('\n')
                    
                    current_tx: Optional[Dict] = None
                    
                    for line in lines:
                        clean_line = line.strip()
                        
                        # Detección de sección
                        if "Movimientos en pesos" in clean_line or "Movimientos en dólares" in clean_line:
                            capturing = True
                            continue
                        
                        if any(header in clean_line for header in ["Tarjeta Santander", "Consumos del mes", "Tarjeta de débito", "Tarjeta de crédito"]):
                            capturing = False
                            continue
                            
                        if not capturing:
                            continue

                        # Filtro de líneas informativas
                        if "Saldo Inicial" in clean_line:
                            continue

                        # Parseo de transacciones
                        date_match = re.match(r'^(\d{2}/\d{2}/\d{2})\s+(.*)', line)
                        
                        if date_match:
                            if current_tx:
                                movements.append(finalize_santander_tx(current_tx))
                            
                            raw_date, text_part = date_match.groups()
                            day, month, year = raw_date.split('/')
                            try:
                                date_obj = datetime.strptime(f"{day}/{month}/20{year}", "%d/%m/%Y")
                                current_tx = {
                                    'date': date_obj,
                                    'desc_parts': [],
                                    'amount': None
                                }
                                parse_santander_line(line, text_part, current_tx)
                            except:
                                current_tx = None
                        
                        elif current_tx:
                            parse_santander_line(line, line, current_tx)

                    if current_tx:
                        movements.append(finalize_santander_tx(current_tx))

        except Exception as e:
            print(f"Error Santander {filename}: {e}")
            
    return movements

def parse_santander_line(full_line: str, text_content: str, tx_obj: Dict) -> None:
    """Analiza una línea para buscar montos y texto."""
    clean_line = re.sub(r'^\d{2}/\d{2}/\d{2}', '', full_line).strip()
    
    money_matches = re.findall(r'(-?\$\s?[\d\.,]+)', clean_line)
    
    if not money_matches:
        money_matches = re.findall(r'(-?[\d\.,]+)', clean_line)

    clean_text = text_content.strip()
    
    for amt in money_matches:
        clean_text = clean_text.replace(amt, "").strip()
        
    if tx_obj['amount'] is None and money_matches:
        for m in money_matches:
            if '$' in m:
                try:
                    val = parse_money(m)
                    if val != 0 or len(money_matches) == 1:
                        tx_obj['amount'] = val
                        break
                except: continue
        
        if tx_obj['amount'] is None:
             try:
                tx_obj['amount'] = parse_money(money_matches[0])
             except: pass

    clean_text = re.sub(r'^\d{6,}\s+', '', clean_text)
    
    if clean_text:
        tx_obj['desc_parts'].append(clean_text)

def finalize_santander_tx(tx: Dict) -> Dict:
    """Finaliza el objeto de transacción de Santander."""
    return {
        'date': tx['date'],
        'month_key': tx['date'].strftime('%Y-%m'),
        'description': " ".join(tx['desc_parts']),
        'amount': tx['amount'] if tx['amount'] is not None else 0.0,
        'source': 'Santander'
    }

def process_mercadopago(directory: str) -> List[Dict]:
    """Procesa archivos PDF de resúmenes de MercadoPago."""
    movements: List[Dict] = []
    print(f"Procesando MP en: {directory}")
    if not os.path.exists(directory): return []

    files = [f for f in os.listdir(directory) if f.endswith('.pdf')]
    for filename in files:
        path = os.path.join(directory, filename)
        try:
            with pdfplumber.open(path) as pdf:
                for page in pdf.pages:
                    lines = (page.extract_text() or "").split('\n')
                    
                    i = 0
                    while i < len(lines):
                        line = lines[i]
                        
                        if "Pago cancelado" in line:
                            i += 1
                            continue

                        match_date = re.match(r'^(\d{2}-\d{2}-\d{4})', line)
                        match_amount = re.search(r'(-?\$?\s?[\d\.,]+)\s+(-?\$?\s?[\d\.,]+)$', line)
                        
                        if match_date and match_amount:
                            try:
                                date_obj = datetime.strptime(match_date.group(1), "%d-%m-%Y")
                                amount = parse_money(match_amount.group(1))
                                
                                desc = line[len(match_date.group(1)):].replace(match_amount.group(0), "").strip()
                                desc = re.sub(r'^\s*\d+\s+', '', desc)
                                
                                # Lógica multilínea
                                if i + 1 < len(lines):
                                    next_line = lines[i+1]
                                    if not re.match(r'^(\d{2}-\d{2}-\d{4})', next_line):
                                        if len(next_line.strip()) > 2 and "Página" not in next_line:
                                            desc += " " + next_line.strip()
                                            i += 1
                                
                                movements.append({
                                    'date': date_obj,
                                    'month_key': date_obj.strftime('%Y-%m'),
                                    'description': desc,
                                    'amount': amount,
                                    'source': 'MercadoPago'
                                })
                            except:
                                pass
                        
                        i += 1
                        
        except Exception as e:
            print(f"Error MP {filename}: {e}")
            
    return movements

def process_credicoop(directory: str) -> List[Dict]:
    """Procesa archivos PDF de resúmenes de Credicoop."""
    movements: List[Dict] = []
    print(f"Procesando Credicoop en: {directory}")
    if not os.path.exists(directory): return []

    files = [f for f in os.listdir(directory) if f.endswith('.pdf')]
    for filename in files:
        path = os.path.join(directory, filename)
        
        file_year = "2020"
        ym = re.search(r'Del (\d{4})', filename)
        if ym: file_year = ym.group(1)

        try:
            with pdfplumber.open(path) as pdf:
                for page in pdf.pages:
                    lines = (page.extract_text() or "").split('\n')
                    
                    i = 0
                    while i < len(lines):
                        line = lines[i]
                        match = re.match(r'^(\d{2}/\d{2})\s+(.+?)\s+(-?[\d\.,]+)\s+(-?[\d\.,]+)$', line)
                        
                        if match:
                            dm, desc, amt_str, _ = match.groups()
                            
                            if "SALDO" in desc.upper() or "TRANSPORTE" in desc.upper(): 
                                i += 1
                                continue
                                
                            try:
                                date_obj = datetime.strptime(f"{dm}/{file_year}", "%d/%m/%Y")
                                desc = desc.strip()
                                
                                if i + 1 < len(lines):
                                    next_line = lines[i+1]
                                    if not re.match(r'^(\d{2}/\d{2})', next_line):
                                        if len(next_line.strip()) > 2 and "Hoja" not in next_line:
                                            desc += " " + next_line.strip()
                                            i += 1
                                
                                movements.append({
                                    'date': date_obj,
                                    'month_key': date_obj.strftime('%Y-%m'),
                                    'description': desc,
                                    'amount': parse_money(amt_str),
                                    'source': 'Credicoop'
                                })
                            except: pass
                        
                        i += 1
                        
        except Exception as e:
            pass
    return movements

def process_western_union(file_path: str) -> List[Dict]:
    """Procesa archivos PDF de recibos de Western Union."""
    movements: List[Dict] = []
    print(f"Procesando Western Union: {file_path}")
    if not os.path.exists(file_path): return []

    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                rows = page.extract_table()
                if not rows: continue
                
                for row in rows:
                    if not row: continue
                    
                    clean_row = [x for x in row if x and str(x).strip()]
                    
                    if len(clean_row) < 6: continue
                    if clean_row[0] == "MTCN": continue
                    
                    try:
                        mtcn = clean_row[0]
                        sender = clean_row[3]
                        date_str = clean_row[4] # MM/DD/YYYY
                        amount_str = clean_row[5] # ARS 108,010.00
                        
                        date_obj = datetime.strptime(date_str, "%m/%d/%Y")
                        
                        clean_amt = amount_str.replace("ARS", "").strip().replace(",", "")
                        amount = float(clean_amt)
                        
                        movements.append({
                            'date': date_obj,
                            'month_key': date_obj.strftime('%Y-%m'),
                            'description': f"WU {mtcn} - {sender}",
                            'amount': amount,
                            'source': 'Western Union'
                        })
                    except:
                        pass
                        
    except Exception as e:
        print(f"Error Western Union {file_path}: {e}")
            
    return movements


# SRC: temp_restore/web_designer\accountly\src\generator.py
import json
import os

def generate_html_report(data, template_path, output_path):
    """Inyecta el JSON de datos en la plantilla HTML."""
    
    # Convertir datos a JSON string y escapar comillas para evitar romper el script JS
    # ensure_ascii=False para mantener tildes y ñ
    json_data = json.dumps(data, default=str, ensure_ascii=False)
    
    # Escapar caracteres que rompen HTML script tags
    json_data = json_data.replace('<', '\u003c').replace('>', '\u003e')
    
    try:
        with open(template_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        # Inyección exacta
        target = '{{ data_json | safe }}'
        if target not in html_content:
            print(f"ADVERTENCIA: No se encontró la marca '{target}' en el template.")
        
        final_html = html_content.replace(target, json_data)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(final_html)
            
        print(f"Reporte generado exitosamente en: {output_path}")
        return True
    except Exception as e:
        print(f"Error generando HTML: {e}")
        return False

# SRC: temp_restore/web_designer\accountly\src\processors.py
from collections import defaultdict
import re
from datetime import datetime

def classify_movement(description, amount, source):
    """
    Clasifica el movimiento basándose en reglas semánticas estrictas.
    Retorna: (Categoría, EsTransferenciaPropia)
    """
    desc_upper = description.upper()
    
    # 1. Detectar Transferencia Propia
    is_own_transfer = False
    own_keywords = ['SELVAGGI', 'ESTEBAN', 'MISMO TITULAR', 'PROPIA', '20433102593']
    if any(k in desc_upper for k in own_keywords):
        is_own_transfer = True

    category = 'Otro'
    
    if amount > 0:
        # --- INGRESOS ---
        category = 'Ingreso (Transf. Propia)' if is_own_transfer else 'Ingreso (Ventas/Terceros)'
    else:
        # --- EGRESOS ---
        # Lógica estricta para diferenciar Gasto vs Pago de Deuda
        
        # Caso A: Pago del resumen de la tarjeta (Deuda)
        # Santander suele poner: "PAGO TARJETA DE CREDITO" o "PAGO DE TARJETA"
        if "PAGO" in desc_upper and "TARJETA" in desc_upper and "DEBITO" not in desc_upper:
             category = 'Pago Tarjeta / Crédito'
        elif "PAGO" in desc_upper and ("VISA" in desc_upper or "MASTER" in desc_upper or "AMEX" in desc_upper) and "DEBITO" not in desc_upper:
             category = 'Pago Tarjeta / Crédito'
             
        # Caso B: Consumo con débito o gasto directo (Gasto Corriente)
        # Ej: "COMPRA CON TARJETA DE DEBITO", "DEBITO AUTOMATICO"
        else:
             category = 'Egreso (Gasto)'

    return category, is_own_transfer

def normalize_concept_text(text):
    """Limpia el nombre para la visualización, pero retiene la esencia."""
    if not text: return "DESCONOCIDO"
    clean = text.upper().strip()
    
    # Prefijos que indican el TIPO de transacción (útiles para lógica, ruidosos para agrupación visual)
    prefixes = [
        "COMPRA CON TARJETA DE DEBITO", "DEBITO AUTOMATICO", "DEBITO DIRECTO", 
        "COMPRA", "PAGO", "DEBITO", "CONSUMO", "TRANSFERENCIA REALIZADA"
    ]
    
    # Eliminar prefijos del nombre visual
    for p in prefixes:
        clean = clean.replace(p, "")
    
    # Limpieza de basura técnica
    clean = clean.replace("S.A.", "").replace("S.R.L.", "").replace("SRL", "").replace("SA", "")
    clean = clean.replace(".COM.AR", "").replace(".COM", "").replace(".NET", "")
    
    # Quitar IDs numéricos largos
    clean = re.sub(r'\d{6,}', '', clean) 
    clean = clean.strip()
    
    # Separar Pasarelas (MP, DLO, etc)
    parts = re.split(r'[\*\-]', clean)
    parts = [p.strip() for p in parts if p.strip()]
    if not parts: return "OTROS"
    
    candidate = parts[0]
    aggregators = ["MERCADOPAGO", "MERPAGO", "MP", "PAYU", "PAGOS360", "DLO", "FISERV", "DEBIN", "CREDIN"]
    
    # Si el primero es un agregador, tomamos el segundo como el comercio real
    if len(parts) > 1 and any(agg in candidate for agg in aggregators):
        candidate = parts[1]

    # Diccionario Canónico (Mapeo estricto)
    canonical_rules = {
        "NETFLIX": "NETFLIX", "SPOTIFY": "SPOTIFY", "YOUTUBE": "YOUTUBE",
        "UBER": "UBER", "DID": "DIDI", "CABIFY": "CABIFY",
        "PEDIDOS": "PEDIDOSYA", "RAPPI": "RAPPI",
        "CARREFOUR": "CARREFOUR", "COTO": "COTO", "DIA ": "DIA", "VEA": "VEA", "DISCO": "DISCO", "JUMBO": "JUMBO",
        "FARMACITY": "FARMACITY", "OPENFARMA": "OPENFARMA",
        "MC DONALD": "MCDONALDS", "MCDONALD": "MCDONALDS", "BURGER": "BURGER KING", "MOSTAZA": "MOSTAZA", "STARBUCKS": "STARBUCKS",
        "SHELL": "SHELL", "YPF": "YPF", "AXION": "AXION",
        "TELECENTRO": "TELECENTRO", "PERSONAL": "PERSONAL", "MOVISTAR": "MOVISTAR", "CLARO": "CLARO",
        "EDESUR": "EDESUR", "METROGAS": "METROGAS", "AYSA": "AYSA",
        "AFIP": "IMPUESTOS AFIP", "MONOTRIBUTO": "MONOTRIBUTO", "ARBA": "IMPUESTOS ARBA", "AGIP": "IMPUESTOS AGIP",
        "HOSTINGER": "HOSTINGER", "AWS": "AMAZON AWS", "MERCADOLIBRE": "MERCADOLIBRE"
    }
    
    for key, unified in canonical_rules.items():
        if key in candidate: return unified
            
    # Limpieza final de caracteres no alfanuméricos
    candidate = re.sub(r'[^A-Z0-9 ]', '', candidate).strip() 
    return candidate if len(candidate) > 2 else "VARIOS"

def aggregate_data(arca_data, bank_data):
    monthly_map = defaultdict(lambda: {
        'arca': 0.0, 'income': 0.0, 'expenses': 0.0, 
        'own_transfers': 0.0, 'credit_card_payments': 0.0, 'result': 0.0
    })
    
    concepts_map = defaultdict(lambda: {'count': 0, 'total': 0.0, 'details': []})

    # ARCA
    for item in arca_data:
        monthly_map[item['month_key']]['arca'] += item['amount']

    # BANCOS
    concept_blocklist = [
        'NO GRAVADA', 'INMEDIATA', 'ENVIADA', 'DEBIN', 'CREDIN', 
        'IMPUESTO PAIS', 'RG ', 'LEY ', 'INTERESES', 'MANTENIMIENTO', 'DB ', 'IVA ', 'IIBB',
        'COMISION', 'SANTANDER', 'CREDITO', 'VARIOS', 'A ', 'DE '
    ]

    for item in bank_data:
        m = item['month_key']
        desc = item['description']
        amt = item['amount']
        
        category, is_own = classify_movement(desc, amt, item['source'])
        
        # --- Lógica Financiera Mensual ---
        if amt > 0:
            if is_own: 
                monthly_map[m]['own_transfers'] += amt
            else:
                monthly_map[m]['income'] += amt
                monthly_map[m]['result'] += amt
        else:
            # Es negativo (Egreso o Pago Deuda)
            abs_amt = abs(amt)
            monthly_map[m]['result'] += amt # Siempre resta caja
            
            if category == 'Pago Tarjeta / Crédito':
                monthly_map[m]['credit_card_payments'] += abs_amt
                # NO suma a 'expenses' porque es deuda financiera, no gasto operativo del mes
            else:
                monthly_map[m]['expenses'] += abs_amt # Es gasto operativo (Débito, Transferencia, Extracción)

            # --- Análisis de Conceptos ---
            # Solo analizamos GASTOS reales (no pagos de tarjeta ni transf propias)
            if not is_own and category != 'Pago Tarjeta / Crédito':
                unified_name = normalize_concept_text(desc)
                is_blocked = any(unified_name == b or unified_name.startswith(b) for b in concept_blocklist)
                
                if not is_blocked and len(unified_name) > 2:
                    concepts_map[unified_name]['count'] += 1
                    concepts_map[unified_name]['total'] += abs_amt
                    concepts_map[unified_name]['details'].append({
                        'date': item['date'].strftime('%d/%m/%Y'),
                        'original_desc': desc,
                        'amount': abs_amt,
                        'source': item['source']
                    })

    # Generar salidas ordenadas
    sorted_months = sorted(monthly_map.keys())
    history = [{'month': m, **monthly_map[m]} for m in sorted_months]
    
    totals = {'arca': 0, 'income': 0, 'expenses': 0, 'result': 0}
    for h in history:
        totals['arca'] += h['arca']
        totals['income'] += h['income']
        totals['expenses'] += h['expenses']
        totals['result'] += h['result']

    top_concepts = []
    for name, data in concepts_map.items():
        if data['total'] > 0:
            data['details'].sort(key=lambda x: datetime.strptime(x['date'], '%d/%m/%Y'), reverse=True)
            top_concepts.append({'name': name, **data})
    
    top_concepts.sort(key=lambda x: x['total'], reverse=True)

    return {
        'monthly_history': history,
        'recurring_expenses': top_concepts,
        'potential_clients': potential_clients,
        'totals': totals
    }

def extract_sender_name(description):
    """
    Intenta extraer el nombre del remitente de una descripción de transferencia.
    """
    desc = description.upper().strip()
    
    # 1. Santander: "Transferencia recibida De NOMBRE / ..."
    if "TRANSFERENCIA RECIBIDA" in desc and "DE " in desc:
        # Busca lo que hay entre "DE " y el siguiente "/" o el final
        match = re.search(r" DE (.*?)(?:/|$)", desc)
        if match:
            name = match.group(1).strip()
            # Limpiar basura final si quedó
            name = name.split(" - ")[0] 
            return clean_name(name)

    # 2. Santander: "Pago a proveedores recibido NOMBRE ..."
    if "PAGO A PROVEEDORES RECIBIDO" in desc:
        # Generalmente seguido del nombre y luego números
        # Borramos la frase clave
        clean = desc.replace("PAGO A PROVEEDORES RECIBIDO", "").strip()
        # Tomamos todo hasta encontrar el primer bloque de números largo (CUIT/ID)
        match = re.search(r"^([A-Z\s\.]+)(?=\d)", clean)
        if match:
            return clean_name(match.group(1))
        else:
            # Si no hay números, devolvemos todo (con cuidado)
            return clean_name(clean)

    # 3. Patrones Genéricos (Mercado Pago / Otros)
    patterns = [
        r"TRANSFERENCIA DE (.*)",
        r"TRANSFERENCIA RECIBIDA DE (.*)",
        r"CREDITO POR TRANSFERENCIA DE (.*)",
        r"CREDITO TRANSFERENCIA DE (.*)",
        r"^DE (.*)", 
        r"TRANSF. DE (.*)"
    ]
    
    for pat in patterns:
        match = re.search(pat, desc)
        if match:
            return clean_name(match.group(1))
            
    return None

def clean_name(name):
    """Limpieza auxiliar de nombres extraídos."""
    if not name: return None
    name = name.strip()
    
    # Quitar CUIT/CUIL si aparece (ej: NOMBRE APELLIDO 20-...)
    name = re.sub(r'\d{2}-\d{8}-\d', '', name)
    name = re.sub(r'\d{10,}', '', name) # Quitar numeros largos
    
    # Quitar sufijos bancarios
    trash = [" - BANCO", " BANCO", " S.A.", " SA", " CUIT", " CUIL", " VARIOS", "- VAR"]
    for t in trash:
        name = name.replace(t, "")
        
    name = re.sub(r'[^A-Z ]', '', name).strip()
    return name if len(name) > 3 else None

def aggregate_data(arca_data, bank_data, wu_data):
    monthly_map = defaultdict(lambda: {
        'arca': 0.0, 'income': 0.0, 'expenses': 0.0, 
        'own_transfers': 0.0, 'credit_card_payments': 0.0, 'result': 0.0
    })
    
    potential_clients_map = defaultdict(lambda: {'count': 0, 'total': 0.0, 'details': []})

    # ARCA
    for item in arca_data:
        monthly_map[item['month_key']]['arca'] += item['amount']

    # WESTERN UNION (Siempre Ingreso)
    for item in wu_data:
        m = item['month_key']
        amt = item['amount']
        monthly_map[m]['income'] += amt
        monthly_map[m]['result'] += amt
        
        # Add to potential clients
        sender = item['description'] # "WU MTCN - Sender"
        potential_clients_map[sender]['count'] += 1
        potential_clients_map[sender]['total'] += amt
        potential_clients_map[sender]['details'].append({
            'date': item['date'].strftime('%d/%m/%Y'),
            'original_desc': sender,
            'amount': amt,
            'source': item['source']
        })

    # BANCOS
    for item in bank_data:
        m = item['month_key']
        desc = item['description']
        amt = item['amount']
        
        category, is_own = classify_movement(desc, amt, item['source'])
        
        # --- Lógica Financiera Mensual ---
        if amt > 0:
            if is_own: 
                monthly_map[m]['own_transfers'] += amt
            else:
                monthly_map[m]['income'] += amt
                monthly_map[m]['result'] += amt
                
                # --- Análisis de Potenciales Clientes (Ingresos) ---
                sender = desc
                potential_clients_map[sender]['count'] += 1
                potential_clients_map[sender]['total'] += amt
                potential_clients_map[sender]['details'].append({
                    'date': item['date'].strftime('%d/%m/%Y'),
                    'original_desc': desc,
                    'amount': amt,
                    'source': item['source']
                })

        else:
            # Es negativo (Egreso o Pago Deuda)
            abs_amt = abs(amt)
            monthly_map[m]['result'] += amt # Siempre resta caja
            
            if category == 'Pago Tarjeta / Crédito':
                monthly_map[m]['credit_card_payments'] += abs_amt
            else:
                monthly_map[m]['expenses'] += abs_amt

    # Generar salidas ordenadas
    sorted_months = sorted(monthly_map.keys())
    history = [{'month': m, **monthly_map[m]} for m in sorted_months]
    
    totals = {'arca': 0, 'income': 0, 'expenses': 0, 'result': 0}
    for h in history:
        totals['arca'] += h['arca']
        totals['income'] += h['income']
        totals['expenses'] += h['expenses']
        totals['result'] += h['result']

    # Procesar Potenciales Clientes (Orden Alfabético)
    potential_clients = []
    
    # Pre-procesar facturas de ARCA para matching
    available_invoices = []
    for inv in arca_data:
        available_invoices.append({
            'amount': abs(inv['amount']), 
            'date': inv['date'],
            'recipient_name': inv.get('recipient_name'),
            'recipient_cuit': inv.get('recipient_cuit'),
            'matched': False 
        })

    for name, data in potential_clients_map.items():
        data['details'].sort(key=lambda x: datetime.strptime(x['date'], '%d/%m/%Y'), reverse=True)
        
        # Lógica de Matching
        for tx in data['details']:
            # Skip matching for WU if needed, or apply similar logic. 
            # WU receipts are proof themselves, but we might want to match with invoices if they exist.
            # Assuming standard matching logic applies.
            
            tx_amount = tx['amount']
            tx_date = datetime.strptime(tx['date'], '%d/%m/%Y')
            tx_name_clean = name.upper().replace(" ", "")
            
            is_invoiced = False
            
            for inv in available_invoices:
                if inv['matched']: continue
                
                match_amount = abs(inv['amount'] - tx_amount) < 1.0
                delta_days = (inv['date'] - tx_date).days
                match_date = -5 <= delta_days <= 45
                
                match_identity = False
                if inv['recipient_cuit']:
                    cuit_clean = inv['recipient_cuit'].replace("-", "")
                    if inv['recipient_cuit'] in tx_name_clean or cuit_clean in tx_name_clean:
                        match_identity = True
                
                if not match_identity and inv['recipient_name']:
                    inv_name_norm = inv['recipient_name'].upper().strip()
                    tx_desc_norm = name.upper().strip()
                    inv_tokens = [t for t in inv_name_norm.split() if len(t) > 2]
                    matches = sum(1 for t in inv_tokens if t in tx_desc_norm)
                    if len(inv_tokens) > 0 and matches >= len(inv_tokens) * 0.6:
                        match_identity = True

                if (match_amount and match_date and match_identity) or \
                   (match_amount and match_identity) or \
                   (match_amount and match_date and not inv['recipient_name'] and not inv['recipient_cuit']):
                    is_invoiced = True
                    inv['matched'] = True
                    break
            
            tx['is_invoiced'] = is_invoiced

        potential_clients.append({'name': name, **data})
        
    potential_clients.sort(key=lambda x: x['name'])

    return {
        'monthly_history': history,
        'potential_clients': potential_clients,
        'totals': totals
    }


# SRC: temp_restore/web_designer\landing-page-generator\landing-page-generator.py
import csv
import re
from pathlib import Path
import json
from unicodedata import normalize
import shutil
import urllib.request
import urllib.error
import time
import hashlib
from typing import Dict, List, Optional, Tuple, Any


# Diccionario para convertir nombres de país a códigos
COUNTRY_CODES: Dict[str, str] = {
    "Argentina": "ARG"
}

# Plantilla de workflow de WhatsApp para funnel de contactos
WHATSAPP_WORKFLOW_TEMPLATE: Dict[str, Any] = {
    "funnel_steps": [
        {
            "step": 1,
            "name": "Primer contacto",
            "message": "Hola, soy Esteban. Este número figura para {title} en Google. Armé una página web con datos públicos: {backlink} para {category}. ¿Te interesa sugerir cambios en Google?"
        },
        {
            "step": 2,
            "name": "Seguimiento 1",
            "message": "Hola, soy Esteban. Vi mejoras para tu sitio web y tu posicionamiento en Google. ¿Querés que te cuente?"
        },
        {
            "step": 3,
            "name": "Seguimiento 2",
            "message": "Estuve revisando tu posicionamiento web. Soy SEO y experto en desarrollo web. Vi ajustes rápidos para mejorar tu ranking en Google. ¿Te interesa?"
        },
        {
            "step": 4,
            "name": "Seguimiento 3",
            "message": "Ayudo a negocios locales a mejorar su página web y SEO local. Puedo optimizar tu sitio web y tu posicionamiento en Google. ¿Conversamos?"
        },
        {
            "step": 5,
            "name": "Cierre de secuencia",
            "message": "Te preparo gratis un informe SEO para mejorar tu página web y posicionamiento en Google. ¿Querés?"
        }
    ]
}

def create_slug(text: str) -> str:
    """Crea un slug amigable para URLs"""
    if not text:
        return "negocio"
    text = normalize('NFKD', str(text)).encode('ASCII', 'ignore').decode('ASCII')
    text = text.lower()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text)
    return text.strip('-')[:80]

def extract_whatsapp_from_links(website: str = '', order_online: str = '') -> Optional[str]:
    """
    Extrae número de WhatsApp de campos website o order_online.
    Retorna el número en formato +54 9 11 XXXXXXXX o None si no encuentra.
    """
    combined_text = f"{website} {order_online}"

    # Patrón 1: api.whatsapp.com/send?phone=XXXXXXXXXX
    match = re.search(r'whatsapp\.com/send\?phone=(\d+)', combined_text)
    if match:
        phone_digits = match.group(1)
        if phone_digits.startswith('54911') and len(phone_digits) == 13:
            return f"+{phone_digits}"
        elif phone_digits.startswith('549') and len(phone_digits) >= 12:
            return f"+{phone_digits}"

    # Patrón 2: wa.me/XXXXXXXXXX o wa.link/...
    match = re.search(r'wa\.(?:me|link)/[^/\s]*?(\d{10,15})', combined_text)
    if match:
        phone_digits = match.group(1)
        if phone_digits.startswith('54911') and len(phone_digits) == 13:
            return f"+{phone_digits}"
        elif phone_digits.startswith('549') and len(phone_digits) >= 12:
            return f"+{phone_digits}"

    return None

def format_phone_number(phone_string: str, website: str = '', order_online: str = '') -> Tuple[bool, str, int]:
    """
    Elige el mejor número telefónico con mayor probabilidad de ser WhatsApp.

    Prioridad:
      1. WhatsApp explícito en website/order_online (100% seguro)
      2. Celular con "15" en phone (alta probabilidad)
      3. Teléfono fijo en phone (baja probabilidad, sin WhatsApp)

    Formato: +54 9 11 XXXXXXXX (celular) o +54 11 XXXXXXXX (fijo)

    Returns: (True, formatted_number, priority_level) en éxito
             (False, original_number, 0) en fallo
    """
    # PRIORIDAD 1: Buscar WhatsApp explícito en links
    whatsapp_number = extract_whatsapp_from_links(website, order_online)
    if whatsapp_number:
        return (True, whatsapp_number, 1)  # Prioridad máxima

    # PRIORIDAD 2 y 3: Analizar campo phone
    if not phone_string or not isinstance(phone_string, str):
        return (False, phone_string if phone_string else '', 0)

    phone_cleaned = phone_string.strip()

    # Detectar si es celular (tiene "15" después del 011)
    is_mobile = bool(re.search(r'011[\s-]*15[\s-]', phone_cleaned))

    # Extraer solo dígitos
    digits_only = re.sub(r'\D', '', phone_cleaned)

    # Procesar números con código 011 (Buenos Aires)
    if digits_only.startswith('011'):
        after_area_code = digits_only[3:]

        # Si es celular, quitar el "15"
        if is_mobile and after_area_code.startswith('15'):
            after_area_code = after_area_code[2:]

        # Validar 8 dígitos
        if len(after_area_code) >= 8:
            local_number = after_area_code[:8]

            if is_mobile:
                # PRIORIDAD 2: Celular (alta probabilidad de WhatsApp)
                formatted_number = f"+54911{local_number}"
                return (True, formatted_number, 2)
            else:
                # PRIORIDAD 3: Fijo (baja probabilidad, sin WhatsApp)
                formatted_number = f"+5411{local_number}"
                return (True, formatted_number, 3)

    # Fallback: intentar extraer del final
    if len(digits_only) >= 8:
        has_15 = bool(re.search(r'15', phone_cleaned))

        if has_15:
            # Es celular
            match = re.search(r'15[\s-]*(\d{4})[\s-]*(\d{4})', phone_cleaned)
            if match:
                local_number = match.group(1) + match.group(2)
                formatted_number = f"+54911{local_number}"
                return (True, formatted_number, 2)

        # Asumir fijo
        local_number = digits_only[-8:]
        formatted_number = f"+5411{local_number}"
        return (True, formatted_number, 3)

    # No se pudo formatear
    return (False, phone_string, 0)

def generate_url_hash(url: str) -> str:
    """Genera un hash MD5 de la URL para usar como identificador único"""
    return hashlib.md5(url.encode('utf-8')).hexdigest()

def extract_address_data(address: str, complete_address_json: str = '') -> Dict[str, str]:
    """
    Extrae componentes de dirección de complete_address_json o de la cadena address.
    Retorna un diccionario con city, region, postal_code, country, full_address_string, street_address.
    """
    city = ''
    region = ''
    postal_code = ''
    country = ''
    street_address = ''
    full_address_string = ''

    # 1. Intentar parsear complete_address_json
    if complete_address_json:
        try:
            ca_data = json.loads(complete_address_json)
            street_address = ca_data.get('street', '')
            city = ca_data.get('city', '')
            region = ca_data.get('state', '') # Using 'state' from JSON for 'region'
            postal_code = ca_data.get('postal_code', '')
            country_code = ca_data.get('country', '')
            country = "Argentina" if country_code == "AR" else country_code # Map AR to Argentina

            # Construct a human-readable full address
            parts = [street_address, city, region, postal_code, country]
            full_address_string = ", ".join(filter(None, parts))

            return {
                'city': city,
                'region': region,
                'postal_code': postal_code,
                'country': country,
                'full_address_string': full_address_string,
                'street_address': street_address
            }
        except json.JSONDecodeError:
            pass # Fallback to parsing 'address' string if JSON is malformed

    # 2. Fallback a parsear la cadena 'address'
    if not address:
        return {
            'city': '', 'region': '', 'postal_code': '', 'country': '',
            'full_address_string': '', 'street_address': ''
        }

    parts_split = [p.strip() for p in address.split(',')]
    
    # Intenta encontrar el código postal primero
    for part in parts_split:
        match = re.search(r'\b([A-Z]?\d{4,5})\b', part)
        if match:
            postal_code = match.group(1)
            break
            
    # Asume un orden típico para extraer
    if len(parts_split) >= 1:
        country = parts_split[-1]
    if len(parts_split) >= 2:
        region = parts_split[-1] # Assuming region is second to last part, country is last part
        city = parts_split[-2] # Assuming city is third to last part
    if len(parts_split) >= 3: # Street is often the first part
        street_address = parts_split[0]

    # Construct full address string from parsed parts
    parts = [street_address, city, region, postal_code, country]
    full_address_string = ", ".join(filter(None, parts))
    
    return {
        'city': city,
        'region': region,
        'postal_code': postal_code,
        'country': country,
        'full_address_string': full_address_string,
        'street_address': street_address
    }

def parse_opening_hours(open_hours: str) -> Dict[str, str]:
    """Parsea los horarios de apertura desde el campo open_hours del CSV."""
    if not open_hours or open_hours == '':
        return {'weekday_opens': '', 'weekday_closes': '', 'saturday_opens': '', 'saturday_closes': ''}
    try:
        if open_hours.startswith('['):
            horarios_json = json.loads(open_hours)
            weekday_opens, weekday_closes, saturday_opens, saturday_closes = '', '', '', ''
            for dia in horarios_json:
                dia_lower = dia.lower()
                if 'lunes' in dia_lower or 'monday' in dia_lower:
                    match = re.search(r'(\d{1,2}:\d{2})[–-](\d{1,2}:\d{2})', dia)
                    if match:
                        weekday_opens, weekday_closes = match.groups()
                elif 'sábado' in dia_lower or 'saturday' in dia_lower:
                    match = re.search(r'(\d{1,2}:\d{2})[–-](\d{1,2}:\d{2})', dia)
                    if match:
                        saturday_opens, saturday_closes = match.groups()
            return {'weekday_opens': weekday_opens, 'weekday_closes': weekday_closes, 'saturday_opens': saturday_opens, 'saturday_closes': saturday_closes}
    except:
        pass
    return {'weekday_opens': '', 'weekday_closes': '', 'saturday_opens': '', 'saturday_closes': ''}

def generate_canonical_url(slug: str, base_url: str = 'https://todoconsultores.com') -> str:
    """Genera la URL canónica para el slug proporcionado"""
    return f"{base_url}/{slug}.html"

def generate_meta_tags(data: Dict[str, Any], canonical_url: str, address_data: Optional[Dict[str, str]] = None) -> Dict[str, str]:
    """Genera las etiquetas meta para SEO"""
    title = data.get('title', 'Negocio')
    category = data.get('category', 'Servicio')
    thumbnail = data.get('thumbnail', '')
    meta_description = generate_meta_description(data, address_data)
    og_title = f"{title} - {category}"
    og_description = meta_description
    og_image = thumbnail if thumbnail else 'assets/images/carousel-cover.png'
    return {'meta_description': meta_description, 'canonical_url': canonical_url, 'og_title': og_title, 'og_description': og_description, 'og_image': og_image, 'twitter_title': og_title, 'twitter_description': og_description, 'twitter_image': og_image, 'logo_url': og_image}

def generate_faqs(category: str, business_name: str, data: Optional[Dict[str, Any]] = None, address_data: Optional[Dict[str, str]] = None, schedules: Optional[Dict[str, str]] = None) -> List[Tuple[str, str]]:
    """
    Genera 5 FAQs dinámicas optimizadas para SEO usando los datos disponibles del negocio.
    """
    lista_faqs = []

    # Extraer datos de dirección
    ciudad = address_data.get('city', '') if address_data else ''
    region = address_data.get('region', '') if address_data else ''
    barrio = address_data.get('borough', '') if address_data else ''
    calle = address_data.get('street', '') if address_data else ''
    codigo_postal = address_data.get('postal_code', '') if address_data else ''

    # Extraer datos del negocio
    descripciones = data.get('descriptions', '') if data else ''
    calificacion = data.get('review_rating', '') if data else ''
    cantidad_resenas = data.get('review_count', '') if data else ''
    telefono = data.get('phone', '') if data else ''
    correos_electronicos = data.get('emails', '') if data else ''
    sitio_web = data.get('website', '') if data else ''
    enlace_google_maps = data.get('link', '') if data else ''

    # Crear variaciones de la categoría para SEO
    categoria_lower = category.lower()
    
    if 'aluminio' in categoria_lower:
        variacion_categoria_1 = 'aberturas de aluminio'
        variacion_categoria_2 = 'carpintería de aluminio'
    elif 'computación' in categoria_lower or 'computadora' in categoria_lower:
        variacion_categoria_1 = 'servicios informáticos'
        variacion_categoria_2 = 'tecnología'
    elif 'ventana' in categoria_lower:
        variacion_categoria_1 = 'ventanas y aberturas'
        variacion_categoria_2 = 'cerramientos'
    else:
        variacion_categoria_1 = categoria_lower
        variacion_categoria_2 = 'nuestros servicios'

    # FAQ 1: Servicios principales
    pregunta_1 = f'¿Qué servicios de {categoria_lower} ofrece {business_name} en {ciudad}?'
    respuesta_1 = f'{business_name} ofrece servicios de {categoria_lower} en {ciudad}. '

    if descripciones:
        descripciones_recortadas = descripciones[:150].strip()
        if len(descripciones) > 150:
            ultimo_espacio = descripciones_recortadas.rfind(' ')
            if ultimo_espacio > 0:
                descripciones_recortadas = descripciones_recortadas[:ultimo_espacio]
        respuesta_1 = respuesta_1 + descripciones_recortadas + '. '
    else:
        respuesta_1 = respuesta_1 + f'Somos especialistas en {variacion_categoria_1} brindando soluciones profesionales y personalizadas. '

    respuesta_1 = respuesta_1 + f'Contamos con experiencia comprobada en el sector y un equipo de profesionales altamente capacitados para atender todas tus necesidades de {variacion_categoria_2}. Nuestro compromiso es ofrecer servicios de calidad que superen las expectativas de cada cliente en {ciudad} y toda la región de {region}.'

    lista_faqs.append((pregunta_1, respuesta_1))

    # FAQ 2: Ubicación
    if barrio and ciudad and region and codigo_postal:
        texto_ubicacion = f"{barrio}, {ciudad}, {region} (código postal: {codigo_postal})"
    elif barrio and ciudad and region:
        texto_ubicacion = f"{barrio}, {ciudad}, {region}"
    elif ciudad and region:
        texto_ubicacion = f"{ciudad}, {region}"
    elif ciudad:
        texto_ubicacion = ciudad
    else:
        texto_ubicacion = 'la zona'

    pregunta_2 = f'¿Dónde se encuentra {business_name} en {ciudad}?'
    respuesta_2 = f'Estamos ubicados en {texto_ubicacion}. '

    if enlace_google_maps:
        respuesta_2 = respuesta_2 + f'Puedes encontrarnos fácilmente en Google Maps usando este enlace: {enlace_google_maps}. '

    respuesta_2 = respuesta_2 + f'{business_name} es de fácil acceso y atendemos tanto consultas presenciales en nuestra ubicación como consultas remotas para brindarte la mejor experiencia de servicio. Nuestras instalaciones están estratégicamente ubicadas para servir a toda la comunidad de {ciudad} y zonas aledañas con la mayor comodidad posible.'

    lista_faqs.append((pregunta_2, respuesta_2))

    # FAQ 3: Horarios
    horario_lunes_viernes = ''
    horario_sabado = ''
    estado_domingo = 'Cerrado'

    if schedules and schedules.get('weekday_opens') and schedules.get('weekday_closes'):
        horario_semana_apertura = schedules['weekday_opens']
        horario_semana_cierre = schedules['weekday_closes']
        horario_lunes_viernes = f"{horario_semana_apertura} a {horario_semana_cierre}"

        if schedules.get('saturday_opens') and schedules.get('saturday_closes'):
            horario_sabado_apertura = schedules['saturday_opens']
            horario_sabado_cierre = schedules['saturday_closes']
            horario_sabado = f"{horario_sabado_apertura} a {horario_sabado_cierre}"
        else:
            horario_sabado = 'Cerrado'
    else:
        horario_lunes_viernes = 'Horario comercial estándar'
        horario_sabado = 'Consultar disponibilidad'

    pregunta_3 = f'¿Cuál es el horario de atención de {business_name}?'
    respuesta_3 = f'Los horarios de atención de {business_name} son: Lunes a Viernes: {horario_lunes_viernes} | Sábado: {horario_sabado} | Domingo: {estado_domingo}. '
    respuesta_3 = respuesta_3 + f'Te recomendamos contactarnos previamente para coordinar tu visita y asegurar una atención personalizada. En {business_name} nos adaptamos a las necesidades de nuestros clientes, por lo que también podemos coordinar citas fuera del horario regular según disponibilidad. Para mayor información sobre horarios especiales o días festivos, no dudes en comunicarte con nosotros.'

    lista_faqs.append((pregunta_3, respuesta_3))

    # FAQ 4: Formas de contacto
    lista_opciones_contacto = []

    if telefono:
        lista_opciones_contacto.append(f'Llámanos al {telefono}')

    if correos_electronicos:
        primer_correo = correos_electronicos.split(",")[0].strip()
        lista_opciones_contacto.append(f'Escríbenos a {primer_correo}')

    if sitio_web and sitio_web != '#':
        lista_opciones_contacto.append(f'Visita {sitio_web}')

    if enlace_google_maps:
        lista_opciones_contacto.append(f'Encuéntranos en Google Maps')

    if lista_opciones_contacto:
        texto_opciones_contacto = ' | '.join(lista_opciones_contacto)
    else:
        texto_opciones_contacto = 'Contáctanos por los medios de comunicación disponibles'

    pregunta_4 = f'¿Cómo puedo contactar a {business_name}?'
    respuesta_4 = f'Puedes comunicarte con {business_name} de las siguientes formas: {texto_opciones_contacto}. '
    respuesta_4 = respuesta_4 + f'Nuestro equipo está disponible para responder todas tus consultas relacionadas con {variacion_categoria_1} y brindarte asesoramiento profesional sobre nuestros servicios de {category}. En {business_name} valoramos la comunicación directa con nuestros clientes y nos esforzamos por responder a todas las consultas en el menor tiempo posible. Ya sea que necesites un presupuesto, información técnica o simplemente quieras conocer más sobre nuestros servicios, estamos aquí para ayudarte.'

    lista_faqs.append((pregunta_4, respuesta_4))

    # FAQ 5: Reseñas y reputación
    pregunta_5 = f'¿Qué dicen los clientes sobre {business_name}?'

    respuesta_5 = ''
    if calificacion and cantidad_resenas:
        try:
            calificacion_float = float(calificacion)
            cantidad_resenas_int = int(cantidad_resenas)

            if calificacion_float > 0 and cantidad_resenas_int > 0:
                respuesta_5 = f'Con una calificación de {calificacion_float}/5.0 basada en {cantidad_resenas_int} reseñas en Google, {business_name} es reconocido por su excelencia en {category}. '
                respuesta_5 = respuesta_5 + f'Nuestros {cantidad_resenas_int} clientes satisfechos destacan la calidad de nuestro trabajo, la atención personalizada y el compromiso con cada proyecto. '
            else:
                respuesta_5 = f'{business_name} se destaca por su experiencia en {category} y el compromiso con cada cliente. '
        except (ValueError, TypeError):
            respuesta_5 = f'{business_name} se destaca por su experiencia en {category} y el compromiso con cada cliente. '
    else:
        respuesta_5 = f'{business_name} se destaca por su experiencia en {category} y el compromiso con cada cliente. '

    respuesta_5 = respuesta_5 + f'Elegir {business_name} significa optar por profesionalismo, experiencia y dedicación. Trabajamos con tecnología actualizada y seguimos los más altos estándares de calidad en cada servicio que brindamos. Nuestro objetivo es superar las expectativas de cada cliente y construir relaciones de confianza a largo plazo. La satisfacción de nuestros clientes es nuestra mejor carta de presentación y nos motiva a mejorar continuamente nuestros servicios de {variacion_categoria_2} en {ciudad}.'

    lista_faqs.append((pregunta_5, respuesta_5))

    return lista_faqs

def load_image_cache(cache_file: Path) -> Dict[str, Any]:
    """Carga el caché de imágenes desde un archivo JSON"""
    if cache_file.exists():
        try:
            with open(cache_file, 'r', encoding='utf-8') as f: return json.load(f)
        except: return {}
    return {}

def save_image_cache(cache_file: Path, cache_data: Dict[str, Any]) -> None:
    """Guarda el caché de imágenes en un archivo JSON"""
    with open(cache_file, 'w', encoding='utf-8') as f: json.dump(cache_data, f, indent=2, ensure_ascii=False)

def download_image(url: str, output_path: Path, cache_data: Optional[Dict[str, Any]] = None, timeout: int = 10) -> Tuple[bool, bool]:
    """Descarga una imagen desde una URL y la guarda en el disco"""
    if output_path.exists():
        url_hash = generate_url_hash(url)
        if cache_data and url_hash in cache_data and str(output_path) == cache_data[url_hash].get('path', ''):
            return (True, True)
    if cache_data:
        url_hash = generate_url_hash(url)
        if url_hash in cache_data:
            cached_path = Path(cache_data[url_hash]['path'])
            if cached_path.exists() and cached_path != output_path:
                try:
                    shutil.copy2(cached_path, output_path)
                    return (True, True)
                except: pass
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=timeout) as response, open(output_path, 'wb') as f:
            f.write(response.read())
        if cache_data is not None:
            cache_data[generate_url_hash(url)] = {'url': url, 'path': str(output_path), 'filename': output_path.name, 'timestamp': time.time()}
        return (True, False)
    except Exception as e:
        print(f"   ⚠️  Error descargando {url}: {str(e)}")
        return (False, False)

def process_business_images(data: Dict[str, Any], gallery_dir: Path, category: str, business_name: str, index: int, cache_data: Optional[Dict[str, Any]] = None) -> List[Dict[str, str]]:
    """Procesa las imágenes de un negocio para la galería"""
    imagenes_json = data.get('images', '')
    if not imagenes_json: return []
    try:
        imagenes_data = json.loads(imagenes_json)
        if not isinstance(imagenes_data, list): return []
        imagenes_descargadas = []
        slug_base = create_slug(f"{category}-{business_name}")[:50]
        for idx, img_info in enumerate(imagenes_data[:8]):
            if not isinstance(img_info, dict) or 'image' not in img_info: continue
            img_url = img_info['image']
            title_img = img_info.get('title', category)
            alt_text = create_slug(f"{category}-{business_name}-{title_img}")[:60]
            extension = '.jpg'
            if '.png' in img_url.lower(): extension = '.png'
            elif '.webp' in img_url.lower(): extension = '.webp'
            filename = f"{slug_base}-{idx+1}{extension}"
            output_path = gallery_dir / filename
            success, cached = download_image(img_url, output_path, cache_data)
            if success:
                imagenes_descargadas.append({'filename': filename, 'alt': alt_text, 'title': title_img})
        return imagenes_descargadas
    except: return []

def generate_gallery_html(images: List[Dict[str, str]]) -> str:
    """Genera el HTML para la galería de imágenes"""
    if not images: return '<div>Galería no disponible</div>'
    html_items = ''
    for img in images:
        html_items += f'<div class="item"><a href="../assets/images/gallery/{img["filename"]}" data-caption="{img["title"]}"><img src="../assets/images/gallery/{img["filename"]}" alt="{img["alt"]}" /></a></div>'
    return html_items

def generate_meta_description(data: Dict[str, Any], address_data: Optional[Dict[str, str]] = None) -> str:
    """Genera la descripción meta para SEO"""
    nombre = data.get('title', 'Negocio')
    categoria = data.get('category', 'Servicio')
    telefono = data.get('phone', '')
    
    city = address_data.get('city', '') if address_data else ''

    description = f"{categoria} ✓ {nombre}"
    if city: description += f" en {city}"
    description += " - Atención profesional y personalizada. "
    if telefono: description += f"Contacto: {telefono}. "
    return description[:155]

def generate_landing_page(template_html: str, data: Dict[str, Any], output_path: Path, gallery_images: Optional[List[Dict[str, str]]] = None, slug: str = '', address_data: Optional[Dict[str, str]] = None) -> Path:
    """Genera la página de aterrizaje HTML"""
    html = template_html
    title = data.get('title', 'Negocio')
    category = data.get('category', 'Servicio')
    phone = data.get('phone', '')
    address = data.get('address', '')
    website = data.get('website', '#')
    thumbnail = data.get('thumbnail', '')
    latitude = data.get('latitude', '')
    longitude = data.get('longitude', '')
    emails = data.get('emails', '')

    city = address_data.get('city', '') if address_data else ''
    region = address_data.get('region', '') if address_data else ''
    postal_code = address_data.get('postal_code', '') if address_data else ''
    country = address_data.get('country', '') if address_data else ''
    full_address_string = address_data.get('full_address_string', address)
    street_address = address_data.get('street_address', '')

    descriptions = data.get('descriptions', '').strip()
    if not descriptions:
        ciudad = ''
        if address:
            partes = address.split(',')
            if len(partes) >= 2: ciudad = partes[-2].strip()
        descriptions = f'Somos especialistas en {category.lower()} con experiencia comprobada'
        if ciudad: descriptions += f' en {ciudad}'
        descriptions += '. Brindamos atención personalizada con tecnología de vanguardia y un equipo de profesionales altamente capacitados.'

    schedules = parse_opening_hours(data.get('open_hours', ''))
    canonical_url = generate_canonical_url(slug)
    meta_tags = generate_meta_tags(data, canonical_url, address_data)
    faqs = generate_faqs(category, title, data, address_data, schedules)
    
    # Generate Google Maps URL
    google_maps_url = ''
    if latitude and longitude:
        google_maps_url = f"https://www.google.com/maps/search/?api=1&query={latitude},{longitude}"

    # Default values for now
    price_range = data.get('price_range', '')
    search_term_string = data.get('search_term_string', title)
    service_description = descriptions

    # Newly added dynamic content
    html = html.replace('{google_maps_url}', google_maps_url)
    html = html.replace('{services_heading}', f'Nuestros Servicios de {category}')
    html = html.replace('{gallery_heading}', f'Galería de Imágenes de {title}')
    html = html.replace('{price_range}', price_range)
    html = html.replace('{search_term_string}', search_term_string)
    html = html.replace('{service_description}', service_description)

    map_iframe_src = "https://www.google.com/maps/embed?pb=!1m14!1m12!1m3!1d!2d-6.8143!3d35.67445!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!5e0!3m2!1ses!2sar"
    if latitude and longitude:
        map_iframe_src = f"https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3022.68420600377!2d{longitude}!3d{latitude}!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x0%3A0x0!2z{latitude},{longitude}!5e0!3m2!1ses!2sar!4v1625000000000!5m2!1ses!2sar"
    html = html.replace('{map_iframe_src}', map_iframe_src)
    
    html = html.replace('{title}', title)
    html = html.replace('{category}', category)
    html = html.replace('{phone}', phone)
    html = html.replace('{address}', full_address_string)
    html = html.replace('{website}', website)
    html = html.replace('{thumbnail}', thumbnail)
    html = html.replace('{descriptions}', descriptions)
    html = html.replace('{emails}', emails)
    html = html.replace('{email}', emails.split(',')[0] if emails else '')
    html = html.replace('{latitude}', str(latitude))
    html = html.replace('{longitude}', str(longitude))
    html = html.replace('{city}', city)
    html = html.replace('{region}', region)
    html = html.replace('{postal_code}', postal_code)
    html = html.replace('{country}', country)
    html = html.replace('{street_address}', street_address)
    html = html.replace('{meta_description}', meta_tags['meta_description'])
    html = html.replace('{canonical_url}', canonical_url)
    html = html.replace('{og_title}', meta_tags['og_title'])
    html = html.replace('{og_description}', meta_tags['og_description'])
    html = html.replace('{og_image}', meta_tags['og_image'])
    html = html.replace('{twitter_title}', meta_tags['twitter_title'])
    html = html.replace('{twitter_description}', meta_tags['twitter_description'])
    html = html.replace('{twitter_image}', meta_tags['twitter_image'])
    html = html.replace('{logo_url}', meta_tags['logo_url'])

    def generate_service_details(cat, desc, service_num):
        base_title = f"{cat} - Servicio {service_num}"
        image_path = f"../assets/images/service cover {service_num}.webp"
        alt_text = f"Imagen de {base_title}"
        
        if service_num == 1:
            title_s = f"{cat} General"
            description_s = f"Expertos en {cat.lower()} general para todas tus necesidades. {desc[:80]}."
        elif service_num == 2:
            title_s = f"Especialistas en {cat}"
            description_s = f"Nuestro equipo de especialistas ofrece soluciones avanzadas en {cat.lower()}. {desc[50:130]}."
        elif service_num == 3:
            title_s = f"Atención Profesional de {cat}"
            description_s = f"Brindamos atención personalizada y profesional en {cat.lower()}. {desc[100:180]}."
        elif service_num == 4:
            title_s = f"Soluciones Innovadoras en {cat}"
            description_s = f"Ofrecemos las más recientes innovaciones y técnicas en {cat.lower()}. {desc[150:230]}."
        elif service_num == 5:
            title_s = f"Mantenimiento y Prevención de {cat}"
            description_s = f"Servicios completos de mantenimiento y prevención para asegurar tu bienestar en {cat.lower()}. {desc[200:280]}."
        elif service_num == 6:
            title_s = f"Diagnóstico y Tratamiento de {cat}"
            description_s = f"Diagnóstico preciso y tratamientos efectivos para cualquier problema de {cat.lower()}. {desc[250:330]}."
        else:
            title_s = base_title
            description_s = f"Detalles del servicio {service_num} de {cat}: {desc[:50]}..."
        
        if not description_s.strip() or len(description_s.strip()) < 30:
            description_s = f"Servicios de alta calidad en {cat.lower()} para satisfacer todas tus expectativas."

        return {
            'image': image_path,
            'alt': alt_text,
            'title': title_s,
            'description': description_s
        }

    for i in range(1, 7):
        service_details = generate_service_details(category, descriptions, i)
        html = html.replace(f'{{service_{i}_image}}', service_details['image'])
        html = html.replace(f'{{service_{i}_alt}}', service_details['alt'])
        html = html.replace(f'{{service_{i}_title}}', service_details['title'])
        html = html.replace(f'{{service_{i}_description}}', service_details['description'])

    about_us_heading_1 = "Experiencia y Profesionalismo"
    about_us_description_1 = f"En {title} contamos con años de experiencia brindando servicios de {category.lower()}. Nuestro equipo de profesionales se mantiene actualizado con las últimas técnicas y tecnologías del sector para ofrecerte la mejor atención. {descriptions[:150]}"

    about_us_heading_2 = "¿Por qué elegirnos?"
    about_us_description_2 = f"Nos destacamos por nuestra atención personalizada y compromiso con cada cliente. En {title} entendemos que cada caso es único, por eso diseñamos soluciones específicas que se adaptan a tus necesidades. Trabajamos con equipamiento de última generación y mantenemos los más altos estándares de calidad en cada servicio que brindamos. {descriptions[100:250]}"
    
    if len(descriptions) < 250:
        about_us_description_1 = f"En {title} somos líderes en {category.lower()}, ofreciendo soluciones innovadoras y de alta calidad. Nuestro compromiso es garantizar la satisfacción de cada cliente."
        about_us_description_2 = f"Elegir a {title} significa optar por un servicio confiable y eficiente. Nos dedicamos a proporcionar resultados excepcionales, adaptándonos a las necesidades específicas de cada proyecto."

    html = html.replace('{about_us_heading_1}', about_us_heading_1)
    html = html.replace('{about_us_description_1}', about_us_description_1)
    html = html.replace('{about_us_heading_2}', about_us_heading_2)
    html = html.replace('{about_us_description_2}', about_us_description_2)

    carousel_phrases = [
        f"Tu aliado en {category.lower()} en {city}",
        f"Soluciones a medida para {title}",
        f"Calidad y experiencia en cada servicio de {category.lower()}",
        f"Transformando ideas en realidad con {title}"
    ]
    
    if descriptions:
        desc_sentences = [s.strip() for s in descriptions.split('.') if s.strip()]
        if len(desc_sentences) >= 1: carousel_phrases[1] = desc_sentences[0]
        if len(desc_sentences) >= 2: carousel_phrases[2] = desc_sentences[1]
        if len(desc_sentences) >= 3: carousel_phrases[3] = desc_sentences[2]

    slick_carousel_items = ""
    for phrase in carousel_phrases:
        slick_carousel_items += f"""
            <li class="slider-wrapper d-flex align-items-center justify-content-center">
              {phrase}
            </li>"""
    html = html.replace('{slick_carousel_items}', slick_carousel_items)

    banner_1_title = f"Descubre lo mejor de {category} con {title}"
    banner_1_description = f"Explora nuestros servicios de {category.lower()} y encuentra la solución perfecta para tus necesidades. {descriptions[:100]}."

    banner_2_title = f"Contacto directo con expertos en {category}"
    banner_2_description = f"¿Necesitas asesoramiento? Nuestro equipo de {category.lower()} está listo para ayudarte. {descriptions[50:150]}."

    if len(descriptions) < 150:
        banner_1_description = f"Ofrecemos soluciones integrales en {category.lower()} con la calidad y profesionalismo que nos caracteriza."
        banner_2_description = f"Comunícate con nosotros para obtener más información sobre cómo podemos asistirte en tus proyectos de {category.lower()}."

    html = html.replace('{banner_1_title}', banner_1_title)
    html = html.replace('{banner_1_description}', banner_1_description)
    html = html.replace('{banner_2_title}', banner_2_title)
    html = html.replace('{banner_2_description}', banner_2_description)

    rating_value = data.get('rating_value', '5.0')
    review_count = data.get('review_count', '0')
    reviews_per_rating = data.get('reviews_per_rating', '{}')

    html = html.replace('{rating_value}', str(rating_value))
    html = html.replace('{review_count}', str(review_count))

    reviews_per_rating_display = ""
    try:
        if reviews_per_rating:
            reviews_data = json.loads(reviews_per_rating)
            if isinstance(reviews_data, dict):
                formatted_parts = []
                for rating_s, count_s in sorted(reviews_data.items(), key=lambda item: int(item[0]), reverse=True):
                    if count_s > 0:
                        formatted_parts.append(f"{rating_s} estrellas: {count_s}")
                reviews_per_rating_display = f"({', '.join(formatted_parts)})"
    except json.JSONDecodeError:
        reviews_per_rating_display = ""

    html = html.replace('{reviews_per_rating_display}', reviews_per_rating_display)

    for i in range(1, 4):
        html = html.replace(f'{{review_{i}_author}}', '')
        html = html.replace(f'{{review_{i}_rating}}', '')
        html = html.replace(f'{{review_{i}_text}}', '')
        html = html.replace(f'{{review_{i}_date}}', '')

    html = html.replace('{social_facebook}', data.get('social_facebook', ''))
    html = html.replace('{social_instagram}', data.get('social_instagram', ''))
    html = html.replace('{social_twitter}', data.get('social_twitter', ''))
    html = html.replace('{social_linkedin}', data.get('social_linkedin', ''))

    dynamic_gallery_items = generate_gallery_html(gallery_images)
    html = html.replace('{dynamic_gallery_items}', dynamic_gallery_items)

    html = html.replace('{weekday_opens}', schedules['weekday_opens'])
    html = html.replace('{weekday_closes}', schedules['weekday_closes'])
    html = html.replace('{saturday_opens}', schedules['saturday_opens'])
    html = html.replace('{saturday_closes}', schedules['saturday_closes'])

    for i, (pregunta, respuesta) in enumerate(faqs):
        html = html.replace(f'{{faq_question_{i+1}}}', pregunta)
        html = html.replace(f'{{faq_answer_{i+1}}}', respuesta)

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    unpopulated_placeholders = re.findall(r'\{[a-zA-Z0-9_]+\}', html)
    if unpopulated_placeholders:
        print(f"   ⚠️  Advertencia: Se encontraron placeholders no poblados en {output_path.name}: {', '.join(set(unpopulated_placeholders))}")
    
    return output_path


def read_original_csv(file_path: Path) -> List[Dict[str, str]]:
    """Lee el archivo CSV de origen y retorna lista de diccionarios"""
    data = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get('title'):
                    data.append(row)
    except Exception as e:
        print(f"   ⚠️  Error leyendo {file_path.name}: {e}")
    return data

def generate_custom_workflow(workflow_template: Dict[str, Any], title: str, backlink: str, category: str) -> str:
    """
    Genera el workflow de WhatsApp con placeholders reemplazados.
    """
    if not workflow_template:
        return ""

    workflow_personalizado = json.loads(json.dumps(workflow_template))

    if 'funnel_steps' in workflow_personalizado:
        for step in workflow_personalizado['funnel_steps']:
            if 'message' in step:
                step['message'] = step['message'].replace('{title}', title)
                step['message'] = step['message'].replace('{backlink}', backlink)
                step['message'] = step['message'].replace('{category}', category)

    return json.dumps(workflow_personalizado, ensure_ascii=False, separators=(',', ':'))

def generate_whatsapp_notes(workflow_json_string: str, phone_number: str) -> str:
    """
    Genera las notas de WhatsApp en formato de texto plano para una columna de CSV.
    """
    if not workflow_json_string or not phone_number:
        return ""

    try:
        workflow = json.loads(workflow_json_string)
    except json.JSONDecodeError:
        print(f"Error al decodificar el workflow JSON: {workflow_json_string}")
        return ""

    notas_generadas = []
    whatsapp_link_base = f"https://wa.me/{phone_number.replace('+', '')}"

    if 'funnel_steps' in workflow and isinstance(workflow['funnel_steps'], list):
        for step_data in workflow['funnel_steps']:
            message = step_data.get('message', '').strip()
            if message:
                notas_generadas.append(f"{whatsapp_link_base} - {message}")
    
    return "\n\n".join(notas_generadas)

def main() -> None:
    base_path = Path(__file__).parent
    template_path = base_path / 'template.html'
    
    final_headers = [
        "First Name", "Middle Name", "Last Name", "Phonetic First Name", 
        "Phonetic Middle Name", "Phonetic Last Name", "Name Prefix", 
        "Name Suffix", "Nickname", "File As", "Organization Name", 
        "Organization Title", "Organization Department", "Birthday", 
        "Notes", "Photo", "Labels", "E-mail 1 - Label", "E-mail 1 - Value", 
        "Phone 1 - Label", "Phone 1 - Value", "Website 1 - Label", 
        "Website 1 - Value"
    ]
    print("✅ Estructura de CSV de destino definida (hardcoded).")

    input_dir = base_path
    output_base_dir = base_path
    output_csv_path = output_base_dir / 'contactos_google.csv'
    
    csv_files = list(input_dir.glob('*.csv'))

    if not csv_files:
        print(f"❌ No se encontraron archivos CSV de datos en: {input_dir}")
        return

    all_processed_rows = []
    
    print("\n" + "="*70)
    print("  🚀 GENERADOR DE LANDING PAGES Y CSV DE CONTACTOS")
    print("="*70)

    try:
        with open(template_path, 'r', encoding='utf-8') as f:
            template_html = f.read()
    except FileNotFoundError:
        print(f"❌ Error: No se encontró la plantilla HTML en {template_path}")
        return

    print("✅ Workflow de WhatsApp: Activado para columna Notes.")

    for csv_path in csv_files:
        file_part_stem = csv_path.stem
        parts = re.split(r'[ -]', file_part_stem)
        file_part = " ".join(parts[:2]).strip()
        
        print(f"\n\n📂 Procesando: {csv_path.name} (Base de nombre: '{file_part}')")

        business_data = read_original_csv(csv_path)
        if not business_data:
            continue
        
        print(f"   -> Se encontraron {len(business_data)} negocios.")

        cache_file = output_base_dir / '.image_cache.json'
        cache_data = load_image_cache(cache_file)

        category_slug_for_dir = create_slug(file_part)

        for index, row in enumerate(business_data):
            output_row = {header: "" for header in final_headers}

            country_code = ''
            complete_address = row.get('complete_address', '')
            if complete_address:
                try:
                    country = json.loads(complete_address).get('country', '')
                    if country: country_code = COUNTRY_CODES.get(country, '')
                except: pass
            output_row['First Name'] = f"{file_part} {country_code}".strip()

            title = row.get('title', '')
            output_row['Last Name'] = title
            output_row['Organization Name'] = title

            raw_phone = row.get('phone', '')
            website = row.get('website', '')
            order_online_field = row.get('order_online', '')
            is_phone_formatted, phone_value, priority = format_phone_number(raw_phone, website, order_online_field)
            output_row['Phone 1 - Value'] = phone_value

            emails = row.get('emails', '')
            output_row['E-mail 1 - Value'] = emails.split(',')[0].strip() if emails else ''

            output_row['Website 1 - Value'] = row.get('website', '')

            slug = create_slug(title)
            backlink = f"https://google.selvaggiesteban.dev/{category_slug_for_dir}/{slug}.html"
            category = row.get('category', 'Servicio')

            workflow_personalizado = generate_custom_workflow(
                WHATSAPP_WORKFLOW_TEMPLATE,
                title,
                backlink,
                category
            )

            whatsapp_notes = generate_whatsapp_notes(workflow_personalizado, phone_value)
            output_row['Notes'] = whatsapp_notes

            all_processed_rows.append(output_row)

            output_dir = output_base_dir / category_slug_for_dir
            output_dir.mkdir(parents=True, exist_ok=True)
            assets_src = base_path / 'assets'
            assets_dst = output_base_dir / 'assets'
            if not assets_dst.exists():
                try:
                    shutil.copytree(assets_src, assets_dst)
                except FileNotFoundError:
                    pass

            gallery_dir = assets_dst / 'images' / 'gallery'
            gallery_dir.mkdir(parents=True, exist_ok=True)

            output_file = output_dir / f'{slug}.html'
            
            print(f"   -> [{index + 1}/{len(business_data)}] Generando LP for: {title}")
            
            address_data = extract_address_data(row.get('address', ''), row.get('complete_address', ''))

            gallery_images = process_business_images(row, gallery_dir, category, title, index, cache_data)
            
            generate_landing_page(template_html, row, output_file, gallery_images, slug, address_data)

        save_image_cache(cache_file, cache_data)

    if all_processed_rows:
        print(f"\n📝 Escribiendo CSV de contactos en: {output_csv_path}")
        try:
            with open(output_csv_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=final_headers)
                writer.writeheader()
                writer.writerows(all_processed_rows)
            print(f"   ✅ Archivo '{output_csv_path.name}' generado con {len(all_processed_rows)} contactos.")
        except Exception as e:
            print(f"   ❌ Error al escribir el CSV de contactos: {e}")

    print("\n" + "="*70)
    print(f"🎉 ¡Proceso completado!")
    print("======================================================================")

if __name__ == "__main__":
    main()

