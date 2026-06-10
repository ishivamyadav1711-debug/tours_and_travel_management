from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config
db = SQLAlchemy()
login_manager = LoginManager()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access SafarVerse."
    login_manager.login_message_category = "warning"
    # Register event subscribers
    from services.notification_service import NotificationService
    NotificationService.register_subscribers()
    from routes.auth import auth_bp
    from routes.dashboard import dashboard_bp
    from routes.customers import customers_bp
    from routes.packages import packages_bp
    from routes.bookings import bookings_bp
    from routes.hotels import hotels_bp
    from routes.transports import transports_bp
    from routes.payments import payments_bp
    from routes.schedules import schedules_bp
    from routes.reports import reports_bp
    from routes.api import api_bp
    from routes.notifications import notifications_bp
    from routes.guides import guides_bp
    from routes.tours import tours_bp
    from routes.guide_payments import guide_payments_bp
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(dashboard_bp, url_prefix="/")
    app.register_blueprint(customers_bp, url_prefix="/customers")
    app.register_blueprint(packages_bp, url_prefix="/packages")
    app.register_blueprint(bookings_bp, url_prefix="/bookings")
    app.register_blueprint(hotels_bp, url_prefix="/hotels")
    app.register_blueprint(transports_bp, url_prefix="/transports")
    app.register_blueprint(payments_bp, url_prefix="/payments")
    app.register_blueprint(schedules_bp, url_prefix="/schedules")
    app.register_blueprint(reports_bp, url_prefix="/reports")
    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(notifications_bp, url_prefix="/notifications")
    app.register_blueprint(guides_bp, url_prefix="/guides")
    app.register_blueprint(tours_bp, url_prefix="/tours")
    app.register_blueprint(guide_payments_bp, url_prefix="/guide_payments")
    with app.app_context():
        import models.user
        import models.customer
        import models.package
        import models.tour
        import models.guide
        import models.guide_operations
        import models.booking
        import models.hotel
        import models.transport
        import models.payment
        import models.schedule
        import models.notification
        import models.activity
        db.create_all()
        # insert default data
        _seed_data()

    @app.errorhandler(404)
    def not_found(e):
        from flask import render_template
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        from flask import render_template
        return render_template("errors/500.html"), 500

    @app.context_processor
    def inject_globals():
        return {"app_name": Config.APP_NAME, "app_version": Config.APP_VERSION}

    @app.cli.command("check-alerts")
    def check_alerts():
        """Check for upcoming trips and trigger alerts."""
        from models.booking import Booking
        from utils.events import event_bus
        from datetime import datetime, timedelta
        today = datetime.now().date()
        for days in [7, 3, 1]:
            target_date = (today + timedelta(days=days)).strftime("%Y-%m-%d")
            bookings = Booking.query.filter_by(travel_date=target_date, status="Confirmed").all()
            for b in bookings:
                event_bus.publish("trip_upcoming", booking=b, days_left=days)
                print(f"Triggered alert for Booking {b.id} departing in {days} days.")
        print("Done checking alerts.")
    return app


def _seed_data():
    from models.user import User
    from models.customer import Customer
    from models.package import Package
    from models.tour import Tour
    from models.guide import Guide, GuideDocument, GuideAvailability, GuideRating
    from models.guide_operations import GuideAssignment, GuidePayment
    from models.hotel import Hotel
    from models.transport import Transport
    from models.booking import Booking
    from models.payment import Payment
    from models.schedule import Schedule
    from models.notification import Notification
    from models.activity import ActivityLog
    from werkzeug.security import generate_password_hash
    from datetime import datetime, timedelta
    import uuid
    if User.query.count() > 0:
        return
    users = [
        User(id="USR001", username="admin", email="admin@yatraverse.com",
             password_hash=generate_password_hash("admin123"), role="Admin",
             full_name="System Administrator", is_active=True),
        User(id="USR002", username="agent1", email="agent@yatraverse.com",
             password_hash=generate_password_hash("agent123"), role="Agent",
             full_name="Raj Kumar", is_active=True),
        User(id="USR003", username="customer1", email="customer@yatraverse.com",
             password_hash=generate_password_hash("cust123"), role="Customer",
             full_name="Aarav Sharma", is_active=True),
    ]
    db.session.add_all(users)
    customers = [
        Customer(id="CUST001", name="Aarav Sharma",    email="aarav@email.com",   phone="9876543210",
                 nationality="Indian", address="Mumbai, MH",    passport="P1234567", dob="1990-05-15", loyalty_points=1200),
        Customer(id="CUST002", name="Priya Patel",     email="priya@email.com",   phone="9876543211",
                 nationality="Indian", address="Ahmedabad, GJ", passport="P2345678", dob="1992-08-22", loyalty_points=850),
        Customer(id="CUST003", name="Rohan Mehta",     email="rohan@email.com",   phone="9876543212",
                 nationality="Indian", address="Delhi, DL",     passport="P3456789", dob="1988-03-10", loyalty_points=2100),
        Customer(id="CUST004", name="Sneha Iyer",      email="sneha@email.com",   phone="9876543213",
                 nationality="Indian", address="Chennai, TN",   passport="P4567890", dob="1995-11-30", loyalty_points=500),
        Customer(id="CUST005", name="Vikram Singh",    email="vikram@email.com",  phone="9876543214",
                 nationality="Indian", address="Jaipur, RJ",    passport="P5678901", dob="1985-07-18", loyalty_points=3400),
        Customer(id="CUST006", name="Deepika Nair",    email="deepika@email.com", phone="9876543215",
                 nationality="Indian", address="Kochi, KL",     passport="P6789012", dob="1993-02-28", loyalty_points=750),
        Customer(id="CUST007", name="Arjun Gupta",     email="arjun@email.com",   phone="9876543216",
                 nationality="Indian", address="Pune, MH",      passport="P7890123", dob="1991-09-05", loyalty_points=1800),
        Customer(id="CUST008", name="Kavya Reddy",     email="kavya@email.com",   phone="9876543217",
                 nationality="Indian", address="Hyderabad, TS", passport="P8901234", dob="1994-04-12", loyalty_points=620),
        Customer(id="CUST009", name="Ananya Joshi",    email="ananya@email.com",  phone="9876543218",
                 nationality="Indian", address="Bangalore, KA", passport="P9012345", dob="1996-12-05", loyalty_points=340),
        Customer(id="CUST010", name="Karan Malhotra",  email="karan@email.com",   phone="9876543219",
                 nationality="Indian", address="Lucknow, UP",   passport="P0123456", dob="1989-06-20", loyalty_points=2800),
    ]
    db.session.add_all(customers)
    packages = [
        Package(id="PKG001", name="Golden Triangle Tour",   destination="Delhi-Agra-Jaipur",       duration=7,  price=25000, category="Heritage",    max_capacity=20, current_bookings=5, discount=0,    is_active=True, seasonal=False,
                description="Explore India's iconic heritage cities.", inclusions="Accommodation,Meals,Transport,Guide", image_url="https://images.unsplash.com/photo-1564507592333-c60657eea523?w=400"),
        Package(id="PKG002", name="Kerala Backwaters",      destination="Kerala",                  duration=5,  price=18000, category="Nature",      max_capacity=15, current_bookings=3, discount=10,   is_active=True, seasonal=True,
                description="Serene houseboat experience.", inclusions="Houseboat,Meals,Sightseeing", image_url="https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?w=400"),
        Package(id="PKG003", name="Goa Beach Holiday",      destination="Goa",                     duration=4,  price=12000, category="Beach",       max_capacity=25, current_bookings=8, discount=0,    is_active=True, seasonal=False,
                description="Sun, sand, and sea.", inclusions="Hotel,Breakfast,Beach Activities", image_url="https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=400"),
        Package(id="PKG004", name="Himalayan Adventure",    destination="Manali-Shimla",            duration=8,  price=35000, category="Adventure",   max_capacity=10, current_bookings=2, discount=15,   is_active=True, seasonal=True,
                description="Thrilling mountain adventure.", inclusions="Hotel,All Meals,Adventure Activities", image_url="https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=400"),
        Package(id="PKG005", name="Rajasthan Royal Tour",   destination="Rajasthan",               duration=10, price=42000, category="Heritage",    max_capacity=12, current_bookings=4, discount=0,    is_active=True, seasonal=False,
                description="Royal heritage of Rajasthan.", inclusions="Heritage Hotels,All Meals,Cultural Shows", image_url="https://images.unsplash.com/photo-1477587458883-47145ed6979c?w=400"),
        Package(id="PKG006", name="Andaman Escape",         destination="Andaman & Nicobar",       duration=6,  price=28000, category="Beach",       max_capacity=18, current_bookings=6, discount=0,    is_active=True, seasonal=False,
                description="Crystal-clear waters.", inclusions="Resort,Meals,Water Sports", image_url="https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=400"),
        Package(id="PKG007", name="South India Temple Tour", destination="Tamil Nadu & Karnataka",  duration=9,  price=32000, category="Spiritual",   max_capacity=20, current_bookings=3, discount=0,    is_active=True, seasonal=False,
                description="Ancient temples journey.", inclusions="Hotel,Meals,Guide", image_url="https://images.unsplash.com/photo-1582559839367-9e8f9ec1e79c?w=400"),
        Package(id="PKG008", name="Northeast Explorer",     destination="Meghalaya-Assam-Sikkim",  duration=12, price=48000, category="Nature",      max_capacity=8,  current_bookings=1, discount=20,   is_active=True, seasonal=True,
                description="Unexplored Northeast beauty.", inclusions="Homestay,All Meals,Transport", image_url="https://images.unsplash.com/photo-1500534314209-a25ddb2bd429?w=400"),
    ]
    db.session.add_all(packages)
    hotels = [
        Hotel(id="HTL001", name="The Grand Rajputana",    location="Jaipur",     stars=5, price_per_night=8500,
              total_rooms=100, available_rooms=35, amenities="Pool,Spa,Restaurant,Gym,WiFi"),
        Hotel(id="HTL002", name="Backwater Breeze Resort", location="Alleppey",   stars=4, price_per_night=5500,
              total_rooms=50,  available_rooms=20, amenities="Pool,Restaurant,Boat Rides,WiFi"),
        Hotel(id="HTL003", name="Sunset Beach Resort",    location="Goa",        stars=4, price_per_night=6500,
              total_rooms=80,  available_rooms=30, amenities="Pool,Beach,Bar,Restaurant,WiFi"),
        Hotel(id="HTL004", name="Snow Valley Inn",        location="Manali",     stars=3,
              price_per_night=3500,  total_rooms=40,  available_rooms=15, amenities="Restaurant,Heater,WiFi"),
        Hotel(id="HTL005", name="Taj Heritage Palace",    location="Udaipur",    stars=5, price_per_night=12000,
              total_rooms=60,  available_rooms=22, amenities="Pool,Spa,Lake View,Fine Dining"),
        Hotel(id="HTL006", name="Coral Reef Resort",      location="Port Blair", stars=4, price_per_night=7500,
              total_rooms=45,  available_rooms=18, amenities="Pool,Beach,Diving Center"),
        Hotel(id="HTL007", name="Temple View Inn",        location="Madurai",    stars=3, price_per_night=2800,
              total_rooms=60,  available_rooms=25, amenities="Restaurant,WiFi,Temple Tours"),
        Hotel(id="HTL008", name="Cloud9 Mountain Lodge",  location="Gangtok",    stars=3, price_per_night=4200,
              total_rooms=35,  available_rooms=12, amenities="Restaurant,Mountain View,WiFi"),
    ]
    db.session.add_all(hotels)
    transports = [
        Transport(id="TRN001", type="Flight", operator="Air India",       from_loc="Mumbai",    to_loc="Delhi",
                  dep_time="06:00", arr_time="08:15", price=4500,  total_seats=180, available_seats=120, vehicle_no="AI-201"),
        Transport(id="TRN002", type="Flight", operator="IndiGo",          from_loc="Delhi",     to_loc="Goa",
                  dep_time="10:30", arr_time="13:00", price=3800,  total_seats=180, available_seats=95,  vehicle_no="6E-456"),
        Transport(id="TRN003", type="Train",  operator="Indian Railways",  from_loc="Mumbai",    to_loc="Jaipur",
                  dep_time="20:00", arr_time="11:30", price=1200,  total_seats=72,  available_seats=40,  vehicle_no="12955"),
        Transport(id="TRN004", type="Bus",    operator="KSRTC",            from_loc="Bangalore", to_loc="Mysore",
                  dep_time="08:00", arr_time="11:00", price=350,   total_seats=45,  available_seats=30,  vehicle_no="KA-01-1234"),
        Transport(id="TRN005", type="Flight", operator="SpiceJet",         from_loc="Delhi",     to_loc="Manali",
                  dep_time="09:00", arr_time="10:30", price=5200,  total_seats=150, available_seats=80,  vehicle_no="SG-789"),
        Transport(id="TRN006", type="Cab",    operator="Ola Cabs",         from_loc="Agra",      to_loc="Jaipur",
                  dep_time="09:00", arr_time="14:00", price=2800,  total_seats=4,   available_seats=4,   vehicle_no="UP-80-AB-1234"),
        Transport(id="TRN007", type="Train",  operator="Indian Railways",  from_loc="Chennai",   to_loc="Madurai",
                  dep_time="07:00", arr_time="12:30", price=800,   total_seats=72,  available_seats=55,  vehicle_no="12637"),
        Transport(id="TRN008", type="Flight", operator="Vistara",          from_loc="Kolkata",   to_loc="Port Blair",
                  dep_time="08:30", arr_time="10:45", price=6800,  total_seats=180, available_seats=110, vehicle_no="UK-891"),
    ]
    db.session.add_all(transports)
    now = datetime.now()
    bookings = [
        Booking(id="BKG001", customer_id="CUST001", package_id="PKG001", hotel_id="HTL001", transport_id="TRN003",
                travel_date=(now + timedelta(days=15)).strftime("%Y-%m-%d"), return_date=(now + timedelta(days=22)).strftime("%Y-%m-%d"),
                persons=2, amount=52400, status="Confirmed", booking_date=now.strftime("%Y-%m-%d")),
        Booking(id="BKG002", customer_id="CUST002", package_id="PKG002", hotel_id="HTL002", transport_id="TRN001",
                travel_date=(now + timedelta(days=30)).strftime("%Y-%m-%d"), return_date=(now + timedelta(days=35)).strftime("%Y-%m-%d"),
                persons=2, amount=37000, status="Confirmed", booking_date=now.strftime("%Y-%m-%d")),
        Booking(id="BKG003", customer_id="CUST003", package_id="PKG003", hotel_id="HTL003", transport_id="TRN002",
                travel_date=(now + timedelta(days=10)).strftime("%Y-%m-%d"), return_date=(now + timedelta(days=14)).strftime("%Y-%m-%d"),
                persons=4, amount=52000, status="Pending", booking_date=now.strftime("%Y-%m-%d")),
        Booking(id="BKG004", customer_id="CUST004", package_id="PKG005", hotel_id="HTL005", transport_id="TRN006",
                travel_date=(now + timedelta(days=45)).strftime("%Y-%m-%d"), return_date=(now + timedelta(days=55)).strftime("%Y-%m-%d"),
                persons=2, amount=87600, status="Confirmed", booking_date=(now - timedelta(days=2)).strftime("%Y-%m-%d")),
        Booking(id="BKG005", customer_id="CUST005", package_id="PKG004", hotel_id="HTL004", transport_id="TRN005",
                travel_date=(now + timedelta(days=20)).strftime("%Y-%m-%d"), return_date=(now + timedelta(days=28)).strftime("%Y-%m-%d"),
                persons=3, amount=106800, status="Confirmed", booking_date=(now - timedelta(days=3)).strftime("%Y-%m-%d")),
        Booking(id="BKG006", customer_id="CUST006", package_id="PKG006", hotel_id="HTL006", transport_id="TRN008",
                travel_date=(now - timedelta(days=10)).strftime("%Y-%m-%d"), return_date=(now - timedelta(days=4)).strftime("%Y-%m-%d"),
                persons=2, amount=58600, status="Completed", booking_date=(now - timedelta(days=15)).strftime("%Y-%m-%d")),
        Booking(id="BKG007", customer_id="CUST007", package_id="PKG007", hotel_id="HTL007", transport_id="TRN007",
                travel_date=(now - timedelta(days=5)).strftime("%Y-%m-%d"), return_date=(now + timedelta(days=4)).strftime("%Y-%m-%d"),
                persons=2, amount=67600, status="Cancelled", booking_date=(now - timedelta(days=10)).strftime("%Y-%m-%d")),
        Booking(id="BKG008", customer_id="CUST008", package_id="PKG008", hotel_id="HTL008", transport_id="TRN001",
                travel_date=(now + timedelta(days=60)).strftime("%Y-%m-%d"), return_date=(now + timedelta(days=72)).strftime("%Y-%m-%d"),
                persons=1, amount=50400, status="Pending", booking_date=now.strftime("%Y-%m-%d")),
        Booking(id="BKG009", customer_id="CUST009", package_id="PKG001", hotel_id="HTL001", transport_id="TRN003",
                travel_date=(now + timedelta(days=25)).strftime("%Y-%m-%d"), return_date=(now + timedelta(days=32)).strftime("%Y-%m-%d"),
                persons=2, amount=52400, status="Confirmed", booking_date=(now - timedelta(days=1)).strftime("%Y-%m-%d")),
        Booking(id="BKG010", customer_id="CUST010", package_id="PKG002", hotel_id="HTL002", transport_id="TRN001",
                travel_date=(now + timedelta(days=40)).strftime("%Y-%m-%d"), return_date=(now + timedelta(days=45)).strftime("%Y-%m-%d"),
                persons=3, amount=55500, status="Pending", booking_date=now.strftime("%Y-%m-%d")),
    ]
    db.session.add_all(bookings)
    payments = [
        Payment(id="PAY001", booking_id="BKG001", customer_id="CUST001", amount=52400, discount=2620,
                tax=4716, net=54496, method="Credit Card", status="Completed", ref="TXN-001"),
        Payment(id="PAY002", booking_id="BKG002", customer_id="CUST002", amount=37000, discount=3700,
                tax=3330, net=36630, method="UPI",         status="Completed", ref="TXN-002"),
        Payment(id="PAY003", booking_id="BKG003", customer_id="CUST003", amount=52000, discount=0,
                tax=4680, net=56680, method="Debit Card",  status="Pending",   ref="TXN-003"),
        Payment(id="PAY004", booking_id="BKG004", customer_id="CUST004", amount=87600, discount=4380,
                tax=7884, net=91104, method="Net Banking",  status="Completed", ref="TXN-004"),
        Payment(id="PAY005", booking_id="BKG005", customer_id="CUST005", amount=106800, discount=16020,
                tax=9612, net=100392, method="Credit Card",  status="Completed", ref="TXN-005"),
        Payment(id="PAY006", booking_id="BKG006", customer_id="CUST006", amount=58600, discount=0,
                tax=5274, net=63874, method="Cash",         status="Completed", ref="TXN-006"),
        Payment(id="PAY007", booking_id="BKG007", customer_id="CUST007", amount=67600, discount=0,    tax=0,
                net=0,     method="UPI",          status="Refunded",  ref="TXN-007", refund_amount=67600),
        Payment(id="PAY008", booking_id="BKG008", customer_id="CUST008", amount=50400, discount=10080,
                tax=4536, net=44856, method="Credit Card",  status="Pending",   ref="TXN-008"),
    ]
    db.session.add_all(payments)
    schedules = [
        Schedule(id="SCH001", booking_id="BKG001", title="Golden Triangle Itinerary",
                 dep_date=(now + timedelta(days=15)).strftime("%Y-%m-%d"), dep_from="Mumbai",
                 arr_at="Delhi", return_date=(now + timedelta(days=22)).strftime("%Y-%m-%d"),
                 guide="Rajesh Kumar", guide_contact="9812345678", status="Scheduled",
                 activities="Day 1: Delhi Arrival | Day 2-3: Agra Taj Mahal | Day 4-6: Jaipur | Day 7: Departure"),
        Schedule(id="SCH002", booking_id="BKG002", title="Kerala Backwaters Itinerary",
                 dep_date=(now + timedelta(days=30)).strftime("%Y-%m-%d"), dep_from="Ahmedabad",
                 arr_at="Kochi", return_date=(now + timedelta(days=35)).strftime("%Y-%m-%d"),
                 guide="Suresh Nair", guide_contact="9823456789", status="Scheduled",
                 activities="Day 1: Kochi Arrival | Day 2: Fort Kochi | Day 3-4: Alleppey Houseboat | Day 5: Departure"),
        Schedule(id="SCH003", booking_id="BKG006", title="Andaman Expedition",
                 dep_date=(now - timedelta(days=10)).strftime("%Y-%m-%d"), dep_from="Kochi",
                 arr_at="Port Blair", return_date=(now - timedelta(days=4)).strftime("%Y-%m-%d"),
                 guide="Anand Pillai", guide_contact="9834567890", status="Completed",
                 activities="Day 1: Port Blair | Day 2-3: Havelock Island | Day 4-5: Neil Island | Day 6: Departure"),
    ]
    db.session.add_all(schedules)
    db.session.commit()
