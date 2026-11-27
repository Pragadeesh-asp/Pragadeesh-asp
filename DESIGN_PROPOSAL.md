# V3 design proposal: "Rainy Night Coding"

## 1. Inspection of the current profile (V2)
- **Repository:** `Pragadeesh-asp/Pragadeesh-asp` is **not on GitHub yet**: creation was refused for this session's integration. V2 exists only as a local, committed folder (`publish/portfolio-audit/profile/Pragadeesh-asp`, commit `4f31611`).
- **Assets:** 15 static SVGs (17 KB) plus a 47 KB social-preview PNG. Flat dark cards and a text header, with no illustration and no motion.
- **Verdict:** clean and correct, but it reads as a conventional portfolio. V3 keeps V2's facts, wording rules and privacy rules, and replaces its visuals.

## 2. Concept
The visitor enters one continuous scene: **a developer's room on a rainy night.**
The page follows the night from the window view (hero) to the desk (toolkit), out into the city of LEVI projects, then to the activity log, and closes on the city at rest (footer).

| Section | Scene | Motion |
|---|---|---|
| Hero | Back view of an original developer in headphones at dual monitors. Large rain-streaked window, city skyline, warm desk lamp, mug, books | Rain, twinkling city windows, cars on a distant bridge, a tower beacon, monitor flicker, a blinking cursor, mug steam |
| About | Small vignette: a corner of the window with a mug and notebook | none |
| Toolkit | "Second monitor" terminal panel listing the tools by category | none |
| LEVI Universe | 4 wide cards in one visual language. A constellation in each card's corner marks its place in the universe | Only LEVI Dock: data pulses travel between devices |
| Night log | Section banner, then the GitSkins `github-dark` stats, languages and heatmap cards | GitSkins' own subtle motion |
| Footer | Wide city panorama in the rain. One warm lit window in the distance is "the workspace" | Rain, twinkle, cars |

## 3. Palette
`#080D18` midnight navy · `#101B32` deep blue · `#58A6FF` electric blue (primary accent, also the GitSkins `github-dark` accent) · `#42D9FF` cyan (screens, LEDs) · `#9B87F5` soft violet (sky haze, depth) · `#FFB86B` warm amber (lamp, city windows, labels).
Blue and cyan are kept to light sources so the scene doesn't tip into neon or cyberpunk. Amber gives the cozy counterweight.

## 4. Technical approach (within GitHub's limits)
- **Animated SVG with CSS `@keyframes` inside the file.** GitHub serves README images through its image proxy as `<img>`, and browsers run an SVG's internal CSS animations in that context. No JavaScript, no external fonts, no interaction.
  - **Rejected: GIF.** A 1280×720 loop with rain would be 3–8 MB, with banding in the dark gradients. The SVG version is about 100 KB and sharp at any resolution.
- **Static fallbacks, two layers:**
  1. Each animated SVG contains `@media (prefers-reduced-motion: reduce) { * { animation: none } }`.
  2. The README uses `<picture>` with `<source media="(prefers-reduced-motion: reduce)">` pointing at a `*-static.svg` copy.
  The scene is composed so its first frame is a complete picture.
- **Light and dark:** hero, cards, toolkit and footer are framed night scenes. They're illustrations, so they stay night in both themes, with a rounded frame that sits well on a white page. Section banners have **dark and light variants**, switched with `prefers-color-scheme`.
- **Accessibility:** every image has a descriptive `alt`. All information in images is repeated as text: the intro and About are Markdown, and the toolkit and projects have a `<details>` text version.
- **Mobile:** images scale to width. Text inside wide SVGs is set large to stay legible on phones, and the Markdown text versions cover the rest.
- **Originality:** every shape is hand-built vector code in `build_v3.py`. There are no traced or third-party images and no existing characters. The developer is a deliberately generic back-view figure.
- **Privacy:** LEVI cards keep the status "Private · Coming Soon", with no repository links and no code.
