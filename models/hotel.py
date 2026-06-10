class Hotel:
    STAR_RATINGS = [1, 2, 3, 4, 5]

    def __init__(
        self,
        hotel_id: str,
        hotel_name: str,
        location: str,
        star_rating: int = 3,
        room_types: str = "Standard",
        price_per_night: float = 0.0,
        total_rooms: int = 50,
        available_rooms: int = 50,
        amenities: str = "",
        contact_email: str = "",
        contact_phone: str = "",
    ):
        self._hotel_id: str = hotel_id
        self._hotel_name: str = hotel_name
        self._location: str = location
        self._star_rating: int = max(1, min(5, star_rating))
        self._room_types: str = room_types
        self._price_per_night: float = price_per_night
        self._total_rooms: int = total_rooms
        self.__available_rooms: int = available_rooms
        self._amenities: str = amenities
        self._contact_email: str = contact_email
        self._contact_phone: str = contact_phone

    @property
    def hotel_id(self) -> str:
        return self._hotel_id

    @property
    def hotel_name(self) -> str:
        return self._hotel_name

    @property
    def location(self) -> str:
        return self._location

    @property
    def star_rating(self) -> int:
        return self._star_rating

    @property
    def price_per_night(self) -> float:
        return self._price_per_night

    @property
    def available_rooms(self) -> int:
        return self.__available_rooms

    @property
    def total_rooms(self) -> int:
        return self._total_rooms

    @property
    def is_available(self) -> bool:
        return self.__available_rooms > 0

    @property
    def star_display(self) -> str:
        return "⭐" * self._star_rating

    def reserve_room(self) -> None:
        if self.__available_rooms <= 0:
            raise RuntimeError(f"Hotel '{self._hotel_name}' has no available rooms.")
        self.__available_rooms -= 1

    def release_room(self) -> None:
        if self.__available_rooms < self._total_rooms:
            self.__available_rooms += 1

    @staticmethod
    def calculate_stay_cost(price_per_night: float, nights: int, num_rooms: int = 1) -> float:
        return round(price_per_night * nights * num_rooms, 2)

    def to_dict(self) -> dict:
        return {
            "hotel_id": self._hotel_id,
            "hotel_name": self._hotel_name,
            "location": self._location,
            "star_rating": self._star_rating,
            "room_types": self._room_types,
            "price_per_night": self._price_per_night,
            "total_rooms": self._total_rooms,
            "available_rooms": self.__available_rooms,
            "amenities": self._amenities,
            "contact_email": self._contact_email,
            "contact_phone": self._contact_phone,
        }

    def __str__(self) -> str:
        return (
            f"Hotel({self._hotel_id}) — {self._hotel_name} | "
            f"{self._location} | {'⭐'*self._star_rating} | ₹{self._price_per_night:,.0f}/night"
        )

    def __repr__(self) -> str:
        return (
            f"Hotel(id={self._hotel_id!r}, name={self._hotel_name!r}, "
            f"location={self._location!r}, stars={self._star_rating})"
        )

    def __lt__(self, other: "Hotel") -> bool:
        return self._price_per_night < other._price_per_night
