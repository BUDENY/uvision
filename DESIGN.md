# DESIGN.md — voir.ma by UVISION

Phone-first site for a neighbourhood optician in Meknès. One job: turn a visit into a **WhatsApp message or a call** (then a visit to the shop). French and Arabic (RTL).

## 1. Visual theme & atmosphere
- **Clear, warm, trustworthy neighbourhood shop.** Not a luxury boutique and not a chain.
- Keywords: light, airy, red accent from the logo, WhatsApp green for the main action, soft rounded cards.
- One-line brief: *"The page you open at the bus stop, and 10 seconds later you're on WhatsApp with the shop."*
- Interaction level **L1, chosen deliberately**: soft hover and press feedback, the logo drawing itself in, frames drawing in on scroll. No scroll-jacking, no WebGL, no heavy libraries. Most visitors are on mid-range Android phones on 4G, so speed is part of the design.

## 2. Colour palette & roles
```css
:root {
  --ink: #1e2629;        /* rgb(30 38 41)   text, dark buttons */
  --grey: #425156;       /* rgb(66 81 86)   logo slate, secondary text, steps card */
  --notes: #5c6a6f;      /* rgb(92 106 111) notes (4.9:1 on white) */
  --red: #cc0000;        /* rgb(204 0 0)    logo red: accents, pills, hover */
  --red-hover: #a30000;
  --rose: #fbe6e6;       /* rgb(251 230 230) pill backgrounds, gradient end */
  --mist: #f2f4f5;       /* rgb(242 244 245) cards, gradient start */
  --line: #e1e6e8;       /* borders */
  --white: #fff;
  --whatsapp: #25d366;   /* rgb(37 211 102) the primary call to action only */
  --open: #12805c;       /* rgb(18 128 92)  "open now" dot and text (5.1:1) */
  --closed: #a30000;     /* "closed" text */
}
```
Rules: green = WhatsApp only. Red = brand accents, never a big button background. The text-on-background contrast pairs pass WCAG AA.

## 3. Typography
- **Readex Pro** (variable, weights 300–700, SIL OFL), self-hosted in two subsets: `readex-pro-latin-wght.woff2` (32 KB) and `readex-pro-arabic-wght.woff2` (23 KB). It's one family designed for screen reading, covering Latin and Arabic with matching rhythm.
- Loading: `font-display: swap`. A `unicode-range` split means French pages never download the Arabic file. Each page preloads only the subset its language uses. No Google Fonts request at runtime, which keeps it private and fast.
- Fallback stack: `"Readex Pro", system-ui, -apple-system, "Segoe UI", Roboto, "Noto Sans Arabic", Tahoma, sans-serif`.
- Scale on mobile (375 px) / desktop:

| Role | Mobile | Desktop | Weight | Line-height |
|---|---|---|---|---|
| H1 | 2rem | 3.4rem | 600 | 1.15 (Arabic 1.35) |
| H2 | 1.6rem | 2.3rem | 600 | 1.2 |
| H3 | 1.1rem | 1.15rem | 600 | 1.3 |
| Lead | 1.0625rem | 1.25rem | 400 | 1.55 |
| Body | 1rem | 1.0625rem | 400 | 1.65 (Arabic 1.85) |
| Note | 0.875rem | 0.875rem | 400 | 1.5 |

- Forbidden: letter-spacing on Arabic (it breaks the joined letters), all-caps Arabic, serif headings in Arabic, fonts loaded from a third-party CDN.

## 4. Components
- **Buttons**: pill shape, min-height 48 px (52 px in the action bar).
  - Default: ink background, white text.
  - Hover: red. Active: `scale(.97)`. Focus: 3 px red outline with a 3 px offset. Disabled: 45% opacity, `pointer-events: none`.
  - `.btn--wa`: green background, ink text. Hover: ink background, white text.
  - `.btn--line`: transparent with an ink border. Hover: filled ink.
- **Mobile action bar** (`.phonebar`, under 48 rem):
  - Fixed to the bottom, inside the thumb zone.
  - A status line ("Ouvert maintenant · jusqu'à 20:30") above three buttons: WhatsApp (2 columns wide), Appeler, Itinéraire.
  - Respects the safe-area inset at the bottom of the screen.
- **Open-now chip** (`[data-open-status]`):
  - A green dot with "Ouvert", or red text with "Fermé · ouvre à …".
  - Computed in the browser in Africa/Casablanca time from the hours in `build.py`.
  - Hidden without JavaScript.
- **Trust chip**: "★ 5,0 sur Google", linking to the Google listing.
- **Cards** (`.tiles li`): mist background, 28 px radius, no shadow. Hover: lifts 2 px and shows a red outline. Two columns on phones.
- **Pills**: rose background, red text, all caps in French only.
- **Language switch** (`.lang`): pill with an outline, min 44 px. "العربية" on French pages, "Français" on Arabic pages.
- **Links**: inherit the colour, underline offset .2em. Hover: red.

## 5. Layout
- Container max-width 72 rem, gutter `clamp(1rem, 4vw, 2rem)`. Spacing steps: 0.5 / 0.75 / 1 / 1.5 / 2 / 3 / 5.5 rem.
- Home order, for phones and conversion:
  1. Hero: status + rating chip, H1, lead, two full-width buttons.
  2. Key facts.
  3. Services (2 × 3 grid).
  4. Frame finder.
  5. 3 steps.
  6. Shop (address, hours, directions).
  7. WhatsApp message builder.
  8. Reviews.
  9. Questions.
- On phones the hero buttons are full width, WhatsApp first.

## 6. Depth & elevation
- Flat by default. Elevation only for:
  - the action bar: `0 -6px 20px rgb(30 38 41 / .08)`
  - the consent banner: `0 8px 30px rgb(0 0 0 / .18)`
  - the floating glasses card.
- No stacked shadows on cards.

## 7. Animation & interaction (L1)
- Press feedback: `transform: scale(.97)` over 120 ms on `.btn:active`.
- Open dot: a 2 s pulse (opacity and scale only).
- Logo and frames draw themselves with stroke-dashoffset, triggered once.
- Everything is off under `prefers-reduced-motion: reduce`.
- Never animate `filter`, layout or box-shadow on scroll.

## 8. Do's and don'ts
- **Do** keep WhatsApp the most visible action on every screen.
- **Do** show the opening status next to the action.
- **Do** keep phone numbers and hours left-to-right inside Arabic text (`dir="ltr"`).
- **Do** keep every tap target at least 44 × 44 px.
- **Don't** use green for anything other than WhatsApp.
- **Don't** add a carousel, autoplay video, popup or chat widget.
- **Don't** load fonts, maps or scripts from third parties before consent.
- **Don't** put prices or promises that the shop hasn't confirmed.
- **Don't** add letter-spacing or uppercase to Arabic.
- **Don't** let the consent banner cover the action bar.
- **Don't** call the eye test an "examen médical"; it's a contrôle by an optometrist.

## 9. Responsive behaviour
- Breakpoints: 30 rem (small phone), 48 rem (tablet: the action bar disappears and the header WhatsApp button appears), 60 rem (desktop: two-column hero, three-column services).
- Touch targets ≥ 44 px. No horizontal overflow at 320 px.
- The header on phones is the language pill, the logo, and a scrollable category row.
