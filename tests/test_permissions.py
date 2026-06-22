from app import create_app
from app.extensions import db
from app.models import Playlist, PlaylistShare, User
from app.permissions import can_edit, can_own, can_view, permission_for

class TestConfig:
    SECRET_KEY = "test"
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DEV_LOGIN_ENABLED = True
    LDAP_SERVER_URI = "ldap://localhost"
    LDAP_BASE_DN = ""
    LDAP_USER_SEARCH_FILTER = "(uid={username})"
    LDAP_BIND_DN = ""
    LDAP_BIND_PASSWORD = ""
    LDAP_USE_SSL = False


def test_playlist_permissions():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        owner = User(username="owner", display_name="Owner")
        editor = User(username="editor", display_name="Editor")
        viewer = User(username="viewer", display_name="Viewer")
        stranger = User(username="stranger", display_name="Stranger")
        db.session.add_all([owner, editor, viewer, stranger]); db.session.flush()
        playlist = Playlist(owner_id=owner.id, name="Mix")
        db.session.add(playlist); db.session.flush()
        db.session.add_all([
            PlaylistShare(playlist_id=playlist.id, user_id=editor.id, permission="edit"),
            PlaylistShare(playlist_id=playlist.id, user_id=viewer.id, permission="view"),
        ])
        db.session.commit()

        assert permission_for(playlist, owner) == "owner"
        assert can_own(playlist, owner)
        assert can_edit(playlist, editor)
        assert can_view(playlist, viewer)
        assert not can_edit(playlist, viewer)
        assert not can_view(playlist, stranger)
