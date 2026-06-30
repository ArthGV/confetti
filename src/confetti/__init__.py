"""
confetti — a tiny, dependency-light config loader with attribute access.

Supports YAML, JSON, and TOML. Missing keys return None instead of raising,
nested dicts/lists are wrapped recursively, and a single ConfigError covers
all failure cases.
"""

from src.confetti.core import Config, ConfigError, load

__version__ = "1.0.1"
__all__ = ["Config", "ConfigError", "load"]