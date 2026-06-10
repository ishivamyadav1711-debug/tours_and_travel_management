from datetime import datetime


class Booking:
    STATUSES = ["Pending", "Confirmed", "Cancelled", "Completed", "On Hold"]

    def __init__(
        self,
        booking_id: str,
        customer_id: str,
        travel_date: str,
        total_amount: float,
        package_id: str = None,
        hotel_id: str = None,
        transport_id: str = None,
        return_date: str = "",
        num_persons: int = 1,
        status: str = "Pending",
        notes: str = "",
        booking_date: str = None,
    ):
        self._booking_id: str = booking_id
        self._customer_id: str = customer_id
        self._package_id = package_id
        self._hotel_id = hotel_id
        self._transport_id = transport_id
        self._travel_date: str = travel_date
        self._return_date: str = return_date
        self._num_persons: int = max(1, num_persons)
        self.__total_amount: float = total_amount
        self._status: str = status
        self._notes: str = notes
        self._booking_date: str = booking_date or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @property
    def booking_id(self) -> str:
        return self._booking_id

    @property
    def customer_id(self) -> str:
        return self._customer_id

    @property
    def package_id(self):
        return self._package_id

    @property
    def hotel_id(self):
        return self._hotel_id

    @property
    def transport_id(self):
        return self._transport_id

    @property
    def travel_date(self) -> str:
        return self._travel_date

    @property
    def return_date(self) -> str:
        return self._return_date

    @property
    def num_persons(self) -> int:
        return self._num_persons

    @property
    def total_amount(self) -> float:
        return self.__total_amount

    @property
    def status(self) -> str:
        return self._status

    @property
    def notes(self) -> str:
        return self._notes

    @property
    def booking_date(self) -> str:
        return self._booking_date

    def confirm(self) -> None:
        if self._status == "Cancelled":
            raise RuntimeError("Cannot confirm a cancelled booking.")
        self._status = "Confirmed"

    def cancel(self) -> None:
        if self._status == "Completed":
            raise RuntimeError("Cannot cancel a completed booking.")
        self._status = "Cancelled"

    def complete(self) -> None:
        self._status = "Completed"

    def is_upcoming(self) -> bool:
        try:
            td = datetime.strptime(self._travel_date, "%Y-%m-%d")
            return td > datetime.now()
        except ValueError:
            return False

    def to_dict(self) -> dict:
        return {
            "booking_id": self._booking_id,
            "customer_id": self._customer_id,
            "package_id": self._package_id,
            "hotel_id": self._hotel_id,
            "transport_id": self._transport_id,
            "travel_date": self._travel_date,
            "return_date": self._return_date,
            "num_persons": self._num_persons,
            "total_amount": self.__total_amount,
            "status": self._status,
            "notes": self._notes,
            "booking_date": self._booking_date,
        }

    def __str__(self) -> str:
        return (
            f"Booking({self._booking_id}) — Customer:{self._customer_id} | "
            f"₹{self.__total_amount:,.0f} | {self._status} | Travel:{self._travel_date}"
        )

    def __repr__(self) -> str:
        return (
            f"Booking(id={self._booking_id!r}, customer={self._customer_id!r}, "
            f"status={self._status!r}, amount={self.__total_amount})"
        )

    def __lt__(self, other: "Booking") -> bool:
        return self._travel_date < other._travel_date
