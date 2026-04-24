from flask import Blueprint

bp = Blueprint('voting', __name__, template_folder='templates')

# Exclude this blueprint from CSRF protection
from flask_wtf.csrf import CSRFProtect

csrf = CSRFProtect()

@bp.before_request
def csrf_protect():
    csrf.exempt(bp)

from src.voting import routes
