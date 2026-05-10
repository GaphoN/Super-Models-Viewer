import subprocess
import os
import shutil


def convert_fbx_to_glb(input_path, output_path):
    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        fbx2gltf_path = os.path.join(base_dir, 'bin', 'FBX2glTF.exe')

        if not fbx2gltf_path:
            return False, 'FBX2glTF не установлен. Установите с GitHub: facebookincubator/FBX2glTF'

        cmd = [fbx2gltf_path, '--input', input_path, '--output', output_path, '--binary']
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

        if result.returncode != 0:
            return False, result.stderr or 'Неизвестная ошибка конвертации'

        expected = output_path.replace('.glb', '_out.glb')
        if os.path.exists(expected):
            if os.path.exists(output_path):
                os.remove(output_path)
            os.rename(expected, output_path)

        if not os.path.exists(output_path):
            return False, 'Выходной файл не создан'

        return True, None

    except subprocess.TimeoutExpired:
        return False, 'Превышено время конвертации (5 минут)'
    except Exception as e:
        return False, str(e)