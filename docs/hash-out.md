# Settling decisions with `hash-out`

How `hash-out` settles the decisions that are yours once, up front, so the agent can run without you afterwards.

Most of the steering people do with agents happens because the agent started before anything was settled. It guesses at what you meant, builds the wrong thing well, and you spend the session correcting it. `hash-out` moves your part to the front. You make the calls that are yours once, up front, and everything after runs from what you settled. [`game-plan` and `build`](planning.md) take it from there.

[`hash-out`](../skills/hash-out/SKILL.md) is an interview, not a brainstorm. Before it asks you anything, it looks up what it can find itself in the code, the docs, and the tools, so the only questions that reach you are decisions you own and facts it couldn't reach. Each question comes with its recommended answer. When there's a real choice, it compares two or three approaches grounded in your project and recommends one.

Say "grill me" and it switches to rounds, with every question worded so a plain "yes" accepts the recommendation. It maps the decisions as a tree and asks every question whose prerequisites are settled in one round, so you answer five things at once instead of one at a time. Questions that depend on an open answer wait for the next round. Fact lookups run in the background while you answer. When a question is easier to see than to read, like a layout or a diagram, it shows it in your harness's preview or a local browser page.

It ends with a playback of the outcome, the audience, what success looks like, the approach, and every assumption it filled in, and it's done only when you confirm it. For a substantial design, it writes the document and hands it to a fresh agent with no context, which reports any question a builder would still have to ask. Only the ones that are yours come back to you.

**With thanks.** The browser companion (its server, page template, and start and stop scripts) and the builder check prompt come almost unchanged from the `brainstorming` skill in [Jesse Vincent](https://github.com/obra)'s [Superpowers](https://github.com/obra/superpowers). The changes here are fixes to session cleanup and file serving, and a plain Ystack header in place of the original branding.
