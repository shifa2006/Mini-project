
from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash

from models.user import User
from models.ticket import Ticket, TicketHistory, ActivityLog
from extensions import db

admin = Blueprint("admin", __name__, url_prefix="/admin")


# Admin Dashboard
@admin.route("/dashboard")
@login_required
def dashboard():

    if current_user.role != "admin":
        return redirect(url_for("home"))

    total_users = User.query.filter_by(role="user").count()
    total_technicians = User.query.filter_by(role="technician").count()
    total_tickets = Ticket.query.count()
    pending_tickets = Ticket.query.filter_by(status="Pending").count()

    return render_template(
        "admin_dashboard.html",
        total_users=total_users,
        total_technicians=total_technicians,
        total_tickets=total_tickets,
        pending_tickets=pending_tickets
    )


# Manage Technicians
@admin.route("/technicians", methods=["GET", "POST"])
@login_required
def manage_technicians():

    if current_user.role != "admin":
        return redirect(url_for("home"))

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        specialization = request.form.get("specialization", "")

        if not username or not password or not specialization:
            flash("All fields are required.", "danger")
            return redirect(url_for("admin.manage_technicians"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")
            return redirect(url_for("admin.manage_technicians"))

        existing_user = User.query.filter_by(username=username).first()

        if existing_user:
            flash("Username already exists.", "danger")
            return redirect(url_for("admin.manage_technicians"))

        technician = User(
            username=username,
            password_hash=generate_password_hash(password),
            role="technician",
            specialization=specialization,
            is_active=True
        )

        db.session.add(technician)
        db.session.commit()

        flash("Technician created successfully!", "success")
        return redirect(url_for("admin.manage_technicians"))

    technicians = User.query.filter_by(role="technician").all()

    return render_template(
        "manage_technicians.html",
        technicians=technicians
    )


# Admin Ticket Management
@admin.route("/tickets")
@login_required
def manage_tickets():

    if current_user.role != "admin":
        return redirect(url_for("home"))

    tickets = Ticket.query.order_by(
        Ticket.created_at.desc()
    ).all()

    technicians = User.query.filter_by(
        role="technician",
        is_active=True
    ).all()

    return render_template(
        "admin_tickets.html",
        tickets=tickets,
        technicians=technicians
    )


# Assign Ticket to Technician
@admin.route("/assign-ticket/<int:ticket_id>", methods=["POST"])
@login_required
def assign_ticket(ticket_id):

    if current_user.role != "admin":
        return redirect(url_for("home"))

    ticket = db.session.get(Ticket, ticket_id)

    if not ticket:
        flash("Ticket not found.", "danger")
        return redirect(url_for("admin.manage_tickets"))

    technician_id = request.form.get("technician_id", type=int)

    technician = User.query.filter_by(
        id=technician_id,
        role="technician",
        is_active=True
    ).first()

    if not technician:
        flash("Please select a valid technician.", "danger")
        return redirect(url_for("admin.manage_tickets"))

    old_assignee = ticket.assigned_to_id

    ticket.assigned_to_id = technician.id
    ticket.status = "Assigned"

    history = TicketHistory(
        ticket_id=ticket.id,
        actor_id=current_user.id,
        action="Ticket Assigned",
        old_value=str(old_assignee) if old_assignee else "Unassigned",
        new_value=technician.username
    )

    activity = ActivityLog(
        actor_id=current_user.id,
        event="Ticket Assigned",
        details=f"Ticket #{ticket.id} assigned to {technician.username}"
    )

    db.session.add(history)
    db.session.add(activity)
    db.session.commit()

    flash("Ticket assigned successfully!", "success")

    return redirect(url_for("admin.manage_tickets"))
