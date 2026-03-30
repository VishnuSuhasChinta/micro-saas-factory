// ===================================================
//   MERIDIAN — INTERACTIONS
//   Subtle, considered, no flash.
// ===================================================

(function () {
    'use strict';

    // --- Navbar scroll state ---
    const nav = document.getElementById('nav');
    let lastScroll = 0;

    function handleNavScroll() {
        const y = window.scrollY;
        if (y > 20) {
            nav.classList.add('scrolled');
        } else {
            nav.classList.remove('scrolled');
        }
        lastScroll = y;
    }

    window.addEventListener('scroll', handleNavScroll, { passive: true });

    // --- Mobile menu toggle ---
    const toggle = document.getElementById('nav-toggle');
    const mobileMenu = document.getElementById('mobile-menu');

    if (toggle && mobileMenu) {
        toggle.addEventListener('click', () => {
            toggle.classList.toggle('active');
            mobileMenu.classList.toggle('open');
        });

        // Close on link click
        mobileMenu.querySelectorAll('a').forEach(link => {
            link.addEventListener('click', () => {
                toggle.classList.remove('active');
                mobileMenu.classList.remove('open');
            });
        });
    }

    // --- FAQ Accordion ---
    const faqItems = document.querySelectorAll('.faq-item');

    faqItems.forEach(item => {
        const btn = item.querySelector('.faq-question');
        btn.addEventListener('click', () => {
            const isOpen = item.classList.contains('open');

            // Close all
            faqItems.forEach(i => {
                i.classList.remove('open');
                i.querySelector('.faq-question').setAttribute('aria-expanded', 'false');
            });

            // Open clicked (if wasn't open)
            if (!isOpen) {
                item.classList.add('open');
                btn.setAttribute('aria-expanded', 'true');
            }
        });
    });

    // --- Horizontal scroll drag for case strip ---
    const caseStrip = document.getElementById('case-strip');

    if (caseStrip) {
        let isDown = false;
        let startX;
        let scrollLeft;

        caseStrip.addEventListener('mousedown', (e) => {
            isDown = true;
            caseStrip.style.cursor = 'grabbing';
            startX = e.pageX - caseStrip.offsetLeft;
            scrollLeft = caseStrip.scrollLeft;
        });

        caseStrip.addEventListener('mouseleave', () => {
            isDown = false;
            caseStrip.style.cursor = 'grab';
        });

        caseStrip.addEventListener('mouseup', () => {
            isDown = false;
            caseStrip.style.cursor = 'grab';
        });

        caseStrip.addEventListener('mousemove', (e) => {
            if (!isDown) return;
            e.preventDefault();
            const x = e.pageX - caseStrip.offsetLeft;
            const walk = (x - startX) * 1.5;
            caseStrip.scrollLeft = scrollLeft - walk;
        });
    }

    // --- Reveal on scroll (IntersectionObserver) ---
    const reveals = document.querySelectorAll('.section-header, .method-card, .stat-item, .close-left, .close-right');

    reveals.forEach(el => el.classList.add('reveal'));

    const observer = new IntersectionObserver(
        (entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('visible');
                    observer.unobserve(entry.target);
                }
            });
        },
        {
            threshold: 0.15,
            rootMargin: '0px 0px -40px 0px',
        }
    );

    reveals.forEach(el => observer.observe(el));

    // --- Smooth scroll for anchor links ---
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                e.preventDefault();
                const offset = 80;
                const y = target.getBoundingClientRect().top + window.scrollY - offset;
                window.scrollTo({ top: y, behavior: 'smooth' });
            }
        });
    });

})();
