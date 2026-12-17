# Impeccable — детерминистский анти-slop гейт

Выводы расследования (`github.com/pbakaus/impeccable`, `impeccable.style`, 2026-06).

## Что это

И да, и нет — это **многосоставный инструмент**, распространяемый одним пакетом `impeccable`:

1. **Skill** — `/impeccable <command>` (23 команды: `init`, `audit`, `polish`, `critique`…). Интерактивный, внутри AI-харнесса (Claude Code / Cursor / Codex / Copilot / Gemini CLI). ← это та часть, которую ты имел в виду.
2. **Standalone CLI-детектор** — `npx impeccable detect` — **44 детерминистских правила БЕЗ AI**. ← это то, что мы используем как CI-гейт.
3. **Design hook** (PostToolUse) — гоняет детектор автоматически на каждое редактирование UI-файла и подсовывает findings агенту. Живая анти-slop обратная связь во время кодинга.

## Почему именно CLI-детектор для нашего пайплайна

Агентная критика (3 линзы в `critique.js`) — мощная, но недетерминистская. CLI-детектор ловит то, что машинно проверяемо, **стабильно и дёшево**:
44 правила = AI-slop (purple gradients, bounce easing, side-tab borders, dark glows…) + общее качество (overused fonts вроде Inter, контраст, ритм).

```
npx impeccable detect src/                   # директория
npx impeccable detect dist/index.html        # HTML-файл
npx impeccable detect https://example.com    # URL (через Puppeteer)
npx impeccable detect --json .               # CI-friendly JSON  ← используем это
npx impeccable detect --no-config src/       # без проектного конфига
npx impeccable ignores add-value overused-font Inter --reason "Brand font"
```

## Локальная установка (локально, не глобально)

```
# из корня проекта:
npx impeccable install --scope=project --providers=claude
```
- Кладёт skill в **`.agents/skills/`** — ровно туда же, где лежат `hallmark`, `ui-ux-pro-max` и др.
- Хук пишется в gitignored **`.claude/settings.local.json`** (machine-local, не в общий settings.json).
- `--scope=project` против `--scope=global`; `npx impeccable update` — обновить.

> Один раз поставив project-scope, ты получаешь и `/impeccable` skill, и live design hook, и доступный `npx impeccable detect` для гейта в шаге критики (`critique.js`).

## Как вписано в пайплайн

`pipeline/workflows/critique.js` → **фаза «QA-гейт»** (последний шаг внутри critique.js, после «Правок», флаг `args.qa`, по умолчанию вкл.):
агент гоняет `npx impeccable detect --json <project>/dist`, парсит findings (число, severity, топ-5). **Информативный** гейт — не блокирует, дополняет агентную критику. Если impeccable не установлен / песочница блокирует npx — фаза мягко пропускается (`ran=false`, `skipped_reason`), прогон не падает.

Чтобы гейт реально работал — поставь Impeccable локально (команда выше) **один раз**.

## Оговорки

- `npx impeccable detect` без локальной установки тянет внешний пакет → auto-mode песочница это блокирует (правильно). После `install --scope=project` пакет резолвится локально.
- Детектор статический (CSS/HTML/разметка). Эстетику/иерархию/соответствие референсу он не оценивает — это остаётся за агентной критикой и Playwright-петлёй.
- US-проект (открытый репо), PII не передаём — детектор гоняется локально по файлам.
