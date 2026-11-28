# Test-first

Build the change one vertical slice at a time: a failing test, the smallest code that passes it, then cleanup. Done when every slice went red for the intended reason, then green, and the project suite passes.

Pick a public seam that exercises the behavior, using the existing seams and domain names. A spec or delegated judgment can settle the seam; ask only when the interface choice belongs to the user.

## Each slice

1. Name the break this test must catch. Derive the expected value independently of the implementation.
2. Write one focused test and run it. Confirm it fails for that reason, not a broken fixture, syntax error, or unrelated crash.
3. Write the smallest code that makes it pass.
4. Run it and the neighboring tests. Read the output.
5. Refactor names or duplication while green, then start the next slice.

**Red:** the test fails because the behavior is missing. **Green:** it passes because the behavior now exists. A test that passes on its first run tests either existing behavior or nothing; find out which before moving on.

## Test quality

Follow [writing good tests](tests.md) for every test and double. Test through public interfaces with real components, and mock only at system boundaries.

If code got written before its test, keep the code, write the test, and watch it fail by reverting or breaking the code once. Report failures that existed before your change as baseline.

Report each slice's red reason and green result with the task's check.
