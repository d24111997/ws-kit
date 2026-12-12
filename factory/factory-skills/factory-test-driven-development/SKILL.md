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

## Input

- The behavior to implement or bug to fix, and the Task or plan context for the work.
- Existing tests in the repo, for local patterns and tooling.

## Output

- Tests for the new or changed behavior, and implementation code that makes them pass, in the repo of the project.

## How it works

1. **Read the testing knowledge before writing any test.** You need this knowledge to know what a good test is, at which level to write it, and which traps to avoid. Do not write the first test before the reading sub-bullets of this step. A test written without it tends to test implementation details, sit at the wrong level, or prove nothing. Move to the next step when you have read the testing knowledge in every sub-bullet of this step.
   - **Read [The TDD Cycle](factory-references/factory-test-driven-development-cycle.md).**
   - **Read [Writing Good Tests](factory-references/factory-test-driven-development-writing-good-tests.md).**
   - **Read [The Test Pyramid](factory-references/factory-test-driven-development-pyramid.md) and [Testing — chiến lược và pattern](factory-references/factory-test-driven-development-testing.md).**
   - **Read [Test Anti-Patterns](factory-references/factory-test-driven-development-anti-patterns.md) and [Common Rationalizations and Red Flags](factory-references/factory-test-driven-development-rationalizations.md).**
   - **Read [Testing patterns](../../factory-references/factory-testing-patterns.md) when you need code examples for the repo's stack.**
2. **Pick the path by the kind of work.** Both paths run RED → GREEN → REFACTOR. What RED must prove differs between them. Move to the next step when the path is picked.
   - **New feature or new behavior: go to Step 3 below.**
   - **Bug fix: go to Step 4 below.**
3. **New feature: RED → GREEN → REFACTOR.**
   - **RED: write one failing test for the next behavior, at the smallest level that proves it.** Write one test, run it, move on — do not write a whole suite in one go.
   - **Run the test and confirm it fails because the behavior does not exist yet.** A test that passes immediately proves nothing — rewrite it.
   - **GREEN: write the minimum code to make the test pass.** Don't over-engineer.
   - **If the change runs in a browser:**
     - Read [Browser Testing with DevTools](factory-references/factory-test-driven-development-browser-testing.md).
     - Verify at runtime at the same time: the page behaves as expected and the console is clean. A green test alone is not proof for browser behavior.
   - **REFACTOR: with the test green, clean up the implementation without changing behavior.** Run the tests after every refactor step.
   - **Loop back to the RED sub-bullet of this step for the next behavior.**
4. **Bug fix (Prove-It): RED proves the bug, GREEN proves the fix.**
   - **Read [The Prove-It Pattern](factory-references/factory-test-driven-development-prove-it.md) before writing the reproduction test.**
   - **RED: write a test that reproduces the reported bug.** Do not start by fixing.
   - **Run the test on the current code and confirm it fails.** That failure proves the bug exists; without it, there is nothing proven to fix.
   - **Complex bug: spawn a subagent to write the reproduction test without knowledge of the fix.** Confirm the test fails in the RED sub-bullet above before fixing.
   - **If bug visible in a browser:**
     - Read [Browser Testing with DevTools](factory-references/factory-test-driven-development-browser-testing.md).
     - Reproduce the bug in the browser, and note the steps taken. The browser re-check sub-bullet at the end of this step re-checks the same steps.
   - **GREEN: implement the fix.**
   - **Rerun the reproduction test and confirm it passes.** That pass proves the fix works.
   - **Run the full test suite and check for regressions.**
   - **Bug visible in a browser: repeat the browser steps from the browser sub-bullets above, reload, and confirm the behavior is fixed and the console is clean.**
   - **REFACTOR: if the fix needs cleanup, refactor with the test green and rerun it.** The reproduction test stays as the regression guard for the bug.

## Verification

- [ ] Every new behavior has a corresponding test
- [ ] All tests pass with the repo's test command
- [ ] Bug fixes include a reproduction test that failed before the fix
- [ ] Test names describe the behavior being verified
- [ ] No tests were skipped or disabled
- [ ] Coverage hasn't decreased (if tracked)
- [ ] The references required by the steps taken were read

**Note:** Run each test command after a change that could affect the result. After a clean run, don't repeat the same command unless the code has changed since — re-running on unchanged code adds no confidence.
