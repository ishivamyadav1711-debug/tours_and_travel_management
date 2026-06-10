import csv
import os
from datetime import datetime
from database.db_manager import DatabaseManager
from utils.decorators import log_action
from utils.helpers import Helpers
REPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reports", "exports")


class ReportGenerator:
    def __init__(self, db: DatabaseManager):
        self._db = db
        os.makedirs(REPORTS_DIR, exist_ok=True)

    def _get_filepath(self, report_name: str) -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{report_name}_{timestamp}.csv"
        return os.path.join(REPORTS_DIR, filename)

    def _write_csv(self, filepath: str, headers: list, data_gen) -> str:
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=headers, extrasaction="ignore")
            writer.writeheader()
            count = 0
            for record in data_gen:
                writer.writerow({h: record.get(h, "") if isinstance(record, dict) else record[h] for h in headers})
                count += 1
        return filepath

    @log_action("Generate Booking Report")
    def generate_booking_report(self, status_filter: str = "") -> str:
        data = self._db.get_all_bookings(status=status_filter)
        sorted_data = sorted(data, key=lambda r: r["booking_date"] or "", reverse=True)
        headers = [
            "booking_id", "customer_name", "package_name", "hotel_name",
            "transport_type", "travel_date", "return_date", "num_persons",
            "total_amount", "status", "booking_date"
        ]
        filepath = self._get_filepath("booking_report")
        return self._write_csv(filepath, headers, Helpers.generate_report_records(sorted_data))

    @log_action("Generate Revenue Report")
    def generate_revenue_report(self) -> str:
        data = self._db.execute_query(
        )
        headers = [
            "payment_id", "customer_name", "booking_id", "amount",
            "discount_amount", "tax_amount", "net_amount",
            "payment_method", "payment_status", "payment_date", "refund_amount"
        ]
        filepath = self._get_filepath("revenue_report")
        return self._write_csv(filepath, headers, Helpers.generate_report_records(data))

    @log_action("Generate Customer Report")
    def generate_customer_report(self) -> str:
        data = self._db.execute_query(
        )
        headers = [
            "customer_id", "name", "email", "mobile_number",
            "nationality", "address", "total_bookings", "total_spent"
        ]
        filepath = self._get_filepath("customer_report")
        return self._write_csv(filepath, headers, Helpers.generate_report_records(data))

    @log_action("Generate Package Popularity Report")
    def generate_package_report(self) -> str:
        data = self._db.execute_query(
        )
        headers = [
            "package_id", "package_name", "destination", "category",
            "price", "duration_days", "current_bookings", "max_capacity",
            "seasonal_offer", "discount_pct", "revenue_generated"
        ]
        filepath = self._get_filepath("package_popularity_report")
        return self._write_csv(filepath, headers, Helpers.generate_report_records(data))

    @log_action("Generate Cancellation Report")
    def generate_cancellation_report(self) -> str:
        data = self._db.execute_query(
        )
        headers = [
            "booking_id", "customer_name", "package_name",
            "travel_date", "total_amount", "booking_date",
            "refund_amount", "payment_status"
        ]
        filepath = self._get_filepath("cancellation_report")
        return self._write_csv(filepath, headers, Helpers.generate_report_records(data))

    def get_summary_stats(self) -> dict:
        stats = self._db.get_dashboard_stats()
        row = self._db.execute_one(
            "SELECT SUM(net_amount) FROM payments WHERE payment_status IN ('Completed','Paid')"
        )
        stats["confirmed_revenue"] = row[0] or 0.0
        cancelled = self._db.execute_one("SELECT COUNT(*) FROM bookings WHERE status='Cancelled'")
        stats["cancelled_count"] = cancelled[0] if cancelled else 0
        top_pkg = self._db.execute_one(
            "SELECT package_name, current_bookings FROM packages ORDER BY current_bookings DESC LIMIT 1"
        )
        stats["top_package"] = top_pkg["package_name"] if top_pkg else "N/A"
        return stats
