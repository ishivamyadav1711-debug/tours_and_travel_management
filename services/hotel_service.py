from database.db_manager import DatabaseManager
from utils.decorators import log_action
from utils.validators import Validators

class HotelService:
    def __init__(self, db: DatabaseManager):
        self._db = db

    def get_all(self, search: str = "") -> list:
        return self._db.get_all_hotels(search)

    def get_by_id(self, hotel_id: str):
        row = self._db.get_hotel_by_id(hotel_id)
        if not row:
            raise LookupError(f"Hotel ID '{hotel_id}' not found.")
        return row

    @log_action("Add Hotel")
    def add(self, data: dict) -> str:
        errors = []
        for f in ["hotel_name", "location"]:
            ok, msg = Validators.is_non_empty(data.get(f, ""), f.replace("_", " ").title())
            if not ok:
                errors.append(msg)
        ok, msg = Validators.is_positive_number(data.get("price_per_night", ""), "Price Per Night")
        if not ok:
            errors.append(msg)
        if errors:
            raise ValueError("\n".join(errors))
        return self._db.add_hotel(data)

    @log_action("Update Hotel")
    def update(self, hotel_id: str, data: dict) -> None:
        self.get_by_id(hotel_id)
        self._db.update_hotel(hotel_id, data)

    @log_action("Delete Hotel")
    def delete(self, hotel_id: str) -> None:
        self.get_by_id(hotel_id)
        active = self._db.execute_query(
            "SELECT COUNT(*) FROM bookings WHERE hotel_id=? AND status IN ('Pending','Confirmed')",
            (hotel_id,)
        )
        if active[0][0] > 0:
            raise RuntimeError("Cannot delete a hotel with active bookings.")
        self._db.delete_hotel(hotel_id)

    def get_available_hotels(self) -> list:
        all_hotels = self.get_all()
        return [h for h in all_hotels if h["available_rooms"] > 0]

    def get_star_options(self) -> list:
        return [1, 2, 3, 4, 5]
