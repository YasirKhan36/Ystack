# Condition-based waiting

A fixed delay guesses how long something takes, so the test passes on a fast machine and fails under load. Wait for the condition you actually care about.

```typescript
// BAD: a guess at timing
await new Promise(r => setTimeout(r, 50));
expect(getResult()).toBeDefined();

// GOOD: wait for the condition
await waitFor(() => getResult() !== undefined, "result");
```

```typescript
async function waitFor<T>(condition: () => T | undefined | null | false, description: string, timeoutMs = 5000): Promise<T> {
  const start = Date.now();
  while (true) {
    const result = condition();
    if (result) return result;
    if (Date.now() - start > timeoutMs) throw new Error(`Timeout waiting for ${description} after ${timeoutMs}ms`);
    await new Promise(r => setTimeout(r, 10));
  }
}
```

- Poll every 10ms or so, not every 1ms.
- Always set a timeout with an error that names what you were waiting for.
- Read fresh state inside the loop, never a value cached before it.
- A fixed delay is right only when the test checks timing itself, such as a debounce or a tick interval. Wait for the triggering condition first, base the delay on the known interval, and comment why.

[`condition-based-waiting-example.ts`](condition-based-waiting-example.ts) has event helpers built on the same loop.
