import pytest
from src.config import load_config


def test_config_has_quarters():
    config = load_config()
    assert "start_quarter" in config
    assert "end_quarter" in config


def test_paths_are_absolute():
    config = load_config()
    for path in config["paths"].values():
        assert path.is_absolute()