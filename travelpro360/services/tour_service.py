from app import db
from models.tour import Tour
from models.booking import Booking


class TourService:
    @staticmethod
    def reserve_seats(tour_id: str, persons: int):
        tour = Tour.query.get(tour_id)
        if not tour:
            raise ValueError("Tour not found")
        if tour.remaining_seats < persons:
            raise ValueError(f"Not enough seats available. Requested: {persons}, Remaining: {tour.remaining_seats}")
        tour.occupied_seats += persons
        if tour.occupied_seats >= tour.capacity:
            tour.status = "Fully Booked"
        elif tour.status == "Planning":
            tour.status = "Open"
        db.session.commit()

    @staticmethod
    def release_seats(tour_id: str, persons: int):
        tour = Tour.query.get(tour_id)
        if not tour:
            raise ValueError("Tour not found")
        tour.occupied_seats = max(0, tour.occupied_seats - persons)
        if tour.status == "Fully Booked" and tour.occupied_seats < tour.capacity:
            tour.status = "Open"
        db.session.commit()
