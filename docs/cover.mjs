import {readFileSync, writeFileSync} from 'node:fs';

const layout = readFileSync(process.argv[2], 'utf8');
const board = layout.slice(layout.indexOf('<rect x="99.950"'), layout.indexOf('</svg>'));
const routes = [...board.matchAll(/<path d="([^"]+)" stroke="#d9b36a" stroke-width="([\d.]+)"/g)];
if (!board.startsWith('<rect') || routes.length !== 76 || !board.includes('width="40.100" height="32.100"')) {
  throw new Error('Expected the accepted 40 × 32 mm RFID layout (0001-agent-pass.svg)');
}
const highlights = routes.map(([, path, width], index) =>
  `<path d="${path}" stroke-width="${width}" pathLength="1" style="animation-delay:${(index * 0.043).toFixed(3)}s"/>`
).join('\n');
const cover = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 446" width="1280" height="446" role="img">
  <title>PrimePCB · Can AI agents design a working circuit board?</title>
  <desc>Task 0001. Copper paths on Claude Fable 5.2’s accepted 125 kHz RFID receiver. The highlights are illustrative.</desc>
  <defs>
    <linearGradient id="surface" x2="1" y2=".35">
      <stop stop-color="#0c2131"/><stop offset="1" stop-color="#0e403d"/>
    </linearGradient>
    <pattern id="grid" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="11" cy="11" r="1.3" fill="#aef7db" opacity=".19"/>
    </pattern>
    <linearGradient id="fade"><stop stop-color="white" stop-opacity="0"/><stop offset="1" stop-color="white"/></linearGradient>
    <mask id="right"><rect width="1280" height="446" fill="url(#fade)"/></mask>
    <style>
      .pulse { opacity: 0 }
      @media (prefers-reduced-motion: no-preference) {
        .pulse { opacity: 1 }
        .pulse path { stroke-dasharray: 1; stroke-dashoffset: 1; animation: trace 8s linear infinite }
      }
      @keyframes trace {
        0% { opacity: 0; stroke-dashoffset: 1 }
        2% { opacity: 1 }
        14% { stroke-dashoffset: 0; opacity: 1 }
        30%, 100% { stroke-dashoffset: 0; opacity: 0 }
      }
    </style>
  </defs>
  <rect width="1280" height="446" rx="22" fill="url(#surface)"/>
  <rect width="1280" height="446" rx="22" fill="url(#grid)" mask="url(#right)"/>
  <g font-family="Arial, Helvetica, sans-serif" fill="#f6fcfb">
    <g transform="translate(66 51) scale(1.55)">
      <path d="M0 17V0h24M7 17V7h17" stroke="#71e5bc" stroke-width="2.6" fill="none"/>
      <circle cy="17" r="3"/><circle cx="7" cy="17" r="3"/><circle cx="24" r="3"/><circle cx="24" cy="7" r="3"/>
    </g>
    <text x="125" y="73" fill="#9ae6cd" font-size="20" font-weight="bold" letter-spacing="3.3">AUTONOMOUS PCB DESIGN</text>
    <text x="55" y="198" font-size="122" font-weight="bold" letter-spacing="-6">Prime<tspan fill="#71e5bc">PCB</tspan></text>
    <g font-size="45" letter-spacing="-1.3">
      <text x="62" y="269">Can AI agents design a</text>
      <text x="62" y="320">working circuit board?</text>
    </g>
    <text x="65" y="394" font-size="25" fill="#d2e4e4">50 KiCad tasks<tspan dx="18" fill="#71e5bc">/</tspan><tspan dx="18">16 systems</tspan><tspan dx="18" fill="#71e5bc">/</tspan><tspan dx="18">3 attempts each</tspan></text>
  </g>
  <g transform="translate(748 36)">
    <rect x="-3" y="5" width="436" height="348" rx="7" fill="#091f24"/>
    <g transform="scale(10.75) translate(-100 -100)">
      ${board}
      <g class="pulse" fill="none" stroke="#fff5c0" stroke-linecap="round">
        ${highlights}
      </g>
    </g>
    <g stroke="#9ae6cd" stroke-width="1.5" fill="none">
      <path d="M0 363v12m0-6h154m122 0h154m0-6v12M450 0h12m-6 0v115m0 114v115m-6 0h12"/>
    </g>
    <g font-family="monospace" text-anchor="middle" font-size="22" fill="#b2efd9">
      <text x="215" y="376">40 mm</text>
      <text transform="translate(463 172) rotate(-90)">32 mm</text>
    </g>
  </g>
</svg>\n`;
writeFileSync(new URL('figures/primepcb.svg', import.meta.url), cover);
