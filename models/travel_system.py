from database.db_manager import DatabaseManager


class TravelManagementSystem:
    _instance = None
    _system_name: str = "Tour & Travel Management System"
    _version: str = "1.0.0"

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if hasattr(self, "_ready"):
            return
        self._db: DatabaseManager = DatabaseManager()
        self._ready = True

    @property
    def db(self) -> DatabaseManager:
        return self._db

    @classmethod
    def get_system_name(cls) -> str:
        return cls._system_name

    @classmethod
    def get_version(cls) -> str:
        return cls._version

    @classmethod
    def get_system_info(cls) -> dict:
        return {
            "name": cls._system_name,
            "version": cls._version,
            "description": "A complete travel agency management solution",
        }

    def get_statistics(self) -> dict:
        return self._db.get_dashboard_stats()

    def get_total_revenue(self) -> float:
        stats = self.get_statistics()
        return stats.get("total_revenue", 0.0)

    def get_total_customers(self) -> int:
        stats = self.get_statistics()
        return stats.get("total_customers", 0)

    def get_total_bookings(self) -> int:
        stats = self.get_statistics()
        return stats.get("total_bookings", 0)

    def __str__(self) -> str:
        return f"{self._system_name} v{self._version}"

    def __repr__(self) -> str:
        return f"TravelManagementSystem(version={self._version!r})"
