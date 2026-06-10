import os
import sys
import io
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
if sys.stderr.encoding != 'utf-8':
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


def main():
    from database.db_manager import DatabaseManager
    db = DatabaseManager()
    print(f"[OK] Database ready: {db.db_path}")
    from models.travel_system import TravelManagementSystem
    tms = TravelManagementSystem()
    print(f"[OK] System: {tms}")
    from services.customer_service import CustomerService
    from services.package_service import PackageService
    from services.booking_service import BookingService
    from services.hotel_service import HotelService
    from services.transport_service import TransportService
    from services.payment_service import PaymentService
    from services.schedule_service import ScheduleService
    from reports.report_generator import ReportGenerator
    from utils.file_handler import FileHandler
    services = {
        "customer":     CustomerService(db),
        "package":      PackageService(db),
        "booking":      BookingService(db),
        "hotel":        HotelService(db),
        "transport":    TransportService(db),
        "payment":      PaymentService(db),
        "schedule":     ScheduleService(db),
        "report":       ReportGenerator(db),
        "file_handler": FileHandler(db),
    }
    print(f"[OK] {len(services)} services initialized.")
    _print_oop_demo()
    from gui.app import TravelApp
    app = TravelApp(db, services)
    print("[OK] TravelPro GUI launched.")
    app.mainloop()


def _print_oop_demo():
    from models.customer import Customer
    from models.travel_agent import TravelAgent
    from models.tour_package import TourPackage
    print("\n" + "="*60)
    print("  OOP CONCEPTS DEMONSTRATION")
    print("="*60)
    c = Customer("DEMO001", "Demo User", "demo@travel.com", "9999999999",
                 "Mumbai", "P9999999", "Indian", "1995-01-01")
    a = TravelAgent("AGT001", "Raj Agent", "raj@agency.com", "9888888888",
                    "EMP001", "Operations", 5, "Adventure Tours")
    print("\n[Polymorphism] display_details() called on Customer and TravelAgent:")
    print(c.display_details())
    print(a.display_details())
    c.add_loyalty_points(500)
    print(f"\n[Encapsulation] Loyalty Points (private, via property): {c.loyalty_points}")
    fare = TourPackage.calculate_total_fare(25000.0, 10.0, 2)
    print(f"\n[Static Method] Fare Calc: {fare}")
    print(f"\n[Class Method] Total Customers created: {Customer.get_total_customers()}")
    print(f"\n[Magic __str__] {c}")
    print(f"[Magic __repr__] {repr(c)}")
    pkgs = [{"price": 35000}, {"price": 12000}, {"price": 48000}]
    sorted_pkgs = sorted(pkgs, key=lambda p: p["price"])
    print(f"\n[Lambda] Sorted package prices: {[p['price'] for p in sorted_pkgs]}")
    from utils.helpers import Helpers
    sample_data = [{"id": i, "name": f"Record {i}"} for i in range(3)]
    gen = Helpers.generate_report_records(sample_data)
    print(f"\n[Generator] First report record: {next(gen)}")
    customers = [{"name": "Aarav"}, {"name": "Priya"}, {"name": "Rohan"}]
    results = Helpers.recursive_search(customers, "Priya", ["name"])
    print(f"\n[Recursion] Recursive search result: {results}")
    all_pkgs = [{"price": 10000, "is_active": 1, "max_capacity": 20, "current_bookings": 5}]
    available = Helpers.filter_available_packages(all_pkgs)
    print(f"\n[List Comprehension] Available packages: {len(available)}")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
