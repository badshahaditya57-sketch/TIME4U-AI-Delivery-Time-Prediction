from pathlib import Path
import os

ROOT_DIR = Path(__file__).resolve().parents[3]
MODEL_DIR = Path(os.getenv("TIME4U_MODEL_DIR", ROOT_DIR / "models"))
DATABASE_URL = os.getenv("TIME4U_DATABASE_URL", f"sqlite:///{(ROOT_DIR / 'backend' / 'time4u.db').as_posix()}")
FRONTEND_ORIGINS = [x.strip() for x in os.getenv("TIME4U_CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",") if x.strip()]
APP_VERSION = "1.0.0"
