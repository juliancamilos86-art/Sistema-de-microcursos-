from flask import Blueprint, render_template # type: ignore
from flask_jwt_extended import jwt_required

voip_ui_bp = Blueprint('voip_ui', __name__)

@voip_ui_bp.route('/voip')
@jwt_required(optional=True)
def voip_page():
    return render_template('voip_softphone.html')
