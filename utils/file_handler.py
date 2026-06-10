import json
import os
from datetime import datetime
from database.db_manager import DatabaseManager
from utils.helpers import Helpers
BACKUP_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backups")


class FileHandler:
    def __init__(self, db: DatabaseManager):
        self._db = db
        os.makedirs(BACKUP_DIR, exist_ok=True)

    def _timestamp(self) -> str:
        return datetime.now().strftime("%Y%m%d_%H%M%S")

    def export_full_backup(self) -> str:
        backup = {
            "exported_at": Helpers.now_str(),
            "version": "1.0.0",
            "data": {
                "customers":  [dict(r) for r in self._db.get_all_customers()],
                "packages":   [dict(r) for r in self._db.get_all_packages()],
                "hotels":     [dict(r) for r in self._db.get_all_hotels()],
                "transports": [dict(r) for r in self._db.get_all_transports()],
                "bookings":   [dict(r) for r in self._db.get_all_bookings()],
                "payments":   [dict(r) for r in self._db.get_all_payments()],
                "schedules":  [dict(r) for r in self._db.get_all_schedules()],
            }
        }
        filepath = os.path.join(BACKUP_DIR, f"full_backup_{self._timestamp()}.json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(backup, f, indent=2, ensure_ascii=False, default=str)
        return filepath

    def export_customers(self) -> str:
        data = [dict(r) for r in self._db.get_all_customers()]
        filepath = os.path.join(BACKUP_DIR, f"customers_{self._timestamp()}.json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump({"exported_at": Helpers.now_str(), "customers": data}, f, indent=2, default=str)
        return filepath

    def export_bookings(self) -> str:
        data = [dict(r) for r in self._db.get_all_bookings()]
        filepath = os.path.join(BACKUP_DIR, f"bookings_{self._timestamp()}.json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump({"exported_at": Helpers.now_str(), "bookings": data}, f, indent=2, default=str)
        return filepath

    def import_backup(self, filepath: str) -> dict:
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Backup file not found: {filepath}")
        with open(filepath, "r", encoding="utf-8") as f:
            backup = json.load(f)
        summary = {}
        data = backup.get("data", backup)
        if "customers" in data:
            count = 0
            for c in data["customers"]:
                try:
                    existing = self._db.get_customer_by_id(c.get("customer_id", ""))
                    if not existing:
                        self._db.add_customer(c)
                        count += 1
                except Exception:
                    pass
            summary["customers"] = count
        if "packages" in data:
            count = 0
            for p in data["packages"]:
                try:
                    existing = self._db.get_package_by_id(p.get("package_id", ""))
                    if not existing:
                        self._db.add_package(p)
                        count += 1
                except Exception:
                    pass
            summary["packages"] = count
        if "hotels" in data:
            count = 0
            for h in data["hotels"]:
                try:
                    existing = self._db.get_hotel_by_id(h.get("hotel_id", ""))
                    if not existing:
                        self._db.add_hotel(h)
                        count += 1
                except Exception:
                    pass
            summary["hotels"] = count
        return summary

    def list_backups(self) -> list:
        try:
            files = [
                f for f in os.listdir(BACKUP_DIR)
                if f.endswith(".json")
            ]
            files.sort(reverse=True)
            return [os.path.join(BACKUP_DIR, f) for f in files]
        except FileNotFoundError:
            return []

    def auto_backup(self) -> str:
        return self.export_full_backup()
