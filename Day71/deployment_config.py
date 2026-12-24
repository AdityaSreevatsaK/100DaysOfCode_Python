import os
import secrets

ENVIRONMENTS = ("development", "production")
LOCAL_DATABASE_URL = "sqlite:///blog.db"


def is_production():
    """
    Checks whether the blog runs on a server. Render always sets the RENDER variable, so it counts as production.

    Returns:
        bool: True in production, otherwise False.

    Raises:
        RuntimeError: When APP_ENVIRONMENT is misspelt, because the blog would otherwise start without protection.
    """
    environment = os.environ.get("APP_ENVIRONMENT") or "development"
    if environment not in ENVIRONMENTS:
        raise RuntimeError(f"APP_ENVIRONMENT must be one of {ENVIRONMENTS}, not '{environment}'.")
    return environment == "production" or "RENDER" in os.environ


def get_required_variable(name):
    """
    Reads an environment variable that the blog cannot do without in production.

    Args:
        name (str): The name of the environment variable.

    Returns:
        str: The value of the environment variable.

    Raises:
        RuntimeError: When the variable is missing or empty.
    """
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Set the {name} environment variable before starting the blog in production.")
    return value


def get_secret_key():
    """
    Finds the key that signs the sessions. Only development may use a random key, which changes at every start.

    Returns:
        str: The secret key.
    """
    if is_production():
        return get_required_variable("FLASK_SECRET_KEY")
    return os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)


def get_database_url():
    """
    Finds the address of the database. Production must name one, because a free server loses its files at a restart.

    Returns:
        str: The address of the database in the form that SQLAlchemy accepts.
    """
    if is_production():
        database_url = get_required_variable("DATABASE_URL")
    else:
        database_url = os.environ.get("DATABASE_URL") or LOCAL_DATABASE_URL
    # Some hosts still use the short form, which SQLAlchemy no longer accepts.
    if database_url.startswith("postgres://"):
        return database_url.replace("postgres://", "postgresql://", 1)
    return database_url
