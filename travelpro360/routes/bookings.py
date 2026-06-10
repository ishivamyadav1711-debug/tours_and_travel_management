from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from models.booking import Booking
from models.customer import Customer
from models.package import Package
from models.hotel import Hotel
from models.transport import Transport
from app import db
import uuid
from datetime import datetime
from utils.events import event_bus
from flask_login import current_user
from services.tour_service import TourService
bookings_bp = Blueprint("bookings", __name__)


@bookings_bp.route("/")
@login_required
def index():
    q = request.args.get("q", "").strip()
    status = request.args.get("status", "")
    page = request.args.get("page", 1, type=int)
    query = (db.session.query(Booking, Customer, Package)
             .join(Customer, Booking.customer_id == Customer.id)
             .outerjoin(Package, Booking.package_id == Package.id))
    if q:
        like = f"%{q}%"
        query = query.filter(db.or_(Customer.name.ilike(like), Booking.id.ilike(like)))
    if status:
        query = query.filter(Booking.status == status)
    query = query.order_by(Booking.created_at.desc())
    total = query.count()
    per_page = 10
    offset = (page - 1) * per_page
    rows = query.offset(offset).limit(per_page).all()

    class Pager:
        def __init__(self):
            self.items = rows
            self.total = total
            self.page = page
            self.pages = max(1, -(-total // per_page))
            self.has_prev = page > 1
            self.has_next = page < self.pages
            self.prev_num = page - 1
            self.next_num = page + 1
    return render_template("bookings/index.html",
                           bookings=Pager(), q=q, status=status,
                           statuses=Booking.STATUSES)


@bookings_bp.route("/add", methods=["GET", "POST"])
@login_required
def add():
    if request.method == "POST":
        try:
            b = Booking(
                id=f"BKG{str(uuid.uuid4())[:6].upper()}",
                customer_id=request.form["customer_id"],
                package_id=request.form.get("package_id") or None,
                hotel_id=request.form.get("hotel_id") or None,
                transport_id=request.form.get("transport_id") or None,
                travel_date=request.form["travel_date"],
                return_date=request.form.get("return_date", ""),
                persons=int(request.form.get("persons", 1)),
                amount=float(request.form["amount"]),
                status=request.form.get("status", "Pending"),
                notes=request.form.get("notes", ""),
                booking_date=datetime.now().strftime("%Y-%m-%d"),
            )
            db.session.add(b)
            db.session.commit()
            # Trigger Event
            event_bus.publish("booking_created", booking=b)
            flash(f"Booking {b.id} created and is pending approval!", "success")
            return redirect(url_for("bookings.index"))
        except Exception as e:
            db.session.rollback()
            flash(str(e), "danger")
    customers = Customer.query.order_by(Customer.name).all()
    packages = Package.query.filter_by(is_active=True).all()
    hotels = Hotel.query.all()
    transports = Transport.query.all()
    return render_template("bookings/form.html",
                           booking=None, action="Create",
                           customers=customers, packages=packages,
                           hotels=hotels, transports=transports,
                           statuses=Booking.STATUSES)


@bookings_bp.route("/<bid>/status/<new_status>", methods=["POST"])
@login_required
def update_status(bid, new_status):
    b = Booking.query.get_or_404(bid)
    old_status = b.status
    try:
        if new_status == "Confirmed" or new_status == "Approved":
            b.confirm()
            new_status = "Confirmed"  # Map Approved to Confirmed
            if b.tour_id:
                TourService.reserve_seats(b.tour_id, b.persons)
        elif new_status == "Cancelled" or new_status == "Rejected":
            b.cancel()
            new_status = "Cancelled"  # Map Rejected to Cancelled
            if old_status in ["Confirmed", "Approved"] and b.tour_id:
                TourService.release_seats(b.tour_id, b.persons)
        elif new_status == "Completed":
            b.complete()
        else:
            b.status = new_status
        db.session.commit()
        # Trigger Event
        event_bus.publish("booking_status_changed", booking=b, old_status=old_status,
                          new_status=new_status, user_id=current_user.id)
        flash(f"Booking {bid} → {new_status}", "success")
    except Exception as e:
        db.session.rollback()
        flash(str(e), "danger")
    return redirect(url_for("bookings.index"))


@bookings_bp.route("/<bid>/delete", methods=["POST"])
@login_required
def delete(bid):
    b = Booking.query.get_or_404(bid)
    try:
        db.session.delete(b)
        db.session.commit()
        flash(f"Booking {bid} deleted.", "success")
    except Exception as e:
        db.session.rollback()
        flash(str(e), "danger")
    return redirect(url_for("bookings.index"))
