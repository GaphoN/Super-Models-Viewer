/**
 * 3D-просмотрщик моделей на Three.js.
 * Открывается в модальном окне при нажатии кнопки "3D-предпросмотр".
 */

/**
 * Открывает модальное окно и загружает 3D-модель.
 * @param {number} assetId - ID ассета для загрузки
 */
async function open3DViewer(assetId) {
    const modal = new bootstrap.Modal(document.getElementById('viewer3dModal'));
    modal.show();

    const container = document.getElementById('viewer3dContainer');
    container.innerHTML = '<div class="text-center text-white p-5"><div class="spinner-border"></div><p>Загрузка...</p></div>';

    try {
        // Получаем URL модели через API
        const response = await fetch(`/ar/api/model/${assetId}`);
        const data = await response.json();
        if (!data.glb_url) throw new Error('Модель не найдена');
        await initViewer(container, data.glb_url);
    } catch (error) {
        container.innerHTML = `<div class="text-center text-danger p-5"><p>Ошибка: ${error.message}</p></div>`;
    }
}

/**
 * Инициализирует Three.js сцену и загружает модель.
 * @param {HTMLElement} container - DOM-элемент для рендерера
 * @param {string} modelUrl - URL GLB-файла
 */
async function initViewer(container, modelUrl) {
    container.innerHTML = '';

    // Создаём сцену
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x2a2a2a);

    // Камера
    const camera = new THREE.PerspectiveCamera(45, container.clientWidth / container.clientHeight, 0.1, 1000);
    camera.position.set(2, 1, 3);

    // Рендерер
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(container.clientWidth, container.clientHeight);
    container.appendChild(renderer.domElement);

    // Управление (вращение, масштаб)
    const controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.autoRotate = true;

    // Освещение
    scene.add(new THREE.AmbientLight(0x404060));
    const light = new THREE.DirectionalLight(0xffffff, 1);
    light.position.set(1, 2, 1);
    scene.add(light);

    // Загружаем модель
    const loader = new THREE.GLTFLoader();
    loader.load(modelUrl, (gltf) => {
        const model = gltf.scene;
        const box = new THREE.Box3().setFromObject(model);
        const size = box.getSize(new THREE.Vector3());
        const maxDim = Math.max(size.x, size.y, size.z);
        model.scale.setScalar(2 / maxDim);
        scene.add(model);
    });

    // Анимация
    function animate() {
        requestAnimationFrame(animate);
        controls.update();
        renderer.render(scene, camera);
    }
    animate();
}

window.open3DViewer = open3DViewer;