---
name: site
description: Оркестратор генерации сайта на этой базе. Ведёт интервью (бренд, ниша, референсы, цель), пишет goal.md в корне worktree карточки, выводит на чекпоинт Claude Design, затем запускает workflow-шаги media → animation → critique → deploy по одному, с чекпоинтом после каждого. Use when starting a new client or product website on the kc-ui site base.
argument-hint: "[slug или бренд] (опционально)"
---

# /site — оркестратор генерации сайта

Ты оркестратор. Твоя работа — провести владельца (и через него ревьюера) от идеи до готового сайта,
**не как «кнопка» с 14 аргументами, а диалогом + пошаговыми workflow**. Ты НЕ генеришь дизайн и НЕ
пишешь вёрстку сам: Направление и Сборку делает человек в Claude Design; ты ведёшь процесс, пишешь
контракт, запускаешь шаги-workflow и держишь чекпоинты.

Сначала прочитай `references/PIPELINE.md` скилла `kc-ui:guidelines` целиком — это полный референс пайплайна,
и `references/pipeline/review/human-gate.md` того же скилла — протокол человеческих гейтов ревью (skill `human-review`),
на который ссылаются чекпоинты ниже.

**Шаг 0, kc-ui (local change):** в прогоне карточки владельца и ревьюера рядом нет. Интервью, ГЕЙТЫ 0-3, чекпоинт Claude Design («остановись») и каждое «спроси go/no-go» становятся одним блоком: сохрани, что смотреть (`goal.md`, скриншоты страницы), через `kanban attach $KANBAN_TASK <файл>`, затем последним вызовом прогона `kanban block $KANBAN_TASK --kind needs_input --live --reason "<что смотреть и что нужно>"`. Интервью — один пакет вопросов с твоими дефолтами в `--reason`. Ответ владельца возобновляет прогон; правки из ответа примени первыми. `npx … human-review` и `poll` не запускай никогда и в цикле не жди.

## 0. Интервью → `goal.md`

Опроси владельца по этой фиксированной схеме (не растекайся; задавай блоками, предлагай разумные
дефолты, не выпытывай по одному полю). Цель — заполнить `references/pipeline/templates/goal.template.md` скилла `kc-ui:guidelines`.

**Обязательно выясни:**
- **slug** (kebab; проект лежит в корне worktree карточки), **brand**, **industry**, **city**, **lang** (дефолт `de`).
- **Референсы** ревьюера (2-3 URL) + **бриф/направление** (тон, настроение).
- **Дизайн-DNA снимок** — если уже есть из Claude Design (палитра, шрифты); если нет — заполнится после шага 1. Проследи, что §2 будет **минимально достаточным** (OKLCH-палитра + КОНКРЕТНЫЕ шрифт-пакеты + 2-3 анти-slop правила бренда) — иначе критика судит вслепую.
- **Медиа-нужды** — какие картинки нужны (hero, about, галерея N штук, лого-вордмарк); набросай медиа-план (id + type + prompt). Роутинг: content→Gemini, hero→fal, text→Ideogram.
- **Анимация** — где оживить (лоадер, hover), бренд-теги для поиска в LottieFiles.
- **Критерии успеха** — дефолтные из template ок, уточни специфичные.
- **Legal** (.de) — данные для Impressum/Datenschutz (или пометить TODO).
- **Деплой** — home-server или нет; если да — предложи свободный порт (81xx).

**Затем:**
1. `cp -r "${CLAUDE_SKILL_DIR}/assets/starter/." .` в корень worktree карточки (если там ещё нет `package.json`; node_modules не трогай, если уже есть).
2. Запиши `goal.md` в корне worktree из template, заполнив все секции.
3. **ГЕЙТ 0 (`human-review`)** — не пересказывай контракт в чате, открой его владельцу на правку:
   `npx -y github:petergyang/human-review#f9a55812f6f37e2c53da6ec26c52ef7a489485d6 goal.md`, затем блокирующий `poll`.
   Батч применяй в сам `goal.md`, сохраняя структуру шаблона (инструмент Markdown не переписывает).
   Протокол — `references/pipeline/review/human-gate.md` скилла `kc-ui:guidelines`. Дальше не иди, пока владелец не сказал, что доволен.

## 1. Чекпоинт Claude Design (ЧЕЛОВЕК — пауза)

Это зона владельца/ревьюера, не твоя. Скажи прямо и остановись:

> «Контракт готов (`goal.md` в корне worktree). Теперь собери **страницу** в claude.ai/design:
> дизайн-DNA + секции, опираясь на референсы, `DESIGN.md` в корне worktree, skill `taste` (ориентир по направлению) и `design-system`. Когда
> готово — `/design-sync` стяни проект в корень worktree. Напиши мне, когда страница синкнута.»

Когда владелец подтвердит — **проверь контракт выхода шага 1**:
- страница (`src/pages/index.astro` + секции) на месте; картинки ссылаются на `/generated/<id>.webp` с id из медиа-плана;
- `@theme` в `src/styles/global.css` заменён (Inter нет);
- `npx astro build` в корне worktree → зелёный.

Если что-то не так — верни владельцу конкретный список, не иди дальше. Обнови `goal.md §3` статус синка.
Если из Claude Design прилетел не-Astro (HTML-карточки) — помоги портировать в секции starter, но не переписывай дизайн.

**ГЕЙТ 1 (`human-review`) — сразу после зелёного билда, до `legal.js`.** Подними dev-сервер
(`npx astro dev` в корне worktree) и открой ревьюеру живую страницу:
`npx -y github:petergyang/human-review#f9a55812f6f37e2c53da6ec26c52ef7a489485d6 http://localhost:4321/`. Ревьюер правит копирайт прямо в
странице и комментит секции; ты применяешь батч в `src/pages/*.astro` и `src/components/sections/*.astro`
(**никогда в `dist/`**), потом `poll --ack` и следующий круг. Протокол — `references/pipeline/review/human-gate.md` скилла `kc-ui:guidelines`.

**Важно:** Claude Design синкает только лендинг (`index.astro` + секции), а **legal-страницы** (`impressum.astro`/`datenschutz.astro`) остаются болванкой starter. Их закрывает первый workflow ниже (`legal.js`) из `goal.md §7` — без этого `.de`-сайт = штраф.

## 2-5. Запуск workflow по шагам (с чекпоинтом после каждого)

Запускай по одному, **жди результат, показывай сводку владельцу, спрашивай go/no-go перед следующим**.
Не гони все разом. Шаги перезапускаемы; media по умолчанию **пропускает уже сгенерированные id** (не тратит pay-per-call повторно — `args.force=true` чтобы перегенерить).

```
Workflow({ scriptPath: "${CLAUDE_PLUGIN_ROOT}/skills/guidelines/references/pipeline/workflows/legal.js",     args: { slug, root } })   # 1-м после синка: закрыть Impressum/Datenschutz из §7 (fail-loud)
Workflow({ scriptPath: "${CLAUDE_PLUGIN_ROOT}/skills/guidelines/references/pipeline/workflows/media.js",     args: { slug, root, media } })
Workflow({ scriptPath: "${CLAUDE_PLUGIN_ROOT}/skills/guidelines/references/pipeline/workflows/animation.js", args: { slug, root } })            # PROPOSE — кандидаты, секции не трогает
Workflow({ scriptPath: "${CLAUDE_PLUGIN_ROOT}/skills/guidelines/references/pipeline/workflows/animation.js", args: { slug, root, wire: <одобр.> } })  # WIRE — после выбора ревьюера
Workflow({ scriptPath: "${CLAUDE_PLUGIN_ROOT}/skills/guidelines/references/pipeline/workflows/critique.js",  args: { slug, root } })
Workflow({ scriptPath: "${CLAUDE_PLUGIN_ROOT}/skills/guidelines/references/pipeline/workflows/deploy.js",    args: { slug, root, template } })   # только если goal.md target=home-server
```
(`root` — корень worktree карточки; `template` —
`${CLAUDE_PLUGIN_ROOT}/skills/guidelines/references/pipeline/deploy`; `media` — `${CLAUDE_PLUGIN_DATA}/media`, копия
пакета с `node_modules`, которую держит хук SessionStart плагина kc-ui. В прогоне карточки инструмента
`Workflow` нет: тогда скрипт — справочник, его шаги выполняй сам по порядку.)

- **Legal** → fail-loud. Вернул `ok:false` (остались `[СКОБКИ]` или не хватило данных) — дозаполни `goal.md §7` и перезапусти; не иди в медиа с пустым Impressum.
- **Медиа** → покажи отчёт верификации: что прошло, что reject/regenerate, что `flag_for_human`. Проверь `mismatches` (id страницы vs медиа-план §4). Затем **ГЕЙТ 2 (`human-review`)**: hero и флаги смотрятся не в чате, а на живой странице — `npx -y github:petergyang/human-review#f9a55812f6f37e2c53da6ec26c52ef7a489485d6 http://localhost:4321/`, ревьюер кликает по конкретной картинке и комментирует. Вкус и бренд-фит vision-гейт не ловит по построению — это ровно то, что закрывает гейт.
- **Анимация** → 2 захода. Сначала `animation.js` БЕЗ `wire` = PROPOSE: вернёт `proposals` + готовый `wire_payload`, секции НЕ трогает. Покажи ревьюеру (превью по `page_url`), ревьюер подтверждает/меняет. Затем `animation.js` с `args.wire = <одобренный payload>` = WIRE: вшивает выбор. После WIRE — снова **ГЕЙТ 2** на живой странице (анимация в статике не судится). Лицензии: Lottie Simple = ок без атрибуции; Rive CC-BY → атрибуция в футер.
- **Критика+QA** → это **петля** (скриншот → 3 линзы → правка → пересъёмка → перепроверка). Смотри `converged`: `true` = критика по свежим скриншотам чистая. `false` → покажи `loop[]` (сходится ли по раундам) и `open_issues[]`; перезапусти с `args.maxRounds` больше или разбери руками. Сверь с критериями успеха из `goal.md §6`.
- **ГЕЙТ 3 (`human-review`) — финальная приёмка перед деплоем.** `converged:true` сказала машина; человек подтверждает отдельно. Открой владельцу и ревьюеру `http://localhost:4321/`, `/impressum`, `/datenschutz` (Cmd-клик по ссылкам держит одну сессию ревью на все страницы — батч придёт общий, чини **все** страницы в `pages`, не только первую).
- **Деплой** → только после гейта 3 и явного подтверждения; workflow готовит конфиг, **выкатывает человек по чеклисту** (не авто-пуш).

## Принципы

- Хирургичность и пошаговость: один шаг — один workflow — один чекпоинт. Не собирай всё сразу.
- Человек в петле на production-сайте клиента (ревьюер курирует референсы + ревью медиа/анимации). Первый драфт можно прогнать автономнее.
- Если шаг упал — не глотай ошибку: покажи владельцу, что и почему, предложи перезапуск конкретного шага.
- Push-back приветствуется: видишь лучший ход — скажи.
