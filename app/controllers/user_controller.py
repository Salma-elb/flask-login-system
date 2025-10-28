
from flask import Blueprint, render_template, request, session, redirect, url_for
from ..models.user import User
from .. import db, bcrypt
import re

user_bp = Blueprint("user", __name__)

@user_bp.route("/")
def index():
    return render_template("home.html")

@user_bp.route("/login", methods=["GET"])
def login_page():
    return render_template("login.html")

@user_bp.route("/login", methods=["POST"])
def login():
    email = request.form["email"]
    password = request.form["password"]
    user = User.query.filter_by(email=email).first()
    if user and bcrypt.check_password_hash(user.password, password):
        session["email"] = email
        session["name"] = user.name
        session["created_at"] = user.created_at.strftime('%d/%m/%Y')  # Format de date
        return redirect(url_for("user.profile"))
    return render_template("login.html", error="Email ou mot de passe incorrect.")

@user_bp.route("/signup", methods=["GET"])
def signup_page():
    return render_template("signup.html")

@user_bp.route("/signup", methods=["POST"])
def signup():
    email = request.form["email"]
    password = request.form["password"]
    name = request.form["name"]
    
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        return render_template("signup.html", error="Email invalide.")
    if len(password) < 6:
        return render_template("signup.html", error="Le mot de passe doit avoir au moins 6 caractères.")
    if not name or len(name.strip()) < 2:
        return render_template("signup.html", error="Le nom doit avoir au moins 2 caractères.")
    
    if not User.query.filter_by(email=email).first():
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        new_user = User(email=email, password=hashed_password, name=name)
        db.session.add(new_user)
        db.session.commit()
        return render_template("login.html", success="Inscription réussie ! Connectez-vous.")
    return render_template("signup.html", error="Cet email est déjà utilisé.")

@user_bp.route("/profile")
def profile():
    if "email" in session:
        return render_template("profile.html", 
                             email=session["email"], 
                             name=session["name"],
                             created_at=session.get("created_at"))
    return redirect(url_for("user.login_page"))

# pour la mise à jour du profil
@user_bp.route("/update_profile", methods=["GET", "POST"])
def update_profile():
    if "email" not in session:
        return redirect(url_for("user.login_page"))
    
    user = User.query.filter_by(email=session["email"]).first()
    
    if request.method == "POST":
        new_name = request.form["name"]
        new_password = request.form["password"]
        
        if len(new_name.strip()) < 2:
            return render_template("update_profile.html", error="Le nom doit avoir au moins 2 caractères.")
        
        user.name = new_name
        if new_password:
            if len(new_password) < 6:
                return render_template("update_profile.html", error="Le mot de passe doit avoir au moins 6 caractères.")
            user.password = bcrypt.generate_password_hash(new_password).decode('utf-8')
        
        db.session.commit()
        session["name"] = new_name
        return redirect(url_for("user.profile"))
    
    return render_template("update_profile.html", name=user.name)

@user_bp.route("/logout")
def logout():
    session.pop("email", None)
    session.pop("name", None)
    session.pop("created_at", None)
    return redirect(url_for("user.index"))