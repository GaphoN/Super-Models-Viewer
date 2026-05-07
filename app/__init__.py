from flask import Flask, render_template
from app.config import Config
from app.extensions import db

def create_app(config_class=Config):

    app = Flask(__name__)
    app.config.from_object(config_class)
    db.init_app(app)

    @app.route('/')
    def index():
        return render_template('index.html')

    return app