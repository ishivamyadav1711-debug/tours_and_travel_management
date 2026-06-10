from app import db
from models.guide import Guide, GuideAvailability
from models.tour import Tour
from models.guide_operations import GuideAssignment
from datetime import datetime


class GuideService:
    @staticmethod
    def recommend_guides(tour_id: str):
        tour = Tour.query.get(tour_id)
        if not tour:
            return []
        # All Active Guides
        active_guides = Guide.query.filter_by(status="Active").all()
        recommended = []
        tour_start = datetime.strptime(tour.departure_date, "%Y-%m-%d")
        tour_end = datetime.strptime(tour.return_date, "%Y-%m-%d")
        for guide in active_guides:
            # 1. Check Availability
            is_available = True
            for avail in guide.availabilities:
                if avail.status == "Booked":
                    a_start = datetime.strptime(avail.start_date, "%Y-%m-%d")
                    a_end = datetime.strptime(avail.end_date, "%Y-%m-%d")
                    # Overlap logic
                    if max(tour_start, a_start) <= min(tour_end, a_end):
                        is_available = False
                        break
            if not is_available:
                continue
            # Score Calculation
            score = 0
            # Destination Match
            if tour.destination.lower() in (guide.preferred_locations or "").lower():
                score += 30
            # Location Match
            if tour.destination.lower() in (guide.city or "").lower() or tour.destination.lower() in (guide.state or "").lower():
                score += 20
            # Experience Level
            score += min(guide.experience_years * 2, 20)
            # Rating
            score += guide.average_rating * 5
            recommended.append({
                "guide": guide,
                "score": score
            })
        recommended.sort(key=lambda x: x["score"], reverse=True)
        return recommended

    @staticmethod
    def assign_guide(tour_id: str, guide_id: str):
        tour = Tour.query.get(tour_id)
        guide = Guide.query.get(guide_id)
        assignment = GuideAssignment(tour_id=tour_id, guide_id=guide_id)
        db.session.add(assignment)
        # Mark availability as Booked
        avail = GuideAvailability(
            guide_id=guide_id,
            start_date=tour.departure_date,
            end_date=tour.return_date,
            status="Booked"
        )
        db.session.add(avail)
        guide.total_tours_assigned += 1
        db.session.commit()
