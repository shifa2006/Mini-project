
from flask import Flask, jsonify, render_template
from config import Config
from extensions import db, login_manager

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
login_manager.init_app(app)

# Import database models
from models.user import User
from models.ticket import Ticket, TicketHistory, ActivityLog

# Register authentication routes
from routes.auth import auth
app.register_blueprint(auth)

# Register admin routes
from routes.admin import admin
app.register_blueprint(admin)

# Register technician routes
from routes.technician import technician
app.register_blueprint(technician)

# Register user routes
from routes.user import user
app.register_blueprint(user)


# Load logged-in users
@login_manager.user_loader
def load_user(user_id):
    try:
        return db.session.get(User, int(user_id))
    except (ValueError, TypeError):
        return None


# Homepage
@app.route("/")
def home():
    return render_template("index.html")


# Database health check
@app.route("/health")
def health():
    try:
        with db.engine.connect() as connection:
            connection.exec_driver_sql("SELECT 1")

        return jsonify({
            "status": "success",
            "message": "Database connected successfully"
        })

    except Exception as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    print("College IT Helpdesk Backend Started!")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
