from datetime import datetime, timezone
from flask_login import UserMixin
from sqlalchemy import UniqueConstraint
from .extensions import db, login_manager

def utcnow():
    return datetime.now(timezone.utc)

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(255), unique=True, nullable=False, index=True)
    display_name = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255))
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

class Playlist(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    owner = db.relationship("User", backref=db.backref("owned_playlists", lazy=True))
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, default="", nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
    items = db.relationship("PlaylistItem", backref="playlist", lazy=True, cascade="all, delete-orphan", order_by="PlaylistItem.position")
    shares = db.relationship("PlaylistShare", backref="playlist", lazy=True, cascade="all, delete-orphan")

class PlaylistItem(db.Model):
    __table_args__ = (UniqueConstraint("playlist_id", "video_id", name="uq_playlist_video"),)
    id = db.Column(db.Integer, primary_key=True)
    playlist_id = db.Column(db.Integer, db.ForeignKey("playlist.id"), nullable=False, index=True)
    video_id = db.Column(db.String(11), nullable=False)
    position = db.Column(db.Integer, nullable=False, default=0)
    added_by_user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    added_by = db.relationship("User")
    added_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

class PlaylistShare(db.Model):
    __table_args__ = (UniqueConstraint("playlist_id", "user_id", name="uq_playlist_share_user"),)
    id = db.Column(db.Integer, primary_key=True)
    playlist_id = db.Column(db.Integer, db.ForeignKey("playlist.id"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    user = db.relationship("User", backref=db.backref("playlist_shares", lazy=True))
    permission = db.Column(db.String(10), nullable=False)

    def can_edit(self):
        return self.permission == "edit"

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))
