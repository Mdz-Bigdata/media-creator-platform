from core.config import Settings


def test_settings_builds_postgres_database_url_from_components():
    settings = Settings(
        DATABASE_URL='',
        DB_HOST='db.example.com',
        DB_PORT=5433,
        DB_NAME='luminary',
        DB_USER='luminary_user',
        DB_PASSWORD='secret',
    )

    assert settings.database_url == 'postgresql+psycopg://luminary_user:secret@db.example.com:5433/luminary'


def test_settings_keeps_sqlite_default_without_db_components():
    settings = Settings()

    assert settings.database_url == 'sqlite:///./data/autoclip.db'
