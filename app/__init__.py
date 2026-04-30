from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    
    login_manager.login_view = 'auth.login'
    login_manager.login_message = '请先登录以访问此页面'
    
    from app.routes.auth import auth
    from app.routes.main import main
    from app.routes.donation_center import donation_center
    from app.routes.appointment import appointment
    from app.routes.health_screening import health_screening
    from app.routes.donation_record import donation_record
    from app.routes.statistics import statistics
    from app.routes.certificate import certificate
    from app.routes.reminder import reminder
    
    app.register_blueprint(auth, url_prefix='/auth')
    app.register_blueprint(main)
    app.register_blueprint(donation_center, url_prefix='/centers')
    app.register_blueprint(appointment, url_prefix='/appointments')
    app.register_blueprint(health_screening, url_prefix='/screening')
    app.register_blueprint(donation_record, url_prefix='/records')
    app.register_blueprint(statistics, url_prefix='/statistics')
    app.register_blueprint(certificate, url_prefix='/certificates')
    app.register_blueprint(reminder, url_prefix='/reminders')
    
    from app.models import User
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    with app.app_context():
        db.create_all()
    
    return app
