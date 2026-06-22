from app import create_app
from app.auth import _config_admin_authenticate

class TestConfig:
    SECRET_KEY = "test"
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DEV_LOGIN_ENABLED = False
    ADMIN_USERNAME = "admin"
    ADMIN_PASSWORD = "secret"
    ADMIN_DISPLAY_NAME = "Emergency Admin"
    ADMIN_EMAIL = "admin@example.local"
    LDAP_SERVER_URI = "ldap://localhost"
    LDAP_BASE_DN = ""
    LDAP_USER_SEARCH_FILTER = "(uid={username})"
    LDAP_BIND_DN = ""
    LDAP_BIND_PASSWORD = ""
    LDAP_USE_SSL = False


def test_config_admin_authenticates_without_ldap():
    app = create_app(TestConfig)
    with app.app_context():
        profile = _config_admin_authenticate("admin", "secret")
        assert profile == {
            "username": "admin",
            "display_name": "Emergency Admin",
            "email": "admin@example.local",
        }
        assert _config_admin_authenticate("admin", "wrong") is None
        assert _config_admin_authenticate("someone", "secret") is None
