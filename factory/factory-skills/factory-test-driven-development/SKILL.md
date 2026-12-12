---
name: factory-test-driven-development
description: Drives development with tests. Use when implementing any logic, fixing any bug, or changing any behavior. Use when you need to prove that code works, when a bug report arrives, or when you're about to modify existing functionality.
---

# Skill: `factory-test-driven-development`

Write a failing test before writing the code that makes it pass. For bug fixes, reproduce the bug with a test before attempting a fix.

## When to use

- Implementing any new logic or behavior
- Fixing any bug (the Prove-It Pattern)
- Modifying existing functionality
- Adding edge case handling
- Any change that could break existing behavior

**When NOT to use:** Pure configuration changes, documentation updates, or static content changes that have no behavioral impact.

## References

- [The TDD Cycle](factory-references/factory-test-driven-development-cycle.md) — read when starting new logic or behavior, for the RED → GREEN → REFACTOR steps and examples.
- [The Prove-It Pattern](factory-references/factory-test-driven-development-prove-it.md) — read when fixing a bug, before attempting the fix.
- [The Test Pyramid](factory-references/factory-test-driven-development-pyramid.md) — read when choosing the test level for a behavior, or sizing the test suite.
- [Writing Good Tests](factory-references/factory-test-driven-development-writing-good-tests.md) — read when writing or revising a test.
- [Test Anti-Patterns](factory-references/factory-test-driven-development-anti-patterns.md) — read when a test is flaky, breaks on refactor, or looks suspicious.
- [Common Rationalizations and Red Flags](factory-references/factory-test-driven-development-rationalizations.md) — read when tempted to skip tests, write tests after the code, or rely on manual checks.
- [Browser Testing with DevTools](factory-references/factory-test-driven-development-browser-testing.md) — read when the change runs in a browser and needs runtime verification.
- [Testing — chiến lược và pattern](factory-references/factory-test-driven-development-testing.md) — read when layer order or tooling by BE/FE/E2E is needed.
- [Testing patterns](../../factory-references/factory-testing-patterns.md) — read when code examples by stack are needed.

## Input

- The behavior to implement or bug to fix, with the Task or plan context given for the work.
- Existing tests in the repo, to follow local patterns and tooling.

## Output

- Tests for the new or changed behavior, and implementation code that makes them pass, in the repo of the project.

## How it works

### Step 1 — Read the testing knowledge before writing any test

You need this knowledge to know what a good test is, at which level to write it, and which traps to avoid. Do not write the first test before 1.1–1.4: a test written without it tends to test implementation details, sit at the wrong level, or prove nothing.

#### 1.1. Read [The TDD Cycle](factory-references/factory-test-driven-development-cycle.md).

#### 1.2. Read [Writing Good Tests](factory-references/factory-test-driven-development-writing-good-tests.md).

#### 1.3. Read [The Test Pyramid](factory-references/factory-test-driven-development-pyramid.md) and [Testing — chiến lược và pattern](factory-references/factory-test-driven-development-testing.md).

#### 1.4. Read [Test Anti-Patterns](factory-references/factory-test-driven-development-anti-patterns.md) and [Common Rationalizations and Red Flags](factory-references/factory-test-driven-development-rationalizations.md).

#### 1.5. Read [Testing patterns](../../factory-references/factory-testing-patterns.md) when you need code examples for the repo's stack.

### Step 2 — Pick the path by the kind of work

Both paths run RED → GREEN → REFACTOR. What RED must prove differs between them.

#### 2.1. New feature or new behavior → Step 3.

#### 2.2. Bug fix → Step 4.

### Step 3 — New feature: RED → GREEN → REFACTOR

#### 3.1. RED: write one failing test for the next behavior, at the smallest level that proves it. Write one test, run it, move on — do not write a whole suite in one go.

#### 3.2. Run the test and confirm it fails because the behavior does not exist yet. A test that passes immediately proves nothing — rewrite it.

#### 3.3. GREEN: write the minimum code to make the test pass. Don't over-engineer.

#### 3.4. If the change runs in a browser 
 3.4.1. Read [Browser Testing with DevTools](factory-references/factory-test-driven-development-browser-testing.md)
 3.4.2. Verify at runtime at the same time: the page behaves as expected and the console is clean. A green test alone is not proof for browser behavior.

#### 3.5. REFACTOR: with the test green, clean up the implementation without changing behavior. Run the tests after every refactor step.

#### 3.6. Loop back to 3.1 for the next behavior.

### Step 4 — Bug fix (Prove-It): RED proves the bug, GREEN proves the fix

#### 4.1. Read [The Prove-It Pattern](factory-references/factory-test-driven-development-prove-it.md) before writing the reproduction test.

#### 4.2. RED: write a test that reproduces the reported bug. Do not start by fixing.

#### 4.3. Run the test on the current code and confirm it **fails**. That failure proves the bug exists; without it, there is nothing proven to fix.

#### 4.4. Complex bug → spawn a subagent to write the reproduction test without knowledge of the fix. Confirm the test fails (4.3) before fixing.

#### 4.5. If bug visible in a browser 
 4.5.1. Read [Browser Testing with DevTools](factory-references/factory-test-driven-development-browser-testing.md) 
 4.5.2. Reproduce the bug in the browser, and note the steps taken. Step 4.9 re-checks the same steps.

#### 4.6. GREEN: implement the fix.

#### 4.7. Rerun the reproduction test and confirm it **passes**. That pass proves the fix works.

#### 4.8. Run the full test suite and check for regressions.

#### 4.9. Bug visible in a browser → repeat the browser steps from 4.5, reload, and confirm the behavior is fixed and the console is clean.

#### 4.10. REFACTOR: if the fix needs cleanup, refactor with the test green and rerun it. The reproduction test stays as the regression guard for the bug.

## Verification

- [ ] Every new behavior has a corresponding test
- [ ] All tests pass with the repo's test command
- [ ] Bug fixes include a reproduction test that failed before the fix
- [ ] Test names describe the behavior being verified
- [ ] No tests were skipped or disabled
- [ ] Coverage hasn't decreased (if tracked)
- [ ] The references required by the steps taken were read

**Note:** Run each test command after a change that could affect the result. After a clean run, don't repeat the same command unless the code has changed since — re-running on unchanged code adds no confidence.
