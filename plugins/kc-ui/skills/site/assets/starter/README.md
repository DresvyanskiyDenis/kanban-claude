# SMB Landing Page Starter

Wiederverwendbarer Astro-Starter für lokale Business-Landingpages (Salons, Restaurants, Dienstleister).

## Stack

- **Astro 7** - Static Site Generator
- **Tailwind v4** (@tailwindcss/vite) - Styling mit CSS-basierter Konfiguration
- **React 19** - Interaktive Inseln (islands)
- **GSAP** - Scroll-Animationen
- **Motion** - Deklarative Animationen
- **Rive** (@rive-app/canvas) - UI-Mikroanimationen (<5s)
- **Lottie** (@lottiefiles/dotlottie-web) - Kompakte Vektoranimationen
- **Inter Variable** - Platzhalter-Schriftart (wird durch DESIGN.md ersetzt)

## Verwendung

### 1. Neues Projekt erstellen

```bash
# Klone den Starter in ein neues Projektverzeichnis
cp -r starter mein-projekt
cd mein-projekt
```

### 2. DESIGN.md ausfüllen

1. Kopiere `DESIGN.template.md` nach `DESIGN.md`:
   ```bash
   cp DESIGN.template.md DESIGN.md
   ```

2. Fülle alle Abschnitte in `DESIGN.md` aus:
   - Markenidentität & Positionierung
   - Farbpalette (OKLCH-Werte)
   - Typografie (Schriftarten, Skala)
   - Sektions-Inhalte (Hero, Services, etc.)
   - Medien-Prompts für Bildgenerierung

**Tipp**: Nutze den `hallmark` Skill in Claude Code, um die Design-Entscheidungen zu treffen:
```
Skill: hallmark
Task: Design-System für [BRANCHE] in [STADT]
```

### 3. Seite & Design aus Claude Design

Richtung und Aufbau der Seite entstehen in Claude Design (`claude.ai/design`) und werden per `/design-sync`
hierher gezogen (`src/pages/` + `src/components/sections/`; `@theme`-Tokens in `src/styles/global.css`).
Danach laufen die Workflow-Schritte über den `/site`-Orchestrator:

```text
legal.js → media.js → animation.js → critique.js → deploy.js
# Details: PIPELINE.md im Skill kc-ui:guidelines
```

### 4. Entwicklung starten

```bash
npm run dev
```

Die Site läuft auf `http://localhost:4321`.

### 5. Build & Deployment

```bash
npm run build
npm run preview  # Vorschau der Production-Build
```

Das `dist/` Verzeichnis kann auf jedem Static-Host deployed werden (Netlify, Vercel, etc.).

## Struktur

```
starter/
├── src/
│   ├── components/
│   │   ├── Animation.astro    # Rive/Lottie Micro-Animations
│   │   └── sections/          # Wiederverwendbare Sektionen
│   │       ├── Header.astro
│   │       ├── Hero.astro
│   │       ├── Services.astro
│   │       ├── Pricing.astro
│   │       ├── Gallery.astro
│   │       ├── Testimonials.astro
│   │       ├── About.astro
│   │       ├── BookingCTA.astro
│   │       ├── Contact.astro
│   │       └── Footer.astro
│   ├── layouts/
│   │   └── Layout.astro        # Basis-Layout mit SEO
│   ├── lib/
│   │   └── animations.ts       # GSAP ScrollTrigger Helpers
│   ├── pages/
│   │   ├── index.astro         # Hauptseite
│   │   ├── impressum.astro     # Impressum (DE Legal)
│   │   └── datenschutz.astro   # Datenschutz (DSGVO)
│   └── styles/
│       └── global.css          # Tailwind + Design Tokens
├── public/
│   ├── animations/             # Rive/Lottie Animationsdateien
│   └── generated/              # AI-generierte Bilder
├── DESIGN.template.md          # Leeres Design-System Template
└── README.md                   # Diese Datei
```

## Anpassung

### Sektionen bearbeiten

Jede Sektion unter `src/components/sections/` akzeptiert Props für individuelle Inhalte. Beispiel:

```astro
<Hero
  headline="Ihr individueller Headline"
  subheadline="Beschreibung"
  ctaText="Jetzt buchen"
  heroImage="/generated/custom-hero.webp"
/>
```

### Neue Sektion hinzufügen

1. Erstelle `src/components/sections/NeueSektion.astro`
2. Importiere und füge sie in `src/pages/index.astro` ein:
   ```astro
   import NeueSektion from '../components/sections/NeueSektion.astro';
   
   <NeueSektion />
   ```

### Animationen

Nutze die `data-animate` Attribute für Scroll-Animationen:

```astro
<div data-animate="fade-up">Animierter Inhalt</div>
```

Verfügbare Animationen:
- `fade-up`, `fade-down`, `fade-left`, `fade-right`
- `fade`, `scale`

Für gestaffelte Animationen:
```astro
<div data-stagger-parent>
  <div data-stagger-child>Item 1</div>
  <div data-stagger-child>Item 2</div>
</div>
```

### Mikroanimationen (Rive/Lottie)

Für UI-Mikroanimationen (<5s: Loader, Icons, Hover-Effekte, Scroll-Akzente) nutze den `Animation.astro` Komponenten:

```astro
import Animation from '../components/Animation.astro';

<Animation
  src="/animations/loader.riv"
  width="64px"
  height="64px"
  ariaLabel="Loading animation"
/>
```

**Unterstützte Formate:**
- **Rive** (`.riv`) - Interaktive UI-Animationen, exportiert mit Rive Editor (Cadet $9/Monat für Export)
- **Lottie** (`.lottie`) - Moderne kompakte Format von After Effects/Bodymovin

**Wo Animationen finden:**
- **LottieFiles** (https://lottiefiles.com) - Tausende kostenlose .lottie/.json Animationen
- **Rive Community** (https://rive.app/community) - Kostenlose .riv Vorlagen (Viewer gratis, Export $9)

**Regel:**
- **<5s UI-Mikro → Rive/Lottie** (Loader, Icons, Transitions)
- **Kinem. Hero-Loop → Video** (MP4/WebM, optimiert mit Sharp → AVIF/WebP)

**Features:**
- ✅ Lazy-Loading (Bibliothek wird nur geladen, wenn Animation im Viewport)
- ✅ `prefers-reduced-motion` Support (zeigt statisches Bild bei reduce)
- ✅ Minimal Core Web Vitals Impact (IntersectionObserver-basiert)
- ✅ Auto-Detect Format (.riv oder .lottie)

Lade Animationsdateien in `public/animations/` hoch und referenziere sie mit `/animations/dateiname.riv`.

### Legal-Seiten (Impressum, Datenschutz)

Ersetze alle Platzhalter (`{{COMPANY}}`, `{{ADDRESS}}`, etc.) in:
- `src/pages/impressum.astro`
- `src/pages/datenschutz.astro`

mit den echten Unternehmensdaten aus `DESIGN.md`.

## Design Tokens (Tailwind v4)

Design Tokens werden in `src/styles/global.css` im `@theme` Block definiert:

```css
@theme {
  --color-paper: oklch(97% 0.005 60);
  --color-accent: oklch(55% 0.12 240);
  --font-heading: "Inter Variable", sans-serif;
  /* ... */
}
```

Verwendung in Components:
```astro
<div class="bg-[var(--color-paper)] text-[var(--color-ink)]">
  <h1 class="font-[var(--font-heading)]">Heading</h1>
</div>
```

## Workflow-Integration

Dieser Starter ist Teil des Site-Pipeline-Workflows:

1. **Starten**: `starter/` als Basis
2. **Richtung & Aufbau**: Seite in Claude Design, per `/design-sync` ins Projekt-Root
3. **Schritte**: `/site`-Orchestrator führt aus: legal → media → animation → critique → deploy
4. **Deployment**: `deploy.js` bereitet home-server-Konfig vor (kein Auto-Push)

## Lizenz

Privat
