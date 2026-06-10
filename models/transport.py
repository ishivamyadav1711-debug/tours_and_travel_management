class Transport:
    TYPES = ["Flight", "Train", "Bus", "Cab", "Ship"]

    def __init__(
        self,
        transport_id: str,
        transport_type: str,
        operator: str,
        route_from: str,
        route_to: str,
        departure_time: str = "",
        arrival_time: str = "",
        price: float = 0.0,
        total_seats: int = 40,
        available_seats: int = 40,
        vehicle_no: str = "",
    ):
        self._transport_id: str = transport_id
        self._transport_type: str = transport_type
        self._operator: str = operator
        self._route_from: str = route_from
        self._route_to: str = route_to
        self._departure_time: str = departure_time
        self._arrival_time: str = arrival_time
        self._price: float = price
        self._total_seats: int = total_seats
        self.__available_seats: int = available_seats
        self._vehicle_no: str = vehicle_no

    @property
    def transport_id(self) -> str:
        return self._transport_id

    @property
    def transport_type(self) -> str:
        return self._transport_type

    @property
    def operator(self) -> str:
        return self._operator

    @property
    def route_from(self) -> str:
        return self._route_from

    @property
    def route_to(self) -> str:
        return self._route_to

    @property
    def price(self) -> float:
        return self._price

    @property
    def available_seats(self) -> int:
        return self.__available_seats

    @property
    def is_available(self) -> bool:
        return self.__available_seats > 0

    @property
    def type_icon(self) -> str:
        icons = {"Flight": "✈", "Train": "🚂", "Bus": "🚌", "Cab": "🚕", "Ship": "🚢"}
        return icons.get(self._transport_type, "🚗")

    def book_seat(self, count: int = 1) -> None:
        if self.__available_seats < count:
            raise RuntimeError(
                f"Not enough seats on {self._operator} {self._transport_type}. "
                f"Available: {self.__available_seats}, Requested: {count}"
            )
        self.__available_seats -= count

    def release_seat(self, count: int = 1) -> None:
        self.__available_seats = min(self._total_seats, self.__available_seats + count)

    @staticmethod
    def calculate_group_fare(price: float, num_persons: int, group_discount_pct: float = 0.0) -> float:
        total = price * num_persons
        discount = total * group_discount_pct / 100
        return round(total - discount, 2)

    def to_dict(self) -> dict:
        return {
            "transport_id": self._transport_id,
            "transport_type": self._transport_type,
            "operator": self._operator,
            "route_from": self._route_from,
            "route_to": self._route_to,
            "departure_time": self._departure_time,
            "arrival_time": self._arrival_time,
            "price": self._price,
            "total_seats": self._total_seats,
            "available_seats": self.__available_seats,
            "vehicle_no": self._vehicle_no,
        }

    def __str__(self) -> str:
        return (
            f"{self.type_icon} {self._transport_type}({self._transport_id}) — "
            f"{self._operator} | {self._route_from} → {self._route_to} | ₹{self._price:,.0f}"
        )

    def __repr__(self) -> str:
        return (
            f"Transport(id={self._transport_id!r}, type={self._transport_type!r}, "
            f"operator={self._operator!r}, from={self._route_from!r}, to={self._route_to!r})"
        )

    def __lt__(self, other: "Transport") -> bool:
        return self._price < other._price
