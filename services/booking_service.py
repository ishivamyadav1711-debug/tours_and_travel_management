import uuid
from database.db_manager import DatabaseManager
from utils.decorators import log_action
from utils.validators import Validators


class BookingService:
    def __init__(self, db: DatabaseManager):
        self._db = db

    def get_all(self, search: str = "", status: str = "") -> list:
        return self._db.get_all_bookings(search, status)

    def get_by_id(self, booking_id: str):
        row = self._db.get_booking_by_id(booking_id)
        if not row:
            raise LookupError(f"Booking ID '{booking_id}' not found.")
        return row

    @log_action("Create Booking")
    def create(self, data: dict) -> str:
        errors = Validators.validate_booking_form(data)
        if errors:
            raise ValueError("\n".join(errors))
        cust = self._db.get_customer_by_id(data["customer_id"])
        if not cust:
            raise LookupError(f"Customer '{data['customer_id']}' not found.")
        if data.get("package_id"):
            pkg = self._db.get_package_by_id(data["package_id"])
            if not pkg:
                raise LookupError(f"Package '{data['package_id']}' not found.")
            if not pkg["is_active"]:
                raise RuntimeError(f"Package '{pkg['package_name']}' is currently inactive.")
            avail = pkg["max_capacity"] - pkg["current_bookings"]
            if avail <= 0:
                raise RuntimeError(f"Package '{pkg['package_name']}' is fully booked.")
            self._db.execute_write(
                "UPDATE packages SET current_bookings = current_bookings + 1 WHERE package_id=?",
                (data["package_id"],)
            )
        bid = self._db.add_booking(data)
        return bid

    @log_action("Update Booking")
    def update(self, booking_id: str, data: dict) -> None:
        errors = Validators.validate_booking_form(data)
        if errors:
            raise ValueError("\n".join(errors))
        self.get_by_id(booking_id)
        self._db.update_booking(booking_id, data)

    @log_action("Confirm Booking")
    def confirm(self, booking_id: str) -> None:
        row = self.get_by_id(booking_id)
        if row["status"] == "Cancelled":
            raise RuntimeError("Cannot confirm a cancelled booking.")
        self._db.execute_write(
            "UPDATE bookings SET status='Confirmed', updated_at=datetime('now') WHERE booking_id=?",
            (booking_id,)
        )

    @log_action("Cancel Booking")
    def cancel(self, booking_id: str) -> None:
        row = self.get_by_id(booking_id)
        if row["status"] == "Completed":
            raise RuntimeError("Cannot cancel a completed booking.")
        if row["status"] == "Cancelled":
            raise RuntimeError("Booking is already cancelled.")
        self._db.execute_write(
            "UPDATE bookings SET status='Cancelled', updated_at=datetime('now') WHERE booking_id=?",
            (booking_id,)
        )
        if row["package_id"]:
            self._db.execute_write(
                "UPDATE packages SET current_bookings = MAX(0, current_bookings - 1) WHERE package_id=?",
                (row["package_id"],)
            )

    @log_action("Complete Booking")
    def complete(self, booking_id: str) -> None:
        row = self.get_by_id(booking_id)
        if row["status"] == "Cancelled":
            raise RuntimeError("Cannot complete a cancelled booking.")
        self._db.execute_write(
            "UPDATE bookings SET status='Completed', updated_at=datetime('now') WHERE booking_id=?",
            (booking_id,)
        )

    def delete(self, booking_id: str) -> None:
        self.get_by_id(booking_id)
        self._db.delete_booking(booking_id)

    def get_status_options(self) -> list:
        return ["", "Pending", "Confirmed", "Cancelled", "Completed", "On Hold"]
