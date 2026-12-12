// Roast stage: progress through the pinned section warms the bean from green to dark brown.
const stage = document.getElementById('torra');
const bean = stage.querySelector('.bean');
const temp = stage.querySelector('.temp');
const canvas = stage.querySelector('.heat');
const ctx = canvas.getContext('2d');
const green = [143, 163, 107], dark = [74, 42, 24];
let furthest = 0;

function size() { canvas.width = canvas.clientWidth; canvas.height = canvas.clientHeight; }

function render() {
  const rect = stage.getBoundingClientRect();
  const raw = Math.min(1, Math.max(0, -rect.top / (rect.height - innerHeight)));
  furthest = Math.max(furthest, raw);      // keep the roast from "un-roasting"
  const p = furthest;
  const c = green.map((g, i) => Math.round(g + (dark[i] - g) * p));
  bean.style.background = `rgb(${c.join(',')})`;
  temp.textContent = String(Math.round(160 + p * 70));
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  const grad = ctx.createRadialGradient(canvas.width / 2, canvas.height, 0, canvas.width / 2, canvas.height, canvas.height);
  grad.addColorStop(0, `rgba(181, 101, 46, ${0.15 + p * 0.5})`);
  grad.addColorStop(1, 'rgba(181, 101, 46, 0)');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, canvas.width, canvas.height);
}

size();
addEventListener('resize', () => { size(); render(); });
addEventListener('scroll', () => requestAnimationFrame(render), { passive: true });
render();

// Entrances: no animation work at all for people who prefer reduced motion.
if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
  }, { rootMargin: '0px 0px -10% 0px' });
  document.querySelectorAll('.reveal').forEach((el) => io.observe(el));
}
