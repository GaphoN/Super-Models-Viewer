from flask import Blueprint

bp = Blueprint('ar_preview', __name__)

from app.ar_preview import routes