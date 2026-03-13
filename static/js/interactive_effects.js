/**
 * interactive_effects.js
 * Butterfly trail and Flower click effects
 */

(function () {
    'use strict';

    const canvas = document.getElementById('interactive-canvas');
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    let particles = [];
    let mouse = { x: null, y: null };

    // Resize Handling
    function resize() {
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
    }
    window.addEventListener('resize', resize);
    resize();

    class Particle {
        constructor(x, y, type) {
            this.x = x;
            this.y = y;
            this.type = type; // 'butterfly' or 'flower'
            this.size = Math.random() * 8 + 4;
            this.speedX = (Math.random() - 0.5) * 3;
            this.speedY = (Math.random() - 0.5) * 3 - (type === 'butterfly' ? 1 : 0);
            this.color = `hsl(${Math.random() * 60 + 260}, 80%, 70%)`; // Purple-Cyan range
            this.opacity = 1;
            this.angle = Math.random() * Math.PI * 2;
            this.spin = (Math.random() - 0.5) * 0.1;
            this.life = 1.0;
            this.decay = Math.random() * 0.01 + 0.005;
        }

        update() {
            this.x += this.speedX;
            this.y += this.speedY;
            this.angle += this.spin;
            this.life -= this.decay;
            this.opacity = this.life;
            if (this.type === 'butterfly') {
                this.x += Math.sin(this.angle) * 1.5; // Fluttering effect
            }
        }

        draw() {
            ctx.save();
            ctx.translate(this.x, this.y);
            ctx.rotate(this.angle);
            ctx.globalAlpha = this.opacity;
            ctx.fillStyle = this.color;

            if (this.type === 'butterfly') {
                // Draw simple butterfly shape (two wings)
                ctx.beginPath();
                ctx.moveTo(0, 0);
                ctx.quadraticCurveTo(this.size, -this.size, this.size, 0);
                ctx.quadraticCurveTo(this.size, this.size, 0, 0);
                ctx.quadraticCurveTo(-this.size, this.size, -this.size, 0);
                ctx.quadraticCurveTo(-this.size, -this.size, 0, 0);
                ctx.fill();
            } else {
                // Draw simple flower shape (petals)
                for (let i = 0; i < 5; i++) {
                    ctx.rotate((Math.PI * 2) / 5);
                    ctx.beginPath();
                    ctx.ellipse(0, -this.size * 0.8, this.size * 0.4, this.size * 0.8, 0, 0, Math.PI * 2);
                    ctx.fill();
                }
                ctx.fillStyle = '#fff';
                ctx.beginPath();
                ctx.arc(0, 0, this.size * 0.2, 0, Math.PI * 2);
                ctx.fill();
            }

            ctx.restore();
        }
    }

    function handleParticles() {
        for (let i = 0; i < particles.length; i++) {
            particles[i].update();
            particles[i].draw();
            if (particles[i].life <= 0) {
                particles.splice(i, 1);
                i--;
            }
        }
    }

    window.addEventListener('mousemove', (e) => {
        mouse.x = e.clientX;
        mouse.y = e.clientY;
        if (Math.random() > 0.7) {
            particles.push(new Particle(mouse.x, mouse.y, 'butterfly'));
        }
    });

    window.addEventListener('mousedown', (e) => {
        for (let i = 0; i < 12; i++) {
            particles.push(new Particle(e.clientX, e.clientY, 'flower'));
        }
    });

    function animate() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        handleParticles();
        requestAnimationFrame(animate);
    }
    animate();

})();
