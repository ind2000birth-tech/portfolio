/**
 * main.js - Navbar, scroll animations, page loader, misc UI
 */

document.addEventListener('DOMContentLoaded', () => {

    // ─── Page Loader ─────────────────────────────
    const loader = document.getElementById('page-loader');
    if (loader) {
        window.addEventListener('load', () => {
            loader.style.opacity = '0';
            loader.style.transition = 'opacity 0.6s ease';
            setTimeout(() => loader.remove(), 700);
        });
        // Fallback: hide after 3s regardless
        setTimeout(() => {
            if (loader && loader.parentNode) {
                loader.style.opacity = '0';
                setTimeout(() => loader.remove(), 700);
            }
        }, 3000);
    }

    // ─── Navbar scroll effect ─────────────────────
    const navbar = document.getElementById('navbar');
    if (navbar) {
        const onScroll = () => {
            if (window.scrollY > 50) {
                navbar.classList.add('scrolled');
            } else {
                navbar.classList.remove('scrolled');
            }
        };
        window.addEventListener('scroll', onScroll, { passive: true });
        onScroll();
    }

    // ─── Mobile menu ─────────────────────────────
    const mobileMenuBtn = document.getElementById('mobile-menu-btn');
    const mobileMenu = document.getElementById('mobile-menu');

    if (mobileMenuBtn && mobileMenu) {
        mobileMenuBtn.addEventListener('click', () => {
            mobileMenu.classList.toggle('hidden');
        });

        // Close on outside click
        document.addEventListener('click', (e) => {
            if (!navbar.contains(e.target)) {
                mobileMenu.classList.add('hidden');
            }
        });
    }

    // ─── Scroll Reveal ───────────────────────────
    const revealEls = document.querySelectorAll('.reveal-on-scroll');

    if (revealEls.length > 0) {
        const revealObserver = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry, i) => {
                    if (entry.isIntersecting) {
                        setTimeout(() => {
                            entry.target.classList.add('revealed');
                        }, i * 100);
                        revealObserver.unobserve(entry.target);
                    }
                });
            },
            { threshold: 0.12, rootMargin: '0px 0px -40px 0px' }
        );

        revealEls.forEach(el => revealObserver.observe(el));
    }

    // ─── Auto-dismiss flash messages ─────────────
    const flashContainer = document.getElementById('flash-container');
    if (flashContainer) {
        setTimeout(() => {
            const msgs = flashContainer.querySelectorAll('.flash-msg');
            msgs.forEach((msg, i) => {
                setTimeout(() => {
                    msg.style.opacity = '0';
                    msg.style.transform = 'translateX(100%)';
                    msg.style.transition = 'opacity 0.4s, transform 0.4s';
                    setTimeout(() => msg.remove(), 400);
                }, i * 200);
            });
        }, 5000);
    }

    // ─── Smooth active nav highlight ─────────────
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        if (link.href === window.location.href) {
            link.classList.add('active');
        }
    });

    // ─── Hover glow on cards ─────────────────────
    document.querySelectorAll('.glass-card').forEach(card => {
        card.addEventListener('mousemove', (e) => {
            const rect = card.getBoundingClientRect();
            const x = ((e.clientX - rect.left) / rect.width - 0.5) * 20;
            const y = ((e.clientY - rect.top) / rect.height - 0.5) * 20;
            card.style.transform = `perspective(800px) rotateX(${-y * 0.3}deg) rotateY(${x * 0.3}deg) scale(1.01)`;
        });
        card.addEventListener('mouseleave', () => {
            card.style.transform = '';
        });
    });

    console.log('%c✨ Portfolio loaded!', 'color: #a78bfa; font-size: 16px; font-weight: bold;');
});
