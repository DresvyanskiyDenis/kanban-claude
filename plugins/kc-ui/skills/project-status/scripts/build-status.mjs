#!/usr/bin/env node
/**
 * build-status.mjs — переиспользуемый рендерер дашборда состояния проекта.
 * Читает три JSON-файла из каталога проекта и детерминированно пишет
 * STATUS.html. Ничего в этом файле не должно знать о конкретном проекте:
 * ни названия, ни доменов, ни имён гейтов/зондов, ни путей — только форма
 * данных. Перенос в другой репозиторий = скопировать scripts/ как есть.
 *
 * Входы:
 *   - status.data.json    — ОБЯЗАТЕЛЕН, рукописный слой (человек, суждения:
 *     verified/unverified/blocked). Формат описан в самом файле проекта.
 *   - status.probes.json  — ожидается, но легитимно может отсутствовать
 *     (значит: измерения ещё не собирали). Пишется scripts/collect-status.mjs,
 *     ни одного суждения — только {id,label,status,value,detail,ranAt,durationMs}.
 *   - status.matches.json — НЕОБЯЗАТЕЛЕН, пустой по умолчанию. Явная таблица
 *     «зонд ↔ рукописный пункт» для блока сверки; отсутствие файла = блок
 *     сверки просто не рендерится, это не ошибка.
 *
 * Зачем разделение на два слоя вообще: если статус живёт только как готовый
 * HTML, кто-то через месяц поправит один <div> руками, данные разойдутся с
 * разметкой, и статус начнёт врать по забывчивости. Рукописный слой при этом
 * ИЗНАЧАЛЬНО может соврать — не потому что кто-то плохо старался, а потому
 * что "сделано" не текстовый факт, а результат прогона, который никто не
 * гарантирует помнить актуализировать. Отсюда — машинный слой рядом:
 * ни одного суждения, только то, что прогнано и на что можно посмотреть.
 * Этот скрипт не решает сам, что "готово" — только раскладывает то, что уже
 * решено (рукопись) и что уже измерено (зонды).
 *
 * ГРУППИРОВКА ЗОНДОВ: рендерер не знает заранее список id зондов. Группы
 * выводятся из данных — по префиксу id до первой точки (git.head → "git").
 * Незнакомый префикс просто становится новой группой, а не теряется.
 *
 * ДЕТЕРМИНИРОВАННОСТЬ: скрипт ни разу не зовёт `new Date()` без аргумента —
 * все временные метки берутся из JSON. Единственная недетерминированная
 * величина на странице — «N минут/часов назад» у collectedAt/buildDate,
 * и она нарочно вынесена в маленький инлайновый <script>, который считает
 * её в браузере при открытии страницы (см. блок [data-since] в конце файла).
 * Два прогона без изменения входных данных → побайтово одинаковый HTML.
 *
 * Запуск: node scripts/build-status.mjs
 */
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, '..');
const dataPath = join(root, 'status.data.json');
const probesPath = join(root, 'status.probes.json');
const matchesPath = join(root, 'status.matches.json');
const outPath = join(root, 'STATUS.html');

const data = JSON.parse(readFileSync(dataPath, 'utf8'));

/** Машинный слой может отсутствовать — это законное состояние, не ошибка сборки. */
let probesData = null;
let probesReadError = null;
if (existsSync(probesPath)) {
  try {
    probesData = JSON.parse(readFileSync(probesPath, 'utf8'));
  } catch (error) {
    probesReadError = error instanceof Error ? error.message : String(error);
    probesData = null;
  }
}

/**
 * Таблица сопоставлений «зонд ↔ рукописный пункт» — данные, не код. Пустая
 * по умолчанию: проект без status.matches.json (или с пустым matches[])
 * рендерится нормально, просто без блока сверки.
 */
let PROBE_ITEM_MATCHES = [];
if (existsSync(matchesPath)) {
  try {
    const parsed = JSON.parse(readFileSync(matchesPath, 'utf8'));
    if (Array.isArray(parsed?.matches)) PROBE_ITEM_MATCHES = parsed.matches;
  } catch (error) {
    process.stderr.write(
      `build-status: status.matches.json не читается (${error instanceof Error ? error.message : String(error)}) — блок сверки отключён.\n`,
    );
  }
}

const esc = (s) =>
  String(s ?? '').replace(/[&<>"']/g, (c) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  }[c]));

/**
 * Компактные подписи 3-статусной шкалы (verified/unverified/blocked) — это
 * фиксированный словарь дашборда, тот же для любого проекта на этом стандарте
 * (как ok/warn/fail/skip у зондов ниже), поэтому короткий текст остаётся в
 * коде. Развёрнутое ЧЕЛОВЕКОЧИТАЕМОЕ объяснение каждого статуса — из
 * data.legend (см. legendText ниже): раньше это поле лежало в JSON и никогда
 * не рендерилось, теперь оно используется в тултипах и в подвале страницы.
 */
const STATUS_LABEL = { verified: 'сделано и проверено', unverified: 'сделано, не проверено', blocked: 'не начато / заблокировано' };
const STATUS_DOT = { verified: '●', unverified: '◐', blocked: '○' };

/** Развёрнутая формулировка статуса из данных проекта, с коротким запасным вариантом. */
function legendText(key) {
  return data.legend?.[key] ?? STATUS_LABEL[key];
}

const PROBE_STATUS_LABEL = { ok: 'зелёный', warn: 'предупреждение', fail: 'красный', skip: 'пропущено' };
const PROBE_STATUS_DOT = { ok: '●', warn: '◐', fail: '○', skip: '·' };

// --- утилиты времени (без завязки на локаль/часовой пояс машины сборки) ----

function formatUtc(iso) {
  if (!iso) return '—';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return String(iso);
  const pad = (n) => String(n).padStart(2, '0');
  return `${pad(d.getUTCDate())}.${pad(d.getUTCMonth() + 1)}.${d.getUTCFullYear()} ${pad(d.getUTCHours())}:${pad(d.getUTCMinutes())}:${pad(d.getUTCSeconds())} UTC`;
}

function formatDuration(ms) {
  if (typeof ms !== 'number' || Number.isNaN(ms)) return '—';
  if (ms < 1000) return `${ms} мс`;
  return `${(ms / 1000).toFixed(1)} с`;
}

/** "01.01.2026" → "2026-01-01T00:00:00.000Z". Возвращает null, если формат не совпал. */
function isoFromGermanDate(s) {
  const m = /^(\d{2})\.(\d{2})\.(\d{4})$/.exec(String(s ?? ''));
  if (!m) return null;
  const [, d, mo, y] = m;
  return `${y}-${mo}-${d}T00:00:00.000Z`;
}

/**
 * Разметка «когда это записано/собрано» с местом под клиентский пересчёт
 * относительного времени. staleAfterHours — необязательный порог, после
 * которого инлайновый скрипт пометит блок как протухший.
 */
function renderFreshness(iso, { staleAfterHours } = {}) {
  if (!iso) return '';
  const staleAttr = staleAfterHours ? ` data-stale-after-hours="${staleAfterHours}"` : '';
  return `<span class="freshness" data-since="${esc(iso)}"${staleAttr}><time datetime="${esc(iso)}">${esc(formatUtc(iso))}</time> · <span class="age-text">считаю…</span></span>`;
}

// --- рукописный слой: пункты/секции (без изменений в логике полей) --------

function countAll() {
  const counts = { verified: 0, unverified: 0, blocked: 0 };
  for (const section of data.sections) {
    for (const item of section.items) counts[item.status] = (counts[item.status] ?? 0) + 1;
  }
  return counts;
}

function renderItem(item) {
  return `
    <li class="item" data-status="${esc(item.status)}">
      <div class="item-head">
        <span class="dot dot-${esc(item.status)}" title="${esc(legendText(item.status))}">${STATUS_DOT[item.status]}</span>
        <span class="item-title">${esc(item.title)}</span>
        <span class="badge badge-${esc(item.status)}">${esc(STATUS_LABEL[item.status])}</span>
      </div>
      <p class="item-detail">${esc(item.detail)}</p>
      <p class="item-source">Источник: ${esc(item.source)}</p>
    </li>`;
}

function renderSection(section, idx) {
  const items = section.items.map(renderItem).join('\n');
  const counts = { verified: 0, unverified: 0, blocked: 0 };
  for (const it of section.items) counts[it.status]++;
  return `
  <section class="wave" data-section-idx="${idx}">
    <button class="wave-toggle" type="button" aria-expanded="true">
      <span class="chevron">&#9662;</span>
      <span class="wave-title">${esc(section.title)}</span>
      <span class="wave-handwritten" title="Этот раздел — суждение человека, не измерение">&#9998; рукопись · ${esc(data.meta.buildDate)}</span>
      <span class="wave-status">${esc(section.status)}</span>
      <span class="wave-counts">
        <span class="mini mini-verified">${counts.verified}●</span>
        <span class="mini mini-unverified">${counts.unverified}◐</span>
        <span class="mini mini-blocked">${counts.blocked}○</span>
      </span>
    </button>
    <div class="wave-body">
      <p class="wave-source">Источник раздела: ${esc(section.source)}</p>
      <ul class="items">${items}</ul>
    </div>
  </section>`;
}

function renderRisks() {
  return data.unverifiedRisks.map((r) => `
    <li class="risk">
      <p class="risk-title">${esc(r.title)}</p>
      <p class="risk-detail">${esc(r.detail)}</p>
      <p class="risk-why"><strong>Почему это важно:</strong> ${esc(r.why)}</p>
    </li>`).join('\n');
}

function renderOpenQuestions() {
  const rows = data.openQuestions.sections.map((s) => `
    <tr>
      <td>${esc(s.range)}</td>
      <td>${esc(s.name)}</td>
      <td class="num">${esc(s.count)}</td>
      <td>${esc(s.blocks)}</td>
    </tr>`).join('\n');
  return `
    <p>${esc(data.openQuestions.note)}</p>
    <p><strong>${esc(data.openQuestions.total)} вопросов</strong> в <code>${esc(data.openQuestions.file)}</code>.</p>
    <table class="questions">
      <thead><tr><th>№</th><th>Раздел</th><th>Вопросов</th><th>Блокирует</th></tr></thead>
      <tbody>${rows}</tbody>
    </table>`;
}

/**
 * Ручной лог команд, прогнанных на момент записи рукописного слоя. Поле в
 * status.data.json исторически называется по-разному (встречается вариант
 * с датой прямо в имени ключа), поэтому ищем по префиксу "liveChecks", а не
 * по одному зашитому имени. Секция целиком опускается, если такого поля нет.
 */
function findLiveChecks() {
  const key = Object.keys(data).find((k) => /^liveChecks/i.test(k));
  return key ? data[key] : null;
}

function renderLiveChecks(list) {
  return list.map((c) => `<li><code>${esc(c)}</code></li>`).join('\n');
}

// --- машинный слой: зонды ----------------------------------------------------

/** true для «простого» значения — строка/число/булево/null — которое не разворачивается в таблицу. */
const isScalar = (x) => x === null || typeof x !== 'object';

function renderScalarList(label, arr, count) {
  const lis = arr.map((x) => `<li><code>${esc(x)}</code></li>`).join('');
  return `<details class="probe-extra"><summary>${esc(label)} (${count})</summary><ul class="probe-file-list">${lis}</ul></details>`;
}

function renderObjectTable(label, rows, count) {
  const cols = Object.keys(rows[0]);
  const head = `<tr>${cols.map((c) => `<th>${esc(c)}</th>`).join('')}</tr>`;
  const body = rows
    .map(
      (row) =>
        `<tr>${cols
          .map((c) => `<td>${isScalar(row[c]) ? esc(row[c]) : `<code>${esc(JSON.stringify(row[c]))}</code>`}</td>`)
          .join('')}</tr>`,
    )
    .join('');
  return `<details class="probe-extra"><summary>${esc(label)} (${count})</summary><table class="probe-table"><thead>${head}</thead><tbody>${body}</tbody></table></details>`;
}

/**
 * Раскрываемые подробности зонда — выведены из ФОРМЫ value, а не из id
 * зонда: рендерер не обязан заранее знать, какие зонды вообще существуют.
 * Скаляры и пустые значения ничего не добавляют — detail уже самодостаточен.
 */
function renderProbeExtra(probe) {
  const v = probe.value;
  if (v == null) return '';

  // value сам — массив: скаляров (список) или объектов (таблица).
  if (Array.isArray(v)) {
    if (v.length === 0) return '';
    return isScalar(v[0]) ? renderScalarList('Показать', v, v.length) : renderObjectTable('Показать', v, v.length);
  }

  // value — объект: ищем первое поле-массив, которое стоит развернуть.
  if (typeof v === 'object') {
    const listField = Object.entries(v).find(([, val]) => Array.isArray(val) && val.length > 0);
    if (!listField) return '';
    const [key, arr] = listField;
    return isScalar(arr[0]) ? renderScalarList(key, arr, arr.length) : renderObjectTable(key, arr, arr.length);
  }

  return '';
}

/** Группа зондов по префиксу id до первой точки — данные решают, какие группы существуют. */
function groupProbes(probes) {
  const groups = new Map();
  for (const p of probes) {
    const prefix = p.id.includes('.') ? p.id.slice(0, p.id.indexOf('.')) : p.id;
    if (!groups.has(prefix)) groups.set(prefix, []);
    groups.get(prefix).push(p);
  }
  return groups;
}

function renderProbe(probe) {
  const extra = renderProbeExtra(probe);
  const label = PROBE_STATUS_LABEL[probe.status] ?? probe.status;
  const dot = PROBE_STATUS_DOT[probe.status] ?? '?';
  return `
    <li class="probe" data-probe-status="${esc(probe.status)}">
      <div class="probe-head">
        <span class="pdot pdot-${esc(probe.status)}" title="${esc(label)}">${dot}</span>
        <span class="probe-label">${esc(probe.label)}</span>
        <span class="probe-badge probe-badge-${esc(probe.status)}">${esc(label)}</span>
        <span class="probe-meta">${esc(formatUtc(probe.ranAt))} · ${esc(formatDuration(probe.durationMs))}</span>
      </div>
      <p class="probe-detail">${esc(probe.detail)}</p>
      ${extra}
    </li>`;
}

function renderMeasuredSection() {
  if (!probesData) {
    const reason = probesReadError
      ? `Файл <code>status.probes.json</code> есть, но не читается (${esc(probesReadError)}).`
      : `Файл <code>status.probes.json</code> не найден.`;
    return `
    <section class="measured measured-missing">
      <h2 class="section-h">Измерено машиной</h2>
      <div class="measured-missing-banner">
        <p><strong>Измерений нет.</strong> ${reason} Запусти <code>node scripts/collect-status.mjs</code>
        (или <code>node scripts/collect-status.mjs --fast</code> — быстрый прогон без гейтов и без обращений к серверу),
        затем пересобери <code>STATUS.html</code>. Ниже — только рукописный слой, без сверки с измерениями.</p>
      </div>
    </section>`;
  }

  const counts = probesData.probes.reduce((acc, p) => ({ ...acc, [p.status]: (acc[p.status] ?? 0) + 1 }), {});
  const modeLabel = probesData.fast ? 'быстрый прогон — часть зондов пропущена' : 'полный прогон';
  const groups = groupProbes(probesData.probes);
  const groupsHtml = [...groups.entries()]
    .map(
      ([prefix, list]) => `
    <div class="probe-group">
      <h3 class="probe-group-title">${esc(prefix)} <span class="probe-group-count">· ${list.length}</span></h3>
      <ul class="probes">${list.map(renderProbe).join('\n')}</ul>
    </div>`,
    )
    .join('\n');

  return `
  <section class="measured" id="measured-section">
    <h2 class="section-h">Измерено машиной <span class="measured-mode">(${esc(modeLabel)})</span></h2>
    <p class="measured-age">
      Собрано ${renderFreshness(probesData.collectedAt, { staleAfterHours: 24 })}
    </p>
    <div class="stale-banner" id="stale-banner" hidden>
      ⚠ Эти измерения собраны более 24 часов назад — вероятно, устарели. Перепрогони сборщик зондов.
    </div>
    <p class="measured-counts">
      всего <b>${probesData.probes.length}</b> ·
      <b class="pc-ok">${counts.ok ?? 0}</b> зелёных ·
      <b class="pc-warn">${counts.warn ?? 0}</b> предупреждений ·
      <b class="pc-fail">${counts.fail ?? 0}</b> красных ·
      <b class="pc-skip">${counts.skip ?? 0}</b> пропущено
    </p>
    ${groupsHtml}
  </section>`;
}

// --- сверка: явные пары «зонд ↔ рукописный пункт», заданные ДАННЫМИ -------
//
// PROBE_ITEM_MATCHES загружена выше из status.matches.json (пусто по
// умолчанию). Формат записи: { probeId, sectionId, itemTitle }. itemTitle
// сверяется буквально (exact match) с полем title в status.data.json —
// никакой нечёткой подстроки/эвристики. Если пара не находится (например,
// кто-то переформулировал заголовок пункта), это фиксируется явно, а не молчит.

function findItem(sectionId, itemTitle) {
  const section = data.sections.find((s) => s.id === sectionId);
  if (!section) return null;
  return section.items.find((it) => it.title === itemTitle) ?? null;
}

/**
 * Единственная логика сопоставления: два узких, явных условия. Никакого
 * общего движка правдоподобия — только то, о чём попросили буквально.
 */
function classifyMismatch(probeStatus, itemStatus) {
  if (probeStatus === 'ok' && itemStatus === 'blocked') {
    return 'зонд зелёный (ok), а рукописный пункт стоит «не начато / заблокировано»';
  }
  if (probeStatus === 'fail' && itemStatus === 'verified') {
    return 'зонд красный (fail), а рукописный пункт стоит «сделано и проверено»';
  }
  return null;
}

/**
 * Разбирает таблицу сопоставлений на три корзины. Различие между ними — не
 * косметика: «зонд не запускался» (быстрый прогон пропустил гейты и сервер) —
 * это нормальное состояние, а «id зонда или заголовок пункта не найден при
 * полном прогоне» — это дрейф, который надо чинить руками. Свалить их в одну
 * кучу значит либо кричать на пустом месте после `--fast`, либо проглядеть
 * настоящий дрейф среди привычного шума.
 */
function resolveMatches() {
  const resolved = [];
  const drifted = [];
  const notRun = [];
  const fast = Boolean(probesData.fast);

  for (const m of PROBE_ITEM_MATCHES) {
    const probe = probesData.probes.find((p) => p.id === m.probeId);
    const item = findItem(m.sectionId, m.itemTitle);
    if (!item) {
      drifted.push({ m, reason: 'нет такого пункта в status.data.json' });
      continue;
    }
    if (!probe) {
      // В быстром прогоне часть зондов физически отсутствует в файле — это не дрейф.
      (fast ? notRun : drifted).push({ m, reason: 'нет такого зонда в status.probes.json' });
      continue;
    }
    resolved.push({ probe, item, sectionId: m.sectionId, mismatch: classifyMismatch(probe.status, item.status) });
  }
  return { resolved, drifted, notRun };
}

function renderConsistencyCheck() {
  if (!probesData || PROBE_ITEM_MATCHES.length === 0) return '';

  const { resolved, drifted, notRun } = resolveMatches();

  if (drifted.length > 0) {
    process.stderr.write(
      `build-status: ${drifted.length} сопоставлени(й) зонд↔пункт не нашли цель — id зонда или заголовок пункта изменился с момента записи status.matches.json:\n` +
        drifted.map((d) => `  - ${d.reason}: ${d.m.probeId} ↔ ${d.m.sectionId} / "${d.m.itemTitle}"\n`).join(''),
    );
  }
  if (notRun.length > 0) {
    process.stderr.write(
      `build-status: ${notRun.length} сопоставлени(й) без сверки — эти зонды в быстром прогоне не запускались: ` +
        `${[...new Set(notRun.map((d) => d.m.probeId))].join(', ')}\n`,
    );
  }

  const mismatches = resolved.filter((r) => r.mismatch);

  const rowHtml = (r, highlighted) => `
    <li class="match ${highlighted ? 'match-mismatch' : ''}">
      <p class="match-probe"><span class="pdot pdot-${esc(r.probe.status)}">${PROBE_STATUS_DOT[r.probe.status] ?? '?'}</span>
        <strong>${esc(r.probe.label)}</strong> — ${esc(PROBE_STATUS_LABEL[r.probe.status] ?? r.probe.status)}: ${esc(r.probe.detail)}</p>
      <p class="match-item"><span class="dot dot-${esc(r.item.status)}">${STATUS_DOT[r.item.status]}</span>
        <strong>${esc(r.item.title)}</strong> (${esc(r.sectionId)}) — ${esc(STATUS_LABEL[r.item.status])}</p>
      ${highlighted ? `<p class="match-reason">⚠ ${esc(r.mismatch)}</p>` : ''}
    </li>`;

  const mismatchListHtml = mismatches.map((r) => rowHtml(r, true)).join('\n');
  const allListHtml = resolved.map((r) => rowHtml(r, Boolean(r.mismatch))).join('\n');

  return `
  <section class="consistency">
    <h2 class="section-h">Сверка зондов с рукописью</h2>
    <p class="consistency-intro">
      ${resolved.length} явных сопоставлени(й) «зонд ↔ пункт» из <code>status.matches.json</code> —
      не общий движок, не эвристика по тексту.
      ${drifted.length > 0 ? `${drifted.length} сопоставлени(й) не нашли цель — см. подвал страницы.` : ''}
      ${notRun.length > 0 ? `${notRun.length} не сверено: эти зонды в быстром прогоне не запускались.` : ''}
    </p>
    ${mismatches.length > 0
      ? `<ul class="match-list mismatch-list">${mismatchListHtml}</ul>`
      : `<p class="consistency-ok">Расхождений не найдено: там, где зонд и рукопись говорят про одно и то же, они не спорят.</p>`}
    <details class="consistency-all"><summary>Показать все ${resolved.length} сопоставлени(й)</summary><ul class="match-list">${allListHtml}</ul></details>
  </section>`;
}

function renderMatchWarningsFooter() {
  if (!probesData || PROBE_ITEM_MATCHES.length === 0) return '';
  const { drifted, notRun } = resolveMatches();
  const parts = [];
  if (drifted.length > 0) {
    parts.push(
      `<p class="footer-warning">⚠ ${drifted.length} сопоставлени(й) зонд↔пункт из <code>status.matches.json</code> ` +
        `не нашли цель — id зонда или заголовок пункта изменился с момента записи файла: ` +
        `${drifted.map((d) => `<code>${esc(d.m.probeId)}</code> (${esc(d.reason)})`).join(', ')}. ` +
        `Их сверка отсутствует выше, а не тихо совпала.</p>`,
    );
  }
  if (notRun.length > 0) {
    parts.push(
      `<p class="footer-note">${notRun.length} сопоставлени(й) не сверено: зонды ` +
        `${[...new Set(notRun.map((d) => `<code>${esc(d.m.probeId)}</code>`))].join(', ')} ` +
        `в быстром прогоне не запускались. Это не дрейф — запусти <code>collect-status.mjs</code> без <code>--fast</code>.</p>`,
    );
  }
  return parts.join('\n');
}

// --- сборка страницы ----------------------------------------------------

const counts = countAll();
const sectionsHtml = data.sections.map(renderSection).join('\n');
const handwrittenSince = isoFromGermanDate(data.meta.buildDate);
const liveChecks = findLiveChecks();
const projectTitle = data.meta?.project || 'Статус проекта';

const html = `<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>${esc(projectTitle)} — статус проекта${data.meta?.buildDate ? ` · ${esc(data.meta.buildDate)}` : ''}</title>
<meta name="robots" content="noindex, nofollow">
<style>
  :root {
    --bg: #17140f;
    --panel: #211d17;
    --panel-2: #2a251d;
    --border: #3a3327;
    --text: #e9e2d6;
    --text-dim: #a89c8a;
    --taupe: #9E8D82;
    --sand: #D2C8BA;
    --verified: #6fae7a;
    --unverified: #d3a441;
    --blocked: #b96a5a;
    --skip: #7a7266;
    --mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  }
  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; background: var(--bg); color: var(--text); }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
    font-size: 15px;
    line-height: 1.5;
    padding: 0 0 80px;
  }
  a { color: var(--sand); }
  code { font-family: var(--mono); font-size: 0.85em; background: #000000; padding: 1px 5px; border-radius: 3px; color: var(--sand); }

  header.top {
    position: sticky; top: 0; z-index: 10;
    background: linear-gradient(180deg, #1c1812 0%, #17140f 100%);
    border-bottom: 1px solid var(--border);
    padding: 18px 24px 16px;
  }
  header.top h1 { margin: 0 0 4px; font-size: 20px; font-weight: 600; color: var(--sand); }
  header.top .sub { color: var(--text-dim); font-size: 13px; margin: 0 0 12px; }
  .meta-grid {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 10px 20px; margin-top: 10px;
  }
  .meta-box { background: var(--panel); border: 1px solid var(--border); border-radius: 6px; padding: 10px 12px; }
  .meta-box .k { font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em; color: var(--taupe); margin: 0 0 4px; }
  .meta-box .v { font-size: 13.5px; color: var(--text); margin: 0; }

  .toolbar {
    display: flex; flex-wrap: wrap; gap: 10px; align-items: center;
    margin-top: 14px;
  }
  .toolbar input[type=search] {
    flex: 1 1 260px; background: #000; border: 1px solid var(--border); color: var(--text);
    padding: 7px 10px; border-radius: 5px; font-size: 13.5px;
  }
  .toolbar button.filter {
    background: var(--panel-2); border: 1px solid var(--border); color: var(--text-dim);
    padding: 6px 12px; border-radius: 5px; font-size: 13px; cursor: pointer;
  }
  .toolbar button.filter.active { color: var(--bg); border-color: transparent; }
  .toolbar button.filter[data-status=verified].active { background: var(--verified); }
  .toolbar button.filter[data-status=unverified].active { background: var(--unverified); }
  .toolbar button.filter[data-status=blocked].active { background: var(--blocked); }
  .toolbar button.filter[data-status=all].active { background: var(--sand); }
  .toolbar .totals { color: var(--text-dim); font-size: 12.5px; margin-left: auto; }
  .toolbar .totals b.verified { color: var(--verified); }
  .toolbar .totals b.unverified { color: var(--unverified); }
  .toolbar .totals b.blocked { color: var(--blocked); }
  .toolbar button.expand-all { margin-left: 8px; }

  main { max-width: 980px; margin: 0 auto; padding: 20px 24px; }

  /* --- машинный слой: зонды --- */
  section.measured {
    background: var(--panel); border: 1px solid var(--border); border-radius: 8px;
    padding: 4px 14px 14px; margin-bottom: 18px;
  }
  section.measured.is-stale { border-color: var(--blocked); }
  .measured-mode { font-size: 12px; font-weight: 400; color: var(--text-dim); font-style: italic; }
  .measured-age { font-size: 13px; color: var(--text-dim); margin: 4px 0 8px; }
  .freshness time { color: var(--text); }
  .freshness.stale, .freshness.stale time { color: var(--blocked); }
  .stale-banner {
    background: #3a1f18; border: 1px solid var(--blocked); color: #e8b7a8;
    border-radius: 6px; padding: 8px 12px; font-size: 13px; margin: 0 0 10px;
  }
  .measured-counts { font-size: 12.5px; color: var(--text-dim); margin: 0 0 10px; }
  .pc-ok { color: var(--verified); } .pc-warn { color: var(--unverified); }
  .pc-fail { color: var(--blocked); } .pc-skip { color: var(--skip); }

  .probe-group { margin-bottom: 10px; }
  .probe-group-title {
    font-size: 11.5px; text-transform: uppercase; letter-spacing: 0.05em;
    color: var(--taupe); margin: 14px 0 2px; font-family: var(--mono); font-weight: 600;
  }
  .probe-group-count { color: var(--text-dim); font-weight: 400; text-transform: none; letter-spacing: normal; }
  ul.probes { list-style: none; margin: 0; padding: 0; }
  li.probe { border-top: 1px solid var(--border); padding: 9px 0; }
  li.probe:first-child { border-top: none; }
  .probe-head { display: flex; align-items: baseline; gap: 8px; flex-wrap: wrap; }
  .pdot { font-size: 13px; width: 14px; text-align: center; flex: 0 0 auto; }
  .pdot-ok { color: var(--verified); }
  .pdot-warn { color: var(--unverified); }
  .pdot-fail { color: var(--blocked); }
  .pdot-skip { color: var(--skip); }
  .probe-label { font-weight: 600; font-size: 13.5px; }
  .probe-badge {
    font-size: 10.5px; padding: 1px 7px; border-radius: 10px;
    white-space: nowrap; border: 1px solid transparent;
  }
  .probe-badge-ok { color: var(--verified); border-color: var(--verified); }
  .probe-badge-warn { color: var(--unverified); border-color: var(--unverified); }
  .probe-badge-fail { color: var(--blocked); border-color: var(--blocked); }
  .probe-badge-skip { color: var(--skip); border-color: var(--skip); }
  .probe-meta { margin-left: auto; font-size: 11px; color: var(--text-dim); font-family: var(--mono); white-space: nowrap; }
  .probe-detail { margin: 5px 0 4px 22px; color: var(--text); font-size: 13.5px; }
  details.probe-extra { margin: 4px 0 0 22px; }
  details.probe-extra summary { cursor: pointer; font-size: 12px; color: var(--taupe); }
  ul.probe-file-list { margin: 6px 0 0; padding-left: 18px; font-size: 12.5px; color: var(--text-dim); }
  table.probe-table { border-collapse: collapse; font-size: 12.5px; margin-top: 6px; width: 100%; }
  table.probe-table th, table.probe-table td { text-align: left; padding: 3px 8px 3px 0; border-bottom: 1px solid var(--border); }
  table.probe-table td.num, table.probe-table th.num { text-align: center; font-family: var(--mono); }

  .measured-missing-banner {
    background: #3a1f18; border: 1px solid var(--blocked); border-radius: 6px;
    padding: 10px 14px; font-size: 13.5px; color: #e8b7a8;
  }

  /* --- сверка зонд/рукопись --- */
  section.consistency {
    background: var(--panel); border: 1px solid var(--border); border-radius: 8px;
    padding: 4px 14px 14px; margin-bottom: 18px;
  }
  .consistency-intro { font-size: 12.5px; color: var(--text-dim); }
  .consistency-ok { font-size: 13.5px; color: var(--verified); }
  ul.match-list { list-style: none; margin: 0; padding: 0; }
  li.match { border-top: 1px solid var(--border); padding: 8px 0; font-size: 13px; }
  li.match:first-child { border-top: none; }
  li.match p { margin: 2px 0; }
  li.match-mismatch { background: #3a1f18; border-radius: 6px; padding: 8px 10px; border-top: none; margin: 6px 0; }
  .match-reason { color: var(--blocked); font-weight: 600; }
  details.consistency-all summary { cursor: pointer; font-size: 12.5px; color: var(--taupe); margin-top: 8px; }

  /* --- рукописный слой --- */
  .handwritten-banner {
    display: flex; align-items: center; gap: 8px;
    background: var(--panel-2); border-left: 3px solid var(--sand); border-radius: 4px;
    padding: 8px 12px; font-size: 12.5px; color: var(--text-dim); margin: 6px 0 18px;
  }
  .wave-handwritten {
    font-size: 10.5px; color: var(--taupe); font-style: italic; white-space: nowrap;
  }
  .handwritten-tag { font-size: 11.5px; color: var(--taupe); font-style: italic; margin: -4px 0 10px; }

  section.wave {
    background: var(--panel); border: 1px solid var(--border); border-radius: 8px;
    margin-bottom: 14px; overflow: hidden;
  }
  .wave-toggle {
    width: 100%; display: flex; align-items: center; gap: 10px;
    background: var(--panel-2); border: none; color: var(--text);
    padding: 12px 14px; cursor: pointer; text-align: left; font-size: 14.5px;
  }
  .wave-toggle .chevron { transition: transform 0.15s ease; color: var(--taupe); }
  .wave[data-collapsed="true"] .wave-toggle .chevron { transform: rotate(-90deg); }
  .wave-title { font-weight: 600; flex: 1; }
  .wave-status { color: var(--text-dim); font-size: 12px; font-style: italic; }
  .wave-counts { display: flex; gap: 8px; font-size: 12px; font-family: var(--mono); }
  .mini-verified { color: var(--verified); }
  .mini-unverified { color: var(--unverified); }
  .mini-blocked { color: var(--blocked); }

  .wave-body { padding: 4px 14px 12px; }
  .wave[data-collapsed="true"] .wave-body { display: none; }
  .wave-source { color: var(--text-dim); font-size: 12px; margin: 6px 0 10px; }

  ul.items { list-style: none; margin: 0; padding: 0; }
  li.item {
    border-top: 1px solid var(--border); padding: 10px 0;
  }
  li.item[data-hidden="true"] { display: none; }
  .item-head { display: flex; align-items: baseline; gap: 8px; flex-wrap: wrap; }
  .dot { font-size: 13px; width: 14px; text-align: center; flex: 0 0 auto; }
  .dot-verified { color: var(--verified); }
  .dot-unverified { color: var(--unverified); }
  .dot-blocked { color: var(--blocked); }
  .item-title { font-weight: 600; font-size: 14px; }
  .badge {
    font-size: 10.5px; padding: 1px 7px; border-radius: 10px; margin-left: auto;
    white-space: nowrap; border: 1px solid transparent;
  }
  .badge-verified { color: var(--verified); border-color: var(--verified); }
  .badge-unverified { color: var(--unverified); border-color: var(--unverified); }
  .badge-blocked { color: var(--blocked); border-color: var(--blocked); }
  .item-detail { margin: 6px 0 4px 22px; color: var(--text); font-size: 13.5px; }
  .item-source { margin: 0 0 0 22px; color: var(--text-dim); font-size: 11.5px; font-family: var(--mono); }

  .risks {
    background: #241712; border: 1px solid #5a3a2c; border-radius: 8px; padding: 4px 14px 12px;
  }
  .risks h2 { color: var(--blocked); }
  ul.risk-list { list-style: none; margin: 0; padding: 0; }
  li.risk { border-top: 1px solid #5a3a2c; padding: 10px 0; }
  .risk-title { font-weight: 700; margin: 0 0 4px; }
  .risk-detail { margin: 0 0 4px; font-size: 13.5px; }
  .risk-why { margin: 0; font-size: 13px; color: var(--text-dim); }

  h2.section-h { font-size: 15px; color: var(--sand); margin: 26px 0 8px; padding-bottom: 6px; border-bottom: 1px solid var(--border); }

  table.questions { width: 100%; border-collapse: collapse; font-size: 13px; margin-top: 8px; }
  table.questions th, table.questions td { text-align: left; padding: 6px 8px; border-bottom: 1px solid var(--border); vertical-align: top; }
  table.questions th { color: var(--taupe); font-weight: 600; font-size: 11.5px; text-transform: uppercase; letter-spacing: 0.03em; }
  table.questions td.num { text-align: center; font-family: var(--mono); }

  ul.live-checks { font-size: 12.5px; color: var(--text-dim); }
  ul.live-checks li { margin-bottom: 3px; }

  .legend { display: flex; gap: 18px; flex-wrap: wrap; font-size: 12.5px; color: var(--text-dim); margin: 10px 0 0; }
  .legend .dot, .legend .pdot { margin-right: 4px; }

  .no-results { display: none; color: var(--text-dim); font-style: italic; padding: 20px 0; text-align: center; }
  footer.bottom { max-width: 980px; margin: 30px auto 0; padding: 0 24px; color: var(--text-dim); font-size: 11.5px; }
  .footer-warning { color: var(--blocked); }
  .footer-note { color: var(--muted); }
</style>
</head>
<body>

<header class="top">
  <h1>${esc(projectTitle)}</h1>
  <p class="sub">Локальный файл, не публикуется. Рукописный слой (суждения человека) + машинные зонды (измерения) — два независимых источника, см. подробности источников внизу страницы.</p>

  <div class="meta-grid">
    <div class="meta-box"><p class="k">Фаза</p><p class="v">${esc(data.meta.phase)}</p></div>
    <div class="meta-box"><p class="k">Что идёт прямо сейчас</p><p class="v">${esc(data.meta.nowDoing)}</p></div>
    <div class="meta-box"><p class="k">Что ждёт человека</p><p class="v">${esc(data.meta.waitingOnHuman)}</p></div>
  </div>

  <div class="toolbar">
    <input type="search" id="search" placeholder="Поиск по пунктам (заголовок / детали / источник)…">
    <button class="filter active" data-status="all" type="button">Все</button>
    <button class="filter" data-status="verified" type="button">${STATUS_DOT.verified} ${esc(STATUS_LABEL.verified)}</button>
    <button class="filter" data-status="unverified" type="button">${STATUS_DOT.unverified} ${esc(STATUS_LABEL.unverified)}</button>
    <button class="filter" data-status="blocked" type="button">${STATUS_DOT.blocked} ${esc(STATUS_LABEL.blocked)}</button>
    <button class="filter expand-all" data-action="expand" type="button">Развернуть всё</button>
    <button class="filter" data-action="collapse" type="button">Свернуть всё</button>
    <span class="totals">
      всего <b>${counts.verified + counts.unverified + counts.blocked}</b> ·
      <b class="verified">${counts.verified}</b> ${esc(STATUS_LABEL.verified)} ·
      <b class="unverified">${counts.unverified}</b> ${esc(STATUS_LABEL.unverified)} ·
      <b class="blocked">${counts.blocked}</b> ${esc(STATUS_LABEL.blocked)}
    </span>
  </div>
</header>

<main>

  ${renderMeasuredSection()}

  ${renderConsistencyCheck()}

  <div class="handwritten-banner">
    &#9998; Всё ниже (кроме блоков «Измерено машиной» и «Сверка» выше) — записано человеком вручную ${renderFreshness(handwrittenSince)}. Это суждения по подписи человека, не измерения — см. легенду ● / ◐ / ○ внизу страницы.
  </div>

  ${liveChecks ? `
  <h2 class="section-h">Ручной лог прогонов на момент записи рукописного слоя (${esc(data.meta.buildDate)})</h2>
  <p class="handwritten-tag">&#9998; рукописный лог того дня — для актуальных измерений см. блок «Измерено машиной» вверху страницы.</p>
  <ul class="live-checks">${renderLiveChecks(liveChecks)}</ul>` : ''}

  ${sectionsHtml}

  ${data.unverifiedRisks?.length ? `
  <h2 class="section-h">Никем не проверено — риски</h2>
  <p class="handwritten-tag">&#9998; рукопись · ${esc(data.meta.buildDate)}</p>
  <div class="risks">
    <ul class="risk-list">${renderRisks()}</ul>
  </div>` : ''}

  ${data.openQuestions ? `
  <h2 class="section-h">Открытые вопросы</h2>
  <p class="handwritten-tag">&#9998; рукопись · ${esc(data.meta.buildDate)}</p>
  ${renderOpenQuestions()}` : ''}

  <p class="no-results" id="no-results">Ничего не найдено по этому фильтру/запросу.</p>
</main>

<footer class="bottom">
  <p>${esc(data.meta.generatedNote)}</p>
  <p>Легенда рукописи: ● ${esc(legendText('verified'))} · ◐ ${esc(legendText('unverified'))} · ○ ${esc(legendText('blocked'))}</p>
  <p>Легенда зондов: ● ${esc(PROBE_STATUS_LABEL.ok)} · ◐ ${esc(PROBE_STATUS_LABEL.warn)} · ○ ${esc(PROBE_STATUS_LABEL.fail)} · · ${esc(PROBE_STATUS_LABEL.skip)}</p>
  ${renderMatchWarningsFooter()}
</footer>

<script>
(function () {
  var items = Array.prototype.slice.call(document.querySelectorAll('li.item'));
  var waves = Array.prototype.slice.call(document.querySelectorAll('section.wave'));
  var currentStatus = 'all';
  var currentQuery = '';

  function applyFilters() {
    var visibleAny = false;
    items.forEach(function (li) {
      var status = li.getAttribute('data-status');
      var text = li.textContent.toLowerCase();
      var statusOk = currentStatus === 'all' || status === currentStatus;
      var queryOk = !currentQuery || text.indexOf(currentQuery) !== -1;
      var show = statusOk && queryOk;
      li.setAttribute('data-hidden', show ? 'false' : 'true');
      if (show) visibleAny = true;
    });
    // hide whole sections with zero visible items when filtering
    waves.forEach(function (section) {
      var visibleInSection = section.querySelectorAll('li.item[data-hidden="false"]').length;
      section.style.display = (visibleInSection === 0 && (currentStatus !== 'all' || currentQuery)) ? 'none' : '';
    });
    document.getElementById('no-results').style.display = visibleAny ? 'none' : 'block';
  }

  document.querySelectorAll('.filter[data-status]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      document.querySelectorAll('.filter[data-status]').forEach(function (b) { b.classList.remove('active'); });
      btn.classList.add('active');
      currentStatus = btn.getAttribute('data-status');
      applyFilters();
    });
  });

  document.getElementById('search').addEventListener('input', function (e) {
    currentQuery = e.target.value.trim().toLowerCase();
    applyFilters();
  });

  document.querySelectorAll('.wave-toggle').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var section = btn.closest('section.wave');
      var collapsed = section.getAttribute('data-collapsed') === 'true';
      section.setAttribute('data-collapsed', collapsed ? 'false' : 'true');
      btn.setAttribute('aria-expanded', collapsed ? 'true' : 'false');
    });
  });

  document.querySelector('[data-action="expand"]').addEventListener('click', function () {
    waves.forEach(function (s) { s.setAttribute('data-collapsed', 'false'); });
  });
  document.querySelector('[data-action="collapse"]').addEventListener('click', function () {
    waves.forEach(function (s) { s.setAttribute('data-collapsed', 'true'); });
  });
})();
</script>

<script>
// Единственная недетерминированная часть страницы: относительный возраст
// ("N минут назад") у меток [data-since], посчитанный в браузере в момент
// открытия. HTML при этом остаётся побайтово одинаковым между сборками —
// абсолютное время уже вписано рендерером, этот скрипт только добавляет
// человекочитаемую дельту и, если задан data-stale-after-hours, помечает
// протухшие измерения.
(function () {
  function pluralRu(n, one, few, many) {
    var mod10 = n % 10;
    var mod100 = n % 100;
    if (mod100 > 10 && mod100 < 20) return many;
    if (mod10 > 1 && mod10 < 5) return few;
    if (mod10 === 1) return one;
    return many;
  }

  function humanize(diffMs) {
    if (diffMs < 0) return 'только что';
    var sec = Math.floor(diffMs / 1000);
    if (sec < 60) return 'меньше минуты назад';
    var min = Math.floor(sec / 60);
    if (min < 60) return min + ' ' + pluralRu(min, 'минуту', 'минуты', 'минут') + ' назад';
    var hrs = Math.floor(min / 60);
    if (hrs < 24) return hrs + ' ' + pluralRu(hrs, 'час', 'часа', 'часов') + ' назад';
    var days = Math.floor(hrs / 24);
    return days + ' ' + pluralRu(days, 'день', 'дня', 'дней') + ' назад';
  }

  document.querySelectorAll('[data-since]').forEach(function (el) {
    var since = new Date(el.getAttribute('data-since')).getTime();
    if (Number.isNaN(since)) return;
    var diff = Date.now() - since;
    var span = el.querySelector('.age-text');
    if (span) span.textContent = humanize(diff);

    var staleAfter = el.getAttribute('data-stale-after-hours');
    if (staleAfter && diff > Number(staleAfter) * 3600 * 1000) {
      el.classList.add('stale');
      var section = document.getElementById('measured-section');
      if (section) section.classList.add('is-stale');
      var banner = document.getElementById('stale-banner');
      if (banner) banner.hidden = false;
    }
  });
})();
</script>

</body>
</html>
`;

writeFileSync(outPath, html, 'utf8');
console.log(
  `STATUS.html written — ${data.sections.reduce((n, s) => n + s.items.length, 0)} пунктов` +
    (data.unverifiedRisks?.length ? `, ${data.unverifiedRisks.length} рисков` : '') +
    (data.openQuestions?.total ? `, ${data.openQuestions.total} открытых вопросов` : '') +
    (probesData ? `, ${probesData.probes.length} зондов (собраны ${formatUtc(probesData.collectedAt)})` : ', измерений нет') +
    '.',
);
