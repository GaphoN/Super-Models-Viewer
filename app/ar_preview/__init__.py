from flask import Blueprint

bp = Blueprint('preview', __name__)

from app.ar_preview import routes