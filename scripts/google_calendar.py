import os.path
import datetime
import pickle
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Si se modifica el SCOPES, borrar el archivo token.pickle.
SCOPES = ['https://www.googleapis.com/auth/calendar']

CLIENT_SECRET_FILE = r'C:\Users\Esteban Selvaggi\Desktop\subagent-driven_development\appointment_setter\google_calendar\client_secret_2_315571396732-6296cdfneulcv88nt8qcc5hf5qua3d2r.apps.googleusercontent.com.json'
TOKEN_PICKLE = r'C:\Users\Esteban Selvaggi\Desktop\subagent-driven_development\appointment_setter\google_calendar\token.pickle'

def get_calendar_service():
    creds = None
    # El archivo token.pickle almacena los tokens de acceso y refresco del usuario.
    if os.path.exists(TOKEN_PICKLE):
        with open(TOKEN_PICKLE, 'rb') as token:
            creds = pickle.load(token)
    
    # Si no hay credenciales válidas disponibles, dejar que el usuario inicie sesión.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRET_FILE, SCOPES)
            # Esto abrirá el navegador para la autorización
            creds = flow.run_local_server(port=0)
        
        # Guardar las credenciales para la próxima vez
        with open(TOKEN_PICKLE, 'wb') as token:
            pickle.dump(creds, token)

    return build('calendar', 'v3', credentials=creds)

def list_upcoming_events(max_results=10):
    service = get_calendar_service()
    now = datetime.datetime.utcnow().isoformat() + 'Z'  # 'Z' indica formato UTC
    print(f'[*] Obteniendo los próximos {max_results} eventos...')
    
    events_result = service.events().list(calendarId='primary', timeMin=now,
                                        maxResults=max_results, singleEvents=True,
                                        orderBy='startTime').execute()
    events = events_result.get('items', [])

    if not events:
        print('No se encontraron eventos próximos.')
    for event in events:
        start = event['start'].get('dateTime', event['start'].get('date'))
        print(f"📅 {start} - {event['summary']}")

def create_event(summary, description, start_time, end_time):
    service = get_calendar_service()
    
    event = {
      'summary': summary,
      'description': description,
      'start': {
        'dateTime': start_time.isoformat(),
        'timeZone': 'America/Argentina/Buenos_Aires',
      },
      'end': {
        'dateTime': end_time.isoformat(),
        'timeZone': 'America/Argentina/Buenos_Aires',
      },
    }

    event = service.events().insert(calendarId='primary', body=event).execute()
    print(f"✅ Evento creado: {event.get('htmlLink')}")

if __name__ == '__main__':
    # Prueba rápida: listar eventos
    try:
        list_upcoming_events()
    except Exception as e:
        print(f"Error: {e}")
