// Moves each layer of the scene by its depth as the page scrolls: far layers barely move, near ones the most.
const layers = [...document.querySelectorAll('.layer')];
let queued = false;
function place() {
  queued = false;
  const y = window.scrollY;
  for (const el of layers) {
    const z = Number(el.dataset.z);
    el.style.transform = `translate3d(0, ${(-y * z * 0.35).toFixed(1)}px, 0)`;
  }
}
window.addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(place); } }, { passive: true });
place();
