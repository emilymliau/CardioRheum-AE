from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config.yaml"

REQUIRED_KEYS = ["start_quarter", "end_quarter", "paths"]

# read config.yaml and return it as a dict with absolute paths
def load_config():
    # throw error if config.yaml is missing
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(f"Could not find {CONFIG_PATH}")

    # read config.yaml as dict
    with open(CONFIG_PATH) as f:
        config = yaml.safe_load(f)

    # throw error if required key is missing
    for key in REQUIRED_KEYS:
        if key not in config:
            raise KeyError(f"config.yaml is missing required key: {key}")

    # convert relative paths into absolute paths
    for name, relative_path in config["paths"].items():
        config["paths"][name] = ROOT / relative_path

    return config