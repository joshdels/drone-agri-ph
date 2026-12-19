# Frontend architecture and design system

## Status and migration boundary

The application UI is server-rendered by Django. New and migrated screens use
Django templates styled with Tailwind CSS and Flowbite components, with Lucide
icons. Tailwind and Flowbite load from a CDN; shared bespoke styling lives in
`static/css/app.css`. There is no frontend package manager or build step.

The earlier React, Vite, and shadcn prototype is retired. Some screens may
still contain legacy Bootstrap or HTMX markup. Migrate one complete route or
workflow at a time and do not mix Bootstrap and Tailwind styling within a
single screen.

Django remains the system of record and the authorization boundary. Views
orchestrate request handling, forms handle input validation, and domain
services own business rules and state transitions. Templates only present
already-authorized data; hiding an action in the UI never replaces a backend
permission check.

## Implementation status

### Implemented now

- `templates/base.html` owns the document head, font, CDN dependencies, and
  global blocks.
- `templates/app_shell.html` provides the sidebar, top bar, message area, and
  `content` block used by application pages.
- Reusable template fragments live in `templates/components/`.
- Shared visual rules and component extensions live in
  `static/css/app.css`.
- Django forms, messages, and server responses provide the primary interaction
  model.

### Phase-gated

- MapLibre GL enters with the map-workspace phase, after authorized raster
  delivery exists.
- Apache ECharts enters with analytical screens that have authoritative
  server-side metrics.
- Additional JavaScript is added only for a proven interaction and should be
  small, page-scoped, and progressively enhanced.

Do not add phase-gated dependencies merely to prepare for future work.

## Required frontend stack

| Concern | Standard |
|---|---|
| Rendering | Django templates and semantic HTML |
| Components | Flowbite plain HTML/data attributes plus shared templates |
| Icons | Lucide only |
| Styling | Tailwind CSS from CDN plus `static/css/app.css` |
| Charts | Apache ECharts when the analysis phase begins |
| Maps | MapLibre GL when the map phase begins |
| Product font | Inter |

Do not introduce a second component, icon, chart, or mapping library without
an architecture decision documenting a capability the standard stack cannot
provide.

## Template composition

All application pages extend `app_shell.html` and fill its `content` block.
Authentication or exceptional pages that intentionally sit outside the shell
extend `base.html` directly.

Put repeated markup in `templates/components/` when it has a stable interface
and appears in more than one workflow. Pass explicit context to includes;
avoid fragments that depend on large implicit page contexts. Extend shared
components through parameters and shared CSS classes instead of copying a
screen-specific variant.

Flowbite interactive primitives use their documented HTML and data
attributes. Any custom JavaScript must preserve semantic fallback behavior,
work with the keyboard, and avoid holding authoritative state that belongs to
Django.

## Visual language

The product should feel controlled, legible, fast, and consistent rather than
decorative.

### Core tokens

| Token | Rule |
|---|---|
| Font | Inter, with a system sans-serif fallback |
| Neutrals | Tailwind slate family for surfaces, text, and borders |
| Brand | One accent: emerald 600 (`#059669`) initially |
| Spacing | 8 px base rhythm; 4 px only for fine internal alignment |
| Radius | 10 px default for controls, cards, sheets, and dialogs |
| Border | Thin neutral border with sufficient surface contrast |
| Shadow | Very subtle for cards; stronger only for temporary overlays |
| Content | Centered maximum width of 1440 px |

Map workspaces may intentionally exceed the normal content width. Their
toolbars and panels still use the same tokens.

### Typography and density

- Use one clear `h1` for the page title and a compact line height.
- Keep section headings visibly subordinate and consistently spaced.
- Optimize body and table text for scanning rather than marketing scale.
- Keep labels, timestamps, units, and secondary metadata readable at WCAG AA
  contrast.
- Align numeric agricultural values consistently and always display units.

Dense means efficient, not cramped. Avoid giant headings, oversized cards,
decorative empty space, and card-inside-card layouts.

### Prohibited patterns

- No gradients except a separately approved marketing hero.
- No glassmorphism, decorative blur, or excessive translucency.
- No emojis as interface icons.
- No competing accent colors or status communicated by color alone.
- No arbitrary shadows, radii, or spacing when an existing token fits.

Semantic success, warning, destructive, and information colors are allowed
for feedback; they are not additional brand accents.

## Application shell

- Desktop: compact sidebar, top context/action bar, and centered content up to
  1440 px.
- Tablet: collapsible navigation and reduced secondary metadata.
- Mobile: navigation drawer, single-column content, and sheets for secondary
  detail.
- Map workspace: full-height map with compact controls; desktop details use a
  side panel and mobile details use a bottom sheet.

Keep the current farm and, after tenancy is implemented, the current
organization obvious. Avoid stacking fixed headers that consume rural phone
screens.

## Responsive requirements

Test at 320, 375, 768, 1024, and 1440 CSS pixels, plus landscape phone mode.

- No accidental page-level horizontal scrolling.
- Controls and touch targets are at least 44×44 CSS pixels.
- Forms stack on mobile and group related fields on wider screens.
- Dense tables preserve essential identity and status through responsive
  columns, a deliberate scroll region, or a card presentation.
- Charts have an explicit responsive height and resize with their container.
- Maps have an explicit height, mobile-safe controls, and a non-map
  list/summary for critical findings.
- Dialogs become sheets or full-screen flows when their contents cannot fit.

## Shared UI states

Every data surface accounts for:

- loading or skeleton feedback;
- first-use and filtered empty states;
- inline validation and form-level errors;
- recoverable request failure with retry;
- permission denied;
- offline or degraded connectivity; and
- destructive-action confirmation.

Reuse the same templates, styling, and tone. Copy should be concise, calm, and
actionable. A map or chart failure must include an explicit text state rather
than leaving a blank visualization.

## Charts (analysis phase)

Use Apache ECharts through one small, page-scoped adapter that handles
resizing, loading, empty/error states, theme tokens, accessible summaries, and
teardown.

- Perform calculations and authoritative statistics on the server.
- Show metric name, units, time period or survey, and source layer.
- Pair complex charts with an accessible text summary or data table.
- Keep palettes limited and color-blind safe.
- Prefer direct labels and useful tooltips over dense legends.

## Maps (map-workspace phase)

Use MapLibre GL through shared map, layer, legend, and selection helpers.

The implemented farm and flight catalog maps use the configurable
`MAP_BASE_STYLE_URL` setting. Development defaults to OpenFreeMap's keyless
Liberty vector style instead of requesting the public OpenStreetMap raster tile
servers directly. Production may point the setting at a contracted or
self-hosted MapLibre-compatible style endpoint.

- Lazy-load the library only on map pages.
- Render authorized COG-backed tiles or previews, never a source GeoTIFF.
- Keep tile URLs short-lived and tenant-scoped.
- Use Lucide icons and accessible text labels for map tools.
- Provide loading, unsupported-layer, empty, and tile-failure states.
- Keep layer visibility, opacity, legend, survey date, and provenance
  discoverable without covering most of the map.
- Keep browser map state presentational; authoritative geometry, permissions,
  catalog metadata, and analysis stay server-side.

## Accessibility and rural performance

- Meet WCAG 2.2 AA with semantic structure, keyboard operation, visible
  focus, contrast, accessible names, announcements, and reduced motion.
- Use lightweight server-rendered HTML as the default experience.
- Add and lazy-load JavaScript only on pages that need it.
- Compress static assets and avoid unnecessary animation.
- Prefer server pagination and filtering for large catalogs.
- Show lightweight previews before high-resolution map layers.
- Test representative mid-range Android devices and constrained connections.
- Never require downloading a source GeoTIFF to render a page.

## Testing and definition of done

A new or migrated screen is complete when it:

- extends the correct base template and uses only the approved stack;
- works at all required widths with keyboard and touch input;
- includes relevant loading, empty, validation, error, permission, and
  slow-network behavior;
- has backend authorization tests because UI visibility is not security;
- has interaction, accessibility, and responsive browser coverage appropriate
  to its risk;
- introduces no new Bootstrap styling or duplicated design tokens; and
- documents any phase-gated dependency and its operational cost before adding
  it.
