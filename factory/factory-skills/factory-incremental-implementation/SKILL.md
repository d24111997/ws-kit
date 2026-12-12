---
name: factory-incremental-implementation
description: Delivers changes incrementally. Use when implementing any feature or change that touches more than one file. Use when you're about to write a large amount of code at once, or when a task feels too big to land in one step.
---

# Skill: `factory-incremental-implementation`

Build in thin vertical slices — implement one piece, test it, verify it, then expand. Avoid implementing an entire feature in one pass. Each increment should leave the system in a working, testable state.

## When to use

- Implementing any multi-file change
- Building a new feature from a task breakdown
- Refactoring existing code
- Any time you're tempted to write more than ~100 lines before testing

**When NOT to use:** Single-file, single-function changes where the scope is already minimal.

## References

- [The Increment Cycle](factory-references/factory-incremental-implementation-cycle.md) — read when running a slice end to end, for the Implement → Test → Verify → Commit cycle.
- [Slicing Strategies](factory-references/factory-incremental-implementation-slicing.md) — read when breaking the work into slices, before writing code for the first slice.
- [Simplicity First](factory-references/factory-incremental-implementation-simplicity.md) — read before writing code for a slice.
- [Scope Discipline](factory-references/factory-incremental-implementation-scope-discipline.md) — read before writing code for a slice.
- [Slice Rules](factory-references/factory-incremental-implementation-slice-rules.md) — read when implementing a slice, for the rules that keep each increment separate, compilable, and revertable.
- [Working with Agents](factory-references/factory-incremental-implementation-directing-agents.md) — read when directing another agent to implement a slice.
- [Common Rationalizations and Red Flags](factory-references/factory-incremental-implementation-rationalizations.md) — read when tempted to test everything at the end, write the whole feature at once, or expand the scope mid-slice.

## Input

- The feature or change to implement, with the Task or plan breakdown given for the work.
- The existing code and conventions of the repo, to slice along its real paths.

## Output

- The implemented change, landed slice by slice — each increment tested, verified, and committed — in the repo of the project.

## How it works

### Step 1 — Read the slicing knowledge before writing code for the first slice

You need this knowledge to slice the work thin, keep each slice simple and in scope, and keep every increment separately revertable. Do not write code for the first slice before 1.1–1.5: code written without it tends to land as one large pass, with mixed concerns and no clean rollback point.

#### 1.1. Read [The Increment Cycle](factory-references/factory-incremental-implementation-cycle.md).

#### 1.2. Read [Slicing Strategies](factory-references/factory-incremental-implementation-slicing.md).

#### 1.3. Read [Simplicity First](factory-references/factory-incremental-implementation-simplicity.md) and [Scope Discipline](factory-references/factory-incremental-implementation-scope-discipline.md).

#### 1.4. Read [Slice Rules](factory-references/factory-incremental-implementation-slice-rules.md).

#### 1.5. Read [Common Rationalizations and Red Flags](factory-references/factory-incremental-implementation-rationalizations.md).

### Step 2 — Slice the work

Pick the slicing strategy by the situation; the slice order follows from it.

#### 2.1. Vertical slices by default: one complete path through the stack per slice, each slice working end to end.

#### 2.2. Contract-first when backend and frontend need to develop in parallel: define the contract first, implement each side against it, then integrate.

#### 2.3. Risk-first when a piece is the riskiest or most uncertain: prove that piece in the first slice, before investing in the slices that depend on it.

### Step 3 — Run the cycle for each slice

#### 3.1. Implement the smallest complete piece of the slice. Touch only what the slice requires.

#### 3.2. Test — run the test suite, or write a test if none exists.

#### 3.3. Verify the slice works as expected: tests pass, build succeeds, manual check where relevant. After the increment, the project still builds and existing tests still pass.

#### 3.4. Commit the slice with a descriptive message. One logical thing per commit — do not mix a refactor, a feature, and a config change in one commit.

#### 3.5. Move to the next slice — carry forward, don't restart. Loop back to 3.1.

### Step 4 — Direct another agent to implement a slice

Skip this step when you implement the slice yourself.

#### 4.1. Read [Working with Agents](factory-references/factory-incremental-implementation-directing-agents.md).

#### 4.2. State explicitly what is in scope and what is NOT in scope for this increment, and tell the agent to run the tests and build after implementing.

## Verification

- [ ] Each increment does one thing and does it completely
- [ ] Each increment was individually tested and committed, with a descriptive message
- [ ] Existing tests still pass, and type checking and linting pass, under the repo's commands
- [ ] The new functionality works as expected
- [ ] The full test suite passes, the build is clean, and the feature works end to end as specified
- [ ] No uncommitted changes remain
- [ ] The references required by the steps taken were read

**Note:** Run each verification command after a change that could affect it. After a successful run, don't repeat the same command unless the code has changed since — re-running on unchanged code adds no information.
