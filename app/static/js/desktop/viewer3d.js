// app/static/js/desktop/viewer3d.js

async function open3DViewer(assetId) {
    const modal = new bootstrap.Modal(document.getElementById('viewer3dModal'));
    modal.show();

    const container = document.getElementById('viewer3dContainer');
    container.innerHTML = '<div class="text-center text-white p-5"><div class="spinner-border"></div><p>Загрузка...</p></div>';

    try {
        const response = await fetch(`/ar/api/model/${assetId}`);
        const data = await response.json();
        if (!data.glb_url) throw new Error('Модель не найдена');
        await initViewer(container, data.glb_url);
    } catch (error) {
        container.innerHTML = `<div class="text-center text-danger p-5"><p>Ошибка: ${error.message}</p></div>`;
    }
}

async function initViewer(container, modelUrl) {
    container.innerHTML = '';

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x2a2a2a);

    const camera = new THREE.PerspectiveCamera(45, container.clientWidth / container.clientHeight, 0.1, 1000);
    camera.position.set(2, 1, 3);

    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(container.clientWidth, container.clientHeight);
    renderer.shadowMap.enabled = true;
    container.appendChild(renderer.domElement);

    const controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.05;
    controls.autoRotate = true;
    controls.autoRotateSpeed = 1.5;
    controls.enableZoom = true;
    controls.enablePan = true;
    controls.target.set(0, 0.5, 0);

    scene.add(new THREE.AmbientLight(0x404060));

    const dirLight = new THREE.DirectionalLight(0xffffff, 1);
    dirLight.position.set(1, 2, 1);
    dirLight.castShadow = true;
    scene.add(dirLight);

    const backLight = new THREE.PointLight(0x4466ff, 0.5);
    backLight.position.set(-1, 0.5, -1);
    scene.add(backLight);

    const gridHelper = new THREE.GridHelper(10, 20, 0x888888, 0x444444);
    gridHelper.position.y = -0.5;
    scene.add(gridHelper);

    const loader = new THREE.GLTFLoader();
    loader.load(
        modelUrl,
        (gltf) => {
            const model = gltf.scene;
            const box = new THREE.Box3().setFromObject(model);
            const size = box.getSize(new THREE.Vector3());
            const center = box.getCenter(new THREE.Vector3());
            const maxDim = Math.max(size.x, size.y, size.z);
            const scale = 2.0 / maxDim;
            model.scale.setScalar(scale);
            model.position.sub(center.multiplyScalar(scale));
            model.position.y += size.y * scale / 2;

            model.traverse((node) => {
                if (node.isMesh) {
                    node.castShadow = true;
                    node.receiveShadow = true;
                }
            });

            scene.add(model);
            controls.target.copy(center.multiplyScalar(scale));
        },
        (xhr) => {
            const percent = Math.floor((xhr.loaded / xhr.total) * 100);
            console.log('Загрузка: ' + percent + '%');
        },
        (error) => {
            console.error('Ошибка загрузки модели:', error);
        }
    );

    function animate() {
        requestAnimationFrame(animate);
        controls.update();
        renderer.render(scene, camera);
    }
    animate();

    const resizeObserver = new ResizeObserver(() => {
        const w = container.clientWidth;
        const h = container.clientHeight;
        renderer.setSize(w, h);
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
    });
    resizeObserver.observe(container);
}

window.open3DViewer = open3DViewer;