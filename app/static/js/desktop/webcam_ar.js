/**
 * AR-просмотрщик без маркеров.
 * Накладывает 3D-модель поверх видео с веб-камеры.
 */
let scene, camera, renderer;
let video, animationId;
let model;

/**
 * Запускает AR-просмотр: запрашивает камеру и загружает модель.
 * @param {number} assetId - ID ассета
 */
async function initWebAR(assetId) {
    const videoEl = document.getElementById('ar-video');
    const canvas = document.getElementById('ar-canvas');
    const loadingOverlay = document.getElementById('loading-overlay');
    const trackingStatus = document.getElementById('tracking-status');

    // Шаг 1: Запрос камеры
    try {
        const stream = await navigator.mediaDevices.getUserMedia({
            video: { width: { ideal: 1280 }, height: { ideal: 720 } }
        });
        videoEl.srcObject = stream;
        await videoEl.play();
        if (loadingOverlay) loadingOverlay.style.display = 'none';
        if (trackingStatus) trackingStatus.innerHTML = '<span class="badge bg-success">Камера активна</span>';
    } catch(e) {
        if (loadingOverlay) loadingOverlay.innerHTML = '<p class="text-danger">Ошибка камеры</p>';
        return;
    }

    // Шаг 2: Настройка Three.js
    scene = new THREE.Scene();
    camera = new THREE.PerspectiveCamera(60, videoEl.videoWidth / videoEl.videoHeight, 0.1, 100);
    camera.position.set(0, 0, 0);
    camera.lookAt(0, 0, -1);
    renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true });
    renderer.setSize(videoEl.videoWidth, videoEl.videoHeight);

    // Освещение
    scene.add(new THREE.AmbientLight(0xffffff, 0.6));
    const light = new THREE.DirectionalLight(0xffffff, 0.8);
    light.position.set(1, 2, 3);
    scene.add(light);

    // Шаг 3: Загрузка модели
    try {
        const response = await fetch(`/ar/api/model/${assetId}`);
        const data = await response.json();
        const loader = new THREE.GLTFLoader();
        loader.load(data.glb_url, (gltf) => {
            model = gltf.scene;
            const box = new THREE.Box3().setFromObject(model);
            const size = box.getSize(new THREE.Vector3());
            const center = box.getCenter(new THREE.Vector3());
            const maxDim = Math.max(size.x, size.y, size.z);
            const scale = 0.5 / maxDim;  // Масштаб модели
            model.scale.setScalar(scale);
            model.position.set(-center.x * scale, -center.y * scale, -1.5 - center.z * scale);
            scene.add(model);
            if (trackingStatus) trackingStatus.innerHTML = '<span class="badge bg-success">Модель загружена</span>';
        });
    } catch(e) {
        console.error('Ошибка загрузки модели:', e);
        return;
    }

    // Шаг 4: Анимация (вращение модели)
    function animate() {
        animationId = requestAnimationFrame(animate);
        if (model) model.rotation.y += 0.005;
        renderer.render(scene, camera);
    }
    animate();

    // Обработка изменения размера окна
    window.addEventListener('resize', () => {
        if (videoEl && renderer && camera) {
            renderer.setSize(videoEl.videoWidth, videoEl.videoHeight);
            camera.aspect = videoEl.videoWidth / videoEl.videoHeight;
            camera.updateProjectionMatrix();
        }
    });
}

// Очистка при уходе со страницы
window.addEventListener('beforeunload', () => {
    if (animationId) cancelAnimationFrame(animationId);
    const v = document.getElementById('ar-video');
    if (v && v.srcObject) v.srcObject.getTracks().forEach(t => t.stop());
});

window.initWebAR = initWebAR;