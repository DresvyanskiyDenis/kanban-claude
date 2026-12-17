# PIPELINE.md — как генерировать сайты этой базой

Операционная инструкция к переиспользуемому пайплайну. **Модель — не «кнопка», а оркестратор:**
есть набор skills/tools + этот файл, врученный агенту-оркестратору. Оркестратор в чате опрашивает
тебя (бренд, ниша, рефы, цель), пишет `goal.md`, проводит через **чекпоинт Claude Design**, и затем
запускает **отдельные workflow по одному шагу** — с чекпоинтами между ними. Гибкость держится
диалогом и пошаговостью, а не списком из 14 аргументов.

## Поток (один проход)

```
0. Интервью        skill /site          → <worktree>/goal.md            (чат с владельцем/ревьюером)
   └ ГЕЙТ 0        human-review         → goal.md на правку владельцу           ← ЧЕЛОВЕК
1. Направление+    Claude Design        → собираешь страницу в claude.ai/design,
   Сборка          (+/design-sync)        /design-sync → <worktree>/    ← ЧЕЛОВЕК (владелец/ревьюер)
   └ ГЕЙТ 1        human-review         → localhost:4321 — копирайт/секции   ← ЧЕЛОВЕК (ревьюер)
2. Legal           workflow legal.js    → Impressum/Datenschutz из §7 (fail-loud; Claude Design их не трогает)
3. Медиа           workflow media.js    → картинки + vision-верификация + Sharp (префлайт id, skip-if-exists)
4. Анимация        workflow animation.js→ PROPOSE (кандидаты) → [выбор ревьюера] → WIRE (вшить)
   └ ГЕЙТ 2        human-review         → localhost:4321 — вкус/бренд-фит    ← ЧЕЛОВЕК (ревьюер)
5. Критика+QA      workflow critique.js → скриншоты → 3 линзы → правки → rebuild → Impeccable
   └ ГЕЙТ 3        human-review         → финальная приёмка (+ legal-страницы) ← ЧЕЛОВЕК
6. Деплой          workflow deploy.js   → home-server-конфиг (без авто-пуша)
```

Каждый шаг 2-6 — **самостоятельный workflow**: запускается отдельно, резюмится, инспектируется.
Это разделение ответственности → меньше ошибок, чем у монолита.

## Шаг 0 — Оркестратор (skill `/site`)

Запускаешь `/site` в сессии с рабочей папкой = корень репо. Skill:
1. Читает этот файл.
2. Интервьюирует по фиксированной схеме (бренд/ниша/город/язык, рефы ревьюера, бриф,
   нужды медиа и анимации, критерии успеха, деплой-таргет, legal-данные).
3. Клонирует `starter/` → `<worktree>/` (Astro-оболочка: Layout, global.css, Animation.astro,
   impressum/datenschutz, build-конфиг).
4. Пишет `<worktree>/goal.md` из `pipeline/templates/goal.template.md`.
5. Выводит на **чекпоинт Claude Design** (шаг 1) и ждёт.
6. После синка — последовательно запускает workflow 2→5, с чекпоинтом после каждого.

Детали — в скилле `kc-ui:site`.

## Шаг 1 — Claude Design (Направление + Сборка, ЧЕЛОВЕК)

Это твоя зона (владелец + ревьюер), не авто-генерация. В `claude.ai/design`:
- Собираешь дизайн-DNA и **целую страницу** лендинга (токены, типографика, секции) — с помощью
  `<worktree>/DESIGN.md`, skills `taste` (ориентир по направлению) / `design-system` и реальных референсов ревьюера.
- `/design-sync` (инструмент `DesignSync`) стягивает проект **покомпонентно** в `<worktree>/`
  (`list → finalize_plan → write`). Целевая папка — оболочка из starter; синк наполняет `src/pages/`
  и `src/components/sections/`.

**Контракт выхода шага 1** (что должно лежать в `<worktree>/` перед шагом 2):
- страница с секциями ссылается на картинки как `/generated/<id>.webp` (id совпадают с медиа-планом в `goal.md`);
- `@theme`-токены в `src/styles/global.css` заменены (Inter нет);
- `npx astro build` зелёный.

Дизайн-DNA снимком кладётся в `goal.md §2`; downstream-шаги читают его, а не лезут в Claude Design
(US-хостинг → PII клиентов туда не гнать). Снимок §2 должен быть **минимально достаточным** (OKLCH-палитра + конкретные шрифт-пакеты + 2-3 анти-slop правила), иначе критика судит вслепую.

## Шаг 2 — Legal (`pipeline/workflows/legal.js`)

Claude Design синкает только лендинг — `impressum.astro`/`datenschutz.astro` остаются болванкой starter. Шаг заполняет их из `goal.md §7` и **падает, если осталась хоть одна `[СКОБКА]`** (fail-loud: `.de` без Impressum/Datenschutz = штраф €1000+, плюс критерий успеха `0 [PLACEHOLDER]` иначе недостижим). Значения — только из §7, не выдумываются; чего нет — в `missing_data` + явный TODO (не скобка). Запуск первым после синка: `Workflow({ scriptPath: ".../legal.js", args: { slug } })`.

## Шаг 3 — Медиа (`pipeline/workflows/media.js`)

Генерация по медиа-плану `goal.md` + **обязательная vision-верификация** (повод: на смоке у руки было
6 пальцев) + regenerate-on-reject. Запуск: `Workflow({ scriptPath: ".../media.js", args: { slug } })`. Перед генерацией — **префлайт**: grep `/generated/<id>` по `src/`, сверка с id плана §4, расхождения в `mismatches`. Повторный запуск **пропускает уже существующие `<id>.png`** (экономит pay-per-call; `args.force=true` — перегенерить).

**Каналы (порядок по стоимости/скорости):**
1. **Gemini** (`GEMINI_API_KEY`, `gemini-2.5-flash-image`/Nano Banana, SDK `@google/genai`) — bulk/content, дёшево/быстро. **Первый выбор.**
2. **fal.ai** (`FAL_KEY`, `fal-ai/flux-pro`) — hero/премиум фото, pay-per-call.
3. **Ideogram** (`fal-ai/ideogram/v3`, `rendering_speed: TURBO` ≈ $0.03, тот же `FAL_KEY`) — **текст-в-картинке** (меню, вывески, ценники, текст в лого). `type:'text'` роутится только сюда.
4. **Draw Things** (локально, `:7860`) — **backup** для bulk: €0, но медленно. По умолчанию выключен; включается в приложении при выбитой Gemini-квоте.

**Верификация (vision-гейт, из research):** агент читает каждый PNG через Read и выносит вердикт по
рубрике — пальцы на каждой кисти (ждём 5), деформации кистей/лиц, лишние конечности, читаемость текста
(для `type:'text'`), водяные знаки, артефакты. Вердикт: `pass` / `reject` / `flag_for_human`.
- `reject` (blocking-дефект) → **regenerate** с усиленным негатив-промптом → упрощённый промпт → смена модели.
  Бюджет попыток: free-модели (Gemini/DrawThings) до 3, pay-per-call (fal/Ideogram) до 2 — потом флаг.
- `flag_for_human` (пограничное / низкая уверенность) и **все hero** → на глаз ревьюеру.
- Грубый брак ловится на ~75-85%; вкус/бренд-фит авто-гейт НЕ ловит — это человек.

Негатив-промпт на генерацию: `extra fingers, fused fingers, deformed hands, malformed limbs,
asymmetric eyes, watermark, text artifacts, blurry, low quality`. Позы рук — простые.

Прошедшие ассеты → `optimize.ts` (Sharp) → `.webp`/`.avif` (@1x/@2x). Провайдер упал → пропуск + запись
в failures, прогон не рушится (страница деградирует на placeholder-фон).

**Когда фотографии не генерируются, а приходят от клиента** — отдельный вход `upscale.ts`, не флаг
на `gen.ts`: у апскейлера нет промпта, а геометрия задаётся множителем от входа, не размером выхода.
Зарегистрированы только негенеративные модели (`fal-ai/esrgan`, `fal-ai/aura-sr`), `face: false`
зашит. Это не осторожность, а условие честности: снимки идут на сайт как подлинные работы мастера,
и дорисованная диффузией ресница — утверждение о результате процедуры, которого не было. Отбирать
модель по объективному признаку: есть в input-схеме `prompt`/`creativity`/`resemblance` — модель
дорисовывает. Апскейл делать ровно ×2, точный размер слота оставлять Sharp'у. Разбор —
`pipeline/media/README.md §4`.

## Шаг 4 — Анимация (`pipeline/workflows/animation.js`)

То, что делает сайт живым. **Готовые ассеты — основной путь, code-driven — backup** (агент-написанная
анимация ошибётся и съест время). **Два режима:** без `args.wire` = **PROPOSE** (ищет кандидатов, секции НЕ трогает, возвращает `wire_payload`); с `args.wire=<одобренный payload>` = **WIRE** (вшивает выбор ревьюера). Так HITL-граница не нарушается — авто-правок секций до одобрения нет.

**Источники (из research):**
1. **LottieFiles — основной, автономный.** Есть поиск/API; **Lottie Simple License = коммерция без
   атрибуции**. Агент ищет по бренд-тегам из `goal.md §5`, тянет `.lottie` (dotLottie), предлагает
   3-5 кандидатов; финальный выбор — ревьюер (5 мин вместо 30). Рантайм `@lottiefiles/dotlottie-web`.
   Guardrail: брать только Simple License, не Premium; не скрейпить библиотеку массово.
2. **Rive — ручной upgrade, не автономно.** Community-файлы требуют Cadet ($9/мес) для экспорта `.riv`;
   Marketplace — **CC-BY (атрибуция обязательна)**; публичного API нет. → ревьюер курирует 1-2 hero-куска,
   ты экспортируешь, **атрибуция в футер** («Animation by … / CC BY 4.0»). Рантайм `@rive-app/canvas`.
3. **Code-driven (GSAP/Motion) — backup.** Только когда готового ассета под нужду не нашлось.

Вшивание (режим WIRE) — через готовый слот `starter/src/components/Animation.astro` (lazy + `prefers-reduced-motion`).
Ассеты кладутся в `public/animations/`. Workflow предлагает варианты человеку, сам массово не решает.

## Шаг 5 — Критика + QA (`pipeline/workflows/critique.js`)

Один объединённый шаг (бывшие «скриншоты + критика + правки + Impeccable»). Запуск:
`Workflow({ scriptPath: ".../critique.js", args: { slug } })`.
**Это ПЕТЛЯ, а не один проход** — ключевой принцип базы: анти-slop держится
screenshot-compare-refine циклом. Каждый раунд:
1. `astro build` + `astro preview` + Playwright MCP → скриншоты секций (desktop+mobile) в `.screenshots/r<N>/`
   (папка на раунд → before/after остаётся как доказательство).
2. **3 линзы параллельно** (read-only): **anti-slop**, **aesthetics**, **a11y-de (BFSG/WCAG AA)** — каждая
   выдаёт issues с severity. С раунда 2 линза сначала **верифицирует прошлые правки** по свежим скриншотам
   («сказали, что починили» ≠ «починено») и ловит регрессии.
3. Применяет high/medium issues → `astro build` до зелёного → **следующий раунд пересниимает и перепроверяет**.

Выход из петли: критика по свежим скриншотам чистая (`converged: true`), либо красный билд, либо
`maxRounds` (по умолч. 3, `args.maxRounds`). Итог отдаёт `loop[]` — по раундам видно, сходится ли,
и `open_issues[]` — что осталось. Если не сошлось, правки последнего раунда помечены как неперепроверенные.
4. **Impeccable** — детерминистский детектор 44 анти-slop правил (`npx impeccable detect --json dist/`),
   дополняет агентную критику. Мягко пропускается, если Impeccable не установлен.

## Человеческие гейты (`pipeline/review/human-gate.md`, skill `human-review`)

Четыре точки, где страницу или контракт смотрит **человек** — не пересказом в чате, а в браузере:
Владелец/ревьюер правят текст прямо в странице, вешают комментарии на конкретную картинку или секцию,
жмут Send, агент получает весь батч разом и применяет его **в исходники** (`src/**/*.astro`, `goal.md`),
никогда в `dist/`.

**Гейт живёт в оркестраторе `/site`, не в workflow.** `poll` — блокирующее ожидание живого человека;
внутри `Workflow` человека нет. Машинная петля `critique.js` и человеческий гейт дополняют друг друга:
машина ловит контраст, регрессии и 44 правила Impeccable, человек — вкус, бренд-фит и копирайт.

Команда — **всегда `npx -y github:petergyang/human-review#f9a55812f6f37e2c53da6ec26c52ef7a489485d6`**: голый `human-review` не в PATH,
а npm-версия отстаёт от GitHub и **не умеет localhost-роуты**, на которых держатся гейты 1-3.
Порядок вызовов, что приходит в батче и оговорки — в `pipeline/review/human-gate.md`.

## Шаг 6 — Деплой (`pipeline/workflows/deploy.js`)

Только если `goal.md §8 target=home-server` и ты подтвердил. `cp -r pipeline/deploy → <worktree>/deploy`,
подставляет slug/порт, собирает чеклист (секреты GitHub, запись в Cloudflare `config.yml` перед catch-all,
restart cloudflared). **Не пушит и не выкатывает** — outward-facing, ручной чеклист.

## Структура базы

```
plugins/kc-ui/
├── agents/designer.md                     # роль designer: маршрутизация скиллов, гейты владельца
├── skills/site/SKILL.md                   # ← оркестратор (вход kc-ui:site)
├── skills/site/assets/starter/            # Astro7+Tailwind v4+React19 оболочка (10 секций + legal + Animation.astro)
├── skills/project-status/                 # дашборд состояния: STATUS.html из зондов + рукописного слоя
├── skills/human-review/                   # человеческий гейт ревью (в kc-ui — kanban attach + block)
└── skills/guidelines/references/
    ├── PIPELINE.md                        # этот файл
    └── pipeline/
        ├── review/human-gate.md           # где и как гейт вставлен в пайплайн (4 гейта)
        ├── templates/goal.template.md     # контракт одного сайта
        ├── media/                         # провайдеры {gemini,fal,drawthings,ideogram}.ts + optimize.ts (Sharp)
        ├── deploy/                        # шаблон деплоя (Dockerfile+nginx+compose+GH Actions+CF tunnel)
        ├── qa/IMPECCABLE.md               # детерминистский анти-slop гейт (44 правила)
        └── workflows/                     # legal.js · media.js · animation.js · critique.js · deploy.js
<worktree>/                                # сайт карточки: сюда синкается страница из Claude Design, льют медиа/анимацию
<папка данных kc-ui>/media/                # копия media/ с node_modules (ставит SessionStart-хук)
```

## Запуск workflow вручную (для отладки)

Шаги независимы — любой можно прогнать отдельно:
```
Workflow({ scriptPath: "<папка скилла kc-ui:guidelines>/references/pipeline/workflows/media.js", args: { slug: "example-site", root: "<worktree>", media: "<папка данных kc-ui>/media" } })
```

## Guardrails / known gotchas

- **`.env` пишет только владелец** — агенты в `*.env` не пишут. Ключи (`GEMINI_API_KEY` + `FAL_KEY`) — в `~/.config/kc/kc-ui/.env`.
- **fal.ai тратит деньги** — hero/text-ассеты = реальные списания. Бесплатный прогон: Gemini + включённый Draw Things.
- **Gemini-квота** — подписка на Gemini ≠ API-квота; при выбитой квоте медиа деградирует на placeholder.
- **Lottie vs Rive лицензии** — Lottie Simple License коммерч. без атрибуции; Rive Marketplace = CC-BY (атрибуция обязательна). Для клиента не пропускать атрибуцию.
- **Vercel Hobby / Flux Dev веса — non-commercial.** Клиентам: деплой home-server/Cloudflare Pages; картинки — Flux Schnell/SDXL/облако. PII клиентов не гнать через Claude Design (US) и Draw Things-промпты.
- **`.de` без Impressum/Datenschutz = штраф** — заполняется из `goal.md §7`; проверяй, что не осталось `[PLACEHOLDER]`.
- **Tailwind v4 + Vite** → нужен `@tailwindcss/vite` (уже в starter).
- **human-review: только `npx -y github:petergyang/human-review#f9a55812f6f37e2c53da6ec26c52ef7a489485d6`.** `npx -y human-review` тянет npm-релиз (на 2026-08-07 это 0.3.0 против 0.5.0 на GitHub) — **без поддержки localhost-страниц**, то есть гейты 1-3 просто не откроются. Голый `human-review` не в PATH: его установщик пишет эту команду в SKILL.md, но глобального npm-install у нас нет.
- **repo не инициализирован** (`git init` по необходимости). Деплой-конфиг готовится, но не пушится.
