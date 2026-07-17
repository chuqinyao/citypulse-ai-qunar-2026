from pathlib import Path
import os


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "demo"
DEMO_MODE = os.getenv("DEMO_MODE", "true").lower() == "true"
DISCLAIMER = "当前结果用于产品和模型能力演示，不构成真实商业预测。"
DATA_UPDATED_AT = "2026-07-18 09:00 CST"

