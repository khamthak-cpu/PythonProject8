# Default application settings
DEFAULT_SETTINGS = {
    "app_name": "PythonProject8",
    "version": "1.0.0",
    "debug": True,
}


def get_setting(key: str, default=None):
    """Fetch a setting value by key."""
    return DEFAULT_SETTINGS.get(key, default)
