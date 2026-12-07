"""
Configuration management - the "12-factor app" way.

* ALL configuration comes from environment variables, so the SAME image runs
  in dev, qa and prod - only the environment changes (see environments/*.env.example).
* Configuration is VALIDATED at startup ("fail fast"): a mis-configured
  production container refuses to start instead of misbehaving later.
* Secrets (SECRET_KEY) are never logged or returned by the API.
"""

import os

VALID_ENVS = ("dev", "qa", "prod")
VALID_LOG_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR")


class ConfigError(RuntimeError):
    """Raised when the configuration is invalid."""


def _as_bool(value: str) -> bool:
    return str(value).strip().lower() in ("1", "true", "yes", "on")


class Config:
    def __init__(self, environ=None):
        env = os.environ if environ is None else environ
        self.app_env = env.get("APP_ENV", "dev").lower()
        self.app_version = env.get("APP_VERSION", "1.0.0")
        self.log_level = env.get("LOG_LEVEL", "INFO").upper()
        self.log_format = env.get("LOG_FORMAT", "json").lower()  # json | text
        self.feature_new_greeting = _as_bool(env.get("FEATURE_NEW_GREETING", "false"))
        self.enable_debug_endpoints = _as_bool(env.get("ENABLE_DEBUG_ENDPOINTS", "false"))
        self.max_tasks = int(env.get("MAX_TASKS", "100"))
        self.secret_key = env.get("SECRET_KEY", "")

    def validate(self) -> "Config":
        errors = []
        if self.app_env not in VALID_ENVS:
            errors.append(f"APP_ENV must be one of {VALID_ENVS}, got '{self.app_env}'")
        if self.log_level not in VALID_LOG_LEVELS:
            errors.append(f"LOG_LEVEL must be one of {VALID_LOG_LEVELS}, got '{self.log_level}'")
        if self.max_tasks < 1:
            errors.append("MAX_TASKS must be >= 1")
        if self.app_env == "prod":
            if len(self.secret_key) < 16 or self.secret_key.startswith("change-me"):
                errors.append("SECRET_KEY must be set to a real value (>= 16 chars) in prod")
            if self.enable_debug_endpoints:
                errors.append("ENABLE_DEBUG_ENDPOINTS must be false in prod")
        if errors:
            raise ConfigError("Invalid configuration: " + "; ".join(errors))
        return self

    def public_dict(self) -> dict:
        """Configuration that is safe to show (no secret values)."""
        return {
            "app_env": self.app_env,
            "app_version": self.app_version,
            "log_level": self.log_level,
            "log_format": self.log_format,
            "feature_new_greeting": self.feature_new_greeting,
            "enable_debug_endpoints": self.enable_debug_endpoints,
            "max_tasks": self.max_tasks,
            "secret_key_set": bool(self.secret_key),
        }
