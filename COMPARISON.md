# V2 vs V3

See `previews/compare_v2_v3.png` (desktop, dark theme, side by side).

| | V2 (current) | V3 "Rainy Night Coding" |
|---|---|---|
| First impression | Text header card | Full-width illustrated scene (rain, city, lamp, developer at dual monitors) |
| Motion | None (only GitSkins' own) | Hero: rain, twinkling windows, cars on the bridge, tower beacon, monitor flicker, cursor, mug steam. Dock card: data pulses. Footer: rain and cars. Every animated image has a static twin for reduced-motion visitors |
| About | Bullet list | Section banner, illustrated vignette and short personal text |
| Tools | Plain table | "Second monitor" terminal panel, with a text version |
| Projects | 4 small flat cards in a 2×2 grid | 4 wide illustrated cards, each with its own scene and a shared "universe" constellation marker, with a text version |
| Stats | Same GitSkins cards | Same GitSkins `github-dark` cards, under a "Night Log" banner |
| Footer | One-line text strip | Rainy city panorama with the lit workspace window |
| README image payload | about 17 KB | about 550 KB of SVG (hero 153 KB). No GIFs |
| Light theme | Separate light assets | Night scenes stay night (framed illustrations); section banners switch to light variants |

## Verification (local render that imitates GitHub's styles)
- 22 SVGs parse as valid XML. All 19 local paths in the README exist.
- All 3 GitSkins URLs return HTTP 200 `image/svg+xml` with `username=Pragadeesh-asp`.
- Desktop (1012 px) and mobile (390 px), dark and light: 16 images, 0 broken, no horizontal scrolling.
- Animation: about 12,000 pixels change between two frames 0.4 s apart. With reduced motion: 0 change, and the README serves `hero-static.svg`, `levi-dock-static.svg` and `footer-static.svg`.
- Social preview: `assets/social-preview.jpg`, 1280×640, 99 KB.

## Known trade-offs
- **Phones:** text inside the wide illustrations (hero subtitle, card descriptions, toolkit chips) gets small at 390 px. Everything is repeated as real text (the intro, About, and the "as text" sections), so nothing is lost.
- **Fonts:** GitHub's image proxy can't load web fonts. The SVGs use a system-font stack, so letterforms vary slightly between Windows, macOS and Linux.
- **Length:** the four full-width project cards make the page about 2.5× longer than V2. This is deliberate, so the projects read as a scroll through the universe.
- **Not yet checked on GitHub itself:** the profile repository doesn't exist yet. A real check needs the repository.
