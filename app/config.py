import os

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-change-me")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///playlist_dev.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DEV_LOGIN_ENABLED = os.getenv("DEV_LOGIN_ENABLED", "false").lower() in {"1", "true", "yes", "on"}
    ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
    ADMIN_DISPLAY_NAME = os.getenv("ADMIN_DISPLAY_NAME", "Local Admin")
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "")
    LDAP_SERVER_URI = os.getenv("LDAP_SERVER_URI", "ldap://localhost")
    LDAP_BASE_DN = os.getenv("LDAP_BASE_DN", "")
    LDAP_USER_SEARCH_FILTER = os.getenv("LDAP_USER_SEARCH_FILTER", "(uid={username})")
    LDAP_BIND_DN = os.getenv("LDAP_BIND_DN", "")
    LDAP_BIND_PASSWORD = os.getenv("LDAP_BIND_PASSWORD", "")
    LDAP_USE_SSL = os.getenv("LDAP_USE_SSL", "false").lower() in {"1", "true", "yes", "on"}
