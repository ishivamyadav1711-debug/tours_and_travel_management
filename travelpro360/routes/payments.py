from flask import Blueprint, render_template, request, redirect, url_for, flash, make_response
from flask_login import login_required
from models.payment import Payment, Schedule
from models.booking import Booking
from models.customer import Customer
from app import db
from sqlalchemy import func
import uuid
from datetime import datetime
from utils.events import event_bus
payments_bp = Blueprint("payments", __name__)
schedules_bp = Blueprint("schedules", __name__)


@payments_bp.route("/")
@login_required
def index():
    q = request.args.get("q", "").strip()
    page = request.args.get("page", 1, type=int)
    qry = (db.session.query(Payment, Customer)
           .join(Customer, Payment.customer_id == Customer.id))
    if q:
        like = f"%{q}%"
        qry = qry.filter(db.or_(Customer.name.ilike(like), Payment.id.ilike(like),
                                Payment.booking_id.ilike(like)))
    qry = qry.order_by(Payment.paid_at.desc())
    total = qry.count()
    per_page = 10
    rows = qry.offset((page - 1) * per_page).limit(per_page).all()
    total_revenue = db.session.query(func.sum(Payment.net)).filter(
        Payment.status == "Completed").scalar() or 0.0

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
    return render_template("payments/index.html",
                           payments=Pager(), q=q, total_revenue=total_revenue,
                           methods=Payment.METHODS, statuses=Payment.STATUSES)


@payments_bp.route("/add", methods=["GET", "POST"])
@login_required
def add():
    if request.method == "POST":
        try:
            bid = request.form["booking_id"]
            b = Booking.query.get_or_404(bid)
            amount = float(request.form["amount"])
            disc = float(request.form.get("discount", 0))
            result = Payment.compute_net(amount, disc)
            p = Payment(
                id=f"PAY{str(uuid.uuid4())[:6].upper()}",
                booking_id=bid,
                customer_id=b.customer_id,
                amount=amount,
                discount=result["discount_amount"],
                tax=result["tax_amount"],
                net=result["net"],
                method=request.form.get("method", "Cash"),
                status="Completed",
                ref=f"TXN-{str(uuid.uuid4())[:8].upper()}",
                notes=request.form.get("notes", ""),
            )
            db.session.add(p)
            db.session.commit()
            # Trigger Event
            event_bus.publish("payment_received", payment=p, booking=b)
            flash(f"Payment {p.id} processed — ₹{p.net:,.2f}", "success")
            return redirect(url_for("payments.index"))
        except Exception as e:
            db.session.rollback()
            flash(str(e), "danger")
    bookings = Booking.query.filter_by(status="Confirmed").all()
    return render_template("payments/form.html", payment=None, action="Process",
                           bookings=bookings, methods=Payment.METHODS)


@payments_bp.route("/<pid>/refund", methods=["POST"])
@login_required
def refund(pid):
    p = Payment.query.get_or_404(pid)
    try:
        p.refund_amount = p.net
        p.refund_date = datetime.utcnow()
        p.status = "Refunded"
        db.session.commit()
        flash(f"Refund of ₹{p.net:,.2f} processed.", "success")
    except Exception as e:
        db.session.rollback()
        flash(str(e), "danger")
    return redirect(url_for("payments.index"))


@payments_bp.route("/<pid>/invoice")
@login_required
def invoice(pid):
    p = Payment.query.get_or_404(pid)
    return render_template("payments/invoice.html", payment=p)


@payments_bp.route("/<pid>/delete", methods=["POST"])
@login_required
def delete(pid):
    p = Payment.query.get_or_404(pid)
    try:
        db.session.delete(p)
        db.session.commit()
        flash("Payment deleted.", "success")
    except Exception as e:
        db.session.rollback()
        flash(str(e), "danger")
    return redirect(url_for("payments.index"))


@schedules_bp.route("/")
@login_required
def index():
    q = request.args.get("q", "").strip()
    page = request.args.get("page", 1, type=int)
    qry = (db.session.query(Schedule, Customer)
           .join(Booking, Schedule.booking_id == Booking.id)
           .join(Customer, Booking.customer_id == Customer.id))
    if q:
        like = f"%{q}%"
        qry = qry.filter(db.or_(Schedule.title.ilike(like), Customer.name.ilike(like)))
    qry = qry.order_by(Schedule.dep_date.desc())
    total = qry.count()
    per_page = 10
    rows = qry.offset((page - 1) * per_page).limit(per_page).all()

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
    return render_template("schedules/index.html", schedules=Pager(), q=q,
                           statuses=Schedule.STATUSES)


@schedules_bp.route("/add", methods=["GET", "POST"])
@login_required
def add():
    if request.method == "POST":
        try:
            s = Schedule(
                id=f"SCH{str(uuid.uuid4())[:6].upper()}",
                booking_id=request.form["booking_id"],
                title=request.form["title"],
                dep_date=request.form["dep_date"],
                dep_from=request.form["dep_from"],
                arr_at=request.form.get("arr_at", ""),
                return_date=request.form.get("return_date", ""),
                activities=request.form.get("activities", ""),
                guide=request.form.get("guide", ""),
                guide_contact=request.form.get("guide_contact", ""),
                status=request.form.get("status", "Scheduled"),
                notes=request.form.get("notes", ""),
            )
            db.session.add(s)
            db.session.commit()
            flash(f"Schedule '{s.title}' created!", "success")
            return redirect(url_for("schedules.index"))
        except Exception as e:
            db.session.rollback()
            flash(str(e), "danger")
    bookings = Booking.query.filter(Booking.status.in_(["Confirmed", "Pending"])).all()
    return render_template("schedules/form.html", schedule=None, action="Add",
                           bookings=bookings, statuses=Schedule.STATUSES)


@schedules_bp.route("/<sid>/status/<new_status>", methods=["POST"])
@login_required
def update_status(sid, new_status):
    s = Schedule.query.get_or_404(sid)
    try:
        s.status = new_status
        db.session.commit()
        flash(f"Schedule status → {new_status}", "success")
    except Exception as e:
        db.session.rollback()
        flash(str(e), "danger")
    return redirect(url_for("schedules.index"))


@schedules_bp.route("/<sid>/delete", methods=["POST"])
@login_required
def delete(sid):
    s = Schedule.query.get_or_404(sid)
    try:
        db.session.delete(s)
        db.session.commit()
        flash("Schedule deleted.", "success")
    except Exception as e:
        db.session.rollback()
        flash(str(e), "danger")
    return redirect(url_for("schedules.index"))
