from abc import ABC, abstractmethod
from datetime import datetime


class Person(ABC):
    def __init__(self, person_id: str, name: str, email: str, mobile_number: str):
        self.__person_id: str = person_id
        self._name: str = name
        self._email: str = email
        self._mobile_number: str = mobile_number
        self._created_at: str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @property
    def person_id(self) -> str:
        return self.__person_id

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Name cannot be empty.")
        self._name = value.strip()

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        if "@" not in value or "." not in value:
            raise ValueError(f"Invalid email address: {value}")
        self._email = value.strip().lower()

    @property
    def mobile_number(self) -> str:
        return self._mobile_number

    @mobile_number.setter
    def mobile_number(self, value: str) -> None:
        cleaned = "".join(filter(str.isdigit, value))
        if len(cleaned) < 10:
            raise ValueError("Mobile number must have at least 10 digits.")
        self._mobile_number = cleaned

    @abstractmethod
    def display_details(self) -> str:
        pass

    @abstractmethod
    def update_details(self, **kwargs) -> None:
        pass

    def __str__(self) -> str:
        return f"{self.__class__.__name__}(id={self.__person_id}, name={self._name})"

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"person_id={self.__person_id!r}, "
            f"name={self._name!r}, "
            f"email={self._email!r})"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Person):
            return NotImplemented
        return self.__person_id == other.__person_id

    def __hash__(self) -> int:
        return hash(self.__person_id)
