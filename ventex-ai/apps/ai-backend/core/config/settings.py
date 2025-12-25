"""
Configuration settings for Chat-to-3D application.
"""
import os
from pathlib import Path

# Base directory resolution
# In development: core/config/settings.py -> config -> core -> root
# In production: Use environment variable or fallback to user data directory
if os.environ.get("VENTEX_BASE_DIR"):
    BASE_DIR = Path(os.environ["VENTEX_BASE_DIR"])
else:
    # Try to resolve from current file location (works in development)
    BASE_DIR = Path(__file__).resolve().parent.parent.parent
    
    # If that doesn't work or we're in a packaged app, use user data directory
    if not BASE_DIR.exists() or os.environ.get("VENTEX_PACKAGED"):
        import platform
        if platform.system() == "Windows":
            BASE_DIR = Path(os.environ.get("APPDATA", Path.home())) / "Ventex"
        else:
            BASE_DIR = Path.home() / ".ventex"
        BASE_DIR.mkdir(parents=True, exist_ok=True)

# User directories
HOME_DIR = Path.home()
TRELLIS_DIR = HOME_DIR / ".trellis"
ASSETS_DIR = TRELLIS_DIR / "assets"
PROMPTS_DIR = TRELLIS_DIR / "prompts"
SCENE_DIR = TRELLIS_DIR / "scene"

# Create directories
ASSETS_DIR.mkdir(parents=True, exist_ok=True)
PROMPTS_DIR.mkdir(parents=True, exist_ok=True)
SCENE_DIR.mkdir(parents=True, exist_ok=True)

# Define file paths
OUTPUT_DIR = ASSETS_DIR
PROMPTS_FILE = PROMPTS_DIR / "prompts.json"

# Static asset paths (in repo root)
STATIC_DIR = BASE_DIR / "static"
CSS_DIR = STATIC_DIR / "css"
JS_DIR = STATIC_DIR / "js"
IMAGES_DIR = STATIC_DIR / "images"

# Bundled Assets (in repo root)
ASSETS_APP_DIR = BASE_DIR / "assets"
GENERATED_IMAGES_DIR = ASSETS_APP_DIR / "images"
MODELS_DIR = ASSETS_APP_DIR / "models"

GENERATED_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
MODELS_DIR.mkdir(parents=True, exist_ok=True)

CUSTOM_CSS_FILE = CSS_DIR / "custom.css"
NVIDIA_LOGO_FILE = IMAGES_DIR / "nvidia_logo.png"

# Settings
NUM_OF_OBJECTS = 20
MAX_CARDS = 20
CARDS_PER_ROW = 4
VRAM_THRESHOLD_SANA = 16
VRAM_THRESHOLD_DISABLE_IMAGE_GEN_DURING_3D_GENERATION = 16
VRAM_THRESHOLD_LLM = 31

DEFAULT_SEED = 42
DEFAULT_SPARSE_STEPS = 25
DEFAULT_SLAT_STEPS = 25
DEFAULT_CFG_STRENGTH = 7.5
MAX_PROMPT_LENGTH = 50

# Services
AGENT_BASE_URL = "http://localhost:19002/v1"
TRELLIS_BASE_URL = "http://localhost:8000/v1"

# LLM
LLM_TEMPERATURE = 0.4
LLM_RANDOM_SEED_ENABLED = True
AGENT_MODEL = "meta/llama-3.1-8b-instruct"

# Models
TRELLIS_TEXT_LARGE_MODEL = "JeffreyXiang/TRELLIS-text-large"
TRELLIS_TEXT_BASE_MODEL = "JeffreyXiang/TRELLIS-text-base"
TRELLIS_MODEL_NAME_MAP = {
    "TRELLIS-text-large": TRELLIS_TEXT_LARGE_MODEL,
    "TRELLIS-text-base": TRELLIS_TEXT_BASE_MODEL
}
DEFAULT_TRELLIS_MODEL = "TRELLIS-text-large"
SPCONV_ALGO = "spconv2"

# Security
SECRET_KEY_PATH = BASE_DIR / "secret.key"

LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

