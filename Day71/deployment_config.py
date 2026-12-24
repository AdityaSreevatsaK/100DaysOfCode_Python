import os
import secrets

ENVIRONMENTS = ("development", "production")


def is_production():
    """Checks whether the blog runs on a server. Render always sets the RENDER variable, so it counts as production."""
    environment = os.environ.get("APP_ENVIRONMENT") or "development"
    # A misspelt value would otherwise start the blog without protection.
    if environment not in ENVIRONMENTS:
        raise RuntimeError(f"APP_ENVIRONMENT must be one of {ENVIRONMENTS}, not '{environment}'.")
    return environment == "production" or "RENDER" in os.environ


def get_required_variable(name):
    """Reads an environment variable that the blog cannot do without in production."""
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Set the {name} environment variable before starting the blog in production.")
    return value


def get_secret_key():
    """Finds the key that signs the sessions. Only development may use a random key, which changes at every start."""
    if is_production():
        return get_required_variable("FLASK_SECRET_KEY")
    return os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)


def get_database_url():
    """Finds the address of the database. Production must name one, as a free server loses its files at a restart."""
    if is_production():
        database_url = get_required_variable("DATABASE_URL")
    else:
        database_url = os.environ.get("DATABASE_URL") or "sqlite:///blog.db"
    # Some hosts still use the short form, which SQLAlchemy no longer accepts.
    if database_url.startswith("postgres://"):
        return database_url.replace("postgres://", "postgresql://", 1)
    return database_url
