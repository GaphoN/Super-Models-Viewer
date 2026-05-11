import os
from flask import current_app
from app.extensions import db
from app.models.asset import Asset
from app.models.conversion_task import ConversionTask
from app.conversion.converter import convert_fbx_to_glb


def process_conversion_task(task_id):
    from app import create_app
    app = create_app()

    with app.app_context():
        task = ConversionTask.query.get(task_id)
        if not task:
            return

        asset = Asset.query.get(task.asset_id)
        if not asset:
            task.status = 'failed'
            task.error_message = 'Ассет не найден'
            db.session.commit()
            return

        try:
            task.status = 'processing'
            task.started_at = db.func.now()
            asset.status = 'processing'
            db.session.commit()

            upload_folder = current_app.config['UPLOAD_FOLDER']
            glb_path = os.path.join(upload_folder, 'glb', f'{asset.id}.glb')
            glb_path = os.path.relpath(glb_path, os.path.join(current_app.root_path, 'static'))

            success, error = convert_fbx_to_glb(asset.original_path, glb_path)

            if success:
                asset.status = 'completed'
                asset.glb_path = glb_path
                asset.processed_at = db.func.now()
                task.status = 'completed'
                task.completed_at = db.func.now()
            else:
                asset.status = 'failed'
                asset.error_message = error
                task.status = 'failed'
                task.error_message = error

        except Exception as e:
            asset.status = 'failed'
            asset.error_message = str(e)
            task.status = 'failed'
            task.error_message = str(e)

        db.session.commit()