# Frontend architecture and design system

## Status and migration boundary

The current prototype uses server-rendered Bootstrap templates. New product UI
targets React and TypeScript built with Vite. Migrate one complete route or
workflow at a time; do not restyle isolated elements with Tailwind inside a
Bootstrap screen.

Django remains responsible for authentication, authorization, validation,
tenant-scoped data, files, and business state. React owns interaction and
presentation. Internal JSON endpoints should be shaped around named screens
and services; adding the frontend does not require publishing a general API.

This is one deployable application. Vite compiles hashed CSS/JavaScript during
the Docker multi-stage build, then the Django image collects and serves those
assets. The Vite development server is an iteration tool, not a production
service.

## Required frontend stack

| Concern | Standard |
|---|---|
| Components | shadcn/ui only |
| Icons | Lucide only |
| Styling | Tailwind CSS |
| Language | TypeScript with strict mode |
| Application UI | React |
| Build | Vite |
| Charts | Apache ECharts |
| Maps | MapLibre GL |
| Product font | Inter |

Do not introduce a second component, icon, chart, or mapping library without
an architecture decision documenting a capability the standard stack cannot
provide.

## Premium visual language

Premium means controlled, legible, fast, and consistent—not decorative.

### Core tokens

| Token | Rule |
|---|---|
| Font | Inter, with a system sans-serif fallback |
| Neutrals | Tailwind slate family for surfaces, text, and borders |
| Brand | One accent: emerald 600 (`#059669`) initially |
| Spacing | 8 px base rhythm; use 4 px only for fine internal alignment |
| Radius | 10 px default for controls, cards, sheets, and dialogs |
| Border | 1 px neutral slate, sufficient contrast on its surface |
| Shadow | Very subtle for cards; stronger only for menus/dialogs/sheets |
| Content | Centered maximum width of 1440 px |

Map workspaces may intentionally exceed the normal content width. Their
toolbars and panels still use the same tokens.

### Typography hierarchy

- Page title: one clear `h1`, compact line height, paired with short context.
- Section headings: visibly subordinate and consistently spaced.
- Body and table text: optimized for scanning rather than marketing scale.
- Labels, timestamps, units, and secondary metadata: slate-muted but still
  WCAG AA readable.
- Numeric agricultural values align consistently and always display units.

Use a compact professional dashboard density. Avoid giant headings, oversized
cards, large empty decorative areas, and needless card-inside-card layouts.

### Prohibited visual patterns

- No gradients except an approved marketing hero.
- No excessive glassmorphism, translucent panels, or decorative blur.
- No emojis as interface icons.
- No multiple accent colors competing with the brand token.
- No status conveyed by color alone.
- No arbitrary shadows, radii, or spacing on individual screens.

Semantic status colors for success, warning, destructive, and information are
allowed only for status feedback; they are not additional brand accents.

## Application shell

- Desktop: compact sidebar, top context/action bar, and centered content up to
  1440 px. The active organization and farm must remain obvious.
- Tablet: collapsible navigation and reduced secondary metadata.
- Mobile: navigation drawer, single-column content, sticky primary action only
  where it does not obscure content, and sheets for secondary detail.
- Map workspace: full-height map with compact controls; desktop details use a
  side panel and mobile details use a bottom sheet.

Avoid a global fixed header plus multiple fixed subheaders that consume rural
phone screens.

## Responsive requirements

Test at 320, 375, 768, 1024, and 1440 CSS pixels, plus landscape phone mode.

- No accidental page-level horizontal scroll.
- Controls and touch targets are at least 44×44 px on touch layouts.
- Forms stack on mobile and group related fields on wider screens.
- Data tables keep essential identity/status visible; use responsive columns,
  a deliberate scroll region, or cards rather than shrinking unreadably.
- Charts call `resize` through a container observer and have a meaningful
  minimum height.
- Maps have explicit height, mobile-safe controls, and a non-map list/summary
  for critical findings.
- Dialogs become sheets/full-screen flows when their content cannot fit safely.

## Shared UI states

Every data surface must use shared components for:

- loading/skeleton;
- first-use and filtered empty states;
- inline validation and form-level errors;
- recoverable request failure with retry;
- permission denied;
- offline or degraded connectivity; and
- destructive-action confirmation.

Copy is concise, calm, and actionable. Empty states explain the next valid
action. Error states provide a correlation/reference ID when support needs it.

## Charts

Use Apache ECharts through a small shared wrapper that handles resizing,
loading, empty/error states, theme tokens, export policy, and teardown.

- Put calculations and authoritative statistics on the server.
- Always show metric name, units, time period/survey, and source layer.
- Pair complex charts with an accessible text summary or data table.
- Keep palettes limited and color-blind safe; reserve the brand color for the
  primary series or selection.
- Prefer direct labels and useful tooltips over dense legends.

## Maps

Use MapLibre GL through shared map, layer, legend, and selection abstractions.

- Lazy-load MapLibre and map routes.
- Render COG-backed tiles/previews, never the source GeoTIFF in the browser.
- Keep authorized URLs short-lived and tenant-scoped.
- Use Lucide icons for map tools and text labels/tooltips where meaning is not
  immediately obvious.
- Provide loading progress, unsupported-layer, empty, and tile-failure states.
- Keep layer visibility, opacity, legend, survey date, and data provenance
  discoverable without covering most of the map.

## Accessibility and performance

- Meet WCAG 2.2 AA: semantic structure, keyboard support, visible focus,
  contrast, accessible names, screen-reader announcements, and reduced motion.
- Route-split the application and lazy-load charts/maps.
- Use subset/self-hosted Inter assets where licensing and deployment allow;
  preload only weights used above the fold.
- Prefer server pagination/filtering for large catalogs and annotations.
- Show lightweight previews before high-resolution map layers.
- Measure JavaScript size and interaction performance on representative
  mid-range Android devices and constrained connections.

## Suggested source structure

```text
frontend/
  src/
    app/             routing, providers, application shell
    components/ui/   shadcn/ui source-owned primitives
    components/      shared product components and states
    features/        organizations, farms, catalog, maps, analysis
    lib/             API client, auth/CSRF, formatting, constants
    styles/          Tailwind theme and global Inter setup
    test/            shared test setup and accessibility helpers
```

Feature modules may depend on shared UI/lib code. Shared components must not
import feature modules.

## Definition of done for a migrated screen

- Uses only the approved component/icon/chart/map stack.
- Works at required widths with keyboard and touch input.
- Includes loading, empty, error, permission, and slow-network behavior.
- Backend authorization is tested; UI visibility is not the security control.
- Critical interactions have component/browser coverage and accessibility
  checks.
- No new Bootstrap dependency or duplicated design token was introduced.
