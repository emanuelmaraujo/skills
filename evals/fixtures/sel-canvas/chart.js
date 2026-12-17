// Monthly revenue chart on the operations panel
export function drawChart(canvas, values) {
  canvas.width = 640;
  canvas.height = 280;
  const ctx = canvas.getContext("2d");
  const max = Math.max(...values);
  ctx.clearRect(0, 0, 640, 280);
  ctx.font = "12px sans-serif";
  values.forEach((v, i) => {
    const h = (v / max) * 240;
    ctx.fillStyle = "#2a6f97";
    ctx.fillRect(20 + i * 50, 260 - h, 34, h);
    ctx.fillText(String(v), 22 + i * 50, 254 - h);
  });
}
