---
name: factory-code-review-and-quality
description: Conducts multi-axis code review. Use before merging any change. Use when reviewing code written by yourself, another agent, or a human. Use when you need to assess code quality across multiple dimensions before it enters the main branch.
---

# Code Review and Quality

## Overview

Multi-dimensional code review with quality checks. Every change gets reviewed before merge — no exceptions. Review covers five axes: correctness, readability, architecture, security, and performance.

**The approval standard:** Approve a change when it definitely improves overall code health, even if it isn't perfect. Perfect code doesn't exist — the goal is continuous improvement. Don't block a change because it isn't exactly how you would have written it. If it improves the codebase and follows the project's conventions, approve it.

## When to Use

- Before merging any PR or change
- After completing a feature implementation
- When another agent or model produced code you need to evaluate
- When refactoring existing code
- After any bug fix (review both the fix and the regression test)

## The Five-Axis Review

Every review evaluates code across these dimensions:

### 1. Correctness

Does the code do what it claims to do?

- Does it match the spec or task requirements?
- Are edge cases handled (null, empty, boundary values)?
- Are error paths handled (not just the happy path)?
- Does it pass all tests? Are the tests actually testing the right things?
- Are there off-by-one errors, race conditions, or state inconsistencies?

### 2. Readability & Simplicity

Can another engineer (or agent) understand this code without the author explaining it?

- Are names descriptive and consistent with project conventions? (No `temp`, `data`, `result` without context)
- Is the control flow straightforward (avoid nested ternaries, deep callbacks)?
- Is the code organized logically (related code grouped, clear module boundaries)?
- Are there any "clever" tricks that should be simplified?
- **Could this be done in fewer lines?** (1000 lines where 100 suffice is a failure)
- **Are abstractions earning their complexity?** (Don't generalize until the third use case)
- Would comments help clarify non-obvious intent? (But don't comment obvious code.)
- Are there dead code artifacts: no-op variables (`_unused`), backwards-compat shims, or `// removed` comments?

### 3. Architecture

Does the change fit the system's design?

- Does it follow existing patterns or introduce a new one? If new, is it justified?
- Does it maintain clean module boundaries?
- Is there code duplication that should be shared?
- Are dependencies flowing in the right direction (no circular dependencies)?
- Is the abstraction level appropriate (not over-engineered, not too coupled)?
- Does an invariant that has to read other rows — does the parent still exist, is it in the same
  thread, how deep is the tree, what is the next number — live inside the aggregate's write
  function, in the same transaction, with the condition in the read itself? Reading in one call
  and writing in another leaves a gap: two concurrent requests both pass the check and both
  write. A constraint cannot read other rows, so nothing below will catch it — that gap is a
  finding.

#### Limits and allowed sets

For every length, size, count, depth, range, or closed set of allowed values that the change
touches, find three things: where it is **declared**, where it is **enforced**, and what
**unit** it is measured in. Then answer:

- **Declared once, with a name and a unit?** A second declaration — a literal, a new constant,
  or an equivalent expression (`n >= 262145` for `n > 262144`, `256*1024`) — is a finding.
- **Enforced in one place?** Two functions checking the same rule drift apart. One shared
  function, called from both write paths.
- **Not enforced in an adapter?** An HTTP handler, MCP tool handler, CLI, or UI must not decide
  a business limit. If it does, the write layer is missing it or the adapter is duplicating it —
  move it down.
- **Same unit and same definition?** Bytes, characters, code points, and grapheme clusters are
  four different limits; "trim" means different things in different languages and databases.
  Measuring one rule two ways is a bug.

Check the whole repository, not only the changed lines: search by name and by value, in both
spellings (`262144`, `262_144`), and include equivalent expressions. Two declarations mean two
places to change together. Keep them separate only when they are genuinely two different facts,
and tell the difference by asking: do they have to change together? would fixing one and
forgetting the other be a bug? do they differ in reader, protocol or format? Say the answer in
the report.

`0`, `1`, `2`, and protocol status codes need no name — unless they carry business meaning
(for example, "at least 2 approvers").

Severity: a violation inside the change is Fix Required; a pre-existing one elsewhere is a note
in the report, not a blocker — unless the change adds a third copy.

#### Closed sets and parse points

For every field whose valid values form a closed set — a status, kind, role, mode, state, or any
column with `CHECK (x IN (…))` — find where the raw value is **parsed** and what type crosses
into the interior. Then answer:

- **Parsed once, at each boundary?** Every entry point (HTTP handler, MCP tool, CLI, queue
  consumer, scheduler) parses at its own edge, through one shared function. A second hand-rolled
  `match` on the same literals is a finding.
- **What does the parse return?** A value that cannot hold an invalid state — enum, newtype with
  a private field, validated record. `fn check(x: &str) -> bool` or
  `fn check(x: &str) -> Result<(), _>` is a finding: it answers the question and throws the answer
  away, so the caller keeps the wide value.
- **Does anything downstream still take a raw string?** Walk boundary → storage: a signature
  taking `String`/`&str` for that field means the law is not applied, and the compiler is silent.
  That is the whole finding.
- **Does a filter take the raw value too?** A list/query parameter over the same field is another
  boundary: an invalid value must be rejected with the closed set named, not silently matched to
  nothing (an empty page reads as "there is no data").
- **Is a flag part of the set?** A boolean query or body field has three states — absent, true,
  false — and an invalid value must not collapse into either. `Option<String>` decoded with
  `matches!(…, Some("true") | Some("1"))` is a finding: the unknown value silently becomes
  `false`, so a typo reads as "the feature is off". Deserialize into the small type, or parse
  through one function that returns an error naming the accepted spellings. Absence is a
  default; an invalid value is a bug report.
- **Storage keeps its constraint.** The DB `CHECK` stays as the last net for values that bypass
  the app (scripts, migrations, restores) — and is never the only place the user learns the rule.
  If no constraint exists, the narrow type is the only net: say so in the report.
- **Normalisation has one definition.** A boundary that trims or case-folds forces the others to
  do the same, or the difference must be deliberate and written down. Two normalisations is two
  rules.

Severity: a wide type on a path that reaches storage is Fix Required inside the change; a
pre-existing one elsewhere is a note — unless the change adds a third variant of the same rule.

#### Layer boundaries

A layer boundary that matters is the one an **import** can cross, so check the imports, not the
intent.

- **Does the inner layer import the outer one?** The model/domain layer must not import the
  layer that performs I/O — no DB client, no HTTP framework, no transport runtime, and no
  `crate::db` / `crate::api` path. One `use` line is the whole violation.
- **Is the boundary stated as a rule or pinned by a test?** A convention decays silently; a
  structural test that walks the source files fails the moment someone adds the import. Write
  it once, next to the layer it guards.
- **Say what it does not cover.** A direct-import test does not catch the detour through a
  shared utility module. Name that gap in the test's own comment instead of implying coverage.

### 4. Security

For detailed security checks (secrets · authN · authZ · input · headers · CORS · data · dependency · error · OWASP Top 10), read `../factory-references/factory-code-review-security-checklist.md`.

Does the change introduce vulnerabilities?

- Is user input validated and sanitized?
- Are secrets kept out of code, logs, and version control?
- Is authentication/authorization checked where needed?
- Are SQL queries parameterized (no string concatenation)?
- Are outputs encoded to prevent XSS?
- Are dependencies from trusted sources with no known vulnerabilities?
- Is data from external sources (APIs, logs, user content, config files) treated as untrusted?
- Are external data flows validated at system boundaries before use in logic or rendering?
- Are the resource limits the client can move — request body size, page size, offset, timeout —
  declared by this app, not inherited from a framework or library default? A default is a
  decision nobody made: it changes with a dependency bump, and no test goes red.

### 5. Performance

Does the change introduce performance problems? Đo trước khi kết luận — Lighthouse / DevTools Performance panel, RUM (Web Vitals), DB query timing; không đoán.

**Ngân sách tham chiếu:** LCP ≤ 2.5s · INP ≤ 200ms · CLS ≤ 0.1 · JS bundle initial < 200KB gzip · API p95 < 200ms

- Any N+1 query patterns? (join/include thay vì query trong loop)
- Any unbounded loops or unconstrained data fetching? (mọi list endpoint có pagination)
- Any synchronous operations that should be async?
- Any unnecessary re-renders in UI components?
- Ảnh/bundle: format + kích thước hợp lý, không ship dependency lớn không dùng?
- Thiếu caching ở chỗ đọc lặp lại (HTTP cache, Redis, memo)?
- Any large objects created in hot paths?

## Change Sizing

Small, focused changes are easier to review, faster to merge, and safer to deploy. Target these sizes:

```
~100 lines changed   → Good. Reviewable in one sitting.
~300 lines changed   → Acceptable if it's a single logical change.
~1000 lines changed  → Too large. Split it.
```

**What counts as "one change":** A single self-contained modification that addresses one thing, includes related tests, and keeps the system functional after submission. One part of a feature — not the whole feature.

**Splitting strategies when a change is too large:**

| Strategy | How | When |
|----------|-----|------|
| **Stack** | Submit a small change, start the next one based on it | Sequential dependencies |
| **By file group** | Separate changes for groups needing different reviewers | Cross-cutting concerns |
| **Horizontal** | Create shared code/stubs first, then consumers | Layered architecture |
| **Vertical** | Break into smaller full-stack slices of the feature | Feature work |

**When large changes are acceptable:** Complete file deletions and automated refactoring where the reviewer only needs to verify intent, not every line.

**Separate refactoring from feature work.** A change that refactors existing code and adds new behavior is two changes — submit them separately. Small cleanups (variable renaming) can be included at reviewer discretion.

## Change Descriptions

Every change needs a description that stands alone in version control history.

**First line:** Short, imperative, standalone. "Delete the FizzBuzz RPC" not "Deleting the FizzBuzz RPC." Must be informative enough that someone searching history can understand the change without reading the diff.

**Body:** What is changing and why. Include context, decisions, and reasoning not visible in the code itself. Link to bug numbers, benchmark results, or design docs where relevant. Acknowledge approach shortcomings when they exist.

**Anti-patterns:** "Fix bug," "Fix build," "Add patch," "Moving code from A to B," "Phase 1," "Add convenience functions."

## Review Process

### Step 1: Understand the Context

Before looking at code, understand the intent:

```
- What is this change trying to accomplish?
- What spec or task does it implement?
- What is the expected behavior change?
```

### Step 2: Review the Tests First

Tests reveal intent and coverage:

```
- Do tests exist for the change?
- Do they test behavior (not implementation details)?
- Are edge cases covered?
- Do tests have descriptive names?
- Would the tests catch a regression if the code changed?
```

### Step 3: Review the Implementation

Walk through the code with the five axes in mind:

```
For each file changed:
1. Correctness: Does this code do what the test says it should?
2. Readability: Can I understand this without help?
3. Architecture: Does this fit the system?
4. Security: Any vulnerabilities?
5. Performance: Any bottlenecks?
```

### Step 4: Categorize Findings

Label every comment with its severity so the author knows what's required vs optional:

| Prefix | Meaning | Author Action |
|--------|---------|---------------|
| *(no prefix)* | Required change | Must address before merge |
| **Critical:** | Blocks merge | Security vulnerability, data loss, broken functionality |
| **Nit:** | Minor, optional | Author may ignore — formatting, style preferences |
| **Optional:** / **Consider:** | Suggestion | Worth considering but not required |
| **FYI** | Informational only | No action needed — context for future reference |

This prevents authors from treating all feedback as mandatory and wasting time on optional suggestions.

### Step 5: Verify the Verification

Check the author's verification story:

```
- What tests were run?
- Did the build pass?
- Was the change tested manually?
- Are there screenshots for UI changes?
- Is there a before/after comparison?
```

## Multi-Model Review Pattern

Use different models for different review perspectives:

```
Model A writes the code
    │
    ▼
Model B reviews for correctness and architecture
    │
    ▼
Model A addresses the feedback
    │
    ▼
Human makes the final call
```

This catches issues that a single model might miss — different models have different blind spots.

**Example prompt for a review agent:**
```
Review this code change for correctness, security, and adherence to
our project conventions. The spec says [X]. The change should [Y].
Flag any issues as Critical, Important, or Suggestion.
```

## Dead Code Hygiene

After any refactoring or implementation change, check for orphaned code:

1. Identify code that is now unreachable or unused
2. List it explicitly
3. **Ask before deleting:** "Should I remove these now-unused elements: [list]?"

Don't leave dead code lying around — it confuses future readers and agents. But don't silently delete things you're not sure about. When in doubt, ask.

```
DEAD CODE IDENTIFIED:
- formatLegacyDate() in src/utils/date.ts — replaced by formatDate()
- OldTaskCard component in src/components/ — replaced by TaskCard
- LEGACY_API_URL constant in src/config.ts — no remaining references
→ Safe to remove these?
```

## Review Speed

Slow reviews block entire teams. The cost of context-switching to review is less than the waiting cost imposed on others.

- **Respond within one business day** — this is the maximum, not the target
- **Ideal cadence:** Respond shortly after a review request arrives, unless deep in focused coding. A typical change should complete multiple review rounds in a single day
- **Prioritize fast individual responses** over quick final approval. Quick feedback reduces frustration even if multiple rounds are needed
- **Large changes:** Ask the author to split them rather than reviewing one massive changeset

## Handling Disagreements

When resolving review disputes, apply this hierarchy:

1. **Technical facts and data** override opinions and preferences
2. **Style guides** are the absolute authority on style matters
3. **Software design** must be evaluated on engineering principles, not personal preference
4. **Codebase consistency** is acceptable if it doesn't degrade overall health

**Don't accept "I'll clean it up later."** Experience shows deferred cleanup rarely happens. Require cleanup before submission unless it's a genuine emergency. If surrounding issues can't be addressed in this change, require filing a bug with self-assignment.

## Honesty in Review

When reviewing code — whether written by you, another agent, or a human:

- **Don't rubber-stamp.** "LGTM" without evidence of review helps no one.
- **Don't soften real issues.** "This might be a minor concern" when it's a bug that will hit production is dishonest.
- **Quantify problems when possible.** "This N+1 query will add ~50ms per item in the list" is better than "this could be slow."
- **Push back on approaches with clear problems.** Sycophancy is a failure mode in reviews. If the implementation has issues, say so directly and propose alternatives.
- **Accept override gracefully.** If the author has full context and disagrees, defer to their judgment. Comment on code, not people — reframe personal critiques to focus on the code itself.

## Dependency Discipline

Part of code review is dependency review:

**Before adding any dependency:**
1. Does the existing stack solve this? (Often it does.)
2. How large is the dependency? (Check bundle impact.)
3. Is it actively maintained? (Check last commit, open issues.)
4. Does it have known vulnerabilities? (`npm audit`)
5. What's the license? (Must be compatible with the project.)

**Rule:** Prefer standard library and existing utilities over new dependencies. Every dependency is a liability.

## The Review Checklist

```markdown
## Review: [PR/Change title]

### Context
- [ ] I understand what this change does and why

### Correctness
- [ ] Change matches spec/task requirements
- [ ] Edge cases handled
- [ ] Error paths handled
- [ ] Tests cover the change adequately

### Readability
- [ ] Names are clear and consistent
- [ ] Logic is straightforward
- [ ] No unnecessary complexity

### Architecture
- [ ] Follows existing patterns
- [ ] No unnecessary coupling or dependencies
- [ ] Appropriate abstraction level
- [ ] Each limit: declared once with a name and a unit, enforced in one place, adapter does not decide it
- [ ] Each closed-set field: parsed once per boundary (filters included) into a type that cannot hold an invalid value; nothing between boundary and storage takes a raw string
- [ ] Each flag (boolean query/body field): an unknown value is an error, not silently `false`; absent and invalid stay distinct
- [ ] Each layer boundary that matters: the inner layer imports nothing from the I/O layer, and a structural test pins it

### Security
- [ ] No secrets in code
- [ ] Input validated at boundaries
- [ ] No injection vulnerabilities
- [ ] Auth checks in place
- [ ] External data sources treated as untrusted

### Performance
- [ ] No N+1 patterns
- [ ] No unbounded operations
- [ ] Pagination on list endpoints

### Verification
- [ ] Tests pass
- [ ] Build succeeds
- [ ] Manual verification done (if applicable)

### Verdict
- [ ] **Approve** — Ready to merge
- [ ] **Request changes** — Issues must be addressed
```
## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "It works, that's good enough" | Working code that's unreadable, insecure, or architecturally wrong creates debt that compounds. |
| "I wrote it, so I know it's correct" | Authors are blind to their own assumptions. Every change benefits from another set of eyes. |
| "We'll clean it up later" | Later never comes. The review is the quality check — use it. Require cleanup before merge, not after. |
| "AI-generated code is probably fine" | AI code needs more scrutiny, not less. It's confident and plausible, even when wrong. |
| "The tests pass, so it's good" | Tests are necessary but not sufficient. They don't catch architecture problems, security issues, or readability concerns. |

## Red Flags

- PRs merged without any review
- Review that only checks if tests pass (ignoring other axes)
- "LGTM" without evidence of actual review
- Security-sensitive changes without security-focused review
- Large PRs that are "too big to review properly" (split them)
- No regression tests with bug fix PRs
- Review comments without severity labels — makes it unclear what's required vs optional
- Accepting "I'll fix it later" — it never happens

## Verification

After review is complete:

- [ ] All Critical issues are resolved
- [ ] All Important issues are resolved or explicitly deferred with justification
- [ ] Tests pass
- [ ] Build succeeds
- [ ] The verification story is documented (what changed, how it was verified)
