# Flowchain — Design System and UX Direction

## 1. Design intent

Create a calm, high-trust operations product. It should communicate clarity, control and operational intelligence—not a flashy AI chatbot or a generic analytics template.

**Brand:** Flowchain  
**Tagline:** Predict. Investigate. Orchestrate.  
**Descriptor:** Agentic AI-Powered Supply Chain Intelligence & Resilience Platform.

## 2. Visual principles

- Information hierarchy before decoration.
- Dense operational data with generous spacing between content groups.
- Neutral surfaces; restrained accent color.
- Status is communicated with text and icon as well as color.
- Evidence and provenance are first-class UI elements.
- Charts explain operational exposure; they do not decorate empty space.
- Avoid excessive gradients, glassmorphism, glowing AI effects and oversized hero sections inside the app.

## 3. Suggested visual tokens

Treat these as starting tokens; validate contrast before finalizing.

| Token | Suggested value | Usage |
|---|---|---|
| App background | `#F6F8FB` | Main canvas |
| Surface | `#FFFFFF` | Cards and panels |
| Primary text | `#172033` | Headings/body |
| Secondary text | `#64748B` | Metadata |
| Primary accent | `#2563EB` | Primary actions/links |
| Teal accent | `#0F766E` | Positive/flow indicators |
| Border | `#E2E8F0` | Dividers and outlines |
| Critical | `#B91C1C` | Critical state |
| Warning | `#B45309` | Warning state |
| Success | `#15803D` | Resolved/healthy |
| Neutral status | `#475569` | Unknown/inactive |

Do not rely on color alone. Verify WCAG contrast for text and controls.

## 4. Typography

Use a legible sans-serif such as Inter or system UI. Establish:
- Page title: 24–30px desktop.
- Section title: 16–20px.
- Body: 14–16px.
- Table/data: 13–14px with tabular numerals.
- Metadata: 12–13px; never too low contrast.

Use consistent line-height and avoid all-caps for long labels.

## 5. Layout

- Fixed/collapsible left navigation on desktop.
- Top bar with organization context, global search (if implemented), notifications and user menu.
- Main content max-width appropriate to dense data; use full width for operational tables.
- Dashboard cards use consistent spacing and responsive grid.
- Exception detail uses a main investigation column and contextual side panel on wide screens.
- Tables need sticky headers where useful, pagination and explicit empty states.

## 6. Components

Required components:
- App shell and navigation.
- KPI/summary card.
- Severity and lifecycle badges.
- Filter bar and search.
- Data table with pagination.
- Event timeline.
- Evidence reference card.
- Calculation result panel.
- Recommendation comparison card.
- Approval dialog with exact action summary.
- Audit event row.
- Integration status indicator.
- Empty/loading/error state.
- Confirmation dialog for consequential actions.

## 7. Interaction rules

- Destructive or consequential actions require explicit confirmation.
- Approval dialog shows exact action, target, parameters and consequences.
- Disable duplicate submission while a request is in progress.
- Provide success/failure feedback based on server response, not optimistic assumptions.
- Preserve filter state when navigating back where practical.
- Use skeletons for loading only when the operation is actually pending.
- Make demo/sandbox data status persistently visible.

## 8. Charts

Useful initial charts:
- Exceptions by severity/status.
- Shipment ETA variance over time.
- Inventory coverage by material.
- Supplier on-time delivery trend (with sample size and period).
- Exception age / resolution duration.

Each chart must include units, time window, source and accessible tabular alternative. Do not show forecast confidence bands unless the model provides calibrated bounds.

## 9. Responsive breakpoints

Use framework conventions, for example:
- Small: under 640px.
- Medium: 640–1023px.
- Large: 1024px and above.

Do not allow wide tables to silently overflow; provide responsive card view or intentional horizontal scrolling.

## 10. Design acceptance checklist

- [ ] Consistent spacing, typography and colors.
- [ ] Keyboard navigation and visible focus.
- [ ] Contrast checked.
- [ ] Status not conveyed by color alone.
- [ ] All important pages have loading, empty and error states.
- [ ] Demo/sandbox labels are visible.
- [ ] No fabricated operational metrics.
- [ ] Approval is bound to exact action payload.
- [ ] Mobile layout remains usable.
