# The TDD Cycle

> Read when starting new logic or behavior. Read with skill `factory-test-driven-development`.

```
    RED                GREEN              REFACTOR
 Write a test    Write minimal code    Clean up the
that fails  ──→  to make it pass  ──→  implementation  ──→  (repeat)
      │                  │                    │
      ▼                  ▼                    ▼
   Test FAILS        Test PASSES         Tests still PASS
```

## Step 1: RED — Write a Failing Test

Write the test first. It must fail. A test that passes immediately proves nothing.

## Step 2: GREEN — Make It Pass

Write the minimum code to make the test pass. Don't over-engineer.

## Step 3: REFACTOR — Clean Up

With tests green, improve the code without changing behavior:

- Extract shared logic
- Improve naming
- Remove duplication
- Optimize if necessary

Run tests after every refactor step to confirm nothing broke.
