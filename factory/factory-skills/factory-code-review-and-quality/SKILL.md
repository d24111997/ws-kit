---
name: factory-code-review-and-quality
description: Conducts multi-axis code review. Use before merging any change. Use when reviewing code written by yourself, another agent, or a human. Use when you need to assess code quality across multiple dimensions before it enters the main branch.
---

# Skill: `factory-code-review-and-quality`

Multi-dimensional code review with quality checks. Every change gets reviewed before merge — no exceptions. Review covers five axes: correctness, readability, architecture, security, and performance.

**The approval standard:** Approve a change when it definitely improves overall code health, even if it isn't perfect. Perfect code doesn't exist — the goal is continuous improvement. Don't block a change because it isn't exactly how you would have written it. If it improves the codebase and follows the project's conventions, approve it.

## When to use

- Before merging any PR or change
- After completing a feature implementation
- When another agent or model produced code you need to evaluate
- When refactoring existing code
- After any bug fix (review both the fix and the regression test)

## References

- [Review Process](factory-references/factory-code-review-and-quality-review-process.md) — read before starting a review, for the process steps in detail and the finding severity labels.
- [The Five Axes](factory-references/factory-code-review-and-quality-five-axes.md) — read when reviewing the implementation axis by axis: correctness, readability, architecture, security, performance.
- [Security Checklist](factory-references/factory-code-review-security-checklist.md) — read for detailed security checks: secrets, authN, authZ, input, headers, CORS, data, dependency, error handling, OWASP Top 10.
- [Change Sizing and Descriptions](factory-references/factory-code-review-and-quality-change-sizing-and-descriptions.md) — read when judging the size of a change or checking its description.
- [Multi-Model Review Pattern](factory-references/factory-code-review-and-quality-multi-model-review.md) — read when setting up a review by another model or agent, with a human making the final call.
- [Dead Code Hygiene](factory-references/factory-code-review-and-quality-dead-code-hygiene.md) — read when the change refactors or replaces existing code.
- [Review Conduct](factory-references/factory-code-review-and-quality-review-conduct.md) — read when a review is slow, disputed, or the feedback needs pace and honesty guidance.
- [Dependency Discipline](factory-references/factory-code-review-and-quality-dependency-discipline.md) — read when the change adds a dependency.
- [Common Rationalizations and Red Flags](factory-references/factory-code-review-and-quality-rationalizations.md) — read when tempted to rubber-stamp a change, accept "it works" as enough, or defer cleanup to later.

## Input

- The change to review, with the spec or task it implements and the author's description of what changed and why.
- The author's verification story: what tests were run, whether the build passed, what was tested manually, and screenshots or before/after comparisons for UI changes.

## Output

- A review report with severity-labeled findings and a verdict: **Approve** or **Request changes**.

## How it works

### Step 1 — Understand the context and the change itself

#### 1.1. Read the change description and the linked spec or task, and identify what the change is trying to accomplish and the expected behavior change. Read [Review Process](factory-references/factory-code-review-and-quality-review-process.md) for the process steps in detail.

#### 1.2. Check the change size against the targets in [Change Sizing and Descriptions](factory-references/factory-code-review-and-quality-change-sizing-and-descriptions.md): ~100 lines is good, ~300 is acceptable as a single logical change, ~1000 is too large. If the change is too large, ask the author to split it rather than reviewing one massive changeset.

#### 1.3. Check that refactoring is separate from feature work. A change that refactors and adds new behavior is two changes — flag it as such.

#### 1.4. Check that the description stands alone: first line short, imperative, and standalone; body states what is changing and why, with context and decisions not visible in the code. Flag anti-pattern descriptions such as "Fix bug" or "Phase 1".

### Step 2 — Review the tests first

Tests reveal intent and coverage. Review them before the implementation.

#### 2.1. Confirm tests exist for the change.

#### 2.2. Confirm the tests test behavior, not implementation details, and cover edge cases.

#### 2.3. Confirm test names are descriptive.

#### 2.4. Confirm the tests would catch a regression if the code changed. For a bug fix, confirm a regression test covers the fix.

### Step 3 — Review the implementation, five axes per changed file

Walk each changed file through the five axes.

#### 3.1. Correctness: read [The Five Axes](factory-references/factory-code-review-and-quality-five-axes.md). Check the code does what the test and spec say it should — edge cases, error paths, tests testing the right things, off-by-one errors, race conditions, state inconsistencies.

#### 3.2. Readability and simplicity: same reference as 3.1. Check names, control flow, organization, "clever" tricks, whether it could be done in fewer lines, whether abstractions earn their complexity, comments on non-obvious intent, and dead code artifacts.

#### 3.3. Architecture: read [The Five Axes](factory-references/factory-code-review-and-quality-five-axes.md). Check fit with existing patterns and module boundaries, duplication, dependency direction, and abstraction level. When the change touches limits, closed-set fields, or layer boundaries, apply the checks in that reference — declared once with name and unit, parsed once per boundary into a type that cannot hold an invalid value, inner layer importing nothing from the I/O layer.

#### 3.4. Security: read the [Security Checklist](factory-references/factory-code-review-security-checklist.md). Check input is validated and sanitized, secrets stay out of code, logs, and version control, authentication and authorization are checked where needed, queries are parameterized, outputs are encoded against XSS, dependencies are trusted with no known vulnerabilities, external data is treated as untrusted and validated at system boundaries, and resource limits the client can move are declared by this app — not inherited from a framework or library default.

#### 3.5. Performance: read [The Five Axes](factory-references/factory-code-review-and-quality-five-axes.md). Measure before concluding — Lighthouse or DevTools Performance panel, RUM (Web Vitals), DB query timing; do not guess. Check N+1 patterns, unbounded fetching, synchronous operations that should be async, unnecessary re-renders, image and bundle size, missing caching, and large objects in hot paths, against the budget in the reference.

### Step 4 — Categorize findings and write the report

#### 4.1. Label every comment with its severity so the author knows what is required vs optional, per the table in [Review Process](factory-references/factory-code-review-and-quality-review-process.md): no prefix is required, **Critical:** blocks merge, **Nit:** is optional, **Optional:** / **Consider:** is a suggestion, **FYI** is informational only.

#### 4.2. Write the report following [Review Checklist template](assets/review-checklist-template.md), and give the verdict: **Approve** when the change is ready to merge, **Request changes** while issues must still be addressed. Do not approve code with an open Critical finding.

### Step 5 — Verify the verification

Check the author's verification story before approving.

#### 5.1. Confirm what tests were run and that the build passed.

#### 5.2. Confirm the change was tested manually where relevant, with screenshots for UI changes and a before/after comparison where the change is visual.

### Step 6 — Check dead code and dependencies

Skip a substep when the change does not trigger it.

#### 6.1. If the change refactors or replaces code, read [Dead Code Hygiene](factory-references/factory-code-review-and-quality-dead-code-hygiene.md): identify code that is now unreachable or unused, list it explicitly, and ask before deleting — do not silently delete code you are not sure about, and do not leave dead code lying around.

#### 6.2. If the change adds a dependency, read [Dependency Discipline](factory-references/factory-code-review-and-quality-dependency-discipline.md): check whether the existing stack solves it, its size and bundle impact, maintenance, known vulnerabilities, and license. Prefer the standard library and existing utilities.

## Verification

- [ ] All Critical issues are resolved
- [ ] All Important issues are resolved or explicitly deferred with justification
- [ ] Tests pass and the build succeeds
- [ ] The verification story is documented: what changed, and how it was verified
- [ ] Findings carry severity labels, and the verdict matches the findings — no Approve with an open Critical
- [ ] The references required by the steps taken were read
