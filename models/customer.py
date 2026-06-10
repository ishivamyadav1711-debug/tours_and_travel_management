from .person import Person


class Customer(Person):
    _total_customers: int = 0

    def __init__(
        self,
        customer_id: str,
        name: str,
        email: str,
        mobile_number: str,
        address: str = "",
        passport_no: str = "",
        nationality: str = "Indian",
        date_of_birth: str = "",
    ):
        super().__init__(customer_id, name, email, mobile_number)
        self._address: str = address
        self._passport_no: str = passport_no
        self._nationality: str = nationality
        self._date_of_birth: str = date_of_birth
        self.__loyalty_points: int = 0
        self.__booking_count: int = 0
        Customer._total_customers += 1

    @property
    def address(self) -> str:
        return self._address

    @address.setter
    def address(self, value: str) -> None:
        self._address = value

    @property
    def passport_no(self) -> str:
        return self._passport_no

    @property
    def nationality(self) -> str:
        return self._nationality

    @property
    def date_of_birth(self) -> str:
        return self._date_of_birth

    @property
    def loyalty_points(self) -> int:
        return self.__loyalty_points

    @property
    def booking_count(self) -> int:
        return self.__booking_count

    def add_loyalty_points(self, points: int) -> None:
        if points < 0:
            raise ValueError("Cannot add negative loyalty points.")
        self.__loyalty_points += points

    def redeem_loyalty_points(self, points: int) -> float:
        if points > self.__loyalty_points:
            raise ValueError("Insufficient loyalty points.")
        self.__loyalty_points -= points
        return (points / 100) * 10

    def increment_booking_count(self) -> None:
        self.__booking_count += 1

    @classmethod
    def get_total_customers(cls) -> int:
        return cls._total_customers

    def display_details(self) -> str:
        return (
            f"{'='*50}\n"
            f"  CUSTOMER PROFILE\n"
            f"{'='*50}\n"
            f"  ID           : {self.person_id}\n"
            f"  Name         : {self._name}\n"
            f"  Email        : {self._email}\n"
            f"  Mobile       : {self._mobile_number}\n"
            f"  Address      : {self._address}\n"
            f"  Passport No  : {self._passport_no}\n"
            f"  Nationality  : {self._nationality}\n"
            f"  DOB          : {self._date_of_birth}\n"
            f"  Loyalty Pts  : {self.__loyalty_points}\n"
            f"  Bookings     : {self.__booking_count}\n"
            f"{'='*50}"
        )

    def update_details(self, **kwargs) -> None:
        if "name" in kwargs:
            self.name = kwargs["name"]
        if "email" in kwargs:
            self.email = kwargs["email"]
        if "mobile_number" in kwargs:
            self.mobile_number = kwargs["mobile_number"]
        if "address" in kwargs:
            self._address = kwargs["address"]
        if "passport_no" in kwargs:
            self._passport_no = kwargs["passport_no"]
        if "nationality" in kwargs:
            self._nationality = kwargs["nationality"]
        if "date_of_birth" in kwargs:
            self._date_of_birth = kwargs["date_of_birth"]

    def to_dict(self) -> dict:
        return {
            "customer_id": self.person_id,
            "name": self._name,
            "email": self._email,
            "mobile_number": self._mobile_number,
            "address": self._address,
            "passport_no": self._passport_no,
            "nationality": self._nationality,
            "date_of_birth": self._date_of_birth,
        }

    def __str__(self) -> str:
        return f"Customer({self.person_id}) — {self._name} | {self._email}"

    def __repr__(self) -> str:
        return (
            f"Customer(customer_id={self.person_id!r}, name={self._name!r}, "
            f"email={self._email!r}, mobile={self._mobile_number!r})"
        )

    def __lt__(self, other: "Customer") -> bool:
        return self._name.lower() < other._name.lower()
