from flask import Blueprint, render_template, request, make_response
from flask_login import login_required
from models.customer import Customer
from models.booking import Booking
from models.payment import Payment
from models.package import Package
from app import db
from sqlalchemy import func
import csv
import io
import json
reports_bp = Blueprint("reports", __name__)


def _get_report_stats():
    total_revenue = db.session.query(func.sum(Payment.net)).filter(
        Payment.status == "Completed").scalar() or 0.0
    total_bookings = Booking.query.count()
    cancelled = Booking.query.filter_by(status="Cancelled").count()
    top_pkg_row = (db.session.query(Package.name, func.count(Booking.id))
                   .join(Booking, Booking.package_id == Package.id)
                   .group_by(Package.id)
                   .order_by(func.count(Booking.id).desc())
                   .first())
    top_package = top_pkg_row[0] if top_pkg_row else "N/A"
    return {
        "total_revenue": total_revenue,
        "total_bookings": total_bookings,
        "cancelled": cancelled,
        "top_package": top_package,
    }


@reports_bp.route("/")
@login_required
def index():
    stats = _get_report_stats()
    return render_template("reports/index.html", **stats)


@reports_bp.route("/export/bookings.csv")
@login_required
def export_bookings_csv():
    rows = (db.session.query(Booking, Customer, Package)
            .join(Customer, Booking.customer_id == Customer.id)
            .outerjoin(Package, Booking.package_id == Package.id)
            .order_by(Booking.created_at.desc()).all())
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Booking ID", "Customer", "Package", "Travel Date",
                    "Return Date", "Persons", "Amount", "Status", "Booking Date"])
    for b, c, p in rows:
        writer.writerow([b.id, c.name, p.name if p else "", b.travel_date,
                         b.return_date or "", b.persons, f"{b.amount:.2f}", b.status, b.booking_date])
    resp = make_response(output.getvalue())
    resp.headers["Content-Type"] = "text/csv"
    resp.headers["Content-Disposition"] = "attachment; filename=bookings_report.csv"
    return resp


@reports_bp.route("/export/revenue.csv")
@login_required
def export_revenue_csv():
    rows = (db.session.query(Payment, Customer)
            .join(Customer, Payment.customer_id == Customer.id)
            .order_by(Payment.paid_at.desc()).all())
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Payment ID", "Customer", "Booking ID", "Amount",
                    "Discount", "Tax", "Net", "Method", "Status", "Date"])
    for p, c in rows:
        writer.writerow([p.id, c.name, p.booking_id, f"{p.amount:.2f}",
                         f"{p.discount:.2f}", f"{p.tax:.2f}", f"{p.net:.2f}",
                         p.method, p.status, str(p.paid_at)[:16]])
    resp = make_response(output.getvalue())
    resp.headers["Content-Type"] = "text/csv"
    resp.headers["Content-Disposition"] = "attachment; filename=revenue_report.csv"
    return resp


@reports_bp.route("/export/customers.csv")
@login_required
def export_customers_csv():
    customers = Customer.query.order_by(Customer.name).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Customer ID", "Name", "Email", "Phone", "Nationality",
                    "Address", "DOB", "Loyalty Points", "Total Bookings"])
    for c in customers:
        writer.writerow([c.id, c.name, c.email, c.phone, c.nationality,
                         c.address or "", c.dob or "", c.loyalty_points, c.get_total_bookings()])
    resp = make_response(output.getvalue())
    resp.headers["Content-Type"] = "text/csv"
    resp.headers["Content-Disposition"] = "attachment; filename=customers_report.csv"
    return resp


@reports_bp.route("/export/packages.csv")
@login_required
def export_packages_csv():
    packages = Package.query.order_by(Package.current_bookings.desc()).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Package ID", "Name", "Destination", "Category", "Price",
                    "Duration", "Bookings", "Capacity", "Discount", "Seasonal"])
    for p in packages:
        writer.writerow([p.id, p.name, p.destination, p.category, f"{p.price:.2f}",
                         p.duration, p.current_bookings, p.max_capacity,
                         f"{p.discount}%", "Yes" if p.seasonal else "No"])
    resp = make_response(output.getvalue())
    resp.headers["Content-Type"] = "text/csv"
    resp.headers["Content-Disposition"] = "attachment; filename=packages_report.csv"
    return resp


@reports_bp.route("/export/all.json")
@login_required
def export_all_json():
    data = {
        "customers": [c.to_dict() for c in Customer.query.all()],
        "packages":  [p.to_dict() for p in Package.query.all()],
        "bookings":  [b.to_dict() for b in Booking.query.all()],
    }
    resp = make_response(json.dumps(data, indent=2, default=str))
    resp.headers["Content-Type"] = "application/json"
    resp.headers["Content-Disposition"] = "attachment; filename=full_backup.json"
    return resp
