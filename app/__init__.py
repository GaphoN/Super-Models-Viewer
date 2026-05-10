from flask import Flask, render_template
from werkzeug.utils import redirect

from app.config import Config
from app.extensions import db
from app.extensions import login_manager
from flask_migrate import Migrate


migrate = Migrate()

def create_app(config_class=Config):

    app = Flask(__name__)
    app.config.from_object(config_class)
    db.init_app(app)

    login_manager.init_app(app)
    migrate.init_app(app, db)

    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Пожалуйста, войдите для доступа'
    login_manager.login_message_category = 'info'

    @login_manager.user_loader
    def load_user(user_id):
        from app.models.user import User
        return User.query.get(int(user_id))

    from app.auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')

    from app.assets import bp as assets_bp
    app.register_blueprint(assets_bp, url_prefix='/assets')

    from app.ar_preview import bp as ar_bp
    app.register_blueprint(ar_bp, url_prefix='/ar')

    @app.route('/')
    def index():
        from flask_login import current_user
        '''if current_user.is_authenticated:
            return redirect(url_for(assets.dashboard))'''

        return render_template('index.html')

    return app