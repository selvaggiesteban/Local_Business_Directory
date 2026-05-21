import os
from pathlib import Path
from dotenv import load_dotenv

# Definir la raíz del proyecto
ROOT_DIR = Path(__file__).resolve().parent.parent

# Cargar variables de entorno desde la raíz
load_dotenv(ROOT_DIR / ".env")

# Configuración de Base de Datos Única
DB_PATH = ROOT_DIR / "data" / "contacts.db"

# Directorios de Logs y Datos
LOG_EXECUTION_DIR = ROOT_DIR / "logs" / "execution"
LOG_CAMPAIGN_DIR = ROOT_DIR / "logs" / "campaigns"
DATA_INPUTS_DIR = ROOT_DIR / "data" / "inputs"
DATA_OUTPUTS_DIR = ROOT_DIR / "data" / "outputs"
GOOGLE_CREDS_DIR = ROOT_DIR / "data" / "credentials" / "google"

for d in [LOG_EXECUTION_DIR, LOG_CAMPAIGN_DIR, DATA_INPUTS_DIR, DATA_OUTPUTS_DIR, GOOGLE_CREDS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# Credenciales de Sistema
VPS_HOST = os.getenv("VPS_HOST")
VPS_USER = os.getenv("VPS_USER")
VPS_PASSWORD = os.getenv("VPS_PASSWORD")

# APIs
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
TRELLO_API_KEY = os.getenv("TRELLO_API_KEY")
TRELLO_TOKEN = os.getenv("TRELLO_TOKEN")

# Facebook Campaign
FACEBOOK_POST_MESSAGE = os.getenv("FACEBOOK_POST_MESSAGE", "Hola buen día, Esteban es mi nombre, soy estudiante de Ingeniería Informática en UBA y también emprendedor. Me dedico a ofrecer productos y servicios de informática, si llegaste a leer hasta acá te invito a visitar mi tienda online www.lanuscomputacion.com")
FACEBOOK_GROUPS = os.getenv("FACEBOOK_GROUPS", "").split(",")
