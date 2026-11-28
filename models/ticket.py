
from datetime import datetime
from extensions import db


class Ticket(db.Model):

    __tablename__ = "tickets"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    title = db.Column(
        db.String(150),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=False
    )

    category = db.Column(
        db.String(50),
        nullable=False
    )

    severity = db.Column(
        db.String(20),
        default="normal"
    )

    priority = db.Column(
        db.String(20),
        nullable=False
    )

    status = db.Column(
        db.String(30),
        default="Pending",
        nullable=False
    )

    created_by_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    assigned_to_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=True
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    deadline = db.Column(
        db.DateTime,
        nullable=False
    )

    resolved_at = db.Column(
        db.DateTime,
        nullable=True
    )

    __table_args__ = (
        db.Index(
            "idx_ticket_priority_status",
            "priority",
            "status"
        ),
    )


class TicketHistory(db.Model):

    __tablename__ = "ticket_history"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    ticket_id = db.Column(
        db.Integer,
        db.ForeignKey("tickets.id"),
        nullable=False
    )

    actor_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=True
    )

    action = db.Column(
        db.String(100),
        nullable=False
    )

    old_value = db.Column(
        db.String(150)
    )

    new_value = db.Column(
        db.String(150)
    )

    timestamp = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


class ActivityLog(db.Model):

    __tablename__ = "activity_logs"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    actor_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=True
    )

    event = db.Column(
        db.String(150),
        nullable=False
    )

    details = db.Column(
        db.Text
    )

    timestamp = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )
