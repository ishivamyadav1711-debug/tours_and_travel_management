from database.db_manager import DatabaseManager
from models.transport import Transport
from utils.decorators import log_action
from utils.validators import Validators


class TransportService:
    def __init__(self, db: DatabaseManager):
        self._db = db

    def get_all(self, search: str = "") -> list:
        return self._db.get_all_transports(search)

    def get_by_id(self, transport_id: str):
        row = self._db.get_transport_by_id(transport_id)
        if not row:
            raise LookupError(f"Transport ID '{transport_id}' not found.")
        return row

    @log_action("Add Transport")
    def add(self, data: dict) -> str:
        errors = []
        for f in ["transport_type", "operator", "route_from", "route_to"]:
            ok, msg = Validators.is_non_empty(data.get(f, ""), f.replace("_", " ").title())
            if not ok:
                errors.append(msg)
        ok, msg = Validators.is_positive_number(data.get("price", ""), "Price")
        if not ok:
            errors.append(msg)
        if errors:
            raise ValueError("\n".join(errors))
        return self._db.add_transport(data)

    @log_action("Update Transport")
    def update(self, transport_id: str, data: dict) -> None:
        self.get_by_id(transport_id)
        self._db.update_transport(transport_id, data)

    @log_action("Delete Transport")
    def delete(self, transport_id: str) -> None:
        self.get_by_id(transport_id)
        active = self._db.execute_query(
            "SELECT COUNT(*) FROM bookings WHERE transport_id=? AND status IN ('Pending','Confirmed')",
            (transport_id,)
        )
        if active[0][0] > 0:
            raise RuntimeError("Cannot delete transport with active bookings.")
        self._db.delete_transport(transport_id)

    def get_type_options(self) -> list:
        return Transport.TYPES

    def get_available_transports(self, transport_type: str = "") -> list:
        all_t = self.get_all()
        filtered = [t for t in all_t if t["available_seats"] > 0]
        if transport_type:
            filtered = [t for t in filtered if t["transport_type"] == transport_type]
        return filtered
