from flask import Blueprint, jsonify, request
from flask_login import login_required
from models.package import Package
from models.customer import Customer
from models.booking import Booking
from models.payment import Payment
from app import db
from sqlalchemy import func
api_bp = Blueprint("api", __name__)


@api_bp.route("/stats")
@login_required
def stats():
    return jsonify({
        "customers":  Customer.query.count(),
        "packages":   Package.query.filter_by(is_active=True).count(),
        "bookings":   Booking.query.count(),
        "revenue":    db.session.query(func.sum(Payment.net)).filter(Payment.status == "Completed").scalar() or 0,
        "confirmed":  Booking.query.filter_by(status="Confirmed").count(),
        "pending":    Booking.query.filter_by(status="Pending").count(),
        "cancelled":  Booking.query.filter_by(status="Cancelled").count(),
        "completed":  Booking.query.filter_by(status="Completed").count(),
    })


@api_bp.route("/fare-calc")
@login_required
def fare_calc():
    pid = request.args.get("package_id")
    persons = int(request.args.get("persons", 1))
    extra = float(request.args.get("extra_discount", 0))
    p = Package.query.get(pid)
    if not p:
        return jsonify({"error": "Package not found"}), 404
    disc = p.discount + extra
    result = Package.calculate_total_fare(p.price, disc, persons)
    return jsonify(result)


@api_bp.route("/customers/search")
@login_required
def search_customers():
    q = request.args.get("q", "")
    like = f"%{q}%"
    custs = Customer.query.filter(
        db.or_(Customer.name.ilike(like), Customer.email.ilike(like))
    ).limit(10).all()
    return jsonify([{"id": c.id, "name": c.name, "email": c.email} for c in custs])
