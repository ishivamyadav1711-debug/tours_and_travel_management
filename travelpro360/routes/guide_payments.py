from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from models.guide_operations import GuidePayment
from models.guide import Guide
from models.tour import Tour
from app import db
from datetime import datetime
import uuid
guide_payments_bp = Blueprint("guide_payments", __name__)


@guide_payments_bp.route("/")
@login_required
def index():
    status_filter = request.args.get("status", "")
    query = GuidePayment.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    payments = query.order_by(GuidePayment.created_at.desc()).all()
    return render_template("guide_payments/index.html", payments=payments, status=status_filter)


@guide_payments_bp.route("/add", methods=["GET", "POST"])
@login_required
def add():
    if request.method == "POST":
        try:
            guide_id = request.form["guide_id"]
            amount = float(request.form["amount"])
            p = GuidePayment(
                guide_id=guide_id,
                tour_id=request.form.get("tour_id") or None,
                amount=amount,
                status="Pending"
            )
            db.session.add(p)
            guide = Guide.query.get(guide_id)
            guide.total_earnings += amount
            db.session.commit()
            flash(f"Payment record for {guide.full_name} created.", "success")
            return redirect(url_for("guide_payments.index"))
        except Exception as e:
            db.session.rollback()
            flash(str(e), "danger")
    guides = Guide.query.filter_by(status="Active").all()
    tours = Tour.query.all()
    return render_template("guide_payments/form.html", guides=guides, tours=tours)


@guide_payments_bp.route("/<pid>/status/<new_status>", methods=["POST"])
@login_required
def update_status(pid, new_status):
    p = GuidePayment.query.get_or_404(pid)
    try:
        p.status = new_status
        if new_status == "Paid":
            p.payment_date = datetime.utcnow()
        db.session.commit()
        flash(f"Payment status changed to {new_status}.", "success")
    except Exception as e:
        db.session.rollback()
        flash(str(e), "danger")
    return redirect(url_for("guide_payments.index"))
