# Layered validation

One check at the point of the bug can be bypassed by another code path, a refactor, or a mock. Validate at every layer the bad value passed through, so the bug can't come back by a different route.

1. **Entry point.** Reject obviously invalid input at the API boundary: empty, missing, wrong type.
2. **Business logic.** Check the value makes sense for this operation.
3. **Environment guard.** Refuse dangerous operations in the wrong context, such as `git init` outside a temp folder during tests.
4. **Instrumentation.** Log the value, the working directory, and a stack trace right before the dangerous operation.

```typescript
function createProject(name: string, workingDirectory: string) {
  if (!workingDirectory?.trim()) throw new Error("workingDirectory cannot be empty");
  if (!existsSync(workingDirectory)) throw new Error(`workingDirectory does not exist: ${workingDirectory}`);
  // ...
}
```

Trace where the value came from and every point it passed through, add a check at each layer, then test each layer by bypassing the one before it.
