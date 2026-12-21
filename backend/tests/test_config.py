from app.core.config import Settings


def test_defaults_load() -> None:
    settings = Settings(_env_file=None)
    assert settings.database_url.startswith("postgresql+psycopg://")
    assert settings.redis_url.startswith("redis://")
    assert settings.env == "development"


def test_cors_origins_split_from_string() -> None:
    settings = Settings(
        _env_file=None,
        cors_origins="http://localhost:5173, http://127.0.0.1:5173",
    )
    assert settings.cors_origins == ["http://localhost:5173", "http://127.0.0.1:5173"]


def test_production_flag() -> None:
    assert Settings(_env_file=None).is_production is False
    assert Settings(_env_file=None, env="production").is_production is True
