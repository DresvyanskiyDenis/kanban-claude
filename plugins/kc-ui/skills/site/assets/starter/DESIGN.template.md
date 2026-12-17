# Design System Template

Dieser Datei wird vom Hallmark Skill (oder manuell) beim Erstellen eines neuen Projekts ausgefüllt.

## 1. Positionierung

### Markenidentität
- **Unternehmen**: 
- **Branche**: 
- **Zielgruppe**: 
- **Alleinstellungsmerkmal**: 
- **Markenpersönlichkeit**: 

### Tonalität
- **Ton**: (z.B. professionell, freundlich, luxuriös, modern)
- **Ansprache**: (z.B. Du/Sie, formell/informell)
- **Werte**: 

## 2. Farbpalette (OKLCH)

### Primärfarben
```css
--color-paper: oklch(/* Haupthintergrund */);
--color-paper-2: oklch(/* Sekundärer Hintergrund */);
--color-ink: oklch(/* Haupttext */);
--color-ink-muted: oklch(/* Sekundärtext */);
--color-accent: oklch(/* Akzentfarbe */);
--color-accent-hover: oklch(/* Akzent Hover */);
```

### Semantische Farben
```css
--color-border: oklch(/* Rahmen */);
--color-rule: oklch(/* Linien/Trenner */);
--color-success: oklch(/* Erfolg */);
--color-error: oklch(/* Fehler */);
```

### Farbrationale
- **Paper**: 
- **Ink**: 
- **Accent**: 

## 3. Typografie

### Schriftarten
- **Heading Font**: (Name, Google Fonts URL oder @fontsource Paket)
- **Body Font**: (Name, Google Fonts URL oder @fontsource Paket)
- **Mono Font** (optional): 

### Schriftgrößen-Skala
- **Skala-Basis**: (z.B. minor third 1.2, major third 1.25, perfect fourth 1.333)
- **Basis-Größe**: (z.B. 16px, 18px)

### Typografie-Token
```css
--font-heading: "";
--font-body: "";

--text-xs: ;
--text-sm: ;
--text-base: ;
--text-md: ;
--text-lg: ;
--text-xl: ;
--text-2xl: ;
--text-3xl: ;
--text-display: clamp(/* min */, /* preferred */, /* max */);
```

## 4. Komponenten & Interaktionen

### Border Radius
```css
--radius-sm: /* z.B. 2px für subtil, 4px für moderat */;
--radius-md: /* z.B. 4px, 8px */;
--radius-lg: /* z.B. 8px, 12px, 16px */;
```

### Animationen
```css
--dur-instant: 80ms;
--dur-fast: 150ms;
--dur-normal: 250ms;
--dur-slow: 400ms;

--ease-out: cubic-bezier(0.16, 1, 0.3, 1);
--ease-in: cubic-bezier(0.7, 0, 0.84, 0);
--ease-in-out: cubic-bezier(0.87, 0, 0.13, 1);
```

### Stil-Attribute
- **Button-Stil**: (z.B. solide, outline, ghost, mit Schatten)
- **Card-Stil**: (z.B. flat, mit Schatten, mit Border)
- **Hover-Verhalten**: (z.B. Farbwechsel, Transform, Schatten)

## 5. Sektions-Inhalte

Überschreibe die Platzhalter-Inhalte in den Komponenten:

### Header
- **Logo**: (Pfad oder Beschreibung)
- **Firmenname**: 
- **Navigation**: (Angepasste Links/Labels)

### Hero
- **Headline**: 
- **Subheadline**: 
- **CTA-Text**: 
- **Hero-Bild**: (Beschreibung für Bildgenerierung)

### Services
- **Headline**: 
- **Subheadline**: 
- **Services-Liste**: 
  1. Service 1: Titel, Beschreibung, Icon
  2. Service 2: Titel, Beschreibung, Icon
  3. ...

### Pricing
- **Headline**: 
- **Subheadline**: 
- **Preis-Pakete**:
  1. Paket 1: Name, Preis, Dauer, Beschreibung
  2. ...

### Gallery
- **Headline**: 
- **Subheadline**: 
- **Bilder** (6-8 Beschreibungen für Bildgenerierung):
  1. 
  2. 
  ...

### Testimonials
- **Headline**: 
- **Subheadline**: 
- **Testimonials** (3-6):
  1. Name, Rolle, Text, Rating
  2. ...

### About
- **Headline**: 
- **Über-Text**: 
- **Team-Bild**: (Beschreibung)
- **Werte/Stärken**: 
  - 
  - 
  ...

### Booking CTA
- **Headline**: 
- **Beschreibung**: 
- **CTA-Text**: 
- **Telefonnummer**: 

### Contact
- **Adresse**: 
- **Telefon**: 
- **E-Mail**: 
- **Öffnungszeiten**: 
- **Karten-Integration**: (z.B. Google Maps Embed Code, Koordinaten)

### Footer
- **Social Links**: (Facebook, Instagram, etc. mit URLs)
- **Zusätzliche Links**: 

## 6. Medien-Generierung

### Bild-Prompts
Liste aller zu generierenden Bilder mit Prompts:

1. **Hero-Bild** (`/generated/hero.webp`):
   - Prompt: 
   - Stil: (z.B. fotografisch, illustriert, minimalistisch)
   - Stimmung: 

2. **About-Bild** (`/generated/about.webp`):
   - Prompt: 
   - Stil: 
   - Stimmung: 

3. **Gallery-Bilder** (`/generated/gallery-1.webp` bis `gallery-6.webp`):
   - gallery-1: 
   - gallery-2: 
   - ...

4. **Logo** (`/logo.svg` oder `/logo.png`):
   - Beschreibung: 
   - Stil: 

### Favicon
- **Favicon-Design**: (Beschreibung oder Generator-Link)

## 7. SEO & Meta

### Meta-Daten
- **Site Title**: 
- **Site Description**: 
- **Keywords**: 
- **OG Image**: (Beschreibung, 1200×630px)

### Strukturierte Daten
- **LocalBusiness Schema**: 
  - Name: 
  - Address: 
  - Telefon: 
  - Öffnungszeiten: 
  - Preisspanne: 

## 8. Hosting & Domain (optional)

- **Domain**: 
- **Hosting-Provider**: 
- **Deployment-Ziel**: (z.B. Netlify, Vercel, eigener Server)

---

**Nächster Schritt**: Diese DNA entsteht in Claude Design und landet per `/design-sync` im Projekt-Root. Danach laufen die Workflow-Schritte (media → animation → critique → deploy) über den `/site`-Orchestrator. Siehe `PIPELINE.md` im Skill `kc-ui:guidelines`.
