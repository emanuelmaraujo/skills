# Interface Craft & Component Refinement (V3)

The invisible optical, surface, typographic, and behavioral details that separate functional UI from software that feels unmistakably crafted. Synthesized from design engineering practice (Jakub Krehel *Make Interfaces Feel Better*, Rauno Freiberg *Invisible Details*, Emil Kowalski, and *AgentsORG Design Engineering*).

> **Use as optical sensitivity, never universal dogma.** Adapt every ratio, offset, radius, or shadow to the product's actual aesthetic language (e.g., sharp 0px editorial/brutalist systems deliberately reject rounded radii; expressive brand tools may use bolder color surfaces). Always express polish in the project's existing styling system.

## 1. Surfaces, Depth, Borders & Concentric Geometry

- **Concentric border radii:** when tightly nesting rounded surfaces (`padding ≤ ~24px`), match curvature concentrically: `outerRadius = innerRadius + padding`. Putting identical radii on a container and its tight inner element pinches the corners visually. When padding is wide (`> 24px`), treat inner and outer elements as independent surfaces.
- **Shadows for elevation, borders for structure:**
  - Use subtle **multi-layered translucent shadows** (e.g., a crisp 1px ring + subtle lift + soft ambient spread) on floating cards, buttons, popovers, and elements sitting over varied or photographic backgrounds — translucent shadows adapt gracefully where opaque solid borders clash.
  - Keep **structural borders** for layout dividers, table gridlines, hairline panel separations, form input affordances, and focus/selected states.
  - **Light vs. dark mode elevation:** multi-layered dark shadows vanish on dark grounds. In dark mode, separate elevated layers using **lighter tonal surface steps** paired with a single crisp faint light ring (`0 0 0 1px oklch(1 0 0 / 0.08–0.12)`).
- **Pure neutral image outlines:** to prevent photos, thumbnails, or screenshots with light/dark edges from bleeding into matching page grounds, apply an inset 1px low-opacity outline using **pure black in light mode** (`oklch(0 0 0 / 0.1)`) and **pure white in dark mode** (`oklch(1 0 0 / 0.1)`) with `outline-offset: -1px` (zero layout shift). Avoid tinted neutrals (slate/zinc) on image outlines — they pick up the underlying hue and read as muddy edges.
- **Translucent materials (`backdrop-filter`) with discipline:** give floating toolbars/sheets appropriate blur depth + subtle light-catching top border, never stack one light translucent layer atop another, use vibrant high-contrast ink over blurred backgrounds, prefer soft scroll-edge fades over hard borders where content scrolls beneath floating chrome, and degrade cleanly under `prefers-reduced-transparency: reduce`.

## 2. Optical Alignment (Visual Mass Over Math)

Human vision judges visual mass, not bounding boxes:
- **Buttons with text + icon:** the icon side typically reads visually lighter than solid text; trimming ~2px of padding on the icon side (`iconPadding ≈ textPadding - 2px`) balances the button cleanly.
- **Asymmetric glyphs (play triangles, stars, carets, arrows):** shift play triangles slightly right (or fix alignment directly inside the SVG `viewBox`) so visual weight sits centered.
- **Baseline & optical centering:** align inline icons to cap-height/x-height optically rather than blindly accepting raw flexbox centering when font metrics have uneven ascenders/descenders.
- **Hit areas without visual bloat:** extend visually compact controls (checkboxes, close icons, compact toolbar buttons) via invisible centered `::after` pseudo-elements to comfortable targets (`≥ 44×44px` on touch/mobile; `≥ 40×40px` in dense desktop UI when space permits) — and verify sibling hit areas never overlap.

## 3. Component Typography & Rendering Precision

- **Wrapping craft:** apply `text-wrap: balance` to short headings/titles (≤ 6 lines) for even silhouettes, and `text-wrap: pretty` to short paragraphs, descriptions, and captions to eliminate dangling single-word orphans (leave long 10+ line prose at default wrapping).
- **Tabular numerals:** apply `font-variant-numeric: tabular-nums` to live counters, timers, table numbers, currency columns, and animated metrics so digits never jitter horizontally; leave static decorative numbers, version strings, or phone numbers proportional unless column-aligned.
- **Optical sizing, tracking & leading as a coupled set:** enable `font-optical-sizing: auto` on variable fonts that carry an `opsz` axis; tighten letter-spacing slightly on large display sizes and loosen slightly on tiny labels; keep leading tight on large headings and generous on body copy; apply root `-webkit-font-smoothing: antialiased` consistently on macOS rather than mixing smoothed and unsmoothed elements.
- **No browser-default control typography:** explicitly size, weight, and align buttons, tabs, inputs, table headers, badges, toolbars, and status bars so UI chrome looks deliberately engineered.

## 4. Iconography Consistency & Behavior

- **Match stroke weight to adjacent text:** keep one unified icon family and consistent stroke weight per surface — as a visual baseline on a 24px grid, ~`1.5px` pairs well with regular (`400`) text, ~`2px` with medium/semibold (`500–600`), and ~`2.5px` with bold (`700`). Size inline icons near `1em–1.25em` on native grids (`16`/`20`/`24`) and use real SVG icons for arrows/chevrons instead of raw Unicode punctuation.
- **Single SVG via `currentColor`:** drive default, hover, active, and disabled states through CSS color/opacity rather than shipping duplicate colored assets. Use outline as the calm default and filled variants to signal selected/active states when the icon family supports both.
- **Selective RTL flipping:** mirror directional navigation icons (back/forward arrows, indent, directional send) under `[dir="rtl"]` (`scale: -1 1`), and **never** flip brand logos, checkmarks, clocks, or media playback controls.

## 5. Complex Component States & Micro-Behavior

- **Popovers, menus & tooltips:** open from the trigger's spatial edge (`transform-origin`), support instant keyboard dismissal (`Esc`) and roving focus, avoid animating high-frequency context menu entrances while keeping graceful selection confirmation, and warm up toolbar tooltips once so moving across siblings is instant.
- **Drawers & bottom sheets:** track drag 1:1 with grab offset, dim background scrim proportionally to drag progress, dismiss on distance *or* projected flick velocity, isolate inner scrolling (`overscroll-behavior: contain`), and honor `env(safe-area-inset-bottom)` + `100dvh`.
- **Filters, tables & shortcuts:** provide instant URL-synced or keyboard-first filtering (`/` to search, `j`/`k` or arrows for triage), clear active-filter chips with one-click reset, smooth layout transitions only when they clarify reordering (never blocking rapid triage), and explicit empty/zero/missing states.
- **Stress-test (`break-ui` pass):** before declaring a component finished, test worst-case realistic inputs — 1-character names, 60-character unbroken tokens/emails, `0` vs `null` vs `9,999,999`, empty lists, 50+ items, slow pending loads, keyboard-only operation, and 200% zoom.
