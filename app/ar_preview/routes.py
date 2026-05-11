import os
from flask import jsonify, url_for, render_template
from flask_login import login_required, current_user
from app.ar_preview import bp
from app.models.asset import Asset


@bp.route('/api/model/<int:asset_id>')
@login_required
def ger_ar_model_data(asset_id):
    asset = Asset.query.get_or_404(asset_id)
    if asset.user_id != current_user.id:
        return jsonify({'error': 'Доступ запрещён'}), 403
    if not asset.is_ready():
        return jsonify({'error': 'Модель не готова'}), 400

    glb_filename = os.path.basename(asset.glb_path)
    glb_url = url_for('static', filename=f'uploads/glb/{glb_filename}', _external=True)

    return jsonify({
        'glb_url': glb_url,
        'filename': asset.original_filename,
        'file_size': asset.file_size,
        'formatted_size': asset.get_formatted_size()
    })


@bp.route('/viewer/<int:asset_id>')
@login_required
def web_ar_viewer(asset_id):
    asset = Asset.query.get_or_404(asset_id)
    if asset.user_id != current_user.id:
        return jsonify({'error': 'Доступ запрещён'}), 403
    if not asset.is_ready():
        return jsonify({'error': 'Модель не готова'}), 400
    return render_template('ar_webcam.html', asset=asset)