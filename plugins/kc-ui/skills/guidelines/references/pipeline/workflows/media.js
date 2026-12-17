export const meta = {
  name: 'media',
  description: 'Шаг МЕДИА: генерация картинок по goal.md (Gemini→fal→Ideogram→DrawThings) + vision-верификация (анатомия/текст/артефакты) + regenerate-on-reject + Sharp→WebP/AVIF. Префлайт сверяет id плана с тем, что реально просит страница.',
  whenToUse: 'Запускать после синка страницы из Claude Design и legal.js. Workflow({scriptPath, args:{slug, force?}}).',
  phases: [
    { title: 'Генерация' },
    { title: 'Верификация' },
    { title: 'Оптимизация' },
  ],
}

// ── Конфиг ────────────────────────────────────────────────────────────────────
// Корень worktree карточки (kc-ui): проект лежит в корне своего репозитория. Скриптам workflow
// недоступны process/import.meta, поэтому путь приходит только через args.root, без дефолта.
const ROOT = args?.root
if (!ROOT) throw new Error('args.root: корень worktree карточки обязателен')
const cfg = {
  slug: args?.slug ?? 'smoke-demo',
  envPath: args?.envPath ?? '~/.config/kc/kc-ui/.env',
  force: args?.force ?? false,                 // перегенерить даже уже существующие <id>.png (тратит pay-per-call)
  maxRetriesFree: args?.maxRetriesFree ?? 3,   // gemini / drawthings (бесплатно — можно больше попыток)
  maxRetriesPaid: args?.maxRetriesPaid ?? 2,   // fal / ideogram (pay-per-call — экономим)
}
const PROJ = ROOT
const GOAL = `${PROJ}/goal.md`
// Astro-корень: starter кладёт приложение в корень проекта, но проект может держать его в подпапке
// (например, <корень проекта>/site). Промах мимо public/ = png лягут туда, откуда сайт их не раздаёт.
const SITE = args?.siteDir ?? PROJ
const GEN = args?.genDir ?? `${SITE}/public/generated`
// Отдельный media-plan.json приоритетнее блока json:media в goal.md: в goal.md он черновой (§4),
// а полный план с провайдерами/моделями/размерами пишется файлом на шаге 6.
const PLAN = args?.plan ?? `${PROJ}/media-plan.json`
const MEDIA = args?.media  // копия хука SessionStart с node_modules; полный путь — в таблице скилла kc-ui:guidelines
if (!MEDIA) throw new Error('args.media: папка pipeline/media с node_modules обязательна')

// Негатив-вставка для перегенерации (провайдеры не принимают отдельное negative-поле → правим позитив).
const ANTI_DEFECT = 'anatomically correct hands, exactly five fingers per hand, simple natural hand pose, well-formed face, no watermark, no text artifacts, high quality'

// ── Схемы ─────────────────────────────────────────────────────────────────────
const S_GEN = {
  type: 'object', additionalProperties: false,
  required: ['generated', 'failures', 'mismatches'],
  properties: {
    generated: { type: 'array', items: { type: 'object', additionalProperties: false, required: ['id', 'type', 'provider', 'path', 'prompt', 'size'], properties: {
      id: { type: 'string' }, type: { type: 'string' }, provider: { type: 'string' }, path: { type: 'string' }, prompt: { type: 'string' }, size: { type: 'string' },
      model: { type: 'string' },        // endpoint из плана — без него перегенерация уедет на дефолтную модель
      aspectRatio: { type: 'string' },  // для моделей со схемой aspect_ratio (nano-banana)
    } } },
    skipped_existing: { type: 'array', items: { type: 'string' } },   // id, уже лежавшие на диске (force=false)
    failures: { type: 'array', items: { type: 'string' } },
    mismatches: { type: 'array', items: { type: 'string' } },          // префлайт: id на странице без плана / в плане без страницы
    notes: { type: 'string' },
  },
}
const S_VERDICT = {
  type: 'object', additionalProperties: false,
  required: ['id', 'verdict', 'recommendation', 'attempts', 'final_path'],
  properties: {
    id: { type: 'string' },
    verdict: { type: 'string', enum: ['pass', 'reject', 'flag_for_human'] },
    defects: { type: 'array', items: { type: 'object', additionalProperties: false, required: ['category', 'issue', 'severity'], properties: {
      category: { type: 'string', enum: ['anatomy', 'text', 'technical', 'artifacts', 'other'] },
      issue: { type: 'string' }, severity: { type: 'string', enum: ['blocking', 'moderate', 'minor'] },
      confidence: { type: 'number' }, location: { type: 'string' },
    } } },
    finger_counts: { type: 'string' },   // напр. "left:5 right:5" или "none visible"
    recommendation: { type: 'string', enum: ['pass_to_production', 'regenerated_ok', 'needs_human_review', 'regenerate_exhausted'] },
    attempts: { type: 'integer' },
    final_path: { type: 'string' },
    reason: { type: 'string' },
  },
}
const S_OPT = {
  type: 'object', additionalProperties: false,
  required: ['optimized'],
  properties: { optimized: { type: 'integer' }, files: { type: 'array', items: { type: 'string' } }, failures: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } },
}

// ── Фаза 1: ПРЕФЛАЙТ + ГЕНЕРАЦИЯ ──────────────────────────────────────────────
phase('Генерация')
const gen = await agent(
  `Ты медиа-инженер. Сгенерируй картинки для ${PROJ} по медиа-плану ${PLAN} утилитой ${MEDIA}/src/batch.ts.

ШАГ 0 — ПРЕФЛАЙТ (детерминистски, до генерации):
- ПУТИ. Проверь, что ${SITE}/astro.config.mjs существует и что ${GEN} лежит внутри ${SITE}/public.
  Если нет — НЕ генерируй ничего (деньги уйдут, картинки лягут мимо сайта): верни failures=['bad-paths: <что нашёл>']
  и notes с настоящим путём public/, чтобы прогон перезапустили с args.siteDir/args.genDir.
- ПЛАН. Если ${PLAN} нет — возьми блок \`\`\`json:media из ${GOAL} (§4) и отметь это в notes.
- Ассеты с "skip": true не генерируются никогда (это фото клиента и реальный архив) — batch.ts их отбрасывает сам, не обходи это.
- Собери id из медиа-плана.
- Собери id, которые реально просит страница: grep -rho '/generated/[a-zA-Z0-9_-]\\+' ${SITE}/src | sort -u → вытащи <id> (без расширения).
- Сравни: id в плане, но НЕ на странице (осиротевший ассет) и id на странице, но НЕ в плане (секция останется на placeholder). Каждое расхождение запиши строкой в mismatches[] (напр. "page wants gallery-3 — нет в плане"). Это НЕ повод падать, но важный сигнал.

ШАГ 2 — ГЕНЕРАЦИЯ:
- ${cfg.force ? 'force=true: генерируй ВСЕ ассеты плана (перезапись).' : 'force=false: ПРОПУСКАЙ ассеты, для которых ${GEN}/<id>.png уже существует (экономим pay-per-call) — добавь их id в skipped_existing[]. Генерируй только недостающие.'}
- Сначала сухой прогон: npx tsx src/batch.ts --plan ${PLAN} --env ${cfg.envPath} --out-dir ${GEN} --dry-run
  Сверь провайдера, модель и размер у каждого ассета. Только потом — платный прогон без --dry-run.
- npx tsx src/batch.ts --plan ${PLAN} --env ${cfg.envPath} --out-dir ${GEN}
  Роутинг: явный "provider" в плане всегда главнее; иначе hero → fal, text → ideogram, остальное → gemini
  (Draw Things только с флагом --fallback-drawthings). Пишет ${GEN}/<id>.png.
  Подмножество — флагом --only id1,id2 (временные планы больше не нужны).
- Если провайдер падает (нет ключа, Draw Things выключен, выбита квота) — НЕ обрушивай прогон: ассет в failures, продолжай.

Верни generated[] (для КАЖДОГО реально созданного .png: id, type, provider который сработал, path=${GEN}/<id>.png, prompt и size из плана), skipped_existing[], failures[], mismatches[].`,
  { label: `media:gen:${cfg.slug}`, phase: 'Генерация', schema: S_GEN, agentType: 'ai-engineer' }
)
const assets = (gen?.generated ?? []).filter(a => a?.path)
log(`Генерация: создано=${assets.length}${gen?.skipped_existing?.length ? `, пропущено(существуют)=${gen.skipped_existing.length}` : ''}${gen?.failures?.length ? `, сбоев=${gen.failures.length}` : ''}, провайдеры=${JSON.stringify([...new Set(assets.map(a => a.provider))])}`)
if (gen?.mismatches?.length) log(`⚠ Префлайт расхождения id (страница vs план): ${gen.mismatches.join(' · ')}`)
if (!assets.length) {
  return { ok: false, stage: 'generate', error: 'Ни одного ассета не создано (проверь ключи/квоту/Draw Things, либо всё уже существует).', skipped_existing: gen?.skipped_existing ?? [], failures: gen?.failures ?? [], mismatches: gen?.mismatches ?? [] }
}

// ── Фаза 2: ВЕРИФИКАЦИЯ (vision-гейт + regenerate-on-reject), по ассету параллельно ──
phase('Верификация')
const verdicts = (await parallel(assets.map(a => () => {
  const paid = a.provider === 'fal' || a.provider === 'ideogram'
  const budget = paid ? cfg.maxRetriesPaid : cfg.maxRetriesFree
  return agent(
    `Ты инспектор качества AI-картинок. Проверь сгенерированный ассет и при грубом браке перегенерируй.

АССЕТ: id=${a.id}, type=${a.type}, provider=${a.provider}, size=${a.size}, файл=${a.path}
ПРОМПТ: ${a.prompt}

ШАГ 1 — ОСМОТР. Открой файл через Read (как изображение) и проверь по рубрике:
• Анатомия (если есть люди): на КАЖДОЙ видимой кисти посчитай пальцы (норма 5; брак: 4, 6+, сросшиеся); деформации кистей/суставов; искажения лица (асимметрия глаз, дубли черт); лишние конечности.
• Текст (если type='text'): вся надпись читаема и верна? брак: искажённые/лишние/пропущенные буквы, абракадабра.
• Техника: водяные знаки/брендинг провайдера; компрессия/пиксель-мусор; жёсткие цветовые сбои (черное/выбитые света).
• Артефакты: швы генерации, дубли-паттерны, невозможная физика.

ВЕРДИКТ:
• verdict='reject' если есть хоть один BLOCKING-дефект (лишние пальцы, деформации, нечитаемый текст, водяной знак).
• verdict='flag_for_human' если дефект moderate ЛИБО уверенность <0.7 на важном пункте ЛИБО type='hero' (hero всегда смотрит человек).
• verdict='pass' если дефектов нет или только minor-косметика.
Будь консервативен: сомневаешься — flag_for_human, не pass.

ШАГ 2 — ПЕРЕГЕНЕРАЦИЯ (только если reject). Бюджет попыток: ${budget} (provider ${a.provider} → ${paid ? 'pay-per-call, экономим' : 'free, можно больше'}).
Для повтора (провайдеры НЕ принимают negative-поле, поэтому правим позитив-промпт):
  a) mkdir -p ${PROJ}/.regen ; создай временный план одного ассета в ${PROJ}/.regen/${a.id}.json (СОХРАНИ размер!):
     {"outputDir":"${GEN}","assets":[{"id":"${a.id}","type":"${a.type}","size":"${a.size}","provider":"${a.provider}"${a.model ? `,"model":"${a.model}"` : ''}${a.aspectRatio ? `,"aspectRatio":"${a.aspectRatio}"` : ''},"prompt":"${a.prompt}, ${ANTI_DEFECT}; упрости позу (руки опущены/вне кадра, если они были источником брака)"}]}
     (provider/model/aspectRatio обязаны совпадать с исходным планом — иначе перегенерация уедет на другую модель.)
  b) cd ${MEDIA} && npx tsx src/batch.ts --plan ${PROJ}/.regen/${a.id}.json --env ${cfg.envPath} --out-dir ${GEN}  (перезапишет ${a.path})
  c) Снова Read новый файл → рубрика. Повторяй до ${budget} попыток.
  d) После финала удали временный план: rm -f ${PROJ}/.regen/${a.id}.json
Если после ${budget} попыток всё ещё reject → recommendation='regenerate_exhausted', verdict='flag_for_human'.

Верни вердикт по схеме: id='${a.id}', attempts = сколько раз генерил (0 если pass с первого осмотра), final_path = путь к финальному файлу (НЕ пустой, если файл есть), finger_counts кратко, recommendation, reason одной строкой.`,
    { label: `media:verify:${a.id}`, phase: 'Верификация', schema: S_VERDICT, agentType: 'general-purpose' }
  )
}))).filter(Boolean)

const passed = verdicts.filter(v => v.verdict === 'pass')
const flagged = verdicts.filter(v => v.verdict === 'flag_for_human')
const rejected = verdicts.filter(v => v.verdict === 'reject')
const lostPath = verdicts.filter(v => v.verdict !== 'reject' && !v.final_path)
log(`Верификация: pass=${passed.length}, flag_for_human=${flagged.length}, reject=${rejected.length} (всего ${verdicts.length})`)
if (flagged.length) log(`На глаз ревьюеру: ${flagged.map(v => `${v.id}(${v.recommendation})`).join(', ')}`)
if (lostPath.length) log(`⚠ Без final_path (картинка пропадёт): ${lostPath.map(v => v.id).join(', ')}`)

// Оптимизируем всё, что прошло автогейт ИЛИ ждёт ручного ревью (флаг ≠ удалить; placeholder хуже сомнительного фото).
const toOptimize = verdicts.filter(v => v.verdict !== 'reject' && v.final_path)

// ── Фаза 3: ОПТИМИЗАЦИЯ (Sharp → WebP/AVIF) ───────────────────────────────────
let opt = null
if (toOptimize.length) {
  phase('Оптимизация')
  opt = await agent(
    `Ты медиа-инженер. Оптимизируй прошедшие верификацию картинки утилитой ${MEDIA}/src/optimize.ts.

Файлы (id → путь .png):
${toOptimize.map(v => `- ${v.id}: ${v.final_path}`).join('\n')}

Для КАЖДОГО:
  cd ${MEDIA} && npx tsx src/optimize.ts -i <png> -o ${GEN} -f webp,avif -s 1,2
Это даёт ${GEN}/<id>.webp /@2x и .avif/@2x (именно .webp ждут секции страницы).
Затем cd ${PROJ} && npx astro build — убедись, что билд зелёный с картинками.

Верни optimized (число), files[] (созданные .webp/.avif), failures[] если что-то не оптимизировалось.`,
    { label: `media:opt:${cfg.slug}`, phase: 'Оптимизация', schema: S_OPT, agentType: 'ai-engineer' }
  )
  log(`Оптимизация: ${opt?.optimized ?? 0} ассетов → WebP/AVIF`)
} else {
  log('Оптимизация: нечего оптимизировать (всё reject или пусто).')
}

// ── Итог ──────────────────────────────────────────────────────────────────────
return {
  ok: true,
  slug: cfg.slug,
  generated: assets.length,
  skipped_existing: gen?.skipped_existing ?? [],
  mismatches: gen?.mismatches ?? [],
  verification: {
    pass: passed.length,
    flag_for_human: flagged.map(v => ({ id: v.id, recommendation: v.recommendation, reason: v.reason })),
    reject: rejected.map(v => ({ id: v.id, reason: v.reason })),
  },
  optimized: opt?.optimized ?? 0,
  gen_failures: gen?.failures ?? [],
  next_steps: [
    gen?.mismatches?.length ? `Сверить id: ${gen.mismatches.join('; ')} (страница и медиа-план §4 разошлись).` : null,
    flagged.length ? `Ревьюеру проверить на глаз: ${flagged.map(v => v.id).join(', ')} (hero + пограничные).` : null,
    rejected.length ? `Не прошли даже после перегенерации: ${rejected.map(v => v.id).join(', ')} — упрости промпт/смени провайдера или убери из плана.` : null,
    'Дальше: animation.js (оживить страницу), затем critique.js.',
  ].filter(Boolean),
}
