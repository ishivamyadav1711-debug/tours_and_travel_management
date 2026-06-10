from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from models.package import Package
from app import db
import uuid
packages_bp = Blueprint("packages", __name__)


@packages_bp.route("/")
@login_required
def index():
    q = request.args.get("q", "").strip()
    cat = request.args.get("cat", "")
    page = request.args.get("page", 1, type=int)
    qry = Package.query
    if q:
        like = f"%{q}%"
        qry = qry.filter(db.or_(Package.name.ilike(like), Package.destination.ilike(like)))
    if cat:
        qry = qry.filter_by(category=cat)
    packages = qry.order_by(Package.name).paginate(page=page, per_page=9, error_out=False)
    return render_template("packages/index.html", packages=packages, q=q, cat=cat,
                           categories=Package.CATEGORIES)


@packages_bp.route("/add", methods=["GET", "POST"])
@login_required
def add():
    if request.method == "POST":
        try:
            p = Package(
                id=f"PKG{str(uuid.uuid4())[:6].upper()}",
                name=request.form["name"],
                destination=request.form["destination"],
                duration=int(request.form["duration"]),
                price=float(request.form["price"]),
                description=request.form.get("description", ""),
                inclusions=request.form.get("inclusions", ""),
                exclusions=request.form.get("exclusions", ""),
                max_capacity=int(request.form.get("max_capacity", 20)),
                category=request.form.get("category", "Standard"),
                discount=float(request.form.get("discount", 0)),
                seasonal=bool(request.form.get("seasonal")),
                is_active=True,
                image_url=request.form.get("image_url", ""),
            )
            db.session.add(p)
            db.session.commit()
            flash(f"Package '{p.name}' added!", "success")
            return redirect(url_for("packages.index"))
        except Exception as e:
            db.session.rollback()
            flash(str(e), "danger")
    return render_template("packages/form.html", package=None, action="Add",
                           categories=Package.CATEGORIES)


@packages_bp.route("/<pid>/edit", methods=["GET", "POST"])
@login_required
def edit(pid):
    p = Package.query.get_or_404(pid)
    if request.method == "POST":
        try:
            p.name = request.form["name"]
            p.destination = request.form["destination"]
            p.duration = int(request.form["duration"])
            p.price = float(request.form["price"])
            p.description = request.form.get("description", "")
            p.inclusions = request.form.get("inclusions", "")
            p.exclusions = request.form.get("exclusions", "")
            p.max_capacity = int(request.form.get("max_capacity", 20))
            p.category = request.form.get("category", "Standard")
            p.discount = float(request.form.get("discount", 0))
            p.seasonal = bool(request.form.get("seasonal"))
            p.is_active = bool(request.form.get("is_active", True))
            p.image_url = request.form.get("image_url", "")
            db.session.commit()
            flash(f"Package '{p.name}' updated!", "success")
            return redirect(url_for("packages.index"))
        except Exception as e:
            db.session.rollback()
            flash(str(e), "danger")
    return render_template("packages/form.html", package=p, action="Edit",
                           categories=Package.CATEGORIES)


@packages_bp.route("/<pid>/delete", methods=["POST"])
@login_required
def delete(pid):
    p = Package.query.get_or_404(pid)
    try:
        db.session.delete(p)
        db.session.commit()
        flash(f"Package '{p.name}' deleted.", "success")
    except Exception as e:
        db.session.rollback()
        flash(str(e), "danger")
    return redirect(url_for("packages.index"))
