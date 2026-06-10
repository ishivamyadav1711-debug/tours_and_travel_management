import uuid
import random
import string
from datetime import datetime
from typing import List, Any, Generator, Optional


class Helpers:
    @staticmethod
    def generate_id(prefix: str = "") -> str:
        uid = str(uuid.uuid4()).replace("-", "")[:8].upper()
        return f"{prefix}{uid}" if prefix else uid

    @staticmethod
    def generate_transaction_ref() -> str:
        chars = string.ascii_uppercase + string.digits
        return "TXN-" + "".join(random.choices(chars, k=10))

    @staticmethod
    def format_currency(amount: float, symbol: str = "₹") -> str:
        return f"{symbol}{amount:,.2f}"

    @staticmethod
    def format_date(date_str: str, in_fmt: str = "%Y-%m-%d", out_fmt: str = "%d %b %Y") -> str:
        try:
            dt = datetime.strptime(date_str, in_fmt)
            return dt.strftime(out_fmt)
        except (ValueError, TypeError):
            return date_str or "N/A"

    @staticmethod
    def format_datetime(dt_str: str) -> str:
        try:
            dt = datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S")
            return dt.strftime("%d %b %Y, %I:%M %p")
        except (ValueError, TypeError):
            return dt_str or "N/A"

    @staticmethod
    def truncate(text: str, max_len: int = 30) -> str:
        if not text:
            return ""
        return text if len(text) <= max_len else text[: max_len - 3] + "..."

    @staticmethod
    def sort_packages_by_price(packages: list, reverse: bool = False) -> list:
        return sorted(packages, key=lambda p: p["price"] if isinstance(p, dict) else p._price, reverse=reverse)

    @staticmethod
    def sort_bookings_by_date(bookings: list, reverse: bool = True) -> list:
        return sorted(
            bookings,
            key=lambda b: b["travel_date"] if isinstance(b, dict) else b._travel_date,
            reverse=reverse,
        )

    @staticmethod
    def sort_customers_by_name(customers: list) -> list:
        return sorted(
            customers,
            key=lambda c: (c["name"] if isinstance(c, dict) else c._name).lower()
        )

    @staticmethod
    def filter_available_packages(packages: list) -> list:
        return [
            p for p in packages
            if (p.get("is_active", 1) if isinstance(p, dict) else p._is_active)
            and (
                (p.get("max_capacity", 20) - p.get("current_bookings", 0)) > 0
                if isinstance(p, dict)
                else p.available_seats > 0
            )
        ]

    @staticmethod
    def filter_seasonal_offers(packages: list) -> list:
        return [
            p for p in packages
            if (p.get("seasonal_offer", 0) if isinstance(p, dict) else p._seasonal_offer)
        ]

    @staticmethod
    def recursive_search(items: list, search_term: str, fields: list, index: int = 0) -> list:
        if index >= len(items):
            return []
        item = items[index]
        rest = Helpers.recursive_search(items, search_term, fields, index + 1)
        term = search_term.lower()
        for field in fields:
            val = str(item[field] if hasattr(item, "__getitem__") else getattr(item, field, "")).lower()
            if term in val:
                return [item] + rest
        return rest

    @staticmethod
    def generate_report_records(data: list) -> Generator[dict, None, None]:
        for record in data:
            if hasattr(record, "keys"):
                yield dict(record)
            else:
                yield record

    @staticmethod
    def today_str() -> str:
        return datetime.now().strftime("%Y-%m-%d")

    @staticmethod
    def now_str() -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @staticmethod
    def days_between(date1: str, date2: str) -> int:
        try:
            d1 = datetime.strptime(date1, "%Y-%m-%d")
            d2 = datetime.strptime(date2, "%Y-%m-%d")
            return abs((d2 - d1).days)
        except ValueError:
            return 0

    @staticmethod
    def is_valid_date(date_str: str) -> bool:
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    @staticmethod
    def get_status_color(status: str) -> str:
        colors = {
            "Confirmed":    "#00C896",
            "Completed":    "#4CAF50",
            "Pending":      "#FFC107",
            "Cancelled":    "#F44336",
            "On Hold":      "#FF9800",
            "Refunded":     "#9E9E9E",
            "Scheduled":    "#2196F3",
            "Departed":     "#00BCD4",
            "In Transit":   "#8BC34A",
            "Delayed":      "#FF5722",
            "Failed":       "#F44336",
            "Active":       "#00C896",
            "Inactive":     "#9E9E9E",
        }
        return colors.get(status, "#BDBDBD")
