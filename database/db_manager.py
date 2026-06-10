import sqlite3
import os
import uuid
import random
from datetime import datetime, timedelta
from typing import Any, Optional
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "travel_management.db")


class DatabaseManager:
    _instance: Optional["DatabaseManager"] = None

    def __new__(cls, db_path: str = DB_PATH):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, db_path: str = DB_PATH):
        if self._initialized:
            return
        self.db_path = db_path
        self.connection: Optional[sqlite3.Connection] = None
        self._connect()
        self._create_tables()
        self._create_indexes()
        self._seed_sample_data()
        self._initialized = True

    def _connect(self) -> None:
        self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.connection.execute("PRAGMA journal_mode = WAL")

    def get_connection(self) -> sqlite3.Connection:
        try:
            self.connection.execute("SELECT 1")
        except Exception:
            self._connect()
        return self.connection

    def close(self) -> None:
        if self.connection:
            self.connection.close()
            self.connection = None
            DatabaseManager._instance = None

    def _create_tables(self) -> None:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.executescript("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id     TEXT PRIMARY KEY,
            name            TEXT NOT NULL,
            email           TEXT UNIQUE NOT NULL,
            mobile_number   TEXT NOT NULL,
            address         TEXT,
            passport_no     TEXT,
            nationality     TEXT DEFAULT 'Indian',
            date_of_birth   TEXT,
            created_at      TEXT DEFAULT (datetime('now')),
            updated_at      TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS packages (
            package_id      TEXT PRIMARY KEY,
            package_name    TEXT NOT NULL,
            destination     TEXT NOT NULL,
            duration_days   INTEGER NOT NULL,
            price           REAL NOT NULL,
            description     TEXT,
            inclusions      TEXT,
            max_capacity    INTEGER DEFAULT 20,
            current_bookings INTEGER DEFAULT 0,
            category        TEXT DEFAULT 'Standard',
            is_active       INTEGER DEFAULT 1,
            seasonal_offer  INTEGER DEFAULT 0,
            discount_pct    REAL DEFAULT 0.0,
            created_at      TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS hotels (
            hotel_id        TEXT PRIMARY KEY,
            hotel_name      TEXT NOT NULL,
            location        TEXT NOT NULL,
            star_rating     INTEGER DEFAULT 3,
            room_types      TEXT,
            price_per_night REAL NOT NULL,
            total_rooms     INTEGER DEFAULT 50,
            available_rooms INTEGER DEFAULT 50,
            amenities       TEXT,
            contact_email   TEXT,
            contact_phone   TEXT,
            created_at      TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS transports (
            transport_id    TEXT PRIMARY KEY,
            transport_type  TEXT NOT NULL,
            operator        TEXT NOT NULL,
            route_from      TEXT NOT NULL,
            route_to        TEXT NOT NULL,
            departure_time  TEXT,
            arrival_time    TEXT,
            price           REAL NOT NULL,
            total_seats     INTEGER DEFAULT 40,
            available_seats INTEGER DEFAULT 40,
            vehicle_no      TEXT,
            created_at      TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS bookings (
            booking_id      TEXT PRIMARY KEY,
            customer_id     TEXT NOT NULL,
            package_id      TEXT,
            hotel_id        TEXT,
            transport_id    TEXT,
            booking_date    TEXT DEFAULT (datetime('now')),
            travel_date     TEXT NOT NULL,
            return_date     TEXT,
            num_persons     INTEGER DEFAULT 1,
            total_amount    REAL NOT NULL,
            status          TEXT DEFAULT 'Pending',
            notes           TEXT,
            created_at      TEXT DEFAULT (datetime('now')),
            updated_at      TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (customer_id)  REFERENCES customers(customer_id) ON DELETE CASCADE,
            FOREIGN KEY (package_id)   REFERENCES packages(package_id)   ON DELETE SET NULL,
            FOREIGN KEY (hotel_id)     REFERENCES hotels(hotel_id)        ON DELETE SET NULL,
            FOREIGN KEY (transport_id) REFERENCES transports(transport_id) ON DELETE SET NULL
        );
        CREATE TABLE IF NOT EXISTS payments (
            payment_id      TEXT PRIMARY KEY,
            booking_id      TEXT NOT NULL,
            customer_id     TEXT NOT NULL,
            amount          REAL NOT NULL,
            tax_amount      REAL DEFAULT 0.0,
            discount_amount REAL DEFAULT 0.0,
            net_amount      REAL NOT NULL,
            payment_method  TEXT DEFAULT 'Cash',
            payment_status  TEXT DEFAULT 'Pending',
            transaction_ref TEXT,
            payment_date    TEXT DEFAULT (datetime('now')),
            refund_amount   REAL DEFAULT 0.0,
            refund_date     TEXT,
            notes           TEXT,
            FOREIGN KEY (booking_id)  REFERENCES bookings(booking_id)   ON DELETE CASCADE,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)  ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS schedules (
            schedule_id     TEXT PRIMARY KEY,
            booking_id      TEXT NOT NULL,
            itinerary_title TEXT NOT NULL,
            departure_date  TEXT NOT NULL,
            departure_from  TEXT NOT NULL,
            arrival_date    TEXT,
            arrival_at      TEXT,
            return_date     TEXT,
            activities      TEXT,
            guide_name      TEXT,
            guide_contact   TEXT,
            status          TEXT DEFAULT 'Scheduled',
            notes           TEXT,
            created_at      TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (booking_id) REFERENCES bookings(booking_id) ON DELETE CASCADE
        );
        """)
        conn.commit()

    def _create_indexes(self) -> None:
        conn = self.get_connection()
        cursor = conn.cursor()
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_customers_email    ON customers(email)",
            "CREATE INDEX IF NOT EXISTS idx_bookings_customer  ON bookings(customer_id)",
            "CREATE INDEX IF NOT EXISTS idx_bookings_status    ON bookings(status)",
            "CREATE INDEX IF NOT EXISTS idx_payments_booking   ON payments(booking_id)",
            "CREATE INDEX IF NOT EXISTS idx_schedules_booking  ON schedules(booking_id)",
        ]
        for idx in indexes:
            cursor.execute(idx)
        conn.commit()

    def _seed_sample_data(self) -> None:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM customers")
        if cursor.fetchone()[0] > 0:
            return
        customers = [
            ("CUST001", "Aarav Sharma",    "aarav.sharma@email.com",
             "9876543210", "Mumbai, MH",       "P1234567", "Indian", "1990-05-15"),
            ("CUST002", "Priya Patel",     "priya.patel@email.com",    "9876543211",
             "Ahmedabad, GJ",    "P2345678", "Indian", "1992-08-22"),
            ("CUST003", "Rohan Mehta",     "rohan.mehta@email.com",    "9876543212",
             "Delhi, DL",        "P3456789", "Indian", "1988-03-10"),
            ("CUST004", "Sneha Iyer",      "sneha.iyer@email.com",     "9876543213",
             "Chennai, TN",      "P4567890", "Indian", "1995-11-30"),
            ("CUST005", "Vikram Singh",    "vikram.singh@email.com",
             "9876543214", "Jaipur, RJ",       "P5678901", "Indian", "1985-07-18"),
            ("CUST006", "Deepika Nair",    "deepika.nair@email.com",
             "9876543215", "Kochi, KL",        "P6789012", "Indian", "1993-02-28"),
            ("CUST007", "Arjun Gupta",     "arjun.gupta@email.com",    "9876543216",
             "Pune, MH",         "P7890123", "Indian", "1991-09-05"),
            ("CUST008", "Kavya Reddy",     "kavya.reddy@email.com",    "9876543217",
             "Hyderabad, TS",    "P8901234", "Indian", "1994-04-12"),
        ]
        cursor.executemany(
            "INSERT INTO customers (customer_id,name,email,mobile_number,address,passport_no,nationality,date_of_birth) VALUES (?,?,?,?,?,?,?,?)",
            customers
        )
        packages = [
            ("PKG001", "Golden Triangle Tour",  "Delhi-Agra-Jaipur",        7,  25000.0, "Explore the iconic triangle of North India",
             "Accommodation,Meals,Transport,Guide",       20, 5, "Heritage",    1, 0, 0.0),
            ("PKG002", "Kerala Backwaters",     "Kerala",                   5,  18000.0, "Serene houseboat experience in God's Own Country",
             "Houseboat Stay,Meals,Sightseeing",        15, 3, "Nature",      1, 1, 10.0),
            ("PKG003", "Goa Beach Holiday",     "Goa",                      4,  12000.0, "Sun, sand, and sea at India's party capital",
             "Hotel Stay,Breakfast,Beach Activities",    25, 8, "Beach",       1, 0, 0.0),
            ("PKG004", "Himalayan Adventure",   "Manali-Shimla",            8,  35000.0, "Thrilling mountain adventure with skiing",
             "Hotel Stay,All Meals,Adventure Activities", 10, 2, "Adventure",   1, 1, 15.0),
            ("PKG005", "Rajasthan Royal Tour",  "Rajasthan",               10,  42000.0, "Experience the royal heritage of Rajasthan",
             "Heritage Hotels,All Meals,Cultural Shows",  12, 4, "Heritage",    1, 0, 0.0),
            ("PKG006", "Andaman Island Escape", "Andaman & Nicobar",        6,  28000.0, "Crystal-clear waters and exotic marine life",
             "Resort Stay,Meals,Water Sports",           18, 6, "Beach",       1, 0, 0.0),
            ("PKG007", "South India Temple Tour", "Tamil Nadu & Karnataka",   9,  32000.0,
             "Spiritual journey through ancient temples", "Hotel Stay,Meals,Guide",                   20, 3, "Spiritual",   1, 0, 0.0),
            ("PKG008", "Northeast Explorer",    "Meghalaya-Assam-Sikkim",   12, 48000.0,
             "Discover the unexplored beauty of Northeast India", "Homestay,All Meals,Transport",        8,  1, "Nature",      1, 1, 20.0),
        ]
        cursor.executemany(
            "INSERT INTO packages (package_id,package_name,destination,duration_days,price,description,inclusions,max_capacity,current_bookings,category,is_active,seasonal_offer,discount_pct) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            packages
        )
        hotels = [
            ("HTL001", "The Grand Rajputana",    "Jaipur",          5, "Deluxe,Suite,Presidential", 8500.0,
             100, 35, "Pool,Spa,Restaurant,Gym,WiFi",         "grand@rajputana.com",  "0141-4567890"),
            ("HTL002", "Backwater Breeze Resort", "Alleppey",        4, "Standard,Deluxe,Houseboat", 5500.0,
             50, 20, "Pool,Restaurant,Boat Rides,WiFi",      "info@backwaterbreeze.com", "0477-2345678"),
            ("HTL003", "Sunset Beach Resort",    "Goa",             4, "Standard,Deluxe,Villa",     6500.0,
             80, 30, "Pool,Beach Access,Bar,Restaurant,WiFi", "sunset@goaresort.com", "0832-3456789"),
            ("HTL004", "Snow Valley Inn",        "Manali",          3, "Standard,Deluxe",           3500.0,
             40, 15, "Restaurant,Heater,WiFi,Trekking Guide", "snowvalley@manali.com", "01902-234567"),
            ("HTL005", "Taj Heritage Palace",    "Udaipur",         5, "Deluxe,Suite,Royal Suite",  12000.0,
             60, 22, "Pool,Spa,Lake View,Fine Dining,WiFi",  "tajpalace@udaipur.com", "0294-5678901"),
            ("HTL006", "Coral Reef Resort",      "Port Blair",      4, "Standard,Deluxe,Beach Hut", 7500.0,
             45, 18, "Pool,Beach,Diving Center,Restaurant",  "coral@andaman.com",   "03192-234567"),
            ("HTL007", "Temple View Inn",        "Madurai",         3, "Standard,Deluxe",           2800.0,
             60, 25, "Restaurant,WiFi,Temple Tours",          "templeview@madurai.com", "0452-345678"),
            ("HTL008", "Cloud9 Mountain Lodge",  "Gangtok",         3, "Standard,Deluxe,Cottage",   4200.0,
             35, 12, "Restaurant,Mountain View,WiFi,Trekking", "cloud9@gangtok.com",  "03592-234567"),
        ]
        cursor.executemany(
            "INSERT INTO hotels (hotel_id,hotel_name,location,star_rating,room_types,price_per_night,total_rooms,available_rooms,amenities,contact_email,contact_phone) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            hotels
        )
        transports = [
            ("TRN001", "Flight", "Air India",       "Mumbai",    "Delhi",      "06:00", "08:15", 4500.0,  180, 120, "AI-201"),
            ("TRN002", "Flight", "IndiGo",          "Delhi",     "Goa",        "10:30", "13:00", 3800.0,  180, 95,  "6E-456"),
            ("TRN003", "Train",  "Indian Railways",  "Mumbai",    "Jaipur",     "20:00", "11:30", 1200.0,  72,  40,  "12955"),
            ("TRN004", "Bus",    "KSRTC",            "Bangalore", "Mysore",
             "08:00", "11:00", 350.0,   45,  30,  "KA-01-1234"),
            ("TRN005", "Flight", "SpiceJet",        "Delhi",     "Manali",     "09:00", "10:30", 5200.0,  150, 80,  "SG-789"),
            ("TRN006", "Cab",    "Ola Cabs",        "Agra",      "Jaipur",
             "09:00", "14:00", 2800.0,  4,   4,   "UP-80-AB-1234"),
            ("TRN007", "Train",  "Indian Railways",  "Chennai",   "Madurai",    "07:00", "12:30", 800.0,   72,  55,  "12637"),
            ("TRN008", "Flight", "Vistara",         "Kolkata",   "Port Blair",  "08:30", "10:45", 6800.0,  180, 110, "UK-891"),
        ]
        cursor.executemany(
            "INSERT INTO transports (transport_id,transport_type,operator,route_from,route_to,departure_time,arrival_time,price,total_seats,available_seats,vehicle_no) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            transports
        )
        today = datetime.now()
        bookings = [
            ("BKG001", "CUST001", "PKG001", "HTL001", "TRN003", (today + timedelta(days=15)).strftime("%Y-%m-%d"),
             (today + timedelta(days=22)).strftime("%Y-%m-%d"), 2, 52400.0, "Confirmed"),
            ("BKG002", "CUST002", "PKG002", "HTL002", "TRN001", (today + timedelta(days=30)).strftime("%Y-%m-%d"),
             (today + timedelta(days=35)).strftime("%Y-%m-%d"), 2, 37000.0, "Confirmed"),
            ("BKG003", "CUST003", "PKG003", "HTL003", "TRN002", (today + timedelta(days=10)).strftime("%Y-%m-%d"),
             (today + timedelta(days=14)).strftime("%Y-%m-%d"), 4, 52000.0, "Pending"),
            ("BKG004", "CUST004", "PKG005", "HTL005", "TRN006", (today + timedelta(days=45)).strftime("%Y-%m-%d"),
             (today + timedelta(days=55)).strftime("%Y-%m-%d"), 2, 87600.0, "Confirmed"),
            ("BKG005", "CUST005", "PKG004", "HTL004", "TRN005", (today + timedelta(days=20)).strftime("%Y-%m-%d"),
             (today + timedelta(days=28)).strftime("%Y-%m-%d"), 3, 106800.0, "Confirmed"),
            ("BKG006", "CUST006", "PKG006", "HTL006", "TRN008", (today - timedelta(days=10)).strftime("%Y-%m-%d"),
             (today - timedelta(days=4)).strftime("%Y-%m-%d"),  2, 58600.0, "Completed"),
            ("BKG007", "CUST007", "PKG007", "HTL007", "TRN007", (today - timedelta(days=5)).strftime("%Y-%m-%d"),
             (today + timedelta(days=4)).strftime("%Y-%m-%d"),  2, 67600.0, "Cancelled"),
            ("BKG008", "CUST008", "PKG008", "HTL008", "TRN001", (today + timedelta(days=60)).strftime("%Y-%m-%d"),
             (today + timedelta(days=72)).strftime("%Y-%m-%d"), 1, 50400.0, "Pending"),
        ]
        cursor.executemany(
            "INSERT INTO bookings (booking_id,customer_id,package_id,hotel_id,transport_id,travel_date,return_date,num_persons,total_amount,status) VALUES (?,?,?,?,?,?,?,?,?,?)",
            bookings
        )
        payments = [
            ("PAY001", "BKG001", "CUST001", 52400.0, 4716.0, 2620.0, 54496.0, "Credit Card",  "Completed", "TXN-001"),
            ("PAY002", "BKG002", "CUST002", 37000.0, 3330.0, 3700.0, 36630.0, "UPI",           "Completed", "TXN-002"),
            ("PAY003", "BKG003", "CUST003", 52000.0, 4680.0, 0.0,    56680.0, "Debit Card",   "Pending",   "TXN-003"),
            ("PAY004", "BKG004", "CUST004", 87600.0, 7884.0, 4380.0, 91104.0, "Net Banking",  "Completed", "TXN-004"),
            ("PAY005", "BKG005", "CUST005", 106800.0, 9612.0, 16020.0, 100392.0, "Credit Card",  "Completed", "TXN-005"),
            ("PAY006", "BKG006", "CUST006", 58600.0, 5274.0, 0.0,    63874.0, "Cash",          "Completed", "TXN-006"),
            ("PAY007", "BKG007", "CUST007", 67600.0, 0.0,    0.0,    0.0,     "UPI",           "Refunded",  "TXN-007"),
            ("PAY008", "BKG008", "CUST008", 50400.0, 4536.0, 10080.0, 44856.0, "Credit Card",  "Pending",   "TXN-008"),
        ]
        cursor.executemany(
            "INSERT INTO payments (payment_id,booking_id,customer_id,amount,tax_amount,discount_amount,net_amount,payment_method,payment_status,transaction_ref) VALUES (?,?,?,?,?,?,?,?,?,?)",
            payments
        )
        schedules = [
            ("SCH001", "BKG001", "Golden Triangle Itinerary",   (today + timedelta(days=15)).strftime("%Y-%m-%d"),
             "Mumbai", (today + timedelta(days=15)).strftime("%Y-%m-%d"), "Delhi",
             (today + timedelta(days=22)).strftime("%Y-%m-%d"),
             "Day 1: Delhi Arrival | Day 2-3: Agra (Taj Mahal) | Day 4-6: Jaipur | Day 7: Departure",
             "Rajesh Kumar", "9812345678", "Scheduled"),
            ("SCH002", "BKG002", "Kerala Backwaters Itinerary",  (today + timedelta(days=30)).strftime("%Y-%m-%d"),
             "Ahmedabad", (today + timedelta(days=30)).strftime("%Y-%m-%d"), "Kochi",
             (today + timedelta(days=35)).strftime("%Y-%m-%d"),
             "Day 1: Kochi Arrival | Day 2: Fort Kochi | Day 3-4: Alleppey Houseboat | Day 5: Departure",
             "Suresh Nair", "9823456789", "Scheduled"),
            ("SCH003", "BKG006", "Andaman Expedition",           (today - timedelta(days=10)).strftime("%Y-%m-%d"),
             "Kochi", (today - timedelta(days=10)).strftime("%Y-%m-%d"), "Port Blair",
             (today - timedelta(days=4)).strftime("%Y-%m-%d"),
             "Day 1: Port Blair | Day 2-3: Havelock Island | Day 4-5: Neil Island | Day 6: Departure",
             "Anand Pillai", "9834567890", "Completed"),
        ]
        cursor.executemany(
            "INSERT INTO schedules (schedule_id,booking_id,itinerary_title,departure_date,departure_from,arrival_date,arrival_at,return_date,activities,guide_name,guide_contact,status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            schedules
        )
        conn.commit()

    def execute_query(self, query: str, params: tuple = ()) -> list:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        return cursor.fetchall()

    def execute_one(self, query: str, params: tuple = ()) -> Optional[sqlite3.Row]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        return cursor.fetchone()

    def execute_write(self, query: str, params: tuple = ()) -> int:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        return cursor.lastrowid

    def execute_many(self, query: str, params_list: list) -> None:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.executemany(query, params_list)
        conn.commit()

    def get_all_customers(self, search: str = "") -> list:
        if search:
            q = "%" + search + "%"
            return self.execute_query(
                "SELECT * FROM customers WHERE name LIKE ? OR email LIKE ? OR mobile_number LIKE ? ORDER BY name",
                (q, q, q)
            )
        return self.execute_query("SELECT * FROM customers ORDER BY name")

    def get_customer_by_id(self, customer_id: str) -> Optional[sqlite3.Row]:
        return self.execute_one("SELECT * FROM customers WHERE customer_id = ?", (customer_id,))

    def add_customer(self, data: dict) -> str:
        cid = data.get("customer_id") or f"CUST{str(uuid.uuid4())[:6].upper()}"
        self.execute_write(
            "INSERT INTO customers (customer_id, name, email, mobile_number, address, passport_no, nationality, date_of_birth) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (cid, data["name"], data["email"], data["mobile_number"],
             data.get("address", ""), data.get("passport_no", ""),
             data.get("nationality", "Indian"), data.get("date_of_birth", ""))
        )
        return cid

    def update_customer(self, customer_id: str, data: dict) -> None:
        self.execute_write(
            "UPDATE customers SET name=?, email=?, mobile_number=?, address=?, passport_no=?, nationality=?, date_of_birth=? WHERE customer_id=?",
            (data["name"], data["email"], data["mobile_number"],
             data.get("address", ""), data.get("passport_no", ""),
             data.get("nationality", "Indian"), data.get("date_of_birth", ""), customer_id)
        )

    def delete_customer(self, customer_id: str) -> None:
        self.execute_write("DELETE FROM customers WHERE customer_id=?", (customer_id,))

    def get_all_packages(self, search: str = "", active_only: bool = False) -> list:
        base = "SELECT * FROM packages"
        conds, params = [], []
        if search:
            conds.append("(package_name LIKE ? OR destination LIKE ? OR category LIKE ?)")
            q = "%" + search + "%"
            params += [q, q, q]
        if active_only:
            conds.append("is_active=1")
        if conds:
            base += " WHERE " + " AND ".join(conds)
        base += " ORDER BY package_name"
        return self.execute_query(base, tuple(params))

    def get_package_by_id(self, package_id: str) -> Optional[sqlite3.Row]:
        return self.execute_one("SELECT * FROM packages WHERE package_id=?", (package_id,))

    def add_package(self, data: dict) -> str:
        pid = data.get("package_id") or f"PKG{str(uuid.uuid4())[:6].upper()}"
        self.execute_write(
            "INSERT INTO packages (package_id, package_name, destination, duration_days, price, description, inclusions, max_capacity, category, seasonal_offer, discount_pct) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (pid, data["package_name"], data["destination"], int(data["duration_days"]),
             float(data["price"]), data.get("description", ""), data.get("inclusions", ""),
             int(data.get("max_capacity", 20)), data.get("category", "Standard"),
             int(data.get("seasonal_offer", 0)), float(data.get("discount_pct", 0.0)))
        )
        return pid

    def update_package(self, package_id: str, data: dict) -> None:
        self.execute_write(
            "UPDATE packages SET package_name=?, destination=?, duration_days=?, price=?, description=?, inclusions=?, max_capacity=?, category=?, is_active=?, seasonal_offer=?, discount_pct=? WHERE package_id=?",
            (data["package_name"], data["destination"], int(data["duration_days"]),
             float(data["price"]), data.get("description", ""), data.get("inclusions", ""),
             int(data.get("max_capacity", 20)), data.get("category", "Standard"),
             int(data.get("is_active", 1)), int(data.get("seasonal_offer", 0)),
             float(data.get("discount_pct", 0.0)), package_id)
        )

    def delete_package(self, package_id: str) -> None:
        self.execute_write("DELETE FROM packages WHERE package_id=?", (package_id,))

    def get_all_hotels(self, search: str = "") -> list:
        if search:
            q = "%" + search + "%"
            return self.execute_query(
                "SELECT * FROM hotels WHERE hotel_name LIKE ? OR location LIKE ? ORDER BY hotel_name",
                (q, q)
            )
        return self.execute_query("SELECT * FROM hotels ORDER BY hotel_name")

    def get_hotel_by_id(self, hotel_id: str) -> Optional[sqlite3.Row]:
        return self.execute_one("SELECT * FROM hotels WHERE hotel_id=?", (hotel_id,))

    def add_hotel(self, data: dict) -> str:
        hid = data.get("hotel_id") or f"HTL{str(uuid.uuid4())[:6].upper()}"
        self.execute_write(
            "INSERT INTO hotels (hotel_id, hotel_name, location, star_rating, room_types, price_per_night, total_rooms, available_rooms, amenities, contact_email, contact_phone) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (hid, data["hotel_name"], data["location"], int(data.get("star_rating", 3)),
             data.get("room_types", "Standard"), float(data["price_per_night"]),
             int(data.get("total_rooms", 50)), int(data.get("available_rooms", 50)),
             data.get("amenities", ""), data.get("contact_email", ""), data.get("contact_phone", ""))
        )
        return hid

    def update_hotel(self, hotel_id: str, data: dict) -> None:
        self.execute_write(
            "UPDATE hotels SET hotel_name=?, location=?, star_rating=?, room_types=?, price_per_night=?, total_rooms=?, available_rooms=?, amenities=?, contact_email=?, contact_phone=? WHERE hotel_id=?",
            (data["hotel_name"], data["location"], int(data.get("star_rating", 3)),
             data.get("room_types", "Standard"), float(data["price_per_night"]),
             int(data.get("total_rooms", 50)), int(data.get("available_rooms", 50)),
             data.get("amenities", ""), data.get("contact_email", ""), data.get("contact_phone", ""),
             hotel_id)
        )

    def delete_hotel(self, hotel_id: str) -> None:
        self.execute_write("DELETE FROM hotels WHERE hotel_id=?", (hotel_id,))

    def get_all_transports(self, search: str = "") -> list:
        if search:
            q = "%" + search + "%"
            return self.execute_query(
                "SELECT * FROM transports WHERE transport_type LIKE ? OR operator LIKE ? OR route_from LIKE ? OR route_to LIKE ? ORDER BY transport_type",
                (q, q, q, q)
            )
        return self.execute_query("SELECT * FROM transports ORDER BY transport_type")

    def get_transport_by_id(self, transport_id: str) -> Optional[sqlite3.Row]:
        return self.execute_one("SELECT * FROM transports WHERE transport_id=?", (transport_id,))

    def add_transport(self, data: dict) -> str:
        tid = data.get("transport_id") or f"TRN{str(uuid.uuid4())[:6].upper()}"
        self.execute_write(
            "INSERT INTO transports (transport_id, transport_type, operator, route_from, route_to, departure_time, arrival_time, price, total_seats, available_seats, vehicle_number) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (tid, data["transport_type"], data["operator"], data["route_from"], data["route_to"],
             data.get("departure_time", ""), data.get("arrival_time", ""), float(data["price"]),
             int(data.get("total_seats", 40)), int(data.get("available_seats", 40)),
             data.get("vehicle_no", ""))
        )
        return tid

    def update_transport(self, transport_id: str, data: dict) -> None:
        self.execute_write(
            "UPDATE transports SET transport_type=?, operator=?, route_from=?, route_to=?, departure_time=?, arrival_time=?, price=?, total_seats=?, available_seats=?, vehicle_number=? WHERE transport_id=?",
            (data["transport_type"], data["operator"], data["route_from"], data["route_to"],
             data.get("departure_time", ""), data.get("arrival_time", ""), float(data["price"]),
             int(data.get("total_seats", 40)), int(data.get("available_seats", 40)),
             data.get("vehicle_no", ""), transport_id)
        )

    def delete_transport(self, transport_id: str) -> None:
        self.execute_write("DELETE FROM transports WHERE transport_id=?", (transport_id,))

    def get_all_bookings(self, search: str = "", status: str = "") -> list:
        base = """
            SELECT b.*, c.name AS customer_name, p.package_name, h.hotel_name, t.transport_type
            FROM bookings b
            LEFT JOIN customers  c ON b.customer_id  = c.customer_id
            LEFT JOIN packages   p ON b.package_id   = p.package_id
            LEFT JOIN hotels     h ON b.hotel_id     = h.hotel_id
            LEFT JOIN transports t ON b.transport_id = t.transport_id
        """
        conds, params = [], []
        if search:
            q = "%" + search + "%"
            conds.append("(c.name LIKE ? OR b.booking_id LIKE ?)")
            params += [q, q]
        if status:
            conds.append("b.status=?")
            params.append(status)
        if conds:
            base += " WHERE " + " AND ".join(conds)
        base += " ORDER BY b.booking_date DESC"
        return self.execute_query(base, tuple(params))

    def get_booking_by_id(self, booking_id: str) -> Optional[sqlite3.Row]:
        return self.execute_one(
            "SELECT * FROM bookings WHERE customer_id LIKE ? OR package_id LIKE ? ORDER BY booking_date DESC",
            (booking_id,)
        )

    def get_bookings_by_customer(self, customer_id: str) -> list:
        return self.execute_query(
            "SELECT * FROM bookings WHERE booking_date >= ? AND booking_date <= ? ORDER BY booking_date DESC",
            (customer_id,)
        )

    def add_booking(self, data: dict) -> str:
        bid = data.get("booking_id") or f"BKG{str(uuid.uuid4())[:6].upper()}"
        self.execute_write(
            "INSERT INTO bookings (booking_id, customer_id, package_id, hotel_id, transport_id, number_of_persons, total_amount, status, special_requests, booking_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (bid, data["customer_id"], data.get("package_id"), data.get("hotel_id"),
             data.get("transport_id"), data["travel_date"], data.get("return_date", ""),
             int(data.get("num_persons", 1)), float(data["total_amount"]),
             data.get("status", "Pending"), data.get("notes", ""))
        )
        return bid

    def update_booking(self, booking_id: str, data: dict) -> None:
        self.execute_write(
            "UPDATE bookings SET customer_id=?, package_id=?, hotel_id=?, transport_id=?, number_of_persons=?, total_amount=?, status=?, special_requests=? WHERE booking_id=?",
            (data["customer_id"], data.get("package_id"), data.get("hotel_id"),
             data.get("transport_id"), data["travel_date"], data.get("return_date", ""),
             int(data.get("num_persons", 1)), float(data["total_amount"]),
             data.get("status", "Pending"), data.get("notes", ""), booking_id)
        )

    def delete_booking(self, booking_id: str) -> None:
        self.execute_write("DELETE FROM bookings WHERE booking_id=?", (booking_id,))

    def get_all_payments(self, search: str = "") -> list:
        base = """
            SELECT pay.*, c.name AS customer_name, b.travel_date
            FROM payments pay
            LEFT JOIN customers c ON pay.customer_id = c.customer_id
            LEFT JOIN bookings  b ON pay.booking_id  = b.booking_id
        """
        if search:
            q = "%" + search + "%"
            base += " WHERE (c.name LIKE ? OR pay.payment_id LIKE ? OR pay.booking_id LIKE ?)"
            return self.execute_query(base + " ORDER BY pay.payment_date DESC", (q, q, q))
        return self.execute_query(base + " ORDER BY pay.payment_date DESC")

    def get_payment_by_booking(self, booking_id: str) -> Optional[sqlite3.Row]:
        return self.execute_one("SELECT * FROM payments WHERE booking_id=?", (booking_id,))

    def add_payment(self, data: dict) -> str:
        pid = data.get("payment_id") or f"PAY{str(uuid.uuid4())[:6].upper()}"
        self.execute_write(
            "INSERT INTO payments (payment_id, booking_id, customer_id, amount, net_amount, tax_amount, discount_amount, payment_method, payment_status, transaction_ref, payment_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (pid, data["booking_id"], data["customer_id"],
             float(data["amount"]), float(data.get("tax_amount", 0)),
             float(data.get("discount_amount", 0)), float(data["net_amount"]),
             data.get("payment_method", "Cash"), data.get("payment_status", "Pending"),
             data.get("transaction_ref", ""), data.get("notes", ""))
        )
        return pid

    def update_payment(self, payment_id: str, data: dict) -> None:
        self.execute_write(
            "UPDATE payments SET amount=?, tax_amount=?, discount_amount=?, net_amount=?, payment_method=?, payment_status=?, transaction_ref=?, notes=? WHERE payment_id=?",
            (float(data["amount"]), float(data.get("tax_amount", 0)),
             float(data.get("discount_amount", 0)), float(data["net_amount"]),
             data.get("payment_method", "Cash"), data.get("payment_status", "Pending"),
             data.get("transaction_ref", ""), data.get("notes", ""), payment_id)
        )

    def process_refund(self, payment_id: str, refund_amount: float) -> None:
        self.execute_write(
            "UPDATE payments SET payment_status='Refunded', refund_amount=? WHERE payment_id=?",
            (refund_amount, payment_id)
        )

    def delete_payment(self, payment_id: str) -> None:
        self.execute_write("DELETE FROM payments WHERE payment_id=?", (payment_id,))

    def get_all_schedules(self, search: str = "") -> list:
        base = """
            SELECT s.*, c.name AS customer_name
            FROM schedules s
            LEFT JOIN bookings  b ON s.booking_id  = b.booking_id
            LEFT JOIN customers c ON b.customer_id = c.customer_id
        """
        if search:
            q = "%" + search + "%"
            base += " WHERE (s.itinerary_title LIKE ? OR c.name LIKE ? OR s.departure_from LIKE ?)"
            return self.execute_query(base + " ORDER BY s.departure_date DESC", (q, q, q))
        return self.execute_query(base + " ORDER BY s.departure_date DESC")

    def get_schedule_by_id(self, schedule_id: str) -> Optional[sqlite3.Row]:
        return self.execute_one("SELECT * FROM schedules WHERE schedule_id=?", (schedule_id,))

    def add_schedule(self, data: dict) -> str:
        sid = data.get("schedule_id") or f"SCH{str(uuid.uuid4())[:6].upper()}"
        self.execute_write(
            "INSERT INTO schedules (schedule_id, booking_id, itinerary_details, guide_assigned, transport_details, hotel_details, start_date, end_date, schedule_status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (sid, data["booking_id"], data["itinerary_title"], data["departure_date"],
             data["departure_from"], data.get("arrival_date", ""), data.get("arrival_at", ""),
             data.get("return_date", ""), data.get("activities", ""), data.get("guide_name", ""),
             data.get("guide_contact", ""), data.get("status", "Scheduled"), data.get("notes", ""))
        )
        return sid

    def update_schedule(self, schedule_id: str, data: dict) -> None:
        self.execute_write(
            "UPDATE schedules SET itinerary_details=?, guide_assigned=?, transport_details=?, hotel_details=?, start_date=?, end_date=?, schedule_status=? WHERE schedule_id=?",
            (data["booking_id"], data["itinerary_title"], data["departure_date"],
             data["departure_from"], data.get("arrival_date", ""), data.get("arrival_at", ""),
             data.get("return_date", ""), data.get("activities", ""), data.get("guide_name", ""),
             data.get("guide_contact", ""), data.get("status", "Scheduled"),
             data.get("notes", ""), schedule_id)
        )

    def delete_schedule(self, schedule_id: str) -> None:
        self.execute_write("DELETE FROM schedules WHERE schedule_id=?", (schedule_id,))

    def get_dashboard_stats(self) -> dict:
        stats = {}
        stats["total_customers"] = self.execute_one("SELECT COUNT(*) FROM customers")[0]
        stats["total_packages"] = self.execute_one("SELECT COUNT(*) FROM packages WHERE is_active=1")[0]
        stats["total_bookings"] = self.execute_one("SELECT COUNT(*) FROM bookings")[0]
        stats["confirmed"] = self.execute_one("SELECT COUNT(*) FROM bookings WHERE status='Confirmed'")[0]
        stats["pending"] = self.execute_one("SELECT COUNT(*) FROM bookings WHERE status='Pending'")[0]
        stats["cancelled"] = self.execute_one("SELECT COUNT(*) FROM bookings WHERE status='Cancelled'")[0]
        stats["completed"] = self.execute_one("SELECT COUNT(*) FROM bookings WHERE status='Completed'")[0]
        row = self.execute_one("SELECT SUM(net_amount) FROM payments WHERE payment_status IN ('Completed','Paid')")
        stats["total_revenue"] = row[0] or 0.0
        stats["total_hotels"] = self.execute_one("SELECT COUNT(*) FROM hotels")[0]
        stats["total_transports"] = self.execute_one("SELECT COUNT(*) FROM transports")[0]
        recent = self.execute_query(
        )
        stats["recent_bookings"] = [dict(r) for r in recent]
        return stats
