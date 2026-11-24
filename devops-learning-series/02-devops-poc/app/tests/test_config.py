import pytest

from config import Config, ConfigError


def test_defaults_are_valid():
    cfg = Config({}).validate()
    assert cfg.app_env == "dev"
    assert cfg.enable_debug_endpoints is False


def test_invalid_env_rejected():
    with pytest.raises(ConfigError, match="APP_ENV"):
        Config({"APP_ENV": "staging"}).validate()


def test_prod_requires_secret_key():
    with pytest.raises(ConfigError, match="SECRET_KEY"):
        Config({"APP_ENV": "prod"}).validate()


def test_prod_rejects_placeholder_secret():
    with pytest.raises(ConfigError, match="SECRET_KEY"):
        Config({"APP_ENV": "prod", "SECRET_KEY": "change-me-to-a-generated-value"}).validate()


def test_prod_forbids_debug_endpoints():
    env = {"APP_ENV": "prod", "SECRET_KEY": "x" * 32, "ENABLE_DEBUG_ENDPOINTS": "true"}
    with pytest.raises(ConfigError, match="DEBUG"):
        Config(env).validate()


def test_valid_prod_config():
    cfg = Config({"APP_ENV": "prod", "SECRET_KEY": "x" * 32}).validate()
    assert cfg.public_dict()["secret_key_set"] is True
    assert "x" * 32 not in str(cfg.public_dict())  # secret never exposed
