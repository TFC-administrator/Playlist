from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import func, or_
from .extensions import db
from .models import Playlist, PlaylistItem, PlaylistShare, User
from .permissions import can_edit, can_own, can_view, permission_for
from .youtube import build_embed_url, build_launch_url, extract_video_id

playlists_bp = Blueprint("playlists", __name__, url_prefix="/playlists")

def get_playlist_or_404(playlist_id, need="view"):
    playlist = db.session.get(Playlist, playlist_id) or abort(404)
    allowed = {"view": can_view, "edit": can_edit, "owner": can_own}[need](playlist, current_user)
    if not allowed:
        abort(403)
    return playlist

def normalize_positions(playlist):
    for idx, item in enumerate(sorted(playlist.items, key=lambda i: i.position), start=1):
        item.position = idx

@playlists_bp.route("")
@login_required
def index():
    owned = Playlist.query.filter_by(owner_id=current_user.id).order_by(Playlist.updated_at.desc()).all()
    shared = (Playlist.query.join(PlaylistShare)
              .filter(PlaylistShare.user_id == current_user.id)
              .order_by(Playlist.updated_at.desc()).all())
    return render_template("playlists.html", owned=owned, shared=shared)

@playlists_bp.route("/create", methods=["POST"])
@login_required
def create():
    name = request.form.get("name", "").strip()
    if not name:
        flash("Playlist name is required.", "error")
        return redirect(url_for("playlists.index"))
    playlist = Playlist(owner_id=current_user.id, name=name, description=request.form.get("description", "").strip())
    db.session.add(playlist); db.session.commit()
    return redirect(url_for("playlists.detail", playlist_id=playlist.id))

@playlists_bp.route("/<int:playlist_id>")
@login_required
def detail(playlist_id):
    playlist = get_playlist_or_404(playlist_id)
    video_ids = [item.video_id for item in playlist.items]
    users = User.query.order_by(User.username).all() if can_own(playlist, current_user) else []
    return render_template("playlist_detail.html", playlist=playlist, permission=permission_for(playlist, current_user), users=users,
                           embed_url=build_embed_url(video_ids), launch_url=build_launch_url(video_ids))

@playlists_bp.route("/<int:playlist_id>/update", methods=["POST"])
@login_required
def update(playlist_id):
    playlist = get_playlist_or_404(playlist_id, "owner")
    playlist.name = request.form.get("name", "").strip() or playlist.name
    playlist.description = request.form.get("description", "").strip()
    db.session.commit(); flash("Playlist updated.", "success")
    return redirect(url_for("playlists.detail", playlist_id=playlist.id))

@playlists_bp.route("/<int:playlist_id>/delete", methods=["POST"])
@login_required
def delete(playlist_id):
    playlist = get_playlist_or_404(playlist_id, "owner")
    db.session.delete(playlist); db.session.commit(); flash("Playlist deleted.", "success")
    return redirect(url_for("playlists.index"))

@playlists_bp.route("/<int:playlist_id>/add", methods=["POST"])
@login_required
def add(playlist_id):
    playlist = get_playlist_or_404(playlist_id, "edit")
    video_id = extract_video_id(request.form.get("youtube_url", ""))
    if not video_id:
        flash("Please paste a valid YouTube URL.", "error")
    elif PlaylistItem.query.filter_by(playlist_id=playlist.id, video_id=video_id).first():
        flash("That video is already in this playlist.", "error")
    else:
        max_pos = db.session.query(func.max(PlaylistItem.position)).filter_by(playlist_id=playlist.id).scalar() or 0
        db.session.add(PlaylistItem(playlist_id=playlist.id, video_id=video_id, position=max_pos + 1, added_by_user_id=current_user.id))
        db.session.commit(); flash("Video added.", "success")
    return redirect(url_for("playlists.detail", playlist_id=playlist.id))

@playlists_bp.route("/<int:playlist_id>/items/<int:item_id>/delete", methods=["POST"])
@login_required
def delete_item(playlist_id, item_id):
    playlist = get_playlist_or_404(playlist_id, "edit")
    item = PlaylistItem.query.filter_by(id=item_id, playlist_id=playlist.id).first_or_404()
    db.session.delete(item); db.session.flush(); normalize_positions(playlist); db.session.commit()
    return redirect(url_for("playlists.detail", playlist_id=playlist.id))

@playlists_bp.route("/<int:playlist_id>/items/reorder", methods=["POST"])
@login_required
def reorder(playlist_id):
    playlist = get_playlist_or_404(playlist_id, "edit")
    item = PlaylistItem.query.filter_by(id=request.form.get("item_id", type=int), playlist_id=playlist.id).first_or_404()
    direction = request.form.get("direction")
    ordered = sorted(playlist.items, key=lambda i: i.position)
    idx = ordered.index(item)
    swap_idx = idx - 1 if direction == "up" else idx + 1 if direction == "down" else idx
    if 0 <= swap_idx < len(ordered):
        ordered[idx].position, ordered[swap_idx].position = ordered[swap_idx].position, ordered[idx].position
        db.session.commit()
    return redirect(url_for("playlists.detail", playlist_id=playlist.id))

@playlists_bp.route("/<int:playlist_id>/share", methods=["POST"])
@login_required
def share(playlist_id):
    playlist = get_playlist_or_404(playlist_id, "owner")
    user = User.query.filter_by(username=request.form.get("username", "").strip()).first()
    permission = request.form.get("permission")
    if not user or user.id == current_user.id or permission not in {"view", "edit"}:
        flash("Choose another local user and a valid permission.", "error")
    else:
        share = PlaylistShare.query.filter_by(playlist_id=playlist.id, user_id=user.id).first() or PlaylistShare(playlist_id=playlist.id, user_id=user.id)
        share.permission = permission; db.session.add(share); db.session.commit(); flash("Share saved.", "success")
    return redirect(url_for("playlists.detail", playlist_id=playlist.id))

@playlists_bp.route("/<int:playlist_id>/unshare", methods=["POST"])
@login_required
def unshare(playlist_id):
    playlist = get_playlist_or_404(playlist_id, "owner")
    share = PlaylistShare.query.filter_by(playlist_id=playlist.id, user_id=request.form.get("user_id", type=int)).first_or_404()
    db.session.delete(share); db.session.commit(); flash("Share removed.", "success")
    return redirect(url_for("playlists.detail", playlist_id=playlist.id))

@playlists_bp.route("/<int:playlist_id>/embed")
@login_required
def embed(playlist_id):
    playlist = get_playlist_or_404(playlist_id)
    return redirect(build_embed_url([i.video_id for i in playlist.items]) or url_for("playlists.detail", playlist_id=playlist.id))

@playlists_bp.route("/<int:playlist_id>/launch")
@login_required
def launch(playlist_id):
    playlist = get_playlist_or_404(playlist_id)
    return redirect(build_launch_url([i.video_id for i in playlist.items]) or url_for("playlists.detail", playlist_id=playlist.id))
