from pathlib import Path

APP_NAME = "Keepline"            
TAGLINE = "Customer Retention Desk"
TEAM = ["Emmarie", "Jai", "Pearly", "Mio", "Francis"]



ROOT = Path(__file__).resolve().parent.parent
LOGO_PATH = ROOT / "assets" / "logo.png"     
MODEL_PATH = ROOT / "models" / "churn_pipeline.joblib"
META_PATH = ROOT / "models" / "metadata.json"
FIGURES_DIR = ROOT / "docs" / "figures"
DB_PATH = ROOT / "data" / "keepline.db"   
