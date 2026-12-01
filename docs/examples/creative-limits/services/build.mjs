import { writeFileSync } from 'node:fs';

const polar = (radius, degrees) => {
  const radians = degrees * Math.PI / 180;
  return [Math.cos(radians) * radius, Math.sin(radians) * radius];
};
const point = ([x,y]) => `${x.toFixed(2)},${y.toFixed(2)}`;
const gear = (teeth, root, crown) => Array.from({length: teeth}, (_, index) =>
  [[0,root],[0.20,crown],[0.57,crown],[0.77,root]].map(([at,radius]) =>
    point(polar(radius, (index + at) * 360 / teeth))).join(' ')).join(' ');
const line = (from,to, attributes = '') =>
  `<line x1="${from[0]}" y1="${from[1]}" x2="${to[0]}" y2="${to[1]}" ${attributes}/>`;

const spokes = Array.from({length: 5}, (_, index) =>
  `<g transform="rotate(${index * 72})"><path d="M-34 -49Q-48 -91 -81 -177L-40 -230Q-10 -170 22 -61Z" fill="url(#metal)"/><path d="M-34 -62Q-22 -110 -40 -190" fill="none" stroke="#787b70" stroke-width="2"/><circle cy="-188" cx="-48" r="14" fill="#111311" stroke="#a2a197" stroke-width="5"/><circle cy="-188" cx="-48" r="5" fill="#33382f"/></g>`).join('');
const abrasion = Array.from({length: 96}, (_, index) => {
  const angle = index * 360 / 96;
  return line(polar(258 + index % 3, angle),polar(294 - index % 7, angle + 1.5),
    `stroke="${index % 2 ? '#eee1bf' : '#20221c'}" opacity="${index % 3 ? 0.19 : 0.44}" stroke-width="${index % 3 + 0.5}"`);
}).join('');
const ticks = Array.from({length: 86}, (_, index) => {
  const angle = index * 255 / 85 - 167;
  return line(polar(index % 5 ? 368 : 350,angle),polar(376,angle),
   `stroke="#141914" stroke-width="${index % 5 ? 1.2 : 2.6}"`);
}).join('');
const speed = Array.from({length: 19}, (_, index) => {
  const i = index/18;
  const y = 965 + i * 155;
  return `<path d="M${-115+i*90} ${y}Q473 ${694+i*469} 1131 ${551+i*459}" fill="none" stroke="#feeace" stroke-width="${index%6 ? 1 : 1.8}" opacity="${0.13 + i*0.32}"/>`;
}).join('');

const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350" viewBox="0 0 1080 1350" role="img" aria-labelledby="title desc">
<title id="title">Volta a girar — Oficina Catraca</title>
<desc id="desc">Anúncio da Oficina Catraca. Um pedivela prateado e preto atravessa um cartaz de letras grandes sobre papel creme e faixa vermelha. Revisão urbana por R$ 149: ajuste de freios e marchas, lubrificação e reaperto. Peças à parte. Agende na oficina.</desc>
<defs>
  <linearGradient id="metal" x1="0" y1="0" x2="1" y2="1">
    <stop stop-color="#24291f"/><stop offset=".29" stop-color="#515442"/><stop offset=".36" stop-color="#b0a689"/><stop offset=".48" stop-color="#a19779"/><stop offset=".50" stop-color="#61634f"/><stop offset=".81" stop-color="#35382b"/><stop offset="1" stop-color="#7b7b60"/>
  </linearGradient>
  <linearGradient id="arm" x1="0" y1="1" x2=".2" y2="0">
    <stop stop-color="#292e24"/><stop offset=".47" stop-color="#44493a"/><stop offset=".49" stop-color="#696b51"/><stop offset=".72" stop-color="#89836c"/><stop offset=".73" stop-color="#50523e"/><stop offset="1" stop-color="#a49d80"/>
  </linearGradient>
  <radialGradient id="paper" cx="38%" cy="35%" r="78%">
    <stop stop-color="#f6ecd1"/><stop offset="1" stop-color="#e6d4a8"/>
  </radialGradient>
  <pattern id="fiber" width="5" height="5" patternUnits="userSpaceOnUse">
    <path d="M0 0h1M3 3h1" stroke="#221d10" opacity=".20"/>
  </pattern>
  <filter id="grain">
    <feTurbulence type="fractalNoise" baseFrequency=".7" numOctaves="3" stitchTiles="stitch" seed="18"/>
    <feColorMatrix type="saturate" values="0"/>
  </filter>
  <filter id="print-ink" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency=".61" numOctaves="2" seed="19" result="noise"/>
    <feColorMatrix in="noise" type="matrix" values="0.28 0.42 0.15 0 .16  0.28 0.42 0.15 0 .16  0.28 0.42 0.15 0 .16  0 0 0 .46 0" result="gray"/>
    <feComposite in="gray" in2="SourceAlpha" operator="in" result="ink"/>
    <feBlend in="SourceGraphic" in2="ink" mode="multiply"/>
  </filter>
  <filter id="shadow" x="-50%" y="-50%" width="210%" height="230%">
    <feDropShadow dx="18" dy="21" stdDeviation="21" flood-color="#1c1d12" flood-opacity=".42"/>
  </filter>
  <mask id="plate">
    <rect x="-375" y="-375" width="750" height="750" fill="#fff"/>
    <circle r="244" fill="#000"/>
  </mask>
  <style>
    .solid{font-family:Impact, 'Arial Narrow', sans-serif;fill:#171a13}
    .copy{font-family:Arial,sans-serif;font-weight:700}
    .index{font-family:Consolas,monospace;font-weight:700;letter-spacing:2.4px}
  </style>
</defs>
<rect width="1080" height="1350" fill="url(#paper)"/>
<path d="M0 842Q290 853 570 780Q807 721 1080 581V1350H0Z" fill="#d84120"/>
<g>${speed}</g>
<rect width="1080" height="1350" fill="url(#fiber)" opacity=".35"/>
<rect width="1080" height="1350" opacity=".15" filter="url(#grain)" style="mix-blend-mode:multiply"/>
<path d="M66 91H1014M66 1117H1014" stroke="#1b2017" stroke-width="2"/>
<g fill="#171a13">
  <text x="65" y="74" class="copy" font-size="28" letter-spacing="-.75">OFICINA CATRACA</text>
  <text x="1015" y="74" class="index" font-size="18" text-anchor="end">SERVIÇO DE BICICLETAS</text>
</g>
<g class="solid">
  <text x="57" y="345" textLength="973" lengthAdjust="spacingAndGlyphs" font-size="246">VOLTA A</text>
  <text x="51" y="608" textLength="940" lengthAdjust="spacingAndGlyphs" font-size="283">GIRAR.</text>
</g>
<g fill="#181c15">
  <path d="M69 735 V672H133" fill="none" stroke="currentColor" stroke-width="3"/>
  <path d="M65 676l9 9m-9 0l9-9" fill="none" stroke="#1a1e16" stroke-width="2"/>
  <text x="85" y="701" class="index" font-size="23" letter-spacing="1">REVISÃO</text>
  <text x="85" y="730" class="index" font-size="23" letter-spacing="1">URBANA</text>
</g>
<g transform="translate(788 815) rotate(-23) scale(.97 .65)" filter="url(#shadow)">
  <g transform="translate(0 14)" opacity=".96">
    <polygon points="${gear(49,304,320)}" fill="#1c2019" mask="url(#plate)"/>
  </g>
  <g>
    <circle r="377" fill="none" stroke="#20231a" stroke-width="1.2" stroke-dasharray="370 237"/>
    ${ticks}
    <g filter="url(#print-ink)">
    <polygon points="${gear(49,301,322)}" fill="url(#metal)" stroke="#1d231b" stroke-width="3" mask="url(#plate)"/>
    <circle r="290" fill="none" stroke="#d0cdb6" stroke-width="4"/>
    <circle r="281" fill="none" stroke="#1f271e" stroke-width="5"/>
    <circle r="253" fill="none" stroke="#c5c7b5" stroke-width="5"/>
    ${abrasion}
    ${spokes}
    <circle r="58" fill="url(#metal)" stroke="#171b13" stroke-width="7"/>
    <path d="M-31 -29Q-37 -14 -34 15L-13 103 L20 281 Q27 318 65 308Q94 301 83 265L58 72L31 -18Q28 -39 -31 -29Z" fill="url(#arm)" stroke="#161b14" stroke-width="4"/>
    <path d="M-21 -24Q-24 10 -9 79L30 276Q32 296 48 296" fill="none" stroke="#afb2a2" stroke-width="3"/>
    <circle r="24" fill="#111511" stroke="#a1a796" stroke-width="5"/>
    <circle cx="55" cy="281" r="15" fill="#151b14" stroke="#939888" stroke-width="4"/>
    <path d="M60 278l97 23-9 33-101-33Z" fill="url(#metal)" stroke="#171b14" stroke-width="4"/>
    <path d="M94 286l4 28m13-23l5 28m13-24l5 29" stroke="#b0a88d" opacity=".8" stroke-width="2"/>
    </g>
  </g>
</g>
<path d="M0 1102L1080 1045V1350H0Z" fill="#181b14"/>
<path d="M66 1130H1014" stroke="#e5d1a4" stroke-width="1" opacity=".62"/>
<text x="64" y="1220" class="solid" style="fill:#f4e7c6" font-size="98" letter-spacing="-2">R$ 149</text>
<text x="69" y="1266" class="index" fill="#e5d4a7" font-size="19">PEÇAS À PARTE.</text>
<g class="copy" fill="#f4e7c6" font-size="27" letter-spacing="-.4">
  <text x="420" y="1177">Ajuste de freios e marchas.</text>
  <text x="420" y="1214">Lubrificação e reaperto.</text>
</g>
<path d="M420 1247H997" stroke="#d84120" stroke-width="4"/>
<text x="420" y="1294" class="copy" fill="#f4e7c6" font-size="33" letter-spacing="-1">Agende na oficina.</text>
<path d="M954 1282h42m-16-16l16 16-16 16" fill="none" stroke="#f4e7c6" stroke-width="4"/>
</svg>`;
writeFileSync(new URL('oficina-catraca.svg',import.meta.url),svg);
writeFileSync(new URL('render.html',import.meta.url),`<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Volta a girar — Oficina Catraca</title><style>html,body{margin:0;width:1080px;height:1350px;overflow:hidden}</style>${svg}</html>`);
