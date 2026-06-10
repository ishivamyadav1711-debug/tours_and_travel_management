from app import db
from models.notification import Notification
from models.activity import ActivityLog
from models.user import User
from models.booking import Booking
from utils.events import event_bus
from flask_login import current_user
from flask import has_request_context


class NotificationService:
    @classmethod
    def register_subscribers(cls):
        """Register event handlers with the global EventBus."""
        event_bus.subscribe("booking_created", cls.handle_booking_created)
        event_bus.subscribe("booking_status_changed", cls.handle_booking_status_changed)
        event_bus.subscribe("payment_received", cls.handle_payment_received)
        event_bus.subscribe("trip_upcoming", cls.handle_trip_upcoming)
        event_bus.subscribe("guide_registered", cls.handle_guide_registered)
        event_bus.subscribe("guide_approved", cls.handle_guide_approved)
        event_bus.subscribe("tour_assigned", cls.handle_tour_assigned)

    @staticmethod
    def _notify_admins(message: str, notification_type: str, booking_id: str = None):
        """Creates a notification for all users with the Admin role."""
        admins = User.query.filter_by(role="Admin").all()
        for admin in admins:
            notif = Notification(
                user_id=admin.id,
                booking_id=booking_id,
                notification_type=notification_type,
                message=message
            )
            db.session.add(notif)

    @staticmethod
    def _log_activity(action: str, description: str, user_id: str = None):
        log = ActivityLog(action=action, description=description, user_id=user_id)
        db.session.add(log)

    @classmethod
    def handle_booking_created(cls, booking: Booking):
        # 1. Notify Admins
        dest = booking.package.destination if booking.package else "Custom Trip"
        pkg_name = booking.package.name if booking.package else "Custom Itinerary"
        msg = f"New booking request from {booking.customer.name} (Travelers: {booking.persons}). Destination: {dest}."
        cls._notify_admins(msg, "Booking Request", booking.id)
        # 2. Log Activity
        user_id = current_user.id if has_request_context() and hasattr(current_user, 'id') else None
        cls._log_activity(
            "Booking Created",
            f"Customer {booking.customer.name} booked {pkg_name} for {booking.persons} travelers. Value: ₹{booking.amount}",
            user_id
        )
        db.session.commit()

    @classmethod
    def handle_booking_status_changed(cls, booking: Booking, old_status: str, new_status: str, user_id: str = None):
        # Notify if cancelled or approved
        msg = f"Booking {booking.id} status changed from {old_status} to {new_status}."
        cls._notify_admins(msg, "Status Update", booking.id)
        cls._log_activity(
            f"Booking {new_status}",
            msg,
            user_id
        )
        db.session.commit()

    @classmethod
    def handle_payment_received(cls, payment, booking: Booking):
        msg = f"Payment of ₹{payment.net} received for Booking {booking.id} via {payment.method}."
        cls._notify_admins(msg, "Payment Received", booking.id)
        user_id = current_user.id if has_request_context() and hasattr(current_user, 'id') else None
        cls._log_activity(
            "Payment Received",
            msg,
            user_id
        )
        db.session.commit()

    @classmethod
    def handle_trip_upcoming(cls, booking: Booking, days_left: int):
        msg = f"Upcoming Trip Alert: Booking {booking.id} for {booking.customer.name} departs in {days_left} day(s)."
        cls._notify_admins(msg, "Schedule Alert", booking.id)
        # In a real app we'd also email the customer here
        db.session.commit()

    @classmethod
    def handle_guide_registered(cls, guide):
        msg = f"New Guide Registered: {guide.full_name} is awaiting verification."
        cls._notify_admins(msg, "Guide Alert")
        user_id = current_user.id if has_request_context() and hasattr(current_user, 'id') else None
        cls._log_activity("Guide Registered", msg, user_id)
        db.session.commit()

    @classmethod
    def handle_guide_approved(cls, guide):
        msg = f"Guide Approved: {guide.full_name} is now Active."
        cls._notify_admins(msg, "Guide Alert")
        user_id = current_user.id if has_request_context() and hasattr(current_user, 'id') else None
        cls._log_activity("Guide Approved", msg, user_id)
        db.session.commit()

    @classmethod
    def handle_tour_assigned(cls, tour, guide):
        msg = f"Tour {tour.id} to {tour.destination} has been assigned to Guide {guide.full_name}."
        cls._notify_admins(msg, "Tour Alert")
        user_id = current_user.id if has_request_context() and hasattr(current_user, 'id') else None
        cls._log_activity("Tour Assigned", msg, user_id)
        db.session.commit()
