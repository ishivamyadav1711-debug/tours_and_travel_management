from app import create_app, db
from models.tour import Tour
from models.guide import Guide
from models.booking import Booking
from models.customer import Customer
from models.package import Package
import random
from datetime import datetime, timedelta


def seed():
    app = create_app()
    with app.app_context():
        # Make sure we have a customer
        customer = Customer.query.first()
        if not customer:
            customer = Customer(name="John Doe", email="john@example.com", mobile="1234567890")
            db.session.add(customer)
            db.session.commit()
        # Get packages
        packages = Package.query.all()
        if not packages:
            p1 = Package(id="PKG01", name="Goa Beach", destination="Goa", duration=4, price=15000)
            p2 = Package(id="PKG02", name="Kerala Backwaters", destination="Kerala", duration=5, price=20000)
            db.session.add_all([p1, p2])
            db.session.commit()
            packages = [p1, p2]
        # Add dummy Guides
        if Guide.query.count() == 0:
            g1 = Guide(full_name="Rajesh Kumar", mobile="9876543210", email="rajesh@yatraverse.com",
                       city="Goa", state="Goa", languages="English, Hindi", experience_years=5, status="Active")
            g2 = Guide(full_name="Anita Sharma", mobile="8765432109", email="anita@yatraverse.com", city="Kochi",
                       state="Kerala", languages="English, Malayalam", experience_years=3, status="Active")
            db.session.add_all([g1, g2])
            db.session.commit()
        # Add dummy Tours
        if Tour.query.count() == 0:
            today = datetime.now()
            t1 = Tour(package_id=packages[0].id, destination=packages[0].destination, departure_date=(today + timedelta(days=5)).strftime(
                "%Y-%m-%d"), return_date=(today + timedelta(days=9)).strftime("%Y-%m-%d"), capacity=20, occupied_seats=15, status="Open")
            t2 = Tour(package_id=packages[1].id, destination=packages[1].destination, departure_date=(today + timedelta(days=10)).strftime(
                "%Y-%m-%d"), return_date=(today + timedelta(days=15)).strftime("%Y-%m-%d"), capacity=15, occupied_seats=15, status="Fully Booked")
            t3 = Tour(package_id=packages[0].id, destination=packages[0].destination, departure_date=(today + timedelta(days=2)).strftime(
                "%Y-%m-%d"), return_date=(today + timedelta(days=6)).strftime("%Y-%m-%d"), capacity=25, occupied_seats=5, status="Open")
            db.session.add_all([t1, t2, t3])
            db.session.commit()
        # Add dummy Bookings
        if Booking.query.count() == 0:
            today_str = datetime.now().strftime("%Y-%m-%d")
            tours = Tour.query.all()
            for i in range(10):
                t = random.choice(tours)
                b = Booking(
                    id=f"BKG{random.randint(1000, 9999)}",
                    customer_id=customer.id,
                    package_id=t.package_id,
                    tour_id=t.id,
                    travel_date=t.departure_date,
                    return_date=t.return_date,
                    persons=random.randint(1, 4),
                    amount=random.randint(10000, 50000),
                    status=random.choice(["Confirmed", "Pending", "Completed", "Cancelled"]),
                    booking_date=today_str
                )
                db.session.add(b)
            db.session.commit()
        print("Dummy data seeded successfully!")


if __name__ == "__main__":
    seed()
