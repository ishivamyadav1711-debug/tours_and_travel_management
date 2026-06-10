from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models.notification import Notification
from app import db
import datetime
notifications_bp = Blueprint("notifications", __name__)


@notifications_bp.route("/")
@login_required
def index():
    filter_type = request.args.get("filter", "all")
    query = Notification.query.filter_by(user_id=current_user.id)
    if filter_type == "unread":
        query = query.filter_by(is_read=False)
    elif filter_type == "read":
        query = query.filter_by(is_read=True)
    notifications = query.order_by(Notification.created_at.desc()).paginate(
        page=request.args.get("page", 1, type=int), per_page=15)
    unread_count = Notification.query.filter_by(user_id=current_user.id, is_read=False).count()
    return render_template("notifications/index.html", notifications=notifications, filter_type=filter_type, unread_count=unread_count)


@notifications_bp.route("/<string:nid>/read", methods=["POST"])
@login_required
def mark_read(nid):
    n = Notification.query.get_or_404(nid)
    if n.user_id == current_user.id:
        n.is_read = True
        db.session.commit()
    return redirect(request.referrer or url_for("notifications.index"))


@notifications_bp.route("/read-all", methods=["POST"])
@login_required
def mark_all_read():
    Notification.query.filter_by(user_id=current_user.id, is_read=False).update({"is_read": True})
    db.session.commit()
    flash("All notifications marked as read.", "success")
    return redirect(url_for("notifications.index"))
