/**
 * animations.js - Three.js Starfield Space Background
 */

(function () {
    'use strict';

    const canvas = document.getElementById('bg-canvas');
    if (!canvas || typeof THREE === 'undefined') return;

    // Scene setup
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 2000);
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });

    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setClearColor(0x000000, 0);

    camera.position.z = 600;

    // ─── Stars ───────────────────────────────────
    const starCount = 2000;
    const positions = new Float32Array(starCount * 3);
    const colors = new Float32Array(starCount * 3);
    const sizes = new Float32Array(starCount);

    const colorPalette = [
        new THREE.Color(0xffffff),
        new THREE.Color(0xa78bfa),
        new THREE.Color(0x06b6d4),
        new THREE.Color(0xf9a8d4),
        new THREE.Color(0x93c5fd),
    ];

    for (let i = 0; i < starCount; i++) {
        positions[i * 3] = (Math.random() - 0.5) * 2000;
        positions[i * 3 + 1] = (Math.random() - 0.5) * 2000;
        positions[i * 3 + 2] = (Math.random() - 0.5) * 2000;

        const c = colorPalette[Math.floor(Math.random() * colorPalette.length)];
        colors[i * 3] = c.r;
        colors[i * 3 + 1] = c.g;
        colors[i * 3 + 2] = c.b;

        sizes[i] = Math.random() * 2.5 + 0.5;
    }

    const starGeo = new THREE.BufferGeometry();
    starGeo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    starGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    starGeo.setAttribute('size', new THREE.BufferAttribute(sizes, 1));

    const starMat = new THREE.PointsMaterial({
        size: 1.2,
        vertexColors: true,
        transparent: true,
        opacity: 0.85,
        sizeAttenuation: true,
    });

    const stars = new THREE.Points(starGeo, starMat);
    scene.add(stars);

    // ─── Nebula (large soft blobs) ───────────────
    function createNebulaBlob(color, x, y, z, radius) {
        const geo = new THREE.SphereGeometry(radius, 8, 8);
        const mat = new THREE.MeshBasicMaterial({
            color,
            transparent: true,
            opacity: 0.03,
            side: THREE.FrontSide,
        });
        const mesh = new THREE.Mesh(geo, mat);
        mesh.position.set(x, y, z);
        return mesh;
    }

    scene.add(createNebulaBlob(0x7c3aed, -300, 200, -400, 300));
    scene.add(createNebulaBlob(0x06b6d4, 300, -150, -500, 250));
    scene.add(createNebulaBlob(0xec4899, 0, 300, -600, 200));

    // ─── Mouse parallax ──────────────────────────
    let mouseX = 0, mouseY = 0;
    let targetX = 0, targetY = 0;

    document.addEventListener('mousemove', (e) => {
        mouseX = (e.clientX / window.innerWidth - 0.5) * 0.4;
        mouseY = (e.clientY / window.innerHeight - 0.5) * 0.3;
    });

    // ─── Resize ──────────────────────────────────
    window.addEventListener('resize', () => {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
    });

    // ─── Animation Loop ────────────────────────
    let frameId;
    const clock = new THREE.Clock();
    console.log('Space Background Initialized');

    function animate() {
        frameId = requestAnimationFrame(animate);
        const t = clock.getElapsedTime();

        // Faster rotation for more dynamic feel
        stars.rotation.x = t * 0.0002;
        stars.rotation.y = t * 0.0003;

        // Parallax
        targetX += (mouseX - targetX) * 0.05;
        targetY += (mouseY - targetY) * 0.05;
        camera.position.x += (targetX * 80 - camera.position.x) * 0.04;
        camera.position.y += (-targetY * 60 - camera.position.y) * 0.04;
        camera.lookAt(scene.position);

        // Twinkle
        const sArr = starGeo.attributes.size.array;
        for (let i = 0; i < starCount; i += 10) { // Twinkle more stars
            sArr[i] = sizes[i] * (0.7 + 0.6 * Math.sin(t * 3 + i));
        }
        starGeo.attributes.size.needsUpdate = true;

        renderer.render(scene, camera);
    }

    animate();

    // Pause when hidden to save CPU
    document.addEventListener('visibilitychange', () => {
        if (document.hidden) cancelAnimationFrame(frameId);
        else animate();
    });

})();
