// Sun rise: progress through the pinned stage moves the sun up.
const stage = document.getElementById('nascer');
const sun = stage.querySelector('.sun');
const title = stage.querySelector('.title');

function onScroll() {
  const rect = stage.getBoundingClientRect();
  const p = Math.min(1, Math.max(0, -rect.top / (rect.height - innerHeight)));
  sun.style.transform = `translateY(${-p * 55}vh)`;
  title.style.opacity = String(Math.min(1, p * 4));
}
addEventListener('scroll', onScroll, { passive: true });
onScroll();

// Entrances: skip all animation work for people who prefer reduced motion.
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
if (!reduce) {
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
  }, { rootMargin: '0px 0px -10% 0px' });
  document.querySelectorAll('.reveal').forEach((el) => io.observe(el));
}
