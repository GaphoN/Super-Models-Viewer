"""
Фоновые задачи конвертации.
Запускаются в отдельном потоке после загрузки файла.
"""
import os
import threading
import shutil
from flask import current_app
from app.extensions import db
from app.models.asset import Asset
from app.models.conversion_task import ConversionTask
from app.conversion.converter import convert_fbx_to_glb


def process_conversion_task(task_id):
    """
    Обрабатывает задачу конвертации в отдельном потоке.
    """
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
            # Обновляем статусы
            task.status = 'processing'
            task.started_at = db.func.now()
            asset.status = 'processing'
            db.session.commit()

            # === НАСТРОЙКА ПУТЕЙ ===
            upload_folder = current_app.config['UPLOAD_FOLDER']
            glb_folder = os.path.join(upload_folder, 'glb')
            os.makedirs(glb_folder, exist_ok=True)

            # Имя файла = ID ассета
            glb_filename = f'{asset.id}.glb'
            glb_path = os.path.join(glb_folder, glb_filename)

            # Логируем для отладки
            current_app.logger.info(f'Конвертация: {asset.original_path} -> {glb_path}')

            # === КОНВЕРТАЦИЯ ===
            success, error = convert_fbx_to_glb(asset.original_path, glb_path)

            if success:
                # Если FBX2glTF создал текстуры в текущей папке — удаляем их
                # Они не нужны, так как всё упаковано в GLB
                cleanup_temp_files()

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


def cleanup_temp_files():
    """
    Удаляет временные файлы, которые мог создать FBX2glTF.
    """
    try:
        wd = os.getcwd()
        for f in os.listdir(wd):
            if f.endswith('.bin') or f.endswith('.gltf'):
                path = os.path.join(wd, f)
                if os.path.isfile(path) and os.path.getctime(path) > (os.path.getmtime(path) - 10):
                    os.remove(path)
    except Exception:
        pass