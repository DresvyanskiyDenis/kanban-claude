# goal.md — <BRAND> · <slug>

> Контракт одного сайта. Оркестратор (skill `/site`) заполняет его в интервью с владельцем/ревьюером
> ДО запуска workflow-шагов. Это источник истины «что и зачем»; шаги media/animation/critique/deploy
> читают именно отсюда. Полное дизайн-DNA (палитра, токены, типошкала) рождается в Claude Design и
> живёт в синкнутой странице + `DESIGN.md`; сюда кладём только снимок-сводку для downstream-шагов.

## 1. Идентификация
- **slug**: <kebab>            # папка <worktree>/
- **brand**: <…>
- **industry**: <…>
- **city**: <…>
- **lang**: de   # сейчас DE-fixed: starter Layout.astro захардкожен на lang="de"; поле зарезервировано под мультиязычность

## 2. Дизайн-DNA (снимок из Claude Design)
> Полную систему собираем в claude.ai/design. Сюда — короткий снимок, нужный media/critique.
> **Минимум обязателен и конкретен** (не vibe-слова): без палитры/шрифтов/анти-slop правил `critique.js` судит вслепую.
- **Позиционирование** (1-2 строки):
- **Тон/настроение**:
- **Палитра** (OKLCH/hex, КОНКРЕТНЫЕ значения; какой цвет акцентный):
- **Шрифты**: heading=<точный @fontsource-пакет> · body=<точный пакет>   (НЕ Inter/Roboto/Open Sans)
- **Референсы ревьюера** (URL):
- **Анти-slop для этого бренда** (2-3 конкретных правила, чего избегать именно тут):

## 3. Страница
> Страница приходит из Claude Design (Сборка) и синкается в <worktree>/ через `/design-sync`.
- **Секции** (для сверки медиа/анимации): Header, Hero, Services, Pricing, Gallery, Testimonials, About, BookingCTA, Contact, Footer
- **Статус синка**: [ ] страница в <worktree>/  ·  [ ] `npx astro build` зелёный

## 4. Медиа-план  → читает `media.js`
> id должны совпадать с тем, что ждёт синкнутая страница (`img src=/generated/<id>.webp`).
> `media.js` делает префлайт (grep `/generated/<id>` по `src/`) и сообщает расхождения — но план всё равно собирай под реальные секции. В starter `Gallery.astro` просит `gallery-1..6`, поэтому галерею перечисляй полностью.
```json:media
{ "outputDir": "./public/generated", "assets": [
  { "id": "hero",          "type": "hero",    "size": "1920x1080", "prompt": "..." },
  { "id": "about",         "type": "content", "size": "1200x900",  "prompt": "..." },
  { "id": "gallery-1",     "type": "content", "size": "800x800",   "prompt": "..." },
  { "id": "gallery-2",     "type": "content", "size": "800x800",   "prompt": "..." },
  { "id": "gallery-3",     "type": "content", "size": "800x800",   "prompt": "..." },
  { "id": "logo-wordmark", "type": "text",    "size": "800x400",   "prompt": "точная надпись «<BRAND>», засечки, terracotta on cream" }
] }
```
> (gallery-4..6 добавь по числу плиток, которые реально рендерит секция Gallery.)
Роутинг по `type`: content/background/icon → **Gemini → DrawThings (backup)**; hero/premium → **fal**; text → **Ideogram**.
Фото-промпты: англ., фотореалистично, в эстетике бренда, БЕЗ текста на картинке, простые позы рук (меньше брака). text-ассеты: ТОЧНАЯ надпись в промпте.

## 5. Анимация  → читает `animation.js`
- **Нужды** (где · смысл · длительность <5с): напр. «лоадер логотипа», «hover на карточке услуги»
- **LottieFiles теги** для авто-поиска: напр. "beauty salon, elegant, minimal, gold leaf"
- **Rive hero-кандидаты** (опц.; ручная курация ревьюера; CC-BY → атрибуция в футер):
- code-driven (GSAP/Motion) — только если готового ассета не нашлось

## 6. Критерии успеха  (goal-driven, проверяет `critique.js`)
- [ ] build зелёный, 0 `[PLACEHOLDER]` в Impressum/Datenschutz
- [ ] критика: 0 high; medium закрыты
- [ ] Impeccable: 0 high-находок
- [ ] медиа: 0 blocking-дефектов (vision-гейт); hero одобрен человеком (ревьюер)
- [ ] контраст body ≥ 4.5:1 (WCAG AA)

## 7. Legal (.de)  → для Impressum/Datenschutz
- Company / Owner / Address / PLZ / City / Phone / Email / VAT-ID / Profession / Chamber:

## 8. Деплой  → читает `deploy.js`
- **target**: home-server | none
- **port**: <81xx> (свободный — проверить занятые на хосте: `ss -ltn`)
