"""
config.py — lightweight YAML/JSON/TOML config loader with attribute access.
"""

import os
import json
import yaml

try:
    import tomllib
except ImportError:
    try:
        import tomli as tomllib  # pip install tomli for Python < 3.11
    except ImportError:
        tomllib = None


# ── Helpers ───────────────────────────────────────────────────────────────────

def _coerce(value):
    """Try to cast a string to float if it looks numeric (e.g. scientific notation)."""
    if not isinstance(value, str):
        return value
    try:
        return float(value)
    except (ValueError, TypeError):
        return value


def _wrap(value):
    """Recursively wrap dicts in Config and coerce strings."""
    if isinstance(value, dict):
        return Config(value)
    if isinstance(value, list):
        return [_wrap(i) for i in value]
    return _coerce(value)


# ── Core class ────────────────────────────────────────────────────────────────

class Config:
    """
    Wraps a dict and exposes keys as attributes.
    Missing keys return None instead of raising AttributeError.
    Nested dicts and lists of dicts are wrapped recursively.
    """

    def __init__(self, data: dict):
        if not isinstance(data, dict):
            raise TypeError(f"Config expects a dict, got {type(data).__name__}")
        for key, value in data.items():
            object.__setattr__(self, key.lower(), _wrap(value))

    # Missing key → None (no KeyError / AttributeError)
    def __getattr__(self, item: str):
        return None

    def __contains__(self, item: str) -> bool:
        return item.lower() in vars(self)

    def __iter__(self):
        return iter(vars(self))

    def __repr__(self) -> str:
        return f"Config({self.to_dict()})"

    # ── Public API ────────────────────────────────────────────────────────────

    def get(self, key: str, default=None):
        """Attribute access with an explicit default."""
        value = vars(self).get(key.lower())
        return value if value is not None else default

    def require(self, *keys: str):
        """Raise ConfigError if any key is missing."""
        missing = [k for k in keys if k not in self]
        if missing:
            raise ConfigError(f"Required config key(s) missing: {missing}")

    def to_dict(self) -> dict:
        """Reconstruct a plain nested dict."""
        return {
            k: v.to_dict() if isinstance(v, Config) else
               [i.to_dict() if isinstance(i, Config) else i for i in v] if isinstance(v, list) else v
            for k, v in vars(self).items()
        }

    def merge(self, other: "Config") -> "Config":
        """Return a new Config with *other* values overlaid on top of this one."""
        base = self.to_dict()
        base.update(other.to_dict())
        return Config(base)

    # ── Constructors ──────────────────────────────────────────────────────────

    @classmethod
    def from_dict(cls, data: dict) -> "Config":
        return cls(data)

    @classmethod
    def from_env(cls, prefix: str = "") -> "Config":
        """Build a Config from environment variables (optionally filtered by prefix)."""
        prefix = prefix.upper()
        data = {
            (k[len(prefix):] if prefix else k): v
            for k, v in os.environ.items()
            if k.startswith(prefix)
        }
        return cls(data)

    @classmethod
    def load(cls, path: str) -> "Config":
        """
        Load a config file. Supports .yaml/.yml, .json, and .toml.
        Raises ConfigError on missing file, unsupported format, or parse errors.
        """
        if not os.path.isfile(path):
            raise ConfigError(f"Config file not found: {path!r}")

        ext = os.path.splitext(path)[1].lower()
        try:
            with open(path, "rb" if ext == ".toml" else "r") as f:
                if ext in (".yaml", ".yml"):
                    data = yaml.safe_load(f)
                elif ext == ".json":
                    data = json.load(f)
                elif ext == ".toml":
                    if tomllib is None:
                        raise ConfigError(
                            "TOML support requires Python 3.11+ or 'pip install tomli'"
                        )
                    data = tomllib.load(f)
                else:
                    raise ConfigError(
                        f"Unsupported config format: {ext!r}. Use .yaml, .json, or .toml"
                    )
        except (yaml.YAMLError, json.JSONDecodeError, Exception) as exc:
            raise ConfigError(f"Failed to parse {path!r}: {exc}") from exc

        if not isinstance(data, dict):
            raise ConfigError(f"Config file must contain a mapping, got {type(data).__name__}")

        return cls(data)


# ── Custom exception ──────────────────────────────────────────────────────────

class ConfigError(Exception):
    """Raised for all config-related errors."""


# ── Convenience alias ─────────────────────────────────────────────────────────

load = Config.load
