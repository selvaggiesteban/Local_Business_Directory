import requests
import json
import os
from pathlib import Path

# Configuración de Credenciales (Se recomienda usar variables de entorno)
API_KEY = os.getenv("TRELLO_API_KEY", "YOUR_TRELLO_API_KEY")
TOKEN = os.getenv("TRELLO_TOKEN", "YOUR_TRELLO_TOKEN")

BASE_URL = "https://api.trello.com/1"

def get_boards():
    """Obtiene todos los tableros del usuario."""
    url = f"{BASE_URL}/members/me/boards"
    query = {
        'key': API_KEY,
        'token': TOKEN
    }
    response = requests.get(url, params=query)
    response.raise_for_status()
    return response.json()

def get_lists(board_id):
    """Obtiene todas las listas de un tablero."""
    url = f"{BASE_URL}/boards/{board_id}/lists"
    query = {
        'key': API_KEY,
        'token': TOKEN
    }
    response = requests.get(url, params=query)
    response.raise_for_status()
    return response.json()

def get_cards(list_id):
    """Obtiene todas las tarjetas de una lista."""
    url = f"{BASE_URL}/lists/{list_id}/cards"
    query = {
        'key': API_KEY,
        'token': TOKEN
    }
    response = requests.get(url, params=query)
    response.raise_for_status()
    return response.json()

def extract_all():
    """Extrae toda la información del espacio de trabajo y la guarda en un JSON."""
    print("[*] Iniciando extracción de Trello...")
    workspace_data = []
    
    try:
        boards = get_boards()
        print(f"[+] Se encontraron {len(boards)} tableros.")
        
        for board in boards:
            print(f"  [-] Procesando tablero: {board['name']}")
            board_info = {
                "id": board['id'],
                "name": board['name'],
                "url": board['url'],
                "lists": []
            }
            
            lists = get_lists(board['id'])
            for lst in lists:
                list_info = {
                    "id": lst['id'],
                    "name": lst['name'],
                    "cards": []
                }
                
                cards = get_cards(lst['id'])
                for card in cards:
                    card_info = {
                        "id": card['id'],
                        "name": card['name'],
                        "desc": card['desc'],
                        "url": card['shortUrl'],
                        "labels": [l['name'] for l in card['labels']]
                    }
                    list_info['cards'].append(card_info)
                
                board_info['lists'].append(list_info)
            
            workspace_data.append(board_info)
            
        # Guardar resultados
        output_file = Path(__file__).parent / "trello_workspace_export.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(workspace_data, f, indent=4, ensure_ascii=False)
            
        print(f"\n[!] EXTRACCIÓN COMPLETADA: {output_file}")
        
    except Exception as e:
        print(f"[!] ERROR: {e}")

if __name__ == "__main__":
    extract_all()
