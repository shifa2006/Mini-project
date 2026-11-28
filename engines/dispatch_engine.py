
import heapq

from extensions import db
from models.user import User
from models.ticket import Ticket, TicketHistory, ActivityLog


PRIORITY_ORDER = {
    "High": 1,
    "Medium": 2,
    "Low": 3
}


def build_priority_queue(tickets):

    priority_queue = []

    for ticket in tickets:

        priority = PRIORITY_ORDER.get(
            ticket.priority,
            2
        )

        created_order = (
            ticket.created_at.timestamp()
            if ticket.created_at
            else ticket.id
        )

        heapq.heappush(
            priority_queue,
            (
                priority,
                created_order,
                ticket.id,
                ticket
            )
        )

    return priority_queue


def get_next_ticket(priority_queue):

    if not priority_queue:
        return None

    return heapq.heappop(priority_queue)[3]


def select_technician(ticket, technicians, workload_counts):

    required_specialization = ticket.category.strip().lower()

    matching_technicians = [
        technician
        for technician in technicians
        if technician.specialization
        and technician.specialization.strip().lower()
        == required_specialization
    ]

    if not matching_technicians:
        return None

    selected_technician = min(
        matching_technicians,
        key=lambda technician: (
            workload_counts.get(technician.id, 0),
            technician.id
        )
    )

    return selected_technician


def automatically_assign_tickets():

    technicians = User.query.filter_by(
        role="technician",
        is_active=True
    ).all()

    if not technicians:
        return

    workload_counts = {}

    for technician in technicians:

        workload_counts[technician.id] = Ticket.query.filter(
            Ticket.assigned_to_id == technician.id,
            Ticket.status.in_(["Assigned", "In Progress"])
        ).count()

    unassigned_tickets = Ticket.query.filter_by(
        assigned_to_id=None,
        status="Pending"
    ).all()

    priority_queue = build_priority_queue(unassigned_tickets)

    while priority_queue:

        ticket = get_next_ticket(priority_queue)

        technician = select_technician(
            ticket,
            technicians,
            workload_counts
        )

        if technician is None:
            continue

        ticket.assigned_to_id = technician.id
        ticket.status = "Assigned"

        history = TicketHistory(
            ticket_id=ticket.id,
            action="Automatic Ticket Assignment",
            old_value="Unassigned",
            new_value=technician.username
        )

        activity = ActivityLog(
            event="Automatic Ticket Assignment",
            details=(
                f"Ticket #{ticket.id} automatically assigned "
                f"to {technician.username}"
            )
        )

        db.session.add(history)
        db.session.add(activity)

        workload_counts[technician.id] += 1

    db.session.commit()
