from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from models.hotel import Hotel
from models.transport import Transport
from app import db
import uuid
hotels_bp = Blueprint("hotels", __name__)
transports_bp = Blueprint("transports", __name__)


@hotels_bp.route("/")
@login_required
def index():
    q = request.args.get("q", "").strip()
    page = request.args.get("page", 1, type=int)
    qry = Hotel.query
    if q:
        like = f"%{q}%"
        qry = qry.filter(db.or_(Hotel.name.ilike(like), Hotel.location.ilike(like)))
    hotels = qry.order_by(Hotel.name).paginate(page=page, per_page=10, error_out=False)
    return render_template("hotels/index.html", hotels=hotels, q=q)


@hotels_bp.route("/add", methods=["GET", "POST"])
@login_required
def add():
    if request.method == "POST":
        try:
            h = Hotel(
                id=f"HTL{str(uuid.uuid4())[:6].upper()}",
                name=request.form["name"],
                location=request.form["location"],
                stars=int(request.form.get("stars", 3)),
                price_per_night=float(request.form["price_per_night"]),
                total_rooms=int(request.form.get("total_rooms", 50)),
                available_rooms=int(request.form.get("available_rooms", 50)),
                amenities=request.form.get("amenities", ""),
                contact_email=request.form.get("contact_email", ""),
                contact_phone=request.form.get("contact_phone", ""),
            )
            db.session.add(h)
            db.session.commit()
            flash(f"Hotel '{h.name}' added!", "success")
            return redirect(url_for("hotels.index"))
        except Exception as e:
            db.session.rollback()
            flash(str(e), "danger")
    return render_template("hotels/form.html", hotel=None, action="Add")


@hotels_bp.route("/<hid>/edit", methods=["GET", "POST"])
@login_required
def edit(hid):
    h = Hotel.query.get_or_404(hid)
    if request.method == "POST":
        try:
            h.name = request.form["name"]
            h.location = request.form["location"]
            h.stars = int(request.form.get("stars", 3))
            h.price_per_night = float(request.form["price_per_night"])
            h.total_rooms = int(request.form.get("total_rooms", 50))
            h.available_rooms = int(request.form.get("available_rooms", 50))
            h.amenities = request.form.get("amenities", "")
            h.contact_email = request.form.get("contact_email", "")
            h.contact_phone = request.form.get("contact_phone", "")
            db.session.commit()
            flash(f"Hotel '{h.name}' updated!", "success")
            return redirect(url_for("hotels.index"))
        except Exception as e:
            db.session.rollback()
            flash(str(e), "danger")
    return render_template("hotels/form.html", hotel=h, action="Edit")


@hotels_bp.route("/<hid>/delete", methods=["POST"])
@login_required
def delete(hid):
    h = Hotel.query.get_or_404(hid)
    try:
        db.session.delete(h)
        db.session.commit()
        flash(f"Hotel '{h.name}' deleted.", "success")
    except Exception as e:
        db.session.rollback()
        flash(str(e), "danger")
    return redirect(url_for("hotels.index"))


@transports_bp.route("/")
@login_required
def index():
    q = request.args.get("q", "").strip()
    typ = request.args.get("type", "")
    source = request.args.get("source", "").strip()
    dest = request.args.get("destination", "").strip()
    page = request.args.get("page", 1, type=int)
    qry = Transport.query
    if q:
        like = f"%{q}%"
        qry = qry.filter(Transport.operator.ilike(like))
    if source:
        qry = qry.filter(Transport.from_loc.ilike(f"%{source}%"))
    if dest:
        qry = qry.filter(Transport.to_loc.ilike(f"%{dest}%"))
    if typ:
        qry = qry.filter_by(type=typ)
    transports = qry.order_by(Transport.type).paginate(page=page, per_page=10, error_out=False)
    return render_template("transports/index.html", transports=transports, q=q,
                           type_filter=typ, types=Transport.TYPES, source=source, destination=dest)


@transports_bp.route("/add", methods=["GET", "POST"])
@login_required
def add():
    if request.method == "POST":
        try:
            t = Transport(
                id=f"TRN{str(uuid.uuid4())[:6].upper()}",
                type=request.form["type"],
                operator=request.form["operator"],
                from_loc=request.form["from_loc"],
                to_loc=request.form["to_loc"],
                dep_time=request.form.get("dep_time", ""),
                arr_time=request.form.get("arr_time", ""),
                price=float(request.form["price"]),
                total_seats=int(request.form.get("total_seats", 40)),
                available_seats=int(request.form.get("available_seats", 40)),
                vehicle_no=request.form.get("vehicle_no", ""),
            )
            db.session.add(t)
            db.session.commit()
            flash(f"Transport '{t.operator}' added!", "success")
            return redirect(url_for("transports.index"))
        except Exception as e:
            db.session.rollback()
            flash(str(e), "danger")
    return render_template("transports/form.html", transport=None, action="Add", types=Transport.TYPES)


@transports_bp.route("/<tid>/edit", methods=["GET", "POST"])
@login_required
def edit(tid):
    t = Transport.query.get_or_404(tid)
    if request.method == "POST":
        try:
            t.type = request.form["type"]
            t.operator = request.form["operator"]
            t.from_loc = request.form["from_loc"]
            t.to_loc = request.form["to_loc"]
            t.dep_time = request.form.get("dep_time", "")
            t.arr_time = request.form.get("arr_time", "")
            t.price = float(request.form["price"])
            t.total_seats = int(request.form.get("total_seats", 40))
            t.available_seats = int(request.form.get("available_seats", 40))
            t.vehicle_no = request.form.get("vehicle_no", "")
            db.session.commit()
            flash("Transport updated!", "success")
            return redirect(url_for("transports.index"))
        except Exception as e:
            db.session.rollback()
            flash(str(e), "danger")
    return render_template("transports/form.html", transport=t, action="Edit", types=Transport.TYPES)


@transports_bp.route("/<tid>/delete", methods=["POST"])
@login_required
def delete(tid):
    t = Transport.query.get_or_404(tid)
    try:
        db.session.delete(t)
        db.session.commit()
        flash("Transport deleted.", "success")
    except Exception as e:
        db.session.rollback()
        flash(str(e), "danger")
    return redirect(url_for("transports.index"))
