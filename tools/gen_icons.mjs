#!/usr/bin/env node
/**
 * botyaraRTS - tools/gen_icons.mjs
 *
 * Равстерализует иконки Lucide (SVG) в PNG для Pygame.
 * Источник — vendored npm-пакеты в assets/lucide/:
 *   - lucide-static  (весь пакет, все SVG-иконки, ничего не удаляем)
 *   - lucide         (весь пакет, библиотека JS)
 *
 * Иконки рисуются белыми штрихами на прозрачном фоне;
 * окрашивание в цвет UI happens в ui/icons.py (pygame).
 *
 * Запуск:
 *   npm install @resvg/resvg-js        # один раз
 *   node tools/gen_icons.mjs
 *
 * Результат: assets/icons/<имя>.png (master 128px, масштабируется в рантайме).
 */
import { Resvg } from '@resvg/resvg-js';
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const SVG_DIR = join(ROOT, 'assets', 'lucide', 'lucide-static', 'package', 'icons');
const OUT_DIR = join(ROOT, 'assets', 'icons');
const MASTER_SIZE = 128; // master для чистого масштабирования в pygame

// Иконки, используемые в интерфейсе игры (+ расширьный набор,
// который может понадобиться позже — всё из vendored пакета).
const ICONS = [
  // Меню и основные действия
  'play', 'globe', 'settings', 'cog', 'x', 'check', 'power',
  'arrow-left', 'arrow-right', 'arrow-up', 'arrow-down',
  'chevron-left', 'chevron-right', 'chevron-down',
  'plus', 'minus', 'log-in', 'log-out', 'upload', 'download',
  'server', 'user', 'user-round', 'users', 'users-round',
  // Режимы и состояния
  'pause', 'crosshair', 'target', 'move', 'flag', 'crown', 'bot',
  'swords', 'sword', 'shield', 'shield-plus', 'shield-check', 'shield-alert',
  'zap', 'pickaxe', 'flask-conical', 'gem', 'clock',
  // Экраны
  'trophy', 'skull', 'alert-triangle', 'info', 'loader', 'sparkles',
  'monitor', 'camera', 'palette', 'gamepad-2', 'volume', 'wifi',
  'languages', 'terminal', 'network', 'infinity',
  // Панель управления
  'send', 'message-square', 'search', 'menu', 'badge-check', 'badge-x',
  'circle-check', 'circle-x', 'circle-plus', 'circle-minus',
  // Ресурсы / строительство / детали
  'construction', 'factory', 'hard-hat', 'clipboard', 'mouse-pointer',
  'hourglass', 'lightbulb', 'banknote', 'heart', 'ruler', 'package',
  'inbox', 'telescope', 'brain', 'drum', 'rocket', 'bomb',
  'book-open', 'file-text', 'wallet', 'warehouse', 'wrench',
  'route', 'layers', 'map', 'hash', 'at-sign',
  'trending-up', 'trending-down', 'gauge', 'bar-chart', 'atom', 'orbit',
  'radar', 'satellite', 'scan', 'qr-code', 'compass', 'navigation',
  'layout', 'grid', 'list', 'panels-top-left', 'panel-top',
  'refresh-cw', 'recycle', 'key', 'lock', 'unlock', 'eye', 'eye-off',
];

function renderIcon(name) {
  const svgPath = join(SVG_DIR, `${name}.svg`);
  if (!existsSync(svgPath)) {
    console.warn(`SKIP ${name}: нет SVG`);
    return null;
  }
  let svg = readFileSync(svgPath, 'utf8');
  // Lucide использует stroke="currentColor" — рисуем белым,
  // окрашиваем в pygame через BLEND_RGBA_MULT.
  svg = svg.replace(/currentColor/g, '#ffffff');
  const resvg = new Resvg(svg, {
    fitTo: { mode: 'zoom', value: MASTER_SIZE / 24 },
    background: 'rgba(0,0,0,0)',
  });
  return resvg.render().asPng();
}

mkdirSync(OUT_DIR, { recursive: true });

let ok = 0;
const missing = [];
for (const name of ICONS) {
  const png = renderIcon(name);
  if (!png) {
    missing.push(name);
    continue;
  }
  writeFileSync(join(OUT_DIR, `${name}.png`), png);
  ok += 1;
}

console.log(`icons generated: ${ok}/${ICONS.length} -> ${OUT_DIR}`);
if (missing.length) {
  console.warn('missing icons:', missing.join(', '));
  process.exitCode = 1;
}
