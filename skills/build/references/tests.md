# Writing good tests

A test exists to catch a specific break. Every test names the break it catches and exercises the real code.

## Name the break

1. Before writing the body, name the production change that would make the test fail. If you can't name one, redesign the test around an observable behavior.
2. Derive the expected value by hand. A literal or a hand-checked fixture is right. A value computed by the code under test, or its helpers, passes no matter what the code does.
3. Test behavior, not decisions. `expect(MAX_RETRIES).toBe(5)` only fails on a redesign. "A failing call is retried 5 times and the 6th never happens" fails on a bug.
4. Run scripts and configs against controlled inputs and assert their outputs, side effects, or exit codes. Don't grep their source. Instructions for agents are tested by the agent's behavior, and prose for people earns no test.
5. Test your code's contract at its boundary: the route you register, the query you emit, the payload you produce. The framework's own behavior is its maintainers' test. When upstream behavior surprised you, write one narrow test that names the assumption.
6. Constructors, getters, constants, and plain forwarding earn a test only when they validate, default, derive, or cause a side effect.

```typescript
// BAD: the expected value is computed the way the code computes it
const expected = items.reduce((sum, i) => sum + i.price, 0);
expect(calculateTotal(items)).toBe(expected);

// GOOD: an independent literal
expect(calculateTotal([{ price: 10 }, { price: 5 }])).toBe(15);
```

## Exercise the real code

1. Test through the public interface, and verify through it too, not by reading the database behind it. A test should survive an internal refactor and fail when behavior changes.
2. Mock only at system boundaries: external APIs, time, randomness, and sometimes the database or file system. Never mock your own modules.
3. Never assert on the mock itself. If the assertion would fail when the mock is removed, test the real component or delete it.
4. Before mocking a method, learn its side effects. Mock the slow or external level below it, and keep what the test depends on real.
5. Make doubles specific. Give each branch (success, error, malformed) its own fixture, and assert arguments, counts, or order only when they're part of the contract.
6. A mock response mirrors the complete real structure, not just the fields this test reads.
7. Cleanup only tests need lives in test utilities, never as a method on the production class.
8. When mock setup outgrows the test, switch to an integration test with real components.
9. At a boundary you own, pass dependencies in, and give each external operation its own function, so a double returns one shape without conditional logic.

```typescript
// BAD: tests an implementation detail through a mock
expect(mockPayment.process).toHaveBeenCalledWith(cart.total);

// GOOD: tests what the caller observes
const result = await checkout(cart, paymentMethod);
expect(result.status).toBe("confirmed");
```

## Before finishing

Mutate the code in your head. At least one test should fail for each realistic mutation: a wrong constant or argument, the wrong branch, a missing side effect, an empty return, and missing validation for zero, empty, nil, unauthorized, or malformed input. A mutation nothing catches marks a behavior as unprotected.

Ship the tests the behavior needs and only those. A test written to satisfy process costs maintenance forever.
