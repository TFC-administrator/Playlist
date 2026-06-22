import hmac

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from ldap3 import ALL, Connection, Server
from .extensions import db
from .models import User

auth_bp = Blueprint("auth", __name__)

def _config_admin_authenticate(username, password):
    """Authenticate the one configured local admin without storing a password."""
    cfg = current_app.config
    admin_username = cfg.get("ADMIN_USERNAME") or ""
    admin_password = cfg.get("ADMIN_PASSWORD") or ""
    if not admin_username or not admin_password:
        return None
    if not hmac.compare_digest(username, admin_username):
        return None
    if not hmac.compare_digest(password, admin_password):
        return None
    return {
        "username": admin_username,
        "display_name": cfg.get("ADMIN_DISPLAY_NAME") or admin_username,
        "email": cfg.get("ADMIN_EMAIL") or None,
    }

def _ldap_authenticate(username, password):
    cfg = current_app.config
    server = Server(cfg["LDAP_SERVER_URI"], use_ssl=cfg["LDAP_USE_SSL"], get_info=ALL)
    search_filter = cfg["LDAP_USER_SEARCH_FILTER"].format(username=username)
    if cfg["LDAP_BIND_DN"]:
        conn = Connection(server, user=cfg["LDAP_BIND_DN"], password=cfg["LDAP_BIND_PASSWORD"], auto_bind=True)
        conn.search(cfg["LDAP_BASE_DN"], search_filter, attributes=["cn", "mail", "displayName", "uid"])
        if not conn.entries:
            return None
        entry = conn.entries[0]
        user_dn = entry.entry_dn
        attrs = entry.entry_attributes_as_dict
        conn.unbind()
        Connection(server, user=user_dn, password=password, auto_bind=True).unbind()
    else:
        user_dn = search_filter if "," in search_filter else username
        Connection(server, user=user_dn, password=password, auto_bind=True).unbind()
        attrs = {}
    return {
        "username": username,
        "display_name": (attrs.get("displayName") or attrs.get("cn") or [username])[0],
        "email": (attrs.get("mail") or [None])[0],
    }

def upsert_user(profile):
    user = User.query.filter_by(username=profile["username"]).first()
    if user is None:
        user = User(username=profile["username"], display_name=profile.get("display_name") or profile["username"])
        db.session.add(user)
    user.display_name = profile.get("display_name") or profile["username"]
    user.email = profile.get("email")
    db.session.commit()
    return user

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("playlists.index"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        try:
            profile = _config_admin_authenticate(username, password)
            if profile is None:
                if current_app.config["DEV_LOGIN_ENABLED"]:
                    profile = {"username": username, "display_name": username, "email": f"{username}@example.local"}
                else:
                    profile = _ldap_authenticate(username, password)
            if profile:
                login_user(upsert_user(profile))
                return redirect(request.args.get("next") or url_for("playlists.index"))
        except Exception as exc:
            current_app.logger.warning("Login failed for %s: %s", username, exc)
        flash("Invalid login.", "error")
    return render_template("login.html")

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
