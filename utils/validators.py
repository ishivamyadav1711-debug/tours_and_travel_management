import re
from datetime import datetime


class Validators:
    @staticmethod
    def is_non_empty(value: str, field_name: str = "Field") -> tuple[bool, str]:
        if not value or not str(value).strip():
            return False, f"{field_name} cannot be empty."
        return True, ""

    @staticmethod
    def is_valid_email(email: str) -> tuple[bool, str]:
        pattern = r"^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$"
        if not re.match(pattern, email.strip()):
            return False, f"'{email}' is not a valid email address."
        return True, ""

    @staticmethod
    def is_valid_mobile(mobile: str) -> tuple[bool, str]:
        digits = re.sub(r"\D", "", mobile)
        if len(digits) < 10:
            return False, "Mobile number must have at least 10 digits."
        return True, ""

    @staticmethod
    def is_positive_number(value: str, field_name: str = "Amount") -> tuple[bool, str]:
        try:
            num = float(value)
            if num <= 0:
                return False, f"{field_name} must be a positive number."
            return True, ""
        except (ValueError, TypeError):
            return False, f"{field_name} must be a valid number."

    @staticmethod
    def is_positive_integer(value: str, field_name: str = "Value") -> tuple[bool, str]:
        try:
            num = int(value)
            if num <= 0:
                return False, f"{field_name} must be a positive integer."
            return True, ""
        except (ValueError, TypeError):
            return False, f"{field_name} must be a valid integer."

    @staticmethod
    def is_valid_date(date_str: str, field_name: str = "Date") -> tuple[bool, str]:
        try:
            datetime.strptime(date_str.strip(), "%Y-%m-%d")
            return True, ""
        except ValueError:
            return False, f"{field_name} must be in YYYY-MM-DD format."

    @staticmethod
    def is_future_date(date_str: str, field_name: str = "Date") -> tuple[bool, str]:
        ok, msg = Validators.is_valid_date(date_str, field_name)
        if not ok:
            return False, msg
        dt = datetime.strptime(date_str.strip(), "%Y-%m-%d")
        if dt.date() < datetime.now().date():
            return False, f"{field_name} must be a future date."
        return True, ""

    @staticmethod
    def is_valid_percentage(value: str, field_name: str = "Percentage") -> tuple[bool, str]:
        try:
            num = float(value)
            if not 0 <= num <= 100:
                return False, f"{field_name} must be between 0 and 100."
            return True, ""
        except (ValueError, TypeError):
            return False, f"{field_name} must be a valid number."

    @staticmethod
    def validate_customer_form(data: dict) -> list[str]:
        errors = []
        for field in ["name", "email", "mobile_number"]:
            ok, msg = Validators.is_non_empty(data.get(field, ""), field.replace("_", " ").title())
            if not ok:
                errors.append(msg)
        if data.get("email"):
            ok, msg = Validators.is_valid_email(data["email"])
            if not ok:
                errors.append(msg)
        if data.get("mobile_number"):
            ok, msg = Validators.is_valid_mobile(data["mobile_number"])
            if not ok:
                errors.append(msg)
        return errors

    @staticmethod
    def validate_package_form(data: dict) -> list[str]:
        errors = []
        for field in ["package_name", "destination"]:
            ok, msg = Validators.is_non_empty(data.get(field, ""), field.replace("_", " ").title())
            if not ok:
                errors.append(msg)
        for field, label in [("price", "Price"), ("duration_days", "Duration Days")]:
            ok, msg = Validators.is_positive_number(data.get(field, ""), label)
            if not ok:
                errors.append(msg)
        return errors

    @staticmethod
    def validate_booking_form(data: dict) -> list[str]:
        errors = []
        if not data.get("customer_id"):
            errors.append("Customer is required.")
        ok, msg = Validators.is_valid_date(data.get("travel_date", ""), "Travel Date")
        if not ok:
            errors.append(msg)
        ok, msg = Validators.is_positive_number(data.get("total_amount", ""), "Total Amount")
        if not ok:
            errors.append(msg)
        return errors

    @staticmethod
    def validate_payment_form(data: dict) -> list[str]:
        errors = []
        if not data.get("booking_id"):
            errors.append("Booking ID is required.")
        ok, msg = Validators.is_positive_number(data.get("amount", ""), "Amount")
        if not ok:
            errors.append(msg)
        return errors
