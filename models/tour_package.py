class TourPackage:
    CATEGORIES = ["Standard", "Heritage", "Nature", "Beach", "Adventure", "Spiritual", "Luxury"]
    TAX_RATE = 0.09

    def __init__(
        self,
        package_id: str,
        package_name: str,
        destination: str,
        duration_days: int,
        price: float,
        description: str = "",
        inclusions: str = "",
        max_capacity: int = 20,
        category: str = "Standard",
        seasonal_offer: bool = False,
        discount_pct: float = 0.0,
        is_active: bool = True,
        current_bookings: int = 0,
    ):
        self._package_id: str = package_id
        self._package_name: str = package_name
        self._destination: str = destination
        self._duration_days: int = duration_days
        self._price: float = price
        self._description: str = description
        self._inclusions: str = inclusions
        self._max_capacity: int = max_capacity
        self._category: str = category
        self._seasonal_offer: bool = seasonal_offer
        self._discount_pct: float = discount_pct
        self._is_active: bool = is_active
        self.__current_bookings: int = current_bookings

    @property
    def package_id(self) -> str:
        return self._package_id

    @property
    def package_name(self) -> str:
        return self._package_name

    @property
    def destination(self) -> str:
        return self._destination

    @property
    def duration_days(self) -> int:
        return self._duration_days

    @property
    def price(self) -> float:
        return self._price

    @property
    def category(self) -> str:
        return self._category

    @property
    def is_active(self) -> bool:
        return self._is_active

    @property
    def seasonal_offer(self) -> bool:
        return self._seasonal_offer

    @property
    def discount_pct(self) -> float:
        return self._discount_pct

    @property
    def current_bookings(self) -> int:
        return self.__current_bookings

    @property
    def available_seats(self) -> int:
        return max(0, self._max_capacity - self.__current_bookings)

    @property
    def is_available(self) -> bool:
        return self._is_active and self.available_seats > 0

    @staticmethod
    def calculate_discount(price: float, discount_pct: float) -> float:
        if not 0 <= discount_pct <= 100:
            raise ValueError("Discount percentage must be between 0 and 100.")
        return round(price * discount_pct / 100, 2)

    @staticmethod
    def calculate_tax(price: float) -> float:
        return round(price * TourPackage.TAX_RATE, 2)

    @staticmethod
    def calculate_total_fare(base_price: float, discount_pct: float, num_persons: int) -> dict:
        discount = TourPackage.calculate_discount(base_price, discount_pct)
        discounted = base_price - discount
        tax = TourPackage.calculate_tax(discounted)
        total_per_person = discounted + tax
        total = round(total_per_person * num_persons, 2)
        return {
            "base_price": base_price,
            "discount_pct": discount_pct,
            "discount_amount": discount,
            "discounted_price": discounted,
            "tax_amount": tax,
            "total_per_person": total_per_person,
            "num_persons": num_persons,
            "grand_total": total,
        }

    def book_seat(self) -> None:
        if not self.is_available:
            raise RuntimeError(f"Package '{self._package_name}' is not available.")
        self.__current_bookings += 1

    def cancel_seat(self) -> None:
        if self.__current_bookings > 0:
            self.__current_bookings -= 1

    def get_effective_price(self) -> float:
        discount = self.calculate_discount(self._price, self._discount_pct)
        return self._price - discount

    def to_dict(self) -> dict:
        return {
            "package_id": self._package_id,
            "package_name": self._package_name,
            "destination": self._destination,
            "duration_days": self._duration_days,
            "price": self._price,
            "description": self._description,
            "inclusions": self._inclusions,
            "max_capacity": self._max_capacity,
            "category": self._category,
            "seasonal_offer": self._seasonal_offer,
            "discount_pct": self._discount_pct,
            "is_active": self._is_active,
            "current_bookings": self.__current_bookings,
        }

    def __str__(self) -> str:
        offer = " 🏷 OFFER" if self._seasonal_offer else ""
        return (
            f"Package({self._package_id}) — {self._package_name} | "
            f"{self._destination} | {self._duration_days}D | ₹{self._price:,.0f}{offer}"
        )

    def __repr__(self) -> str:
        return (
            f"TourPackage(id={self._package_id!r}, name={self._package_name!r}, "
            f"dest={self._destination!r}, price={self._price})"
        )

    def __lt__(self, other: "TourPackage") -> bool:
        return self._price < other._price

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, TourPackage):
            return NotImplemented
        return self._package_id == other._package_id
