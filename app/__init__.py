from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_session import Session
from flask_bcrypt import Bcrypt
from .config import Config

db = SQLAlchemy()
bcrypt = Bcrypt()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    db.init_app(app)
    bcrypt.init_app(app)
    Session(app)

    from .models.user import User

    with app.app_context():
        db.drop_all()  # Supprime toutes les tables existantes
        db.create_all()  # Recrée les tables avec la nouvelle structure
        tables = db.inspect(db.engine).get_table_names()
        print("Tables actuelles :", tables)
        columns = db.inspect(db.engine).get_columns('user')
        print("Colonnes de la table 'user' :", [col['name'] for col in columns])

    from .controllers.user_controller import user_bp
    app.register_blueprint(user_bp)

    return app