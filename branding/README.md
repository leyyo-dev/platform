# leyyo brand

The logo of leyyo, decided with the user on 2026-11-18. Every file here is final artwork: the
letters are outlined paths, so no file needs the font.

## The idea

The two y of **leyyo** are two slashes, and the icon is those two slashes: `//`. Developers know
the sign (a comment, a path separator, `https://`), and it carries the motto: two thin lines, a
thin core with edges that grow.

Motto: **"Thin core, growing edges"**, one line (shortened by the user on 2026-12-03: "… until your
perfect fit." is gone).

## Files

| File                                                                 | What                                                          |
| -------------------------------------------------------------------- | ------------------------------------------------------------- |
| `leyyo-logo-{light,dark}.svg`                                        | the main logo: icon and wordmark                              |
| `leyyo-logo-{blue,teal}.svg`                                         | the main logo on a blue or turquoise ground (ground included) |
| `leyyo-logo-motto-{theme}.svg`                                       | the main logo with the motto below it, the same 4 themes      |
| `leyyo-logo-stacked-{light,dark}.svg`                                | icon on top, wordmark, motto on one line, centered            |
| `leyyo-wordmark-{light,dark}.svg`                                    | the wordmark only                                             |
| `leyyo-mark-{light,dark}.svg`                                        | the bare `//`, without the box                                |
| `leyyo-icon.svg`                                                     | the icon: blue box, white and turquoise slashes               |
| `leyyo-icon-white.svg`                                               | the icon: white box, blue and turquoise slashes               |
| `favicon.ico`, `favicon-{16,32}.png`                                 | favicon of the blue icon (the ICO holds 16, 32 and 48 px)     |
| `apple-touch-icon.png`, `icon-512.png`                               | the blue icon at 180 and 512 px                               |
| `favicon-white*`, `apple-touch-icon-white.png`, `icon-white-512.png` | the same for the white icon                                   |

`light` is for light backgrounds, `dark` for dark ones.

## Colors

Two brand colors, each in two tones: the brand tone on light grounds, the light tone on dark
grounds.

| Color     | Brand tone | Light tone |
| --------- | ---------- | ---------- |
| blue      | `#4F46E5`  | `#818CF8`  |
| turquoise | `#14B8A6`  | `#5EEAD4`  |

| Theme   | Ground    | l, e, o   | first y   | second y  | Icon box  | Slashes               |
| ------- | --------- | --------- | --------- | --------- | --------- | --------------------- |
| `light` | light     | `#0F172A` | `#4F46E5` | `#14B8A6` | `#4F46E5` | `#FFFFFF` / `#5EEAD4` |
| `dark`  | dark      | `#F1F5F9` | `#818CF8` | `#5EEAD4` | `#4F46E5` | `#FFFFFF` / `#5EEAD4` |
| `blue`  | `#4F46E5` | `#FFFFFF` | `#5EEAD4` | `#5EEAD4` | `#FFFFFF` | `#4F46E5` / `#14B8A6` |
| `teal`  | `#14B8A6` | `#FFFFFF` | `#4F46E5` | `#4F46E5` | `#4F46E5` | `#FFFFFF` / `#5EEAD4` |

On a colored ground, l, e and o are white and both y take the other brand color. The motto is
`#64748B` (light), `#94A3B8` (dark) and white at 80% (blue) or 90% (turquoise).

White on turquoise has a contrast of about 2.5:1: use the `teal` files only large (a cover, a
banner), never small.

## Type and measures

- Font: [Jost](https://fonts.google.com/specimen/Jost) (SIL Open Font License), italic 500 for
  the wordmark and the slashes, regular 400 for the motto. The y of Jost is two straight strokes,
  which makes the two y read as `//`.
- Wordmark tracking: -2.5%; the two slashes: -6%.
- Icon: a rounded square, corner radius 26% of its size. The two slashes span 70% of its width
  and sit centered.
- The wordmark is exactly as high as the slashes (top of the l to the foot of the y) and aligned
  with them. The gap between icon and wordmark is 28% of the icon size.
- Motto: 17% of the icon size; its first line starts at the wordmark and its cap top sits 16% of
  the icon size below the icon.

## Don't

- Don't set the logo in live text; use these files.
- Don't recolor, stretch, slant further or add effects (shadows, outlines, gradients).
- Don't use other tones of blue or turquoise than the four above.

## Generating the files

`commands/brand.cjs` makes every file here from the measures and colors above; change them there
and run it again. It downloads the two Jost fonts from Google Fonts on the first run (kept in the
temp folder) and needs two tools that are not dependencies of the repository:

```bash
npm i --no-save opentype.js@1 sharp
node commands/brand.cjs
```
