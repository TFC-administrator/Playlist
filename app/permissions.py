from .models import PlaylistShare

def permission_for(playlist, user):
    if playlist.owner_id == user.id:
        return "owner"
    share = PlaylistShare.query.filter_by(playlist_id=playlist.id, user_id=user.id).first()
    return share.permission if share else None

def can_view(playlist, user):
    return permission_for(playlist, user) in {"owner", "edit", "view"}

def can_edit(playlist, user):
    return permission_for(playlist, user) in {"owner", "edit"}

def can_own(playlist, user):
    return permission_for(playlist, user) == "owner"
