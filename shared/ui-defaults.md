# UI defaults

Defaults for web UI when the project's `DESIGN.md`, tokens, and nearby components say nothing. Project rules always win. Write each default in the project's styling system. Where a default gives a range, pick within it and match what's nearby.

## Interaction and accessibility

- `<button>` for actions, `<a>` or the router's link for navigation. No click handlers on `div` or `span`. Semantics before ARIA.
- Every flow works from the keyboard. Composite widgets follow the WAI-ARIA patterns; dialogs trap focus and return it to the trigger on close.
- Tab order follows the visual order, including after the layout reflows at narrow widths.
- One `<h1>` per page, headings in order without skipped levels, and a "Skip to content" link.
- Each page or view has an accurate `<title>`, and `<html>` has a `lang` attribute.
- Every focusable element shows a visible focus ring through `:focus-visible`. Never remove an outline without a replacement. Sticky headers and overlays never cover the focused element.
- Icon-only buttons have an `aria-label`. Decorative icons have `aria-hidden="true"`. Images have `alt`, empty when decorative.
- Toasts and inline validation are announced with `aria-live="polite"`.
- Hit areas: at least 44px on touch. In dense desktop UI at least 24px, 40px where space allows. Extend a small visual with a pseudo-element; two hit areas never overlap. A label and its checkbox or radio share one hit target.
- Every interactive element has a visible hover state, and hover, active, and focus states have more contrast than rest. Hover styles sit inside `@media (hover: hover) and (pointer: fine)`. Pressable elements respond on `:active`; when the project scales on press, use 0.95–0.98.
- Hover never moves the layout: no text turning bold and no border appearing only on hover; use a transparent border in every state, or `box-shadow`. Anything revealed on hover, such as a ••• menu, also shows on focus and on touch.
- Status never relies on color alone.
- Destructive actions need a confirmation or an undo window.
- Never disable zoom with `user-scalable=no` or `maximum-scale=1`.
- Delay the first tooltip in a group; adjacent tooltips then open instantly with no animation.
- Filters, tabs, pagination, and expanded panels live in the URL. Back and Forward restore scroll position.

## Forms

- Every control has a label, and clicking the label focuses the control.
- Set the right `type`, `inputmode`, `autocomplete`, and a meaningful `name`. Turn spellcheck off for emails, codes, and usernames.
- Never block paste or keystrokes; accept the input and explain what's wrong.
- Submit stays enabled until the request starts, then shows a spinner and keeps its label. Don't disable submit to signal an incomplete form.
- Errors sit next to their field, say how to fix the problem, and the first one gets focus on submit.
- Enter submits a single-input form. In a `<textarea>`, ⌘/Ctrl+Enter submits and Enter adds a line.
- Warn before navigation would lose unsaved changes.
- Trim trailing whitespace that text replacement adds before validating.
- A placeholder shows an example value and ends with `…`.

## Motion

- **Whether to animate, by frequency.** Never on keyboard-initiated actions. Actions seen tens of times a day get none, or an opacity or color change of 150ms or less. Occasional surfaces (modals, drawers, toasts) get standard motion. Delight is for rare moments such as onboarding or a success state.
- Every animation has a purpose: feedback, state, spatial continuity, avoiding a jarring change, or explanation. Motion is never the only cue; pair it with a static change in color, icon, or label.
- Never `transition: all`. List the properties.
- Animate `transform` and `opacity`, and `filter` or `clip-path` sparingly. Never animate `width`, `height`, `top`, `left`, `margin`, or `padding`, except a measured-height accordion.
- Anything triggered repeatedly uses CSS transitions or springs, which retarget from where they are. Keyframes are for one-shot entrances and continuous motion such as spinners.
- State changes on input, not when the animation ends. Never make the user wait for an animation: no disabled triggers, no ignored clicks. An overlay stops catching pointer events as soon as it starts closing.
- Easing: `ease-out` for enter and exit. Never `ease-in` on UI; `ease-in-out` for movement on screen; `linear` only for constant motion. Use the project's curves, or a strong ease-out such as `cubic-bezier(0.23, 1, 0.32, 1)`.
- Duration: UI motion stays under 300ms (press 100–160ms, tooltip 125–200ms, dropdown 150–250ms). Modals and drawers may take up to 500ms. Exits are shorter than enters.
- Never enter from `scale(0)`. Start at `scale(0.9)`–`scale(0.97)` with opacity 0.
- Set `transform-origin` where the motion physically starts: popovers and menus grow from their trigger, modals stay centered.
- Stagger only infrequent group entrances, 30–100ms between items, and never block input while it plays.
- Elements already in their default state don't animate in on first render, for example `AnimatePresence initial={false}`.
- Reduced motion: remove movement and keep opacity or color changes that carry meaning. Turning motion off entirely is also fine. Motion that autoplays for more than 5 seconds has a pause control.
- `will-change` only on `transform`, `opacity`, or `filter`, and only after seeing first-frame stutter.

## Typography

- `font-variant-numeric: tabular-nums` on numbers that change or get compared.
- `text-wrap: balance` on headings, `text-wrap: pretty` on short body text, neither on long text.
- `…` instead of `...`. Loading labels end with it: "Saving…".
- Non-breaking spaces keep units and shortcuts together: `10&nbsp;MB`, `⌘&nbsp;K`.
- Keep the project's typeface. Polish never justifies a new font.
- Inputs are at least 16px on mobile so iOS doesn't zoom on focus.

## Surfaces

- Nested radii are concentric: outer radius = inner radius + padding. Past about 24px of padding, treat them as separate surfaces.
- Elevation comes from layered, semi-transparent shadows rather than solid borders. Keep borders that mean structure or state: dividers, inputs, table cells, focus.
- On a tinted background, tint borders and shadows toward the same hue.
- Icons use one stroke weight per set, matched to the weight of adjacent text, and `currentColor`, with states set in CSS.
- Dark themes set `color-scheme: dark` on `<html>`. `theme-color` matches the top of the page, once per color scheme.
- A native `<select>` gets an explicit background and text color, for Windows dark mode.

## Content and data

- Design the empty, one-item, dense, loading, and error states.
- Layout survives short, average, and very long content: `min-width: 0` on flex and grid text children, `overflow-wrap: anywhere` on emails and URLs, `flex-shrink: 0` on avatars, badges, and trailing actions.
- Choose per field: wrap text that identifies something; end-truncate secondary text; middle-truncate values that differ at the end (file names, hashes); clamp previews; never truncate numbers, amounts, or dates. Truncated text has a way to read it in full.
- Plurals through `Intl.PluralRules`. Dates, numbers, and currency through `Intl.DateTimeFormat` and `Intl.NumberFormat`.
- Skeletons match the final layout exactly. Show a spinner only after 150–300ms, and keep it visible at least 300ms once shown.
- Images have explicit dimensions or an `aspect-ratio`. Below-the-fold images load lazily.
- Reserve space for anything that arrives late: banners, async data, fonts (use a fallback with matched metrics). Never hide, fade, or delay content to mask a shift.
- Brand names and code tokens get `translate="no"`.

## Mobile and touch

- `100dvh` for app shells, `100svh` for first screens, not `100vh`.
- `viewport-fit=cover` in the viewport meta, and `env(safe-area-inset-*)` padding on fixed bars, toasts, and sheets.
- `touch-action: manipulation` on controls. Set `-webkit-tap-highlight-color` deliberately and give every tappable element its own `:active` state.
- Overscroll by surface: an app shell with its own scroll containers sets `overscroll-behavior: none` on `html, body`; a scrolling document keeps the browser default on touch and may set it on `<html>` inside `@media (pointer: fine)`. Modals, sheets, and inner scroll areas use `contain`.
- `user-select: none` on controls, never on content.
- Every drag, swipe, or pinch has a tap and keyboard alternative.
- Sticky hover, input zoom, safe areas, the software keyboard, and tap delay don't reproduce in device emulation; they need a real phone.

## Performance

- Virtualize or paginate lists longer than about 50 items.
- No layout reads during render. Batch DOM reads and writes.
- Don't drive a child's transform through a CSS variable set on its parent; set the transform on the element.
- Under load, prefer CSS animation of `transform` and `opacity`. Motion's layout animations run on the main thread.
- Video instead of animated GIF, with a still fallback.

## Visual design

- Squint at the screen: the main element, then the secondary one, then the groups should still read in that order. If everything weighs the same, nothing leads.
- Spacing comes from a scale (a 4px base works), not one-off values. Group by proximity before adding boxes: tight inside a group, generous between groups, more space above a heading than below it.
- Every element aligns to something: a grid, an edge, or a baseline.
- Type uses a fixed set of roles (heading, body, label, metadata) whose sizes and weights are clearly different. Body text is at least 16px, prose runs 45–75 characters a line, and a second font family needs a job only it can do.
- Color has roles: surface, text, action, focus, status. The primary action's color isn't spent on decoration. One primary action per screen or section.
- Contrast is at least 4.5:1 for body text and 3:1 for large text, icons, and focus rings, in both themes. On a colored surface, tint secondary text from that surface instead of using gray.
- Dark mode is designed, not inverted: set elevation and contrast for each theme.

## AI-slop tells

Patterns that mark a screen as generated. Cut them by default; keep one only when the project's design asks for it.

- A page built from same-size grids of cards, each an icon, a heading, and a line of text; cards nested inside cards.
- A strip of three or four big numbers over one-word labels.
- A small uppercase label above every heading; section numbers (01 / 02 / 03) that don't stand for a real sequence.
- Gradient text, glass and blur as decoration, a colored bar down one side of a rounded card, colored glows with no offset.
- A purple or violet accent nobody chose.
- Emoji or Unicode symbols used as icons; icon sets mixed on one screen.
- A fade-in on every section or card as it scrolls into view; parallax on text.
- Monospace used to look technical rather than for code or data.
- Invented testimonials, logos, metrics, or stats; leftover lorem ipsum, `[Company Name]`, or stray markdown on the page.
- Filler words standing in for facts (seamless, powerful, robust, unlock, elevate, cutting-edge, world-class) and stock lines ("Unlock the power of…", "Trusted by teams worldwide"). Say the fact instead.
