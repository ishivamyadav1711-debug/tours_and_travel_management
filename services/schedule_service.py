from database.db_manager import DatabaseManager
from utils.decorators import log_action
from utils.validators import Validators

class ScheduleService:
    def __init__(self, db: DatabaseManager):
        self._db = db

    def get_all(self, search: str = "") -> list:
        return self._db.get_all_schedules(search)

    def get_by_id(self, schedule_id: str):
        row = self._db.get_schedule_by_id(schedule_id)
        if not row:
            raise LookupError(f"Schedule ID '{schedule_id}' not found.")
        return row

    @log_action("Add Schedule")
    def add(self, data: dict) -> str:
        errors = []
        for f in ["booking_id", "itinerary_title", "departure_from"]:
            ok, msg = Validators.is_non_empty(data.get(f, ""), f.replace("_", " ").title())
            if not ok:
                errors.append(msg)
        ok, msg = Validators.is_valid_date(data.get("departure_date", ""), "Departure Date")
        if not ok:
            errors.append(msg)
        if errors:
            raise ValueError("\n".join(errors))
        booking = self._db.get_booking_by_id(data["booking_id"])
        if not booking:
            raise LookupError(f"Booking '{data['booking_id']}' not found.")
        return self._db.add_schedule(data)

    @log_action("Update Schedule")
    def update(self, schedule_id: str, data: dict) -> None:
        self.get_by_id(schedule_id)
        self._db.update_schedule(schedule_id, data)

    def delete(self, schedule_id: str) -> None:
        self.get_by_id(schedule_id)
        self._db.delete_schedule(schedule_id)

    def update_status(self, schedule_id: str, new_status: str) -> None:
        from models.schedule import TravelSchedule
        if new_status not in TravelSchedule.STATUSES:
            raise ValueError(f"Invalid status: {new_status}")
        self._db.execute_write(
            "UPDATE schedules SET status=? WHERE schedule_id=?",
            (new_status, schedule_id)
        )

    def get_status_options(self) -> list:
        from models.schedule import TravelSchedule
        return TravelSchedule.STATUSES

    def get_upcoming(self) -> list:
        from utils.helpers import Helpers
        today = Helpers.today_str()
        return self._db.execute_query(
            """SELECT s.*, c.name AS customer_name
               FROM schedules s
               LEFT JOIN bookings  b ON s.booking_id  = b.booking_id
               LEFT JOIN customers c ON b.customer_id = c.customer_id
               WHERE s.departure_date >= ? ORDER BY s.departure_date""",
            (today,)
        )
