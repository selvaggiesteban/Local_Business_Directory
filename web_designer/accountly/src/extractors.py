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
