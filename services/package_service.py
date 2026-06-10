from database.db_manager import DatabaseManager
from models.tour_package import TourPackage
from utils.decorators import log_action
from utils.validators import Validators
from utils.helpers import Helpers
class PackageService:
    def __init__(self, db: DatabaseManager):
        self._db = db
    def get_all(self, search: str = "", active_only: bool = False) -> list:
        return self._db.get_all_packages(search, active_only)
    def get_by_id(self, package_id: str):
        row = self._db.get_package_by_id(package_id)
        if not row:
            raise LookupError(f"Package ID '{package_id}' not found.")
        return row
    @log_action("Add Package")
    def add(self, data: dict) -> str:
        errors = Validators.validate_package_form(data)
        if errors:
            raise ValueError("\n".join(errors))
        return self._db.add_package(data)
    @log_action("Update Package")
    def update(self, package_id: str, data: dict) -> None:
        errors = Validators.validate_package_form(data)
        if errors:
            raise ValueError("\n".join(errors))
        self.get_by_id(package_id)
        self._db.update_package(package_id, data)
    @log_action("Delete Package")
    def delete(self, package_id: str) -> None:
        self.get_by_id(package_id)
        active_bookings = self._db.execute_query(
            "SELECT COUNT(*) FROM bookings WHERE package_id=? AND status IN ('Pending','Confirmed')",
            (package_id,)
        )
        if active_bookings[0][0] > 0:
            raise RuntimeError("Cannot delete a package with active bookings.")
        self._db.delete_package(package_id)
    def calculate_fare(self, package_id: str, num_persons: int, extra_discount: float = 0.0) -> dict:
        pkg = self.get_by_id(package_id)
        discount_pct = (pkg["discount_pct"] or 0.0) + extra_discount
        return TourPackage.calculate_total_fare(pkg["price"], min(discount_pct, 100), num_persons)
    def get_seasonal_offers(self) -> list:
        all_pkgs = self.get_all(active_only=True)
        return [p for p in all_pkgs if p["seasonal_offer"]]
    def get_categories(self) -> list:
        return TourPackage.CATEGORIES
    def get_available_packages(self) -> list:
        all_pkgs = self.get_all(active_only=True)
        return Helpers.filter_available_packages(list(all_pkgs))
