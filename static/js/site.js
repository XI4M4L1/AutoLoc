document.addEventListener('DOMContentLoaded', () => {
  initHomeMotion();

  const toggle = document.querySelector('.mobile-nav-toggle');
  const nav = document.getElementById('primaryNav');

  if (!toggle || !nav) return;

  const setOpen = (open) => {
    nav.classList.toggle('is-open', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Fermer le menu' : 'Ouvrir le menu');
  };

  toggle.addEventListener('click', () => {
    setOpen(toggle.getAttribute('aria-expanded') !== 'true');
  });

  nav.addEventListener('click', (event) => {
    if (event.target.closest('a')) setOpen(false);
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') setOpen(false);
  });

  window.addEventListener('resize', () => {
    if (window.innerWidth > 760) setOpen(false);
  });
});

function initHomeMotion() {
  const hero = document.querySelector('.home-hero');
  if (!hero || !window.gsap || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  const image = hero.querySelector('.home-hero-media img');
  const content = hero.querySelectorAll('.home-kicker, .home-hero h1, .home-hero-intro, .home-hero-actions');
  const timeline = window.gsap.timeline({ defaults: { ease: 'power3.out' } });

  if (image) {
    timeline.fromTo(image, { scale: 1.045 }, { scale: 1, duration: 1.35 }, 0);
  }
  timeline.fromTo(content, { autoAlpha: 0, y: 18 }, {
    autoAlpha: 1,
    y: 0,
    duration: 0.72,
    stagger: 0.1,
    clearProps: 'transform,opacity,visibility',
  }, 0.16);
}
