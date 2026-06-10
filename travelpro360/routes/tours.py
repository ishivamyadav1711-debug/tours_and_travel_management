from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from models.tour import Tour
from models.package import Package
from models.guide import Guide
from services.guide_service import GuideService
from app import db
from utils.events import event_bus
tours_bp = Blueprint("tours", __name__)


@tours_bp.route("/")
@login_required
def index():
    status_filter = request.args.get("status", "")
    query = Tour.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    tours = query.order_by(Tour.departure_date.desc()).all()
    return render_template("tours/index.html", tours=tours, status=status_filter)


@tours_bp.route("/add", methods=["GET", "POST"])
@login_required
def add():
    if request.method == "POST":
        try:
            t = Tour(
                package_id=request.form["package_id"],
                destination=request.form["destination"],
                departure_date=request.form["departure_date"],
                return_date=request.form["return_date"],
                capacity=int(request.form.get("capacity", 20)),
                status="Open"
            )
            db.session.add(t)
            db.session.commit()
            flash(f"Tour {t.id} scheduled successfully.", "success")
            return redirect(url_for("tours.index"))
        except Exception as e:
            db.session.rollback()
            flash(str(e), "danger")
    packages = Package.query.filter_by(is_active=True).all()
    return render_template("tours/form.html", tour=None, packages=packages, action="Schedule")


@tours_bp.route("/<tid>/edit", methods=["GET", "POST"])
@login_required
def edit(tid):
    t = Tour.query.get_or_404(tid)
    if request.method == "POST":
        try:
            t.package_id = request.form["package_id"]
            t.destination = request.form["destination"]
            t.departure_date = request.form["departure_date"]
            t.return_date = request.form["return_date"]
            t.capacity = int(request.form.get("capacity", 20))
            db.session.commit()
            flash(f"Tour {t.id} updated.", "success")
            return redirect(url_for("tours.index"))
        except Exception as e:
            db.session.rollback()
            flash(str(e), "danger")
    packages = Package.query.filter_by(is_active=True).all()
    return render_template("tours/form.html", tour=t, packages=packages, action="Edit")


@tours_bp.route("/<tid>/status/<new_status>", methods=["POST"])
@login_required
def update_status(tid, new_status):
    t = Tour.query.get_or_404(tid)
    try:
        t.status = new_status
        db.session.commit()
        flash(f"Tour status changed to {new_status}.", "success")
    except Exception as e:
        db.session.rollback()
        flash(str(e), "danger")
    return redirect(url_for("tours.index"))


@tours_bp.route("/<tid>/delete", methods=["POST"])
@login_required
def delete(tid):
    t = Tour.query.get_or_404(tid)
    try:
        db.session.delete(t)
        db.session.commit()
        flash("Tour deleted.", "success")
    except Exception as e:
        db.session.rollback()
        flash(str(e), "danger")
    return redirect(url_for("tours.index"))


@tours_bp.route("/<tid>/assign_guide", methods=["GET", "POST"])
@login_required
def assign_guide(tid):
    t = Tour.query.get_or_404(tid)
    if request.method == "POST":
        guide_id = request.form.get("guide_id")
        try:
            GuideService.assign_guide(tid, guide_id)
            guide = Guide.query.get(guide_id)
            event_bus.publish("tour_assigned", tour=t, guide=guide)
            flash(f"Guide {guide.full_name} assigned to Tour {t.id} successfully.", "success")
            return redirect(url_for("tours.index"))
        except Exception as e:
            flash(str(e), "danger")
    recommended_guides = GuideService.recommend_guides(tid)
    return render_template("tours/assign_guide.html", tour=t, recommendations=recommended_guides)
