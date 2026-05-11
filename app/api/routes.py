from flask import jsonify
from flask_login import login_required, current_user
from app.api import bp
from app.models.asset import Asset


@bp.route('/assets')
@login_required
def get_assets():
    assets = Asset.query.filter_by(user_id=current_user.id).order_by(Asset.created_at.desc()).all()
    return jsonify([a.to_dict() for a in assets])


@bp.route('/asset/<int:id>')
@login_required
def get_asset(id):
    asset = Asset.query.get_or_404(id)
    if asset.user_id != current_user.id:
        return jsonify({'error': 'Доступ запрещён'}), 403
    return jsonify(asset.to_dict())