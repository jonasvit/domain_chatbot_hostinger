"""
Centralized configuration loading.

This module provides a single source of truth for loading config.json.
Uses caching to avoid repeated file reads.
"""
import json
import os
from functools import lru_cache
from typing import Dict, List, Any


def _get_config_path() -> str:
    """Get the absolute path to config.json."""
    base_path = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    return os.path.join(base_path, "config.json")


@lru_cache(maxsize=1)
def load_config() -> Dict[str, Any]:
    """
    Load and cache configuration from config.json.
    
    Returns:
        Dict containing configuration. Falls back to defaults on error.
    """
    try:
        config_path = _get_config_path()
        with open(config_path, "r") as f:
            return json.load(f)
    except Exception:
        return {
            "supported_tlds": [".com"],
            "taken_domains": []
        }


def get_supported_tlds() -> List[str]:
    """Get list of supported TLDs from config."""
    return load_config().get("supported_tlds", [".com"])


def get_taken_domains() -> List[str]:
    """Get list of taken domains from config."""
    return load_config().get("taken_domains", [])
