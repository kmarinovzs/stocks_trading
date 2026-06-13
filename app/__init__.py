import os
from flask import Flask
from extensions import db, login_manager, mail
from .blueprint import main_bp
from app.filters import init_filters
from config import ProductionConfig, TestingConfig, DevelopmentConfig, load_dotenv
from flask_migrate import Migrate

load_dotenv()

profiles = {'development': DevelopmentConfig,
            'testing': TestingConfig,
            'production': ProductionConfig}


def create_app():
    app = Flask(__name__)
    migrate = Migrate(app, db)
    init_filters(app)

    profile = os.environ.get('APP_ENV', default='development')
    app.config.from_object(profiles[profile])

    login_manager.init_app(app)
    db.init_app(app)
    mail.init_app(app)
    migrate.init_app(app, db)
    
    from app.auth import routes
    from app.operations import routes
    from .commands import seed_tickers_command

    app.cli.add_command(seed_tickers_command)
    
    print("BLUEPRINT:", main_bp)
    print("TYPE:", type(main_bp))

    app.register_blueprint(main_bp)

    with app.app_context():
        db.create_all()

    return app


