"""
confetti — a tiny, dependency-light config loader with attribute access.

Supports YAML, JSON, and TOML. Missing keys return None instead of raising,
nested dicts/lists are wrapped recursively, and a single ConfigError covers
all failure cases.
"""

from confetti.core import Config, ConfigError, load

__version__ = "0.1.0"
__all__ = ["Config", "ConfigError", "load"]