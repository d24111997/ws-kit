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

## Input

- The feature or change to implement, and the Task or plan breakdown for the work.
- The existing code and conventions of the repo, for slicing along its real paths.

## Output

- The implemented change, landed slice by slice — each increment tested, verified, and committed — in the repo of the project.

## How it works

1. **Read the slicing knowledge before writing code for the first slice.** You need this knowledge to slice the work thin, keep each slice simple and in scope, and keep every increment separately revertable. Do not write code for the first slice before the reading sub-bullets of this step. Code written without it tends to land as one large pass, with mixed concerns and no clean rollback point. Move to the next step when you have read the slicing knowledge in every sub-bullet of this step.
   - **Read [The Increment Cycle](factory-references/factory-incremental-implementation-cycle.md).**
   - **Read [Slicing Strategies](factory-references/factory-incremental-implementation-slicing.md).**
   - **Read [Simplicity First](factory-references/factory-incremental-implementation-simplicity.md) and [Scope Discipline](factory-references/factory-incremental-implementation-scope-discipline.md).**
   - **Read [Slice Rules](factory-references/factory-incremental-implementation-slice-rules.md).**
   - **Read [Common Rationalizations and Red Flags](factory-references/factory-incremental-implementation-rationalizations.md).**
2. **Slice the work.** Pick the slicing strategy by the situation; the slice order follows from it. Move to the next step when the slices are defined.
   - **Vertical slices by default.** One complete path through the stack per slice, each slice working end to end.
   - **Contract-first when backend and frontend need to develop in parallel.** Define the contract first, implement each side against it, then integrate.
   - **Risk-first when a piece is the riskiest or most uncertain.** Prove that piece in the first slice, before investing in the slices that depend on it.
3. **Run the cycle for each slice.**
   - **Implement the smallest complete piece of the slice.** Touch only what the slice requires.
   - **Test: run the test suite, or write a test if none exists.**
   - **Verify the slice works as expected.** Tests pass, build succeeds, manual check where relevant. After the increment, the project still builds and existing tests still pass.
   - **Commit the slice with a descriptive message.** One logical thing per commit — do not mix a refactor, a feature, and a config change in one commit.
   - **Move to the next slice — carry forward, don't restart.** Loop back to the Implement sub-bullet of this step.
4. **Direct another agent to implement a slice.** Skip this step when you implement the slice yourself.
   - **Read [Working with Agents](factory-references/factory-incremental-implementation-directing-agents.md).**
   - **State explicitly what is in scope and what is NOT in scope for this increment.** Tell the agent to run the tests and build after implementing.

## Verification

- [ ] Each increment does one thing and does it completely
- [ ] Each increment was individually tested and committed, with a descriptive message
- [ ] Existing tests still pass, and type checking and linting pass, under the repo's commands
- [ ] The new functionality works as expected
- [ ] The full test suite passes, the build is clean, and the feature works end to end as specified
- [ ] No uncommitted changes remain
- [ ] The references required by the steps taken were read

**Note:** Run each verification command after a change that could affect it. After a successful run, don't repeat the same command unless the code has changed since — re-running on unchanged code adds no information.
