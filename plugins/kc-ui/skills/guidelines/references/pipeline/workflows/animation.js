export const meta = {
  name: 'animation',
  description: 'Шаг АНИМАЦИЯ. Два режима: PROPOSE (по умолчанию) — ищет готовые ассеты (LottieFiles Simple-License, опц. Rive) и предлагает кандидатов человеку, НИЧЕГО не вшивая; WIRE (args.wire=[одобренные]) — вшивает одобренный выбор через Animation.astro. Code-driven (GSAP/Motion) только backup.',
  whenToUse: 'После медиа, до критики. Сначала PROPOSE → ревьюер выбирает → WIRE. Workflow({scriptPath, args:{slug, wire?}}).',
  phases: [
    { title: 'Инвентаризация' },
    { title: 'Поиск Lottie' },
    { title: 'Вшивание' },
  ],
}

// ── Конфиг ────────────────────────────────────────────────────────────────────
// Корень worktree карточки (kc-ui): проект лежит в корне своего репозитория. Скриптам workflow
// недоступны process/import.meta, поэтому путь приходит только через args.root, без дефолта.
const ROOT = args?.root
if (!ROOT) throw new Error('args.root: корень worktree карточки обязателен')
const cfg = {
  slug: args?.slug ?? 'smoke-demo',
  maxPerNeed: args?.maxPerNeed ?? 4,    // сколько кандидатов искать на одну нужду
  wire: Array.isArray(args?.wire) ? args.wire : null,  // одобренный человеком выбор → режим WIRE
}
const PROJ = ROOT
const GOAL = `${PROJ}/goal.md`
const ANIM_DIR = `${PROJ}/public/animations`

// ── Схемы ─────────────────────────────────────────────────────────────────────
const S_INV = {
  type: 'object', additionalProperties: false,
  required: ['needs'],
  properties: {
    needs: { type: 'array', items: { type: 'object', additionalProperties: false, required: ['where', 'intent', 'tags'], properties: {
      where: { type: 'string' },          // секция/элемент: «Hero лоадер логотипа», «карточка услуги hover»
      intent: { type: 'string' },          // что должно происходить
      duration_s: { type: 'number' },      // <5с для UI-микро
      tags: { type: 'string' },            // поисковые теги для LottieFiles, через запятую
    } } },
    notes: { type: 'string' },
  },
}
const S_SEARCH = {
  type: 'object', additionalProperties: false,
  required: ['where', 'candidates'],
  properties: {
    where: { type: 'string' },
    candidates: { type: 'array', items: { type: 'object', additionalProperties: false, required: ['title', 'source', 'page_url', 'license', 'commercial_safe'], properties: {
      title: { type: 'string' },
      source: { type: 'string', enum: ['lottiefiles', 'rive', 'code'] },
      page_url: { type: 'string' },        // страница ассета для глаза ревьюера
      download_url: { type: 'string' },    // прямой .lottie/.json (если нашёлся)
      license: { type: 'string' },         // «Lottie Simple License», «CC-BY 4.0», …
      commercial_safe: { type: 'boolean' },
      attribution_required: { type: 'boolean' },
    } } },
    recommended_index: { type: 'integer' }, // индекс рекомендуемого кандидата (0-based), -1 если нечего
    notes: { type: 'string' },
  },
}
const S_WIRE = {
  type: 'object', additionalProperties: false,
  required: ['build_ok', 'wired'],
  properties: {
    build_ok: { type: 'boolean' },
    wired: { type: 'array', items: { type: 'object', additionalProperties: false, required: ['where', 'source', 'file'], properties: {
      where: { type: 'string' }, source: { type: 'string' }, file: { type: 'string' },
      license: { type: 'string' }, attribution_required: { type: 'boolean' },
    } } },
    code_fallbacks: { type: 'array', items: { type: 'string' } },  // где пришлось писать GSAP/Motion
    skipped: { type: 'array', items: { type: 'string' } },
    notes: { type: 'string' },
  },
}

// ══════════════════════════════════════════════════════════════════════════════
// РЕЖИМ WIRE — вшить одобренный человеком выбор (args.wire). Никакого поиска.
// ══════════════════════════════════════════════════════════════════════════════
if (cfg.wire) {
  phase('Вшивание')
  const wire = await agent(
    `Ты фронтенд-инженер. Вшей ОДОБРЕННЫЕ человеком анимации в ${PROJ} через готовый слот Animation.astro.

ОДОБРЕННЫЙ ВЫБОР (каждый: where — куда, download_url — .lottie/.json, source, license, attribution_required):
${JSON.stringify(cfg.wire, null, 2)}

ШАГИ:
1. Прочитай ${PROJ}/src/components/Animation.astro — пойми его пропсы (источник .lottie/.riv, lazy, prefers-reduced-motion) и используй ИХ, не выдумывай.
2. mkdir -p ${ANIM_DIR}. Для каждого пункта с download_url: curl -L -o ${ANIM_DIR}/<slug>.lottie "<download_url>". Если download_url пуст (напр. Rive — ручная курация) — пропусти, запиши в skipped с причиной.
3. Вставь Animation.astro в нужное место секции (по полю where). Рантайм Lottie — @lottiefiles/dotlottie-web (проверь ${PROJ}/package.json; нет — npm i внутри ${PROJ}).
4. attribution_required=true (Rive CC-BY) → добавь атрибуцию в футер: «Animation by … / CC BY 4.0».
5. cd ${PROJ} && npx astro build — билд зелёный (Animation.astro lazy, не должен ломать SSG).

Верни build_ok, wired[], code_fallbacks[] (пусто — code-driven тут не делаем), skipped[], notes.`,
    { label: `anim:wire:${cfg.slug}`, phase: 'Вшивание', schema: S_WIRE, agentType: 'frontend-developer' }
  )
  log(`Вшивание (WIRE): build_ok=${wire?.build_ok}, вшито=${wire?.wired?.length ?? 0}, пропущено=${wire?.skipped?.length ?? 0}`)
  const needsAttribution = (wire?.wired ?? []).filter(w => w.attribution_required)
  return {
    ok: true, slug: cfg.slug, mode: 'wire',
    build_ok: wire?.build_ok ?? false,
    wired: wire?.wired ?? [],
    skipped: wire?.skipped ?? [],
    next_steps: [
      needsAttribution.length ? `Проверь атрибуцию в футере (CC-BY): ${needsAttribution.map(w => w.where).join(', ')}.` : null,
      'Дальше: critique.js (критика + QA).',
    ].filter(Boolean),
  }
}

// ══════════════════════════════════════════════════════════════════════════════
// РЕЖИМ PROPOSE (по умолчанию) — найти и предложить, НЕ трогая секции.
// ══════════════════════════════════════════════════════════════════════════════
phase('Инвентаризация')
const inv = await agent(
  `Ты motion-дизайнер. Определи, что на странице ${PROJ} стоит оживить (микро-анимации <5с, не везде — это акценты).

ШАГИ:
1. Прочитай ${GOAL} секцию «§5 Анимация» (нужды, бренд-теги).
2. Прочитай ${PROJ}/src/pages/index.astro и секции в ${PROJ}/src/components/sections/ — где анимация уместна (лоадер логотипа, hover карточки услуги, появление hero, иконки).
3. Не раздувай: 2-4 нужды максимум. Каждая: where, intent, duration_s, tags (англ. поисковые теги под бренд для LottieFiles, напр. "elegant gold sparkle, minimal beauty").

Верни needs[] по схеме.`,
  { label: `anim:inv:${cfg.slug}`, phase: 'Инвентаризация', schema: S_INV, agentType: 'frontend-developer' }
)
const needs = inv?.needs ?? []
log(`Инвентаризация: ${needs.length} нужд анимации — ${needs.map(n => n.where).join(', ')}`)
if (!needs.length) {
  return { ok: true, slug: cfg.slug, mode: 'propose', needs: [], proposals: [], wire_payload: [], notes: 'Нужд анимации не выявлено — страница остаётся статичной (это допустимо).' }
}

phase('Поиск Lottie')
const searches = (await parallel(needs.map(n => () =>
  agent(
    `Найди готовые анимации под нужду на LottieFiles. Нужда: «${n.where}» — ${n.intent}. Теги: ${n.tags}.

ШАГИ:
1. Загрузи веб-инструменты: ToolSearch "select:WebSearch,WebFetch".
2. Поищи бесплатные анимации по тегам: WebSearch с запросом вида \`site:lottiefiles.com free lottie <теги>\`. Открывай найденные страницы ассетов через WebFetch, чтобы снять title/лицензию/ссылку на скачивание. Собери до ${cfg.maxPerNeed} кандидатов.
3. Для каждого: title, page_url (страница ассета), download_url если найдёшь прямой .lottie/.json, license, commercial_safe, attribution_required.

ЛИЦЕНЗИОННЫЕ GUARDRAILS (жёстко):
• LottieFiles **Lottie Simple License** (free) = коммерция без атрибуции → commercial_safe=true, attribution_required=false. Бери такие.
• Premium/платные LottieFiles → commercial_safe=false (не брать без подписки).
• Не скрейпь библиотеку массово — только точечный поиск кандидатов.
• Rive автономно НЕ тяни (нужен Cadet-экспорт + CC-BY атрибуция) — ручная курация ревьюера; если по нужде явно нужен Rive-уровень интерактива, добавь ОДИН кандидат source='rive', page_url на rive.app/community, commercial_safe=true, attribution_required=true, download_url пустой.

recommended_index = индекс лучшего commercial_safe кандидата (0-based), или -1 если безопасных нет. Верни по схеме.`,
    { label: `anim:search:${n.where.slice(0, 24)}`, phase: 'Поиск Lottie', schema: S_SEARCH, agentType: 'general-purpose' }
  )
))).filter(Boolean)

// Готовый к одобрению payload: топ commercial-safe пик на нужду (его человек проверит и передаст в args.wire).
const wire_payload = searches
  .filter(s => (s.recommended_index ?? -1) >= 0 && s.candidates?.[s.recommended_index]?.commercial_safe)
  .map(s => {
    const c = s.candidates[s.recommended_index]
    return { where: s.where, title: c.title, source: c.source, download_url: c.download_url || '', page_url: c.page_url, license: c.license, attribution_required: !!c.attribution_required }
  })
log(`Поиск: кандидаты для ${searches.length} нужд; готовый wire_payload на ${wire_payload.length} нужд`)

// ── Итог PROPOSE ──────────────────────────────────────────────────────────────
return {
  ok: true,
  slug: cfg.slug,
  mode: 'propose',
  proposals: searches.map(s => ({ where: s.where, recommended_index: s.recommended_index, candidates: (s.candidates ?? []).map(c => ({ title: c.title, source: c.source, page_url: c.page_url, license: c.license, commercial_safe: c.commercial_safe, attribution_required: c.attribution_required })) })),
  wire_payload,
  next_steps: [
    'Ревьюеру: глянуть proposals (превью по page_url) и подтвердить/заменить выбор.',
    `Когда выбор одобрен — вшить: Workflow({scriptPath:".../animation.js", args:{slug:"${cfg.slug}", wire: <одобренный wire_payload>}}).`,
    wire_payload.some(p => p.attribution_required) ? 'Часть кандидатов требует атрибуцию (CC-BY) — учесть при выборе.' : null,
  ].filter(Boolean),
}
