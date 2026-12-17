export const meta = {
  name: 'legal',
  description: 'Шаг LEGAL (.de): заполняет Impressum/Datenschutz из goal.md §7. Claude Design синкает только лендинг, а legal-страницы остаются болванкой starter — этот шаг закрывает плейсхолдеры. Fail-loud: падает, если осталась хоть одна [СКОБКА] (иначе штраф €1000+ и недостижимый критерий успеха).',
  whenToUse: 'Сразу после синка страницы из Claude Design, ДО медиа. Workflow({scriptPath, args:{slug}}).',
  phases: [
    { title: 'Legal-заполнение' },
  ],
}

// ── Конфиг ────────────────────────────────────────────────────────────────────
// Корень worktree карточки (kc-ui): проект лежит в корне своего репозитория. Скриптам workflow
// недоступны process/import.meta, поэтому путь приходит только через args.root, без дефолта.
const ROOT = args?.root
if (!ROOT) throw new Error('args.root: корень worktree карточки обязателен')
const cfg = { slug: args?.slug ?? 'smoke-demo' }
const PROJ = ROOT
const GOAL = `${PROJ}/goal.md`

const S_LEGAL = {
  type: 'object', additionalProperties: false,
  required: ['filled', 'remaining_placeholders'],
  properties: {
    filled: { type: 'boolean' },                                  // все скобки закрыты И build зелёный
    files: { type: 'array', items: { type: 'string' } },
    remaining_placeholders: { type: 'array', items: { type: 'string' } },  // непустой → провал
    missing_data: { type: 'array', items: { type: 'string' } },   // чего не хватило в goal.md §7
    build_ok: { type: 'boolean' },
    notes: { type: 'string' },
  },
}

// ── Фаза: заполнить legal из goal.md §7 ───────────────────────────────────────
phase('Legal-заполнение')
const legal = await agent(
  `Ты фронтенд-инженер. Заполни legal-страницы ${PROJ} реальными данными из ${GOAL} (§7 Legal). Юридический текст — НЕ выдумывай значения, бери только из §7.

ШАГИ:
1. Прочитай ${GOAL} §7 (Company / Owner / Address / PLZ / City / Phone / Email / VAT-ID / Profession / Chamber) и §1 (brand, city).
2. В ${PROJ}/src/pages/impressum.astro и ${PROJ}/src/pages/datenschutz.astro замени плейсхолдеры в квадратных скобках ([COMPANY], [OWNER], [ADDRESS], [POSTAL_CODE], [CITY], [PHONE], [EMAIL], [VAT_ID], [PROFESSION], [CHAMBER], [COUNTRY], [HOSTING_PROVIDER], [HOSTING_ADDRESS], [RESPONSIBLE_PERSON] и любые другие [...]) значениями из §7.
3. Хостинг (datenschutz) — это home-server/Cloudflare; если в §7 нет — поставь разумные значения для self-host через Cloudflare tunnel и пометь в missing_data, чтобы человек подтвердил.
4. Если каких-то ОБЯЗАТЕЛЬНЫХ данных в §7 нет (например VAT-ID, Chamber) — НЕ ставь выдуманное: запиши в missing_data и оставь явный TODO-маркер (НЕ квадратные скобки), чтобы человек дозаполнил.
5. Проверка: grep -rn '\\[[A-Z_]\\+\\]' ${PROJ}/src/pages/impressum.astro ${PROJ}/src/pages/datenschutz.astro — НЕ должно остаться ни одной [СКОБКИ]. Все найденные положи в remaining_placeholders.
6. cd ${PROJ} && npx astro build — билд зелёный.

filled=true ТОЛЬКО если remaining_placeholders пуст И build зелёный. Верни по схеме.`,
  { label: `legal:${cfg.slug}`, phase: 'Legal-заполнение', schema: S_LEGAL, agentType: 'frontend-developer' }
)

const ok = !!legal?.filled && (legal?.remaining_placeholders?.length ?? 0) === 0
log(`Legal: заполнено=${legal?.filled}, осталось скобок=${legal?.remaining_placeholders?.length ?? 0}${legal?.missing_data?.length ? `, не хватило данных: ${legal.missing_data.join(', ')}` : ''}`)

// ── Итог (fail-loud) ──────────────────────────────────────────────────────────
return {
  ok,
  slug: cfg.slug,
  filled: legal?.filled ?? false,
  remaining_placeholders: legal?.remaining_placeholders ?? [],
  missing_data: legal?.missing_data ?? [],
  build_ok: legal?.build_ok ?? false,
  next_steps: ok
    ? ['Legal закрыт. Дальше: media.js.']
    : [
        (legal?.remaining_placeholders?.length ?? 0) ? `⛔ Остались плейсхолдеры: ${legal.remaining_placeholders.join(', ')} — .de без заполненного Impressum/Datenschutz = штраф. Дозаполни goal.md §7 и перезапусти legal.js.` : null,
        (legal?.missing_data?.length ?? 0) ? `Не хватило данных в goal.md §7: ${legal.missing_data.join(', ')}.` : null,
        !legal?.build_ok ? 'Билд красный — разобрать.' : null,
      ].filter(Boolean),
}
