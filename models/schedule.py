from datetime import datetime


class TravelSchedule:
    STATUSES = ["Scheduled", "Departed", "In Transit", "Completed", "Delayed", "Cancelled"]

    def __init__(
        self,
        schedule_id: str,
        booking_id: str,
        itinerary_title: str,
        departure_date: str,
        departure_from: str,
        arrival_date: str = "",
        arrival_at: str = "",
        return_date: str = "",
        activities: str = "",
        guide_name: str = "",
        guide_contact: str = "",
        status: str = "Scheduled",
        notes: str = "",
    ):
        self._schedule_id: str = schedule_id
        self._booking_id: str = booking_id
        self._itinerary_title: str = itinerary_title
        self._departure_date: str = departure_date
        self._departure_from: str = departure_from
        self._arrival_date: str = arrival_date
        self._arrival_at: str = arrival_at
        self._return_date: str = return_date
        self._activities: str = activities
        self._guide_name: str = guide_name
        self._guide_contact: str = guide_contact
        self._status: str = status
        self._notes: str = notes

    @property
    def schedule_id(self) -> str:
        return self._schedule_id

    @property
    def booking_id(self) -> str:
        return self._booking_id

    @property
    def itinerary_title(self) -> str:
        return self._itinerary_title

    @property
    def departure_date(self) -> str:
        return self._departure_date

    @property
    def departure_from(self) -> str:
        return self._departure_from

    @property
    def arrival_at(self) -> str:
        return self._arrival_at

    @property
    def return_date(self) -> str:
        return self._return_date

    @property
    def status(self) -> str:
        return self._status

    @property
    def guide_name(self) -> str:
        return self._guide_name

    @property
    def activities(self) -> str:
        return self._activities

    def update_status(self, new_status: str) -> None:
        if new_status not in self.STATUSES:
            raise ValueError(f"Invalid status: {new_status}. Must be one of {self.STATUSES}")
        self._status = new_status

    def days_until_departure(self) -> int:
        try:
            dep = datetime.strptime(self._departure_date, "%Y-%m-%d")
            delta = dep - datetime.now()
            return delta.days
        except ValueError:
            return 0

    def to_dict(self) -> dict:
        return {
            "schedule_id": self._schedule_id,
            "booking_id": self._booking_id,
            "itinerary_title": self._itinerary_title,
            "departure_date": self._departure_date,
            "departure_from": self._departure_from,
            "arrival_date": self._arrival_date,
            "arrival_at": self._arrival_at,
            "return_date": self._return_date,
            "activities": self._activities,
            "guide_name": self._guide_name,
            "guide_contact": self._guide_contact,
            "status": self._status,
            "notes": self._notes,
        }

    def __str__(self) -> str:
        return (
            f"Schedule({self._schedule_id}) — {self._itinerary_title} | "
            f"Depart:{self._departure_date} from {self._departure_from} | {self._status}"
        )

    def __repr__(self) -> str:
        return (
            f"TravelSchedule(id={self._schedule_id!r}, booking={self._booking_id!r}, "
            f"title={self._itinerary_title!r}, status={self._status!r})"
        )

    def __lt__(self, other: "TravelSchedule") -> bool:
        return self._departure_date < other._departure_date
