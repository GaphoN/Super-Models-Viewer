import subprocess
import os


def convert_fbx_to_glb(input_path, output_path):
    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        fbx2gltf_path = os.path.join(base_dir, 'bin', 'FBX2glTF.exe')

        if not os.path.exists(fbx2gltf_path):
            return False, f'FBX2glTF.exe не найден в {base_dir}. Поместите файл туда.'

        cmd = [
            fbx2gltf_path,
            '--input', input_path,
            '--output', output_path,  # Путь к итоговому файлу
            '--binary'
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

        if result.returncode != 0:
            return False, result.stderr or 'Неизвестная ошибка конвертации'

        expected_output = output_path.replace('.glb', '_out.glb')
        if os.path.exists(expected_output) and not os.path.exists(output_path):
            os.rename(expected_output, output_path)

        return True, None

    except Exception as e:
        return False, str(e)