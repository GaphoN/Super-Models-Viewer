import os
from flask import jsonify, url_for, render_template
from flask_login import login_required, current_user
from app.ar_preview import bp
from app.models.asset import Asset


@bp.route('/api/model/<int:asset_id>')
@login_required
def get_ar_model_data(asset_id):
    """API для получения URL модели (обычной или демо)."""
    asset = Asset.query.get_or_404(asset_id)
    if asset.user_id != current_user.id:
        return jsonify({'error': 'Доступ запрещён'}), 403
    if not asset.is_ready():
        return jsonify({'error': 'Модель не готова'}), 400

    if asset.is_demo:
        glb_url = url_for('static', filename=f'uploads/demo_glb/{os.path.basename(asset.glb_path)}', _external=True)
    else:
        glb_filename = os.path.basename(asset.glb_path)
        glb_url = url_for('static', filename=f'uploads/glb/{glb_filename}', _external=True)

    return jsonify({
        'glb_url': glb_url,
        'filename': asset.original_filename,
        'file_size': asset.file_size,
        'formatted_size': asset.get_formatted_size()
    })


@bp.route('/api/demo-model/<int:demo_id>')
@login_required
def get_demo_model(demo_id):
    from app.models.demo_asset import DemoAsset
    demo = DemoAsset.query.get_or_404(demo_id)

    glb_url = url_for('static', filename=f'uploads/demo_glb/{os.path.basename(demo.glb_path)}', _external=True)
    return jsonify({'glb_url': glb_url, 'filename': demo.display_name})


@bp.route('/viewer-demo/<int:demo_id>')
@login_required
def web_ar_viewer_demo(demo_id):
    from app.models.demo_asset import DemoAsset
    demo = DemoAsset.query.get_or_404(demo_id)

    glb_filename = os.path.basename(demo.glb_path)
    glb_url = url_for('static', filename=f'uploads/demo_glb/{glb_filename}', _external=True)

    return render_template('ar_webcam_demo.html', glb_url=glb_url, asset_name=demo.display_name)


@bp.route('/viewer/<int:asset_id>')
@login_required
def web_ar_viewer(asset_id):
    asset = Asset.query.get_or_404(asset_id)
    if asset.user_id != current_user.id:
        return jsonify({'error': 'Доступ запрещён'}), 403
    if not asset.is_ready():
        return jsonify({'error': 'Модель не готова'}), 400
    return render_template('ar_webcam.html', asset=asset)