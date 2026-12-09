# Running the checks

How to run each check in the browser. In T3 Code, use the preview tools. Elsewhere, use the harness's browser or the project's Playwright. A check approximated here is reported as the approximation it was.

| Check | T3 Code | Elsewhere |
|---|---|---|
| Widths | `preview_resize` to the real container width, 320px, and the widest supported layout | Playwright viewport, or DevTools device toolbar |
| Dark mode | `preview_set_appearance` | `emulateMedia({ colorScheme })` |
| Right-to-left | `preview_evaluate` sets `dir="rtl"` on the root or a wrapper | Same |
| 200% text | `preview_evaluate` sets the root font size to 200%; report it as text scaling, not browser zoom | Playwright or browser zoom at 200% |
| Keyboard and focus | `preview_act` presses Tab, Enter, Space, Escape, one key per call; read `document.activeElement` and screenshot the focus ring | Playwright keyboard |
| Interruption | One `preview_evaluate` script (below), with `preview_recording_start` before and `preview_recording_stop` after | Playwright with real input, same assertions |
| Reduced motion | Not available in T3's preview: read the reduced-motion code path, then use Playwright when the project has it, else report it unverified | `emulateMedia({ reducedMotion: "reduce" })` |
| Layout shift | `preview_evaluate` with a buffered `PerformanceObserver` for `layout-shift`, on load and through the interaction; report it as unthrottled | Playwright or DevTools with network throttling and the cache disabled, at 390px and 1440px |
| Phone-only behavior | Not available: report it as needing a real device | A real phone over the LAN with remote devtools |

## Interruption script

Interruptions have to land inside a 150–300ms transition, so drive them from one script in the page rather than separate tool calls. The script:

1. Finds the trigger and the element that moves.
2. Triggers the control with the events it listens to: bubbling `pointerdown` and `pointerup` before `click` (Radix and Base UI triggers open on `pointerdown`), or a bubbling `keydown` on the focused element for keyboard paths.
3. Reverses or repeats on a schedule inside the transition: once at about 30% and once at about 70% of its duration, then 5 triggers within one second.
4. Samples `getComputedStyle` for `transform`, `translate`, `scale`, `rotate`, and `opacity` (or `getBoundingClientRect()`) on every `requestAnimationFrame` until the motion settles, and returns the samples with the trigger times.

Read the samples:

- **Jump:** a change between two frames far larger than the changes around it.
- **Final state:** it ends in the state of the last trigger.
- **Triggers landed:** motion starts after the first trigger and changes direction after each reversal. If it doesn't, the control ignored the scripted events (native `<dialog>` and `popover` dismissal ignore synthetic keys, for example). Rerun with Playwright's real input, or report interruption as unverified. Never report it as passed.
