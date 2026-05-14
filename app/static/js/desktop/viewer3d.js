async function open3DViewer(assetId) {
    const modal = new bootstrap.Modal(document.getElementById('viewer3dModal'));
    modal.show();

    const container = document.getElementById('viewer3dContainer');

    // Сбрасываем состояние
    resetViewerUI(container);

    try {
        // Получаем URL модели через API
        const response = await fetch(`/ar/api/model/${assetId}`);
        if (!response.ok) throw new Error(`API error: ${response.status}`);
        const data = await response.json();
        if (!data.glb_url) throw new Error('URL модели не получен');

        await initViewer(container, data.glb_url);
    } catch (error) {
        showViewerError(container, error.message);
    }
}

/**
 * Сбрасывает UI просмотрщика к начальному состоянию.
 * @param {HTMLElement} container
 */
function resetViewerUI(container) {
    container.innerHTML = `
        <div class="viewer-loading">
            <div class="spinner-border"></div>
            <p>Загрузка модели...</p>
        </div>
        <div class="viewer-stats" style="display:none;">
            Полигонов: <span id="polyCount">—</span>
        </div>
        <div class="viewer-fullscreen-btn" onclick="toggleFullscreen()" title="Полный экран (F)">
            <i class="bi bi-arrows-fullscreen"></i>
        </div>
        <div class="viewer-controls-hint" style="display:none;">
            <div class="hint-title"><i class="bi bi-mouse"></i> Управление</div>
            <div><span class="hint-icon">🖱️</span> Вращение — левая кнопка</div>
            <div><span class="hint-icon">🔍</span> Масштаб — колёсико</div>
            <div><span class="hint-icon">✋</span> Перемещение — правая кнопка</div>
            <div style="margin-top:6px; opacity:0.5; font-size:11px;">Исчезнет через 8 секунд</div>
        </div>
        <div class="viewer-progress">
            <div class="viewer-progress-bar" id="viewerProgressBar"></div>
        </div>
    `;
}

/**
 * Показывает сообщение об ошибке в контейнере.
 * @param {HTMLElement} container
 * @param {string} message
 */
function showViewerError(container, message) {
    container.innerHTML = `
        <div class="viewer-error">
            <i class="bi bi-exclamation-triangle-fill"></i>
            <h5>Ошибка загрузки</h5>
            <p>${message}</p>
            <button class="btn btn-outline-light btn-sm mt-2" onclick="location.reload()">
                <i class="bi bi-arrow-repeat"></i> Попробовать снова
            </button>
        </div>
    `;
}

/**
 * Инициализирует Three.js сцену и загружает модель.
 * @param {HTMLElement} container - DOM-элемент для рендерера
 * @param {string} modelUrl - URL GLB-файла
 */
async function initViewer(container, modelUrl) {
    // Очищаем контейнер, но сохраняем UI-элементы
    container.innerHTML = '';

    // Создаём UI-элементы заново
    const statsDiv = document.createElement('div');
    statsDiv.className = 'viewer-stats';
    statsDiv.innerHTML = 'Полигонов: <span id="polyCount">—</span>';
    container.appendChild(statsDiv);

    const fullscreenBtn = document.createElement('div');
    fullscreenBtn.className = 'viewer-fullscreen-btn';
    fullscreenBtn.title = 'Полный экран (F)';
    fullscreenBtn.innerHTML = '<i class="bi bi-arrows-fullscreen"></i>';
    fullscreenBtn.onclick = function() {
    const container = document.getElementById('viewer3dContainer');
    if (document.fullscreenElement) {
        document.exitFullscreen();
    } else {
        container.requestFullscreen();
    }
};
    container.appendChild(fullscreenBtn);

    const controlsHint = document.createElement('div');
    controlsHint.className = 'viewer-controls-hint';
    controlsHint.innerHTML = `
        <div class="hint-title"><i class="bi bi-mouse"></i> Управление</div>
        <div><span class="hint-icon">🖱️</span> Вращение — левая кнопка</div>
        <div><span class="hint-icon">🔍</span> Масштаб — колёсико</div>
        <div><span class="hint-icon">✋</span> Перемещение — правая кнопка</div>
        <div><span class="hint-icon">📱</span> Сброс вида — <kbd>R</kbd></div>
        <div style="margin-top:6px; opacity:0.5; font-size:11px;">Исчезнет через 8 секунд</div>
    `;
    controlsHint.style.display = 'block';
    container.appendChild(controlsHint);

    const progressBar = document.createElement('div');
    progressBar.className = 'viewer-progress';
    progressBar.innerHTML = '<div class="viewer-progress-bar" id="viewerProgressBar"></div>';
    container.appendChild(progressBar);

    // Авто-скрытие подсказки через 8 секунд
    let hintTimeout = setTimeout(() => {
        controlsHint.style.opacity = '0';
        setTimeout(() => { controlsHint.style.display = 'none'; }, 500);
    }, 8000);

    // Показать подсказку снова при движении мыши
    container.addEventListener('mousemove', () => {
        controlsHint.style.display = 'block';
        controlsHint.style.opacity = '1';
        clearTimeout(hintTimeout);
        hintTimeout = setTimeout(() => {
            controlsHint.style.opacity = '0';
            setTimeout(() => { controlsHint.style.display = 'none'; }, 500);
        }, 8000);
    });

    // === Three.js инициализация ===

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x1a1a2e);

    // Камера
    const camera = new THREE.PerspectiveCamera(
        45,
        container.clientWidth / container.clientHeight,
        0.1,
        1000
    );
    camera.position.set(3, 1.5, 4);

    // Рендерер
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(container.clientWidth, container.clientHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.2;
    container.appendChild(renderer.domElement);

    // OrbitControls
    const controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.autoRotate = true;
    controls.autoRotateSpeed = 1.0;
    controls.enableZoom = true;
    controls.zoomSpeed = 1.2;
    controls.enablePan = true;
    controls.panSpeed = 0.8;
    controls.target.set(0, 0.5, 0);
    controls.minDistance = 0.5;
    controls.maxDistance = 20;

    // === Освещение ===

    // Окружающий свет
    const ambientLight = new THREE.AmbientLight(0x404060, 0.5);
    scene.add(ambientLight);

    // Основной направленный свет (солнце)
    const keyLight = new THREE.DirectionalLight(0xffffff, 1.0);
    keyLight.position.set(5, 8, 5);
    keyLight.castShadow = true;
    keyLight.shadow.mapSize.width = 2048;
    keyLight.shadow.mapSize.height = 2048;
    keyLight.shadow.camera.near = 0.5;
    keyLight.shadow.camera.far = 50;
    keyLight.shadow.camera.left = -10;
    keyLight.shadow.camera.right = 10;
    keyLight.shadow.camera.top = 10;
    keyLight.shadow.camera.bottom = -10;
    keyLight.shadow.bias = -0.0001;
    scene.add(keyLight);

    // Заполняющий свет
    const fillLight = new THREE.DirectionalLight(0x8899ff, 0.4);
    fillLight.position.set(-3, 1, -2);
    scene.add(fillLight);

    // Подсветка снизу (rim light)
    const rimLight = new THREE.DirectionalLight(0xff8844, 0.3);
    rimLight.position.set(0, -1, 3);
    scene.add(rimLight);

    // Hemisphere light для естественного неба/земли
    const hemiLight = new THREE.HemisphereLight(0x4488ff, 0x002244, 0.3);
    scene.add(hemiLight);

    // === Сетка и окружение ===

    // Напольная сетка
    const gridHelper = new THREE.PolarGridHelper(8, 32, 24, 64, 0x444466, 0x222244);
    gridHelper.position.y = -2;
    scene.add(gridHelper);

    // === Загрузка модели ===

    const loader = new THREE.GLTFLoader();

    loader.load(
        modelUrl,
        (gltf) => {
            const model = gltf.scene;

            // Вычисляем bounding box
            const box = new THREE.Box3().setFromObject(model);
            const size = box.getSize(new THREE.Vector3());
            const center = box.getCenter(new THREE.Vector3());
            const maxDim = Math.max(size.x, size.y, size.z);

            // Масштабируем чтобы модель помещалась в сцену
            const scale = 2.5 / maxDim;
            model.scale.setScalar(scale);

            // Центрируем модель
            model.position.set(
                -center.x * scale,
                -center.y * scale,
                -center.z * scale
            );

            // Активируем тени для всех мешей
            let totalPolygons = 0;
            model.traverse((node) => {
                if (node.isMesh) {
                    node.castShadow = true;
                    node.receiveShadow = true;

                    // Считаем полигоны
                    if (node.geometry.index) {
                        totalPolygons += node.geometry.index.count / 3;
                    } else if (node.geometry.attributes.position) {
                        totalPolygons += node.geometry.attributes.position.count / 3;
                    }
                }
            });

            scene.add(model);

            // Обновляем камеру
            controls.target.set(0, size.y * scale * 0.3, 0);
            camera.position.set(maxDim * 1.5, maxDim * 0.8, maxDim * 1.5);
            camera.lookAt(controls.target);

            // Показываем статистику
            document.getElementById('polyCount').textContent =
                totalPolygons > 0 ? totalPolygons.toLocaleString() : '—';
            statsDiv.style.display = 'block';

            // Скрываем прогресс-бар
            progressBar.style.display = 'none';

            console.log(`Модель загружена: ${totalPolygons.toLocaleString()} полигонов`);
        },
        (xhr) => {
            // Прогресс загрузки
            if (xhr.total > 0) {
                const percent = Math.floor((xhr.loaded / xhr.total) * 100);
                const progressBarInner = document.getElementById('viewerProgressBar');
                if (progressBarInner) {
                    progressBarInner.style.width = percent + '%';
                }
                console.log('Загрузка: ' + percent + '%');
            }
        },
        (error) => {
            console.error('Ошибка загрузки модели:', error);
            showViewerError(container, 'Не удалось загрузить 3D-модель');
        }
    );

    // === Анимация ===

    function animate() {
        requestAnimationFrame(animate);

        controls.update();
        renderer.render(scene, camera);
    }
    animate();

    // === Обработка ресайза ===

    const resizeObserver = new ResizeObserver(() => {
        const w = container.clientWidth;
        const h = container.clientHeight;
        renderer.setSize(w, h);
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
    });
    resizeObserver.observe(container);

    // === Горячие клавиши ===

    function onKeyDown(e) {
        if (!document.getElementById('viewer3dModal').classList.contains('show')) return;

        switch(e.key.toLowerCase()) {
            case 'r':
                // Сброс вида
                controls.target.set(0, 0.5, 0);
                camera.position.set(maxDim * 1.5, maxDim * 0.8, maxDim * 1.5);
                controls.update();
                break;
            case 'f':
                // Полный экран
                e.preventDefault();
                toggleFullscreen();
                break;
        }
    }

    document.addEventListener('keydown', onKeyDown);

    // Убираем обработчик при закрытии модального окна
    const modalEl = document.getElementById('viewer3dModal');
    const observer = new MutationObserver(() => {
        if (!modalEl.classList.contains('show')) {
            document.removeEventListener('keydown', onKeyDown);
            observer.disconnect();
        }
    });
    observer.observe(modalEl, { attributes: true, attributeFilter: ['class'] });
}

window.open3DViewer = open3DViewer;