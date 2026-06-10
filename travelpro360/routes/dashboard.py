from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required
from models.customer import Customer
from models.package import Package
from models.booking import Booking
from models.payment import Payment
from models.tour import Tour
from models.guide import Guide
from models.guide_operations import GuidePayment
from models.activity import ActivityLog
from app import db
from sqlalchemy import func
from datetime import datetime, timedelta
dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@dashboard_bp.route("/dashboard")
@login_required
def index():
    stats = _get_stats()
    return render_template("dashboard/index.html", **stats)


@dashboard_bp.route("/api/search")
@login_required
def api_search():
    q = request.args.get("q", "").strip()
    if len(q) < 2:
        return jsonify([])
    like = f"%{q}%"
    results = []
    # Search Customers
    customers = Customer.query.filter(Customer.name.ilike(like) | Customer.phone.ilike(like)).limit(3).all()
    for c in customers:
        results.append({
            "type": "Customer",
            "title": c.name,
            "subtitle": c.phone or "No Phone",
            "icon": "fa-user",
            "url": f"/customers/{c.id}/edit"
        })
    # Search Packages
    packages = Package.query.filter(Package.name.ilike(like) | Package.destination.ilike(like)).limit(3).all()
    for p in packages:
        results.append({
            "type": "Package",
            "title": p.name,
            "subtitle": f"To {p.destination}",
            "icon": "fa-map-marked-alt",
            "url": f"/packages/{p.id}/edit"
        })
    # Search Bookings
    bookings = Booking.query.filter(Booking.id.ilike(like) | Booking.customer_name.ilike(like)).limit(3).all()
    for b in bookings:
        results.append({
            "type": "Booking",
            "title": f"Booking {b.id}",
            "subtitle": b.customer_name,
            "icon": "fa-calendar-check",
            "url": f"/bookings/{b.id}/edit"
        })
    return jsonify(results)


def _get_stats():
    total_customers = Customer.query.count()
    total_bookings = Booking.query.count()
    total_guides = Guide.query.count()
    active_tours = Tour.query.filter_by(status="Ongoing").count()
    confirmed = Booking.query.filter_by(status="Confirmed").count()
    pending_bookings = Booking.query.filter_by(status="Pending").count()
    cancelled = Booking.query.filter_by(status="Cancelled").count()
    completed = Booking.query.filter_by(status="Completed").count()
    total_revenue = db.session.query(func.sum(Payment.net)).filter(
        Payment.status.in_(["Completed"])
    ).scalar() or 0.0
    pending_guide_approvals = Guide.query.filter_by(status="Pending Verification").count()
    pending_requests = Booking.query.filter_by(status="Pending").count()
    guide_payments_pending = GuidePayment.query.filter_by(status="Pending").count()
    today_str = datetime.now().strftime("%Y-%m-%d")
    todays_bookings = Booking.query.filter_by(booking_date=today_str).count()
    seven_days_later = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
    upcoming_departures = Tour.query.filter(Tour.departure_date >= today_str,
                                            Tour.departure_date <= seven_days_later).count()
    recent_bookings = (
        db.session.query(Booking, Customer, Package)
        .join(Customer, Booking.customer_id == Customer.id)
        .outerjoin(Package, Booking.package_id == Package.id)
        .order_by(Booking.created_at.desc())
        .limit(8)
        .all()
    )
    activity_logs = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).limit(15).all()
    # Tour popularity based on occupied seats
    tours = Tour.query.all()
    tour_popularity_labels = []
    tour_popularity_data = []
    for t in tours:
        label = t.destination if t.destination else (t.package.name if t.package else "Custom")
        tour_popularity_labels.append(label[:15])  # truncate long names
        tour_popularity_data.append(t.occupied_seats)
    # If no tours, provide default dummy data
    if not tour_popularity_labels:
        tour_popularity_labels = ['Goa Beach', 'Kerala Backwaters', 'Manali Snow', 'Rajasthan Forts']
        tour_popularity_data = [35, 25, 20, 20]
    top_destinations = (
        db.session.query(Package.destination, func.count(Booking.id).label("cnt"))
        .join(Booking, Booking.package_id == Package.id)
        .filter(Booking.status != "Cancelled")
        .group_by(Package.destination)
        .order_by(func.count(Booking.id).desc())
        .limit(6)
        .all()
    )
    monthly_revenue = _monthly_revenue()
    booking_trend = _booking_trend()
    return {
        "total_customers": total_customers,
        "total_bookings": total_bookings,
        "total_guides": total_guides,
        "active_tours": active_tours,
        "total_revenue": total_revenue,
        "recent_bookings": recent_bookings,
        "top_destinations": top_destinations,
        "monthly_revenue": monthly_revenue,
        "booking_trend": booking_trend,
        "pending_requests": pending_requests,
        "pending_guide_approvals": pending_guide_approvals,
        "guide_payments_pending": guide_payments_pending,
        "todays_bookings": todays_bookings,
        "upcoming_departures": upcoming_departures,
        "activity_logs": activity_logs,
        "confirmed": confirmed,
        "pending": pending_bookings,
        "cancelled": cancelled,
        "completed": completed,
        "tour_popularity_labels": tour_popularity_labels,
        "tour_popularity_data": tour_popularity_data,
    }


def _monthly_revenue():
    months, revenues = [], []
    now = datetime.utcnow()
    # Generate last 6 months labels
    for i in range(5, -1, -1):
        m = now - timedelta(days=30 * i)
        months.append(m.strftime("%b %Y"))
        revenues.append(0.0)
    # Query all completed payments from the last 6 months
    six_months_ago = now - timedelta(days=180)
    payments = Payment.query.filter(Payment.paid_at >= six_months_ago, Payment.status == "Completed").all()
    # Aggregate into buckets
    for p in payments:
        if p.paid_at:
            label = p.paid_at.strftime("%b %Y")
            if label in months:
                idx = months.index(label)
                revenues[idx] += p.net
    return {"labels": months, "data": revenues}


def _booking_trend():
    months, counts = [], []
    now = datetime.utcnow()
    # Generate last 6 months labels
    for i in range(5, -1, -1):
        m = now - timedelta(days=30 * i)
        months.append(m.strftime("%b %Y"))
        counts.append(0)
    # Query all bookings from the last 6 months
    six_months_ago = now - timedelta(days=180)
    bookings = Booking.query.filter(Booking.created_at >= six_months_ago).all()
    # Aggregate into buckets
    for b in bookings:
        if b.created_at:
            label = b.created_at.strftime("%b %Y")
            if label in months:
                idx = months.index(label)
                counts[idx] += 1
    return {"labels": months, "data": counts}
