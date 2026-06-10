from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from models.guide import Guide
from app import db
from utils.events import event_bus
guides_bp = Blueprint("guides", __name__)


@guides_bp.route("/")
@login_required
def index():
    status_filter = request.args.get("status", "")
    q = request.args.get("q", "").strip()
    query = Guide.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    if q:
        query = query.filter(Guide.full_name.ilike(f"%{q}%"))
    guides = query.order_by(Guide.created_at.desc()).all()
    return render_template("guides/index.html", guides=guides, status=status_filter, q=q)


@guides_bp.route("/add", methods=["GET", "POST"])
@login_required
def add():
    if request.method == "POST":
        try:
            g = Guide(
                full_name=request.form["full_name"],
                mobile=request.form["mobile"],
                email=request.form["email"],
                address=request.form.get("address", ""),
                city=request.form.get("city", ""),
                state=request.form.get("state", ""),
                languages=request.form.get("languages", ""),
                experience_years=int(request.form.get("experience_years", 0)),
                expertise=request.form.get("expertise", ""),
                preferred_locations=request.form.get("preferred_locations", ""),
                gov_id=request.form.get("gov_id", ""),
                license_number=request.form.get("license_number", ""),
                status="Pending Verification"
            )
            db.session.add(g)
            db.session.commit()
            event_bus.publish("guide_registered", guide=g)
            flash(f"Guide {g.full_name} registered successfully and is pending verification.", "success")
            return redirect(url_for("guides.index"))
        except Exception as e:
            db.session.rollback()
            flash(str(e), "danger")
    return render_template("guides/form.html", guide=None, action="Register")


@guides_bp.route("/<gid>/edit", methods=["GET", "POST"])
@login_required
def edit(gid):
    g = Guide.query.get_or_404(gid)
    if request.method == "POST":
        try:
            g.full_name = request.form["full_name"]
            g.mobile = request.form["mobile"]
            g.email = request.form["email"]
            g.address = request.form.get("address", "")
            g.city = request.form.get("city", "")
            g.state = request.form.get("state", "")
            g.languages = request.form.get("languages", "")
            g.experience_years = int(request.form.get("experience_years", 0))
            g.expertise = request.form.get("expertise", "")
            g.preferred_locations = request.form.get("preferred_locations", "")
            g.gov_id = request.form.get("gov_id", "")
            g.license_number = request.form.get("license_number", "")
            db.session.commit()
            flash(f"Guide {g.full_name} updated successfully.", "success")
            return redirect(url_for("guides.index"))
        except Exception as e:
            db.session.rollback()
            flash(str(e), "danger")
    return render_template("guides/form.html", guide=g, action="Edit")


@guides_bp.route("/<gid>/status/<new_status>", methods=["POST"])
@login_required
def update_status(gid, new_status):
    g = Guide.query.get_or_404(gid)
    try:
        old_status = g.status
        g.status = new_status
        db.session.commit()
        if new_status == "Active" and old_status != "Active":
            event_bus.publish("guide_approved", guide=g)
        flash(f"Guide status changed to {new_status}.", "success")
    except Exception as e:
        db.session.rollback()
        flash(str(e), "danger")
    return redirect(url_for("guides.index"))


@guides_bp.route("/<gid>/delete", methods=["POST"])
@login_required
def delete(gid):
    g = Guide.query.get_or_404(gid)
    try:
        db.session.delete(g)
        db.session.commit()
        flash("Guide deleted.", "success")
    except Exception as e:
        db.session.rollback()
        flash(str(e), "danger")
    return redirect(url_for("guides.index"))
