
import threading

# Individual lock for each ticket
ticket_locks = {}

# Protects creation of ticket locks
ticket_locks_guard = threading.Lock()


def get_ticket_lock(ticket_id):

    with ticket_locks_guard:

        if ticket_id not in ticket_locks:
            ticket_locks[ticket_id] = threading.Lock()

        return ticket_locks[ticket_id]


def claim_ticket(ticket_id, technician_id):

    from extensions import db
    from models.ticket import Ticket

    lock = get_ticket_lock(ticket_id)

    with lock:

        # Critical section
        try:

            updated_rows = Ticket.query.filter_by(
                id=ticket_id,
                assigned_to_id=None,
                status="Pending"
            ).update(
                {
                    "assigned_to_id": technician_id,
                    "status": "Assigned"
                },
                synchronize_session=False
            )

            if updated_rows == 1:

                db.session.commit()

                return {
                    "success": True,
                    "message": f"Ticket claimed by technician {technician_id}"
                }

            db.session.rollback()

            return {
                "success": False,
                "message": "Ticket already claimed or unavailable"
            }

        except Exception:

            db.session.rollback()
            raise
