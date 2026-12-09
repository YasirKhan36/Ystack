---
name: pixel-peep
description: "Use when building or substantially changing a web interface: a new or reworked component, screen, layout, form, or animation. Not for one-line style tweaks or throwaway prototypes."
---

# Pixel Peep

Build web UI that holds up, then prove it in the running app. Done when every check the change triggers has run and its result is shown, and every check that couldn't run is named as unverified.

Follow [Ystack runtime rules](references/ystack-runtime.md) for browser tools.

## 1. Read the design source

Read the project's `DESIGN.md` if there is one, its design tokens, and the nearest existing components. Write every change in the project's styling system (Tailwind, CSS, CSS-in-JS) and never add a second one. The project's rules and tokens beat the defaults.

## 2. Build to the defaults

Where the project is silent, follow the [UI defaults](references/ui-defaults.md).

## 3. Run the checks the change triggers

Check in the running app, not by reading code. Every change gets the first row. Add each row whose trigger applies.

| Trigger | Checks |
|---|---|
| Any visible change | Before-and-after screenshots of the changed screen at its real container width; squint at them: the main element leads, and no AI-slop tell from the defaults shows |
| Layout, text, or rendered data | 320px and the widest supported layout; text at 200%; [worst-case data](references/worst-case.md); dark mode and right-to-left if the product supports them |
| Interactive control added or changed | Hovering it shows a state and moves nothing; Tab reaches it in visual order, focus is visible, Enter, Space, and Escape work, Escape returns focus to the trigger; it has an accessible name; its hit area meets the default |
| Motion added or changed | Interrupt it mid-way, toggle it 5 times in a second, press Escape mid-open: it ends in the last requested state with no jump. Check the reduced-motion path. Confirm it isn't on a keyboard-initiated or high-frequency action |
| Content that loads asynchronously (data, images, fonts), or a changed loading state | Measure layout shift on load and through the interaction, on a throttled network with the cache disabled when the tools allow |
| A surface built for phones | The mobile defaults, and a list of the phone-only behaviors that need a real device |

[Running the checks](references/checks.md) maps each check to a tool, inside and outside T3 Code, and gives the interruption script.

Worst-case data is temporary: it goes in through the project's existing data entry point and is reverted before you finish.

Fix what the checks find and rerun the affected rows. A check the environment can't run is unverified, with the reason. An approximation, such as text scaled to 200% instead of browser zoom or a layout-shift measurement without throttling, is reported as that approximation. Neither is reported as passed.

**Reply:** what changed; each triggered check with the tool used and what was observed, with before-and-after screenshots for visual changes and a recording or measured values (frame samples, shift scores) for motion and loading; and every unverified or approximated check with its reason.
