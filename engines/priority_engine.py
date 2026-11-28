
from datetime import datetime, timedelta


def classify_ticket(title, description, category, severity="normal"):

    text = f"{title} {description} {category}".lower()

    # Critical issues
    if severity == "critical" or any(word in text for word in [
        "network down",
        "server down",
        "data loss",
        "security breach",
        "electric shock",
        "fire"
    ]):
        return {
            "priority": "High",
            "deadline_minutes": 45
        }

    # Urgent issues
    if severity == "urgent":
        return {
            "priority": "High",
            "deadline_minutes": 45
        }

    # Medium-priority issues
    if any(word in text for word in [
        "printer",
        "projector",
        "computer",
        "hardware",
        "wifi",
        "internet"
    ]):
        return {
            "priority": "Medium",
            "deadline_minutes": 40
        }

    # Low-priority issues
    if any(word in text for word in [
        "password",
        "login",
        "account"
    ]):
        return {
            "priority": "Low",
            "deadline_minutes": 20
        }

    return {
        "priority": "Medium",
        "deadline_minutes": 40
    }


def calculate_deadline(minutes):
    return datetime.utcnow() + timedelta(minutes=minutes)


def analyse_ticket(title, description, category, severity="normal"):
    result = classify_ticket(title, description, category, severity)
    result["deadline"] = calculate_deadline(result["deadline_minutes"])
    return result
