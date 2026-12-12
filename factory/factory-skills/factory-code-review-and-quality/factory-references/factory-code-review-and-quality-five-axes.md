# The Five Axes

> Read when reviewing the implementation axis by axis: correctness, readability, architecture, security, performance. Read with skill `factory-code-review-and-quality`.

## 1. Correctness

Does the code do what it claims to do?

- Does it match the spec or task requirements?
- Are edge cases handled (null, empty, boundary values)?
- Are error paths handled (not just the happy path)?
- Does it pass all tests? Are the tests actually testing the right things?
- Are there off-by-one errors, race conditions, or state inconsistencies?

## 2. Readability & Simplicity

Can another engineer (or agent) understand this code without the author explaining it?

- Are names descriptive and consistent with project conventions? (No `temp`, `data`, `result` without context)
- Is the control flow straightforward (avoid nested ternaries, deep callbacks)?
- Is the code organized logically (related code grouped, clear module boundaries)?
- Are there any "clever" tricks that should be simplified?
- **Could this be done in fewer lines?** (1000 lines where 100 suffice is a failure)
- **Are abstractions earning their complexity?** (Don't generalize until the third use case)
- Would comments help clarify non-obvious intent? (But don't comment obvious code.)
- Are there dead code artifacts: no-op variables (`_unused`), backwards-compat shims, or `// removed` comments?

## 3. Architecture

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

### Limits and allowed sets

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

### Closed sets and parse points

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

### Layer boundaries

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

## 4. Security

For detailed security checks (secrets · authN · authZ · input · headers · CORS · data · dependency · error · OWASP Top 10), read `factory-code-review-security-checklist.md`.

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

## 5. Performance

Does the change introduce performance problems? Đo trước khi kết luận — Lighthouse / DevTools Performance panel, RUM (Web Vitals), DB query timing; không đoán.

**Ngân sách tham chiếu:** LCP ≤ 2.5s · INP ≤ 200ms · CLS ≤ 0.1 · JS bundle initial < 200KB gzip · API p95 < 200ms

- Any N+1 query patterns? (join/include thay vì query trong loop)
- Any unbounded loops or unconstrained data fetching? (mọi list endpoint có pagination)
- Any synchronous operations that should be async?
- Any unnecessary re-renders in UI components?
- Ảnh/bundle: format + kích thước hợp lý, không ship dependency lớn không dùng?
- Thiếu caching ở chỗ đọc lặp lại (HTTP cache, Redis, memo)?
- Any large objects created in hot paths?
