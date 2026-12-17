# ADR 0002 — Colour tokens and contrast adjustments

- Status: Accepted
- Date: 2026-12-17
- Context: The specification supplied starting tokens for Light and Dark and
  required contrast/readability validation. Starting values included light
  secondary text `#77736E` and raw accent `#DD4814`; both need checking for
  WCAG 2.x legibility.

## Decision

`design/tokens/colors.json` is the single source of truth for both variants.
All token adjustments are recorded there and verified by
`scripts/contrast-check.py`; the generated report is `docs/contrast-report.md`.

### Light

- Window `#F2F1F0`, base `#FFFFFF`, header `#3C3B37`, tooltip `#2C2B29`.
- Text primary `#333333`; secondary darkened from `#77736E` (4.17:1 on
  `#F2F1F0`, failing AA) to `#67635E` (5.28:1 on window, 5.96:1 on base).
- Accent `#DD4814`, hover `#F07746`, active/selection `#C23C0E`. White on
  `#DD4814` is 4.19:1 (below 4.5:1 AA for normal text), therefore selection
  backgrounds use `#C23C0E` (white on it is 5.32:1). White on `#F07746` is
  never used for text. `#DD4814` remains the non-text focus/graphic accent
  (3.71:1 on window ≥ 3.0:1).
- Link/active text `#A5320B` (6.08:1 on window).
- Status colours positive `#1A6B32`, negative `#B42318`, neutral `#7A5200`.

### Dark

- Window `#41403B`, alternate `#484742`, base `#2E2D2A`, header `#2C2B29`,
  tooltip `#1D2227`.
- Primary text `#EBEBEB`, secondary `#C9C5BC`, link/active `#FF9D7A`.
- Raw `#DD4814` on `#41403B` is only 3.26:1, insufficient for non-text focus
  indicators (3.0:1) and text. Focus ring / hover indicator uses `#F07746`
  (3.68:1 on window); `#DD4814` remains the graphic accent. Selection uses
  `#C23C0E` with white (5.32:1).
- Status colours positive `#7EE2A8`, negative `#FF9E94`, neutral `#FFD166`.

### Shared rules

- Both variants cover button, window, base/view, header/header-inactive,
  tooltip, selection, complementary, icon, active, WM, disabled and inactive
  states via generator mapping.
- Money/UI code must not derive new arbitrary colours; add tokens first and
  rerun the contrast checker.

## Consequences

- 36 configured pairs pass (32 text ≥ 4.5:1, 4 non-text ≥ 3.0:1); 0 failures.
- Light and Dark share geometry and state semantics while differing in surface
  luminance and focus-ring colour.
- Any change to accent or status colours requires rerunning `build.sh` and
  re-checking contrast and generated assets.
