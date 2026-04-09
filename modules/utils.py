from datetime import datetime
from pathlib import Path

def create_output_dir(base="output", prefix="scan"):
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")
    path = Path.cwd() / base / f"{prefix}_{timestamp}"
    path.mkdir(parents=True, exist_ok=True)
    return path
