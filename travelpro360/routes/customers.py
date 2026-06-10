from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required
from models.customer import Customer
from models.booking import Booking
from app import db
import uuid
customers_bp = Blueprint("customers", __name__)


@customers_bp.route("/")
@login_required
def index():
    q = request.args.get("q", "").strip()
    page = request.args.get("page", 1, type=int)
    query = Customer.query
    if q:
        like = f"%{q}%"
        query = query.filter(
            db.or_(Customer.name.ilike(like), Customer.email.ilike(like),
                   Customer.phone.ilike(like), Customer.nationality.ilike(like))
        )
    customers = query.order_by(Customer.name).paginate(page=page, per_page=10, error_out=False)
    return render_template("customers/index.html", customers=customers, q=q)


@customers_bp.route("/add", methods=["GET", "POST"])
@login_required
def add():
    if request.method == "POST":
        try:
            c = Customer(
                id=f"CUST{str(uuid.uuid4())[:6].upper()}",
                name=request.form["name"],
                email=request.form["email"],
                phone=request.form["phone"],
                nationality=request.form.get("nationality", "Indian"),
                address=request.form.get("address", ""),
                passport=request.form.get("passport", ""),
                dob=request.form.get("dob", ""),
                notes=request.form.get("notes", ""),
                loyalty_points=0,
            )
            db.session.add(c)
            db.session.commit()
            flash(f"Customer '{c.name}' added successfully!", "success")
            return redirect(url_for("customers.index"))
        except Exception as e:
            db.session.rollback()
            flash(f"Error: {str(e)}", "danger")
    return render_template("customers/form.html", customer=None, action="Add")


@customers_bp.route("/<cid>/edit", methods=["GET", "POST"])
@login_required
def edit(cid):
    c = Customer.query.get_or_404(cid)
    if request.method == "POST":
        try:
            c.name = request.form["name"]
            c.email = request.form["email"]
            c.phone = request.form["phone"]
            c.nationality = request.form.get("nationality", "Indian")
            c.address = request.form.get("address", "")
            c.passport = request.form.get("passport", "")
            c.dob = request.form.get("dob", "")
            c.notes = request.form.get("notes", "")
            db.session.commit()
            flash(f"Customer '{c.name}' updated!", "success")
            return redirect(url_for("customers.index"))
        except Exception as e:
            db.session.rollback()
            flash(f"Error: {str(e)}", "danger")
    return render_template("customers/form.html", customer=c, action="Edit")


@customers_bp.route("/<cid>/delete", methods=["POST"])
@login_required
def delete(cid):
    c = Customer.query.get_or_404(cid)
    try:
        db.session.delete(c)
        db.session.commit()
        flash(f"Customer '{c.name}' deleted.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Cannot delete: {str(e)}", "danger")
    return redirect(url_for("customers.index"))


@customers_bp.route("/<cid>/detail")
@login_required
def detail(cid):
    c = Customer.query.get_or_404(cid)
    bookings = Booking.query.filter_by(customer_id=cid).order_by(Booking.created_at.desc()).all()
    return render_template("customers/detail.html", customer=c, bookings=bookings)
