import os
import uuid
from werkzeug.utils import secure_filename


ALLOWED_EXTENSIONS = {'fbx', 'obj', 'gltf', 'glb', 'zip', 'png', 'jpg', 'jpeg'}


def allowed_file(filename):
    if '.' not in filename:
        return False
    return filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_uploaded_file(file, upload_folder, subfolder='originals'):
    original_filename = secure_filename(file.filename)
    ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else ''
    unique_name = f"{uuid.uuid4().hex}.{ext}" if ext else uuid.uuid4().hex
    save_path = os.path.join(upload_folder, subfolder)
    os.makedirs(save_path, exist_ok=True)
    filepath = os.path.join(save_path, unique_name)
    file.save(filepath)
    return filepath