import os
import uuid
from flask import render_template, redirect, url_for, flash, request, current_app, jsonify
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.assets import bp
from app.assets.forms import AssetUploadForm
from app.models.asset import Asset
from app.models.user import User
from app.extensions import db
from app.utils.file_helpers import save_uploaded_file, allowed_file
from app.models.conversion_task import ConversionTask
import threading


@bp.route('/dashboard')
@login_required
def dashboard():
    from app.models.demo_asset import DemoAsset

    page = request.args.get('page', 1, type=int)
    per_page = 12

    # Демо-модели (для всех)
    demo_assets = DemoAsset.query.order_by(DemoAsset.created_at.desc()).all()

    # Обычные модели пользователя
    query = Asset.query.filter_by(user_id=current_user.id, is_demo=False) \
        .order_by(Asset.created_at.desc())
    assets = query.paginate(page=page, per_page=per_page)

    return render_template('assets/dashboard.html', assets=assets, demo_assets=demo_assets)


@bp.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    form = AssetUploadForm()
    if form.validate_on_submit():
        file = form.asset_file.data
        if file and allowed_file(file.filename):
            try:
                filepath = save_uploaded_file(file, current_app.config['UPLOAD_FOLDER'])
                asset = Asset(
                    user_id=current_user.id,
                    original_filename=secure_filename(file.filename),
                    original_path=filepath,
                    file_size=os.path.getsize(filepath),
                    status='pending',
                    display_name=form.display_name.data or None,
                    description=form.description.data or None
                )
                db.session.add(asset)
                db.session.flush()
                task = ConversionTask(asset_id=asset.id, task_type='fbx_to_glb', status='pending')
                db.session.add(task)
                db.session.commit()
                from app.conversion.tasks import process_conversion_task
                thread = threading.Thread(target=process_conversion_task, args=(task.id,), daemon=True)
                thread.start()
                flash('Файл загружен и поставлен в очередь на обработку', 'success')
                return redirect(url_for('assets.dashboard'))
            except Exception as e:
                db.session.rollback()
                flash(f'Ошибка при загрузке: {str(e)}', 'danger')
        else:
            flash('Недопустимый формат файла', 'danger')
    return render_template('assets/upload.html', form=form)


@bp.route('/asset/<int:id>')
@login_required
def detail(id):
    asset = Asset.query.get_or_404(id)
    if asset.user_id != current_user.id:
        flash('Доступ запрещён', 'danger')
        return redirect(url_for('assets.dashboard'))

    if asset.is_demo:
        return redirect(url_for('assets.dashboard'))

    return render_template('assets/detail.html', asset=asset)


@bp.route('/asset/<int:id>/delete', methods=['GET', 'POST'])
@login_required
def delete(id):
    asset = Asset.query.get_or_404(id)
    if asset.user_id != current_user.id:
        return jsonify({'error': 'Accrss denied'}), 403
    try:
        if asset.is_demo:
            flash('Демо-модели нельзя удалить', 'warning')
            return redirect(url_for('assets.dashboard'))
        if asset.original_path and os.path.exists(asset.original_path):
            os.remove(asset.original_path)
        if asset.glb_path and os.path.exists(asset.glb_path):
            os.remove(asset.glb_path)
        db.session.delete(asset)
        db.session.commit()
        flash('Ассет удалён', 'success')
    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'danger')
    return redirect(url_for('assets.dashboard'))


@bp.route('asset/<int:id>/download')
@login_required
def download(id):
    from flask import send_file
    asset = Asset.query.get_or_404(id)
    if asset.user_id != current_user.id:
        flash('Доступ запрещён', 'danger')
        return redirect(url_for('assets.dashboard'))
    if not asset.is_ready():
        flash('Модель не готова', 'warning')
        return redirect(url_for('assets.detail', id=id))
    return send_file(asset.glb_path, as_attachment=True,
                     download_name=f"{asset.original_filename.rsplit('.', 1)[0]}.glb")


@bp.route('/demo-upload', methods=['GET', 'POST'])
def demo_upload():
    from app.assets.forms import DemoUploadForm
    from app.models.demo_asset import DemoAsset
    form = DemoUploadForm()

    if form.validate_on_submit():
        file = form.asset_file.data
        try:
            demo_folder = current_app.config['DEMO_UPLOAD_FOLDER']
            os.makedirs(demo_folder, exist_ok=True)

            fbx_filename = f"{uuid.uuid4().hex}.fbx"
            fbx_path = os.path.join(demo_folder, fbx_filename)
            file.save(fbx_path)

            glb_filename = f"{uuid.uuid4().hex}.glb"
            glb_path = os.path.join(demo_folder, glb_filename)

            from app.conversion.converter import convert_fbx_to_glb
            success, error = convert_fbx_to_glb(fbx_path, glb_path)

            if not success:
                os.remove(fbx_path)
                flash(f'Ошибка конвертации: {error}', 'danger')
                return redirect(url_for('assets.demo_upload'))

            os.remove(fbx_path)

            # Создаём ОДНУ демо-модель для всех
            demo = DemoAsset(
                original_filename=file.filename,
                glb_path=glb_path,
                file_size=os.path.getsize(glb_path),
                display_name=form.display_name.data,
            )
            db.session.add(demo)
            db.session.commit()

            flash(f'Демо-модель "{form.display_name.data}" добавлена!', 'success')
            return redirect(url_for('assets.demo_upload'))

        except Exception as e:
            db.session.rollback()
            flash(f'Ошибка: {str(e)}', 'danger')

    demo_assets = DemoAsset.query.order_by(DemoAsset.created_at.desc()).all()
    return render_template('assets/demo_upload.html', form=form, demo_assets=demo_assets)