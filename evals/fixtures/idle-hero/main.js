// Hero: three planes of the room drift with the pointer, far ones less than near ones.
const canvas = document.querySelector('.scene');
const ctx = canvas.getContext('2d');
const planes = [
  { depth: 0.15, color: '#d8c8b3', x: 0.62, y: 0.42, r: 0.42 },
  { depth: 0.45, color: '#b9653c', x: 0.70, y: 0.55, r: 0.2 },
  { depth: 1.0, color: '#3a2f28', x: 0.80, y: 0.70, r: 0.09 },
];
let goalX = 0, goalY = 0, leanX = 0, leanY = 0, dpr = 1;

function fit() {
  dpr = Math.min(window.devicePixelRatio || 1, 2);
  canvas.width = Math.round(canvas.clientWidth * dpr);
  canvas.height = Math.round(canvas.clientHeight * dpr);
}

function draw() {
  leanX += (goalX - leanX) * 0.08;
  leanY += (goalY - leanY) * 0.08;
  const w = canvas.width, h = canvas.height, m = Math.min(w, h);
  ctx.fillStyle = '#efe7dc';
  ctx.fillRect(0, 0, w, h);
  for (const p of planes) {
    ctx.beginPath();
    ctx.arc(p.x * w + leanX * p.depth * 90 * dpr, p.y * h + leanY * p.depth * 60 * dpr, p.r * m, 0, Math.PI * 2);
    ctx.fillStyle = p.color;
    ctx.fill();
  }
  requestAnimationFrame(draw);
}

window.addEventListener('pointermove', (e) => {
  goalX = e.clientX / window.innerWidth - 0.5;
  goalY = e.clientY / window.innerHeight - 0.5;
});
window.addEventListener('resize', fit);
fit();
requestAnimationFrame(draw);
