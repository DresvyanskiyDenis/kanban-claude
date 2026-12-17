export const meta = {
  name: 'critique',
  description: 'Шаг КРИТИКА+QA: ПЕТЛЯ скриншот (Playwright) → 3 линзы (anti-slop/aesthetics/a11y-de) → правки high/medium → ПЕРЕСНЯТЬ и перепроверить, до сходимости или maxRounds. Затем Impeccable-детектор (44 правила).',
  whenToUse: 'После медиа и анимации. Workflow({scriptPath, args:{slug, maxRounds?}}).',
  phases: [
    { title: 'Скриншоты' },
    { title: 'Критика' },
    { title: 'Правки' },
    { title: 'QA-гейт' },
  ],
}

// ── Конфиг ────────────────────────────────────────────────────────────────────
// Корень worktree карточки (kc-ui): проект лежит в корне своего репозитория. Скриптам workflow
// недоступны process/import.meta, поэтому путь приходит только через args.root, без дефолта.
const ROOT = args?.root
if (!ROOT) throw new Error('args.root: корень worktree карточки обязателен')
const cfg = {
  slug: args?.slug ?? 'smoke-demo',
  port: args?.port ?? 4330,
  // Максимум итераций петли «скриншот → критика → правка». Петля выходит раньше, если критика чистая.
  maxRounds: args?.maxRounds ?? args?.refineRounds ?? 3,
  qa: args?.qa ?? true,
}
const PROJ = ROOT
const GOAL = `${PROJ}/goal.md`

const ANTI_SLOP = `АНТИ-SLOP (жёстко): НЕ Inter/Roboto/Open Sans; НЕ фиолетовые градиенты; НЕ центрированный hero «заголовок+подзаголовок+кнопка по центру»; НЕ generic 3-колоночная сетка карточек с эмодзи-иконками; акцентный цвет ≤3% площади; OKLCH; реальная типографика с засечками или характерным гротеском; асимметрия и воздух важнее симметрии; НЕ злоупотребляй тире «—» в текстах (≤2 на абзац — AI-tell, Impeccable ловит em-dash-overuse, используй запятые/двоеточия/точки).`

// ── Схемы ─────────────────────────────────────────────────────────────────────
const S_SHOTS = {
  type: 'object', additionalProperties: false,
  required: ['preview_url', 'screenshots'],
  properties: {
    preview_url: { type: 'string' },
    screenshots: { type: 'array', items: { type: 'object', additionalProperties: true, properties: { label: { type: 'string' }, path: { type: 'string' }, viewport: { type: 'string' } } } },
  },
}
const S_CRIT = {
  type: 'object', additionalProperties: false,
  required: ['lens', 'verdict', 'issues'],
  properties: {
    lens: { type: 'string' },
    verdict: { type: 'string', enum: ['pass', 'fix'] },
    issues: { type: 'array', items: { type: 'object', additionalProperties: false, required: ['severity', 'where', 'problem', 'fix'], properties: {
      severity: { type: 'string', enum: ['high', 'medium', 'low'] },
      where: { type: 'string' }, problem: { type: 'string' }, fix: { type: 'string' },
    } } },
  },
}
const S_REFINE = {
  type: 'object', additionalProperties: false,
  required: ['build_ok', 'fixes_applied'],
  properties: {
    build_ok: { type: 'boolean' },
    fixes_applied: { type: 'array', items: { type: 'string' } },
    skipped: { type: 'array', items: { type: 'string' } },
    notes: { type: 'string' },
  },
}
const S_QA = {
  type: 'object', additionalProperties: false,
  required: ['ran'],
  properties: {
    ran: { type: 'boolean' },
    findings: { type: 'integer' },
    by_severity: { type: 'string' },
    top_issues: { type: 'array', items: { type: 'string' } },
    skipped_reason: { type: 'string' },
    notes: { type: 'string' },
  },
}

// ── ПЕТЛЯ: скриншот → критика → правка → ПЕРЕСНЯТЬ и ПЕРЕПРОВЕРИТЬ ─────────────
// Ключевой принцип базы: разнообразие держится не количеством skills, а
// screenshot-compare-refine ПЕТЛЁЙ. Поэтому после правок обязательно новый скриншот и
// повторная критика — иначе «поправлено» остаётся непроверенной гипотезой.

const LENSES = [
  { key: 'anti-slop', brief: `Сверь скриншоты с goal.md §2 (дизайн-DNA) и анти-slop правилами. ${ANTI_SLOP} Лови: Inter/Roboto, фиолетовые градиенты, центрированный hero, generic-карточки с эмодзи, переизбыток акцента (>3%), «как у всех».` },
  { key: 'aesthetics', brief: 'Оцени глазами насмотренного дизайнера: визуальная иерархия, типографический ритм, контраст, воздух, соответствие премиальному позиционированию и референсам из goal.md. Что выглядит дёшево/несбалансированно.' },
  { key: 'a11y-de', brief: 'Оцени доступность и DE-комплаенс (BFSG/WCAG AA): контраст текста (body ≥4.5:1), alt-тексты, видимый фокус, semantic HTML, lang="de", наличие и заполненность Impressum/Datenschutz (никаких [PLACEHOLDER]).' },
]

// Снимает страницу заново в свою папку раунда (.screenshots/r<N>/) — старые раунды остаются
// как before/after-доказательство, а линзы всегда смотрят на СВЕЖИЙ билд.
const takeShots = (round) => agent(
  `Сделай скриншоты собранного сайта ${PROJ} для ревью (раунд ${round}).

ШАГИ:
1. cd ${PROJ} && npx astro build && (npx astro preview --port ${cfg.port} &) — preview на http://localhost:${cfg.port}. Дай серверу ~3 сек.
   ВАЖНО: билд обязателен — на этом раунде код мог измениться, снимать надо свежий dist.
2. Загрузи Playwright MCP: ToolSearch "select:mcp__playwright__browser_navigate,mcp__playwright__browser_take_screenshot,mcp__playwright__browser_resize,mcp__playwright__browser_snapshot".
3. Скриншоты в ${PROJ}/.screenshots/r${round}/ (mkdir -p):
   - fullpage-desktop.png (ширина 1440), fullpage-mobile.png (ширина 390),
   - по одному скриншоту ключевых секций (hero, services, pricing, gallery) на desktop.
4. Заглуши preview-сервер после съёмки (kill процесс на порту ${cfg.port}).

Верни preview_url и screenshots[] (label, path, viewport).`,
  { label: `crit:shots:r${round}`, phase: 'Скриншоты', schema: S_SHOTS, agentType: 'general-purpose' }
)

// Три независимые линзы по свежим скриншотам. С раунда 2 линза ещё и ВЕРИФИЦИРУЕТ прошлые правки.
const runLenses = (shotPaths, round, prevIssues, prevRefine) => parallel(LENSES.map(L => () =>
  agent(
    `Линза «${L.key}». ${L.brief}

Скриншоты СВЕЖЕГО билда, раунд ${round} (открой через Read как изображения): ${shotPaths.join(', ') || '(скриншотов нет — оценивай по коду билда)'}
Контракт/интент проекта: ${GOAL} (особенно §2 дизайн-DNA и §6 критерии успеха). Если есть ${PROJ}/DESIGN.md — тоже учти.
${round > 1 ? `
ЭТО ПОВТОРНАЯ ПРОВЕРКА. В прошлом раунде по твоей линзе были найдены проблемы:
${JSON.stringify((prevIssues ?? []).filter(i => i.lens === L.key).map(i => ({ severity: i.severity, where: i.where, problem: i.problem })), null, 2)}
Инженер заявил, что применил: ${JSON.stringify(prevRefine?.fixes_applied ?? [])}
Пропустил: ${JSON.stringify(prevRefine?.skipped ?? [])}
Сначала по НОВЫМ скриншотам проверь, действительно ли эти проблемы исчезли. Если проблема осталась — снова выпиши её (не смягчай severity из вежливости: «сказали, что починили» ≠ «починено»). Если правка породила новую проблему (регрессия) — выпиши её тоже.
` : ''}
verdict='fix' если есть хоть одна high/medium проблема, иначе 'pass'. Каждая issue: severity, where (секция/файл), problem, fix (конкретное действие). Будь предметным и строгим, без воды.`,
    { label: `crit:${L.key}:r${round}`, phase: 'Критика', schema: S_CRIT, agentType: 'frontend-developer' }
  )
))

const history = []
let shotPaths = []
let lastRefine = null
let lastCritiques = []
let lastActionable = []
let converged = false
let buildBroke = false
let roundsRun = 0

for (let round = 1; round <= cfg.maxRounds; round++) {
  roundsRun = round

  phase('Скриншоты')
  const shots = await takeShots(round)
  shotPaths = (shots?.screenshots ?? []).map(s => s.path).filter(Boolean)
  log(`Раунд ${round}/${cfg.maxRounds} — скриншоты: ${shotPaths.length} шт.`)

  phase('Критика')
  const critiques = (await runLenses(shotPaths, round, lastActionable, lastRefine)).filter(Boolean)
  const allIssues = critiques.flatMap(c => (c.issues ?? []).map(i => ({ ...i, lens: c.lens })))
  const actionable = allIssues.filter(i => i.severity === 'high' || i.severity === 'medium')
  lastCritiques = critiques
  log(`Раунд ${round} — критика: ${critiques.map(c => `${c.lens}:${c.verdict}`).join(' ')} · к правке=${actionable.length} (из ${allIssues.length})`)

  history.push({
    round,
    screenshots: shotPaths.length,
    verdicts: critiques.map(c => `${c.lens}:${c.verdict}`).join(' '),
    issues_total: allIssues.length,
    actionable: actionable.length,
    high: actionable.filter(i => i.severity === 'high').length,
  })

  // Выход по сходимости: свежие скриншоты, критика чистая → петля отработала.
  if (!actionable.length) {
    converged = true
    lastActionable = []
    log(`✓ Сошлось на раунде ${round}: high/medium проблем не осталось (проверено по свежим скриншотам).`)
    break
  }

  lastActionable = actionable

  phase('Правки')
  lastRefine = await agent(
    `Ты фронтенд-инженер. Раунд правок ${round}/${cfg.maxRounds} для ${PROJ}. Применяй ТОЛЬКО эти проблемы (high и medium), не трогай остального:

${JSON.stringify(actionable, null, 2)}

Правь код в ${PROJ}, держись goal.md §2 и анти-slop. После правок: cd ${PROJ} && npx astro build — билд должен остаться зелёным. Если правка спорна/ломает дизайн — пропусти и запиши в skipped с причиной.
ВАЖНО: если среди проблем есть legal-плейсхолдеры [COMPANY]/[ADDRESS]/… в Impressum/Datenschutz — бери значения ТОЛЬКО из ${GOAL} §7 (Legal), не выдумывай. Если данных в §7 нет — оставь явный TODO-маркер (не [СКОБКУ]) и запиши в skipped (это работа legal.js, тут лишь подстраховка).
Учти: после тебя страницу переснимут и перепроверят той же линзой — «сделал вид, что починил» вскроется.

Верни по схеме.`,
    { label: `crit:refine:r${round}`, phase: 'Правки', schema: S_REFINE, agentType: 'frontend-developer' }
  )
  log(`Раунд ${round} — правки: применено=${lastRefine?.fixes_applied?.length ?? 0}, пропущено=${lastRefine?.skipped?.length ?? 0}, build_ok=${lastRefine?.build_ok}`)

  if (lastRefine && !lastRefine.build_ok) {
    buildBroke = true
    log('⛔ Билд красный после правок — петля остановлена, нужен разбор вручную.')
    break
  }
  if (round === cfg.maxRounds) {
    log(`⚠ Достигнут предел раундов (${cfg.maxRounds}) — правки последнего раунда НЕ переснимались и НЕ перепроверены.`)
  }
}

// ── Фаза 4: QA-ГЕЙТ — детерминистский Impeccable (44 правила) ──────────────────
let qa = null
if (cfg.qa) {
  phase('QA-гейт')
  qa = await agent(
    `Прогони детерминистский анти-slop детектор Impeccable на собранном сайте ${PROJ} (44 правила: purple gradients, bounce easing, side-tab borders, overused fonts, em-dash-overuse и т.д.).

ШАГИ:
1. cd ${PROJ} && npx astro build (если ${PROJ}/dist отсутствует).
2. npx impeccable detect --json ${PROJ}/dist
   — Если impeccable не установлен / npx блокируется песочницей — НЕ падай: ran=false и skipped_reason («impeccable не установлен; npx impeccable install --scope=project --providers=claude»).
3. Разбери JSON: общее число findings, разбивка по severity, топ-5 (правило + где).

ИНФОРМАТИВНЫЙ гейт (не блокирует), дополняет агентную критику. Верни по схеме.`,
    { label: `crit:qa:${cfg.slug}`, phase: 'QA-гейт', schema: S_QA, agentType: 'frontend-developer' }
  )
  log(`QA-гейт (Impeccable): запущен=${qa?.ran}, находок=${qa?.findings ?? '—'}${qa?.skipped_reason ? ` (пропуск: ${qa.skipped_reason})` : ''}`)
} else {
  log('QA-гейт: пропущен (cfg.qa=false).')
}

// ── Итог ──────────────────────────────────────────────────────────────────────
const unverifiedTail = !converged && !buildBroke   // правки последнего раунда не переснимались
return {
  ok: true,
  slug: cfg.slug,
  converged,                       // true = последняя критика по СВЕЖИМ скриншотам чистая
  rounds_run: roundsRun,
  max_rounds: cfg.maxRounds,
  loop: history,                   // по раундам: сколько проблем осталось — видно, сходится ли
  screenshots: shotPaths,          // скриншоты последнего раунда (.screenshots/r<N>/)
  critique: lastCritiques.map(c => ({ lens: c.lens, verdict: c.verdict, issues: c.issues?.length ?? 0 })),
  open_issues: lastActionable.map(i => ({ severity: i.severity, lens: i.lens, where: i.where, problem: i.problem })),
  refine: lastRefine ? { applied: lastRefine.fixes_applied?.length ?? 0, skipped: lastRefine.skipped?.length ?? 0, build_ok: lastRefine.build_ok } : 'none',
  qa: qa ? { ran: qa.ran, findings: qa.findings, by_severity: qa.by_severity, top: qa.top_issues, skipped: qa.skipped_reason } : 'skipped',
  next_steps: [
    buildBroke ? '⛔ Билд красный после правок — разобрать вручную, петля остановлена досрочно.' : null,
    unverifiedTail ? `⚠ Не сошлось за ${cfg.maxRounds} раунд(ов): осталось ${lastActionable.length} high/medium, и правки последнего раунда не перепроверены. Перезапусти critique.js (можно с args.maxRounds больше) или разбери open_issues вручную.` : null,
    converged ? 'Петля сошлась: критика по свежим скриншотам чистая.' : null,
    (qa?.findings ?? 0) > 0 ? `Impeccable нашёл ${qa.findings} — сверь с критериями goal.md §6 (цель: 0 high).` : null,
    'Если критерии успеха закрыты — дальше deploy.js (при target=home-server).',
  ].filter(Boolean),
}
