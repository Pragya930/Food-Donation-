import os
from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user, login_user, logout_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

from extensions import db, login_manager
from models import User, Donation, NGORequest\



def create_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")

   
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-change-me")
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///food_donation.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "login"

    with app.app_context():
        db.create_all()

   
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))


    @app.route("/")
    def index():
        return render_template("index.html")


    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            role = request.form.get("role", "donor")

            if not name or not email or not password:
                flash("Please fill all fields.", "danger")
                return redirect(url_for("register"))

            if User.query.filter_by(email=email).first():
                flash("Email already registered.", "warning")
                return redirect(url_for("login"))

            user = User(
                name=name,
                email=email,
                password_hash=generate_password_hash(password),
                role=role
            )
            db.session.add(user)
            db.session.commit()

            flash("Account created!", "success")
            return redirect(url_for("login"))

        return render_template("register.html")

  
    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form.get("email").strip().lower()
            password = request.form.get("password")

            user = User.query.filter_by(email=email).first()
            if not user or not check_password_hash(user.password_hash, password):
                flash("Invalid email or password", "danger")
                return redirect(url_for("login"))

            login_user(user)
            return redirect(url_for("dashboard"))

        return render_template("login.html")

    
    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        return redirect(url_for("index"))


    @app.route("/dashboard")
    @login_required
    def dashboard():
        donations = Donation.query.filter_by(user_id=current_user.id).all()
        total_donations = len(donations)

        return render_template(
            "dashboard.html",
            user=current_user,
            donations=donations,
            total_donations=total_donations
        )

    
    @app.route("/add-donation", methods=["GET", "POST"])
    @login_required
    def add_donation():
        if request.method == "POST":
            food_item = request.form.get("food_item")
            quantity = request.form.get("quantity")
            pickup_address = request.form.get("pickup_address")
            contact = request.form.get("contact")
            notes = request.form.get("notes")
            pickup_datetime_str = request.form.get("pickup_datetime")

            if not food_item or not quantity or not pickup_address or not contact:
                flash("Please fill all fields!", "danger")
                return redirect(url_for("add_donation"))

            pickup_datetime = None
            if pickup_datetime_str:
                # Convert string to datetime object
                pickup_datetime = datetime.strptime(pickup_datetime_str, "%Y-%m-%dT%H:%M")

            donation = Donation(
                food_item=food_item,
                quantity=quantity,
                pickup_address=pickup_address,
                contact=contact,
                notes=notes,
                pickup_datetime=pickup_datetime,
                user_id=current_user.id
            )
            db.session.add(donation)
            db.session.commit()
            flash("Donation added!", "success")
            return redirect(url_for("dashboard"))

        return render_template("add_donation.html", user=current_user)

    
    @app.route("/ngo-requests", methods=["GET", "POST"])
    @login_required
    def ngo_requests():
        if request.method == "POST":
            ngo_name = request.form.get("ngo_name")
            ngo_email = request.form.get("ngo_email")
            location = request.form.get("location")
            requirement = request.form.get("requirement")

            if not ngo_name or not ngo_email or not location or not requirement:
                flash("Please fill all fields!", "danger")
                return redirect(url_for("ngo_requests"))

            new_request = NGORequest(
                ngo_name=ngo_name,
                ngo_email=ngo_email,
                location=location,
                requirement=requirement,
                user_id=current_user.id
            )
            db.session.add(new_request)
            db.session.commit()
            flash("NGO Request submitted!", "success")
            return redirect(url_for("ngo_requests"))

        ngo_requests_list = NGORequest.query.filter_by(user_id=current_user.id).all()
        return render_template(
            "ngo_requests.html",
            user=current_user,
            ngo_requests=ngo_requests_list
        )

 
    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    return app



if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
