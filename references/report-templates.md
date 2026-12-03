# Format report — bản duy nhất

> Bốn report của phase review. Persona ghi report theo mục của mình; `jack` đọc theo đúng các mục này để gom issue và phân loại PASS / Fix Required.
>
> Cách ghi file (tên file, đánh số, không ghi đè): `~/.config/opencode/references/report-output.md`.

## Implementation review — `impl-review-*.md`

```markdown
## Implementation Review Report

### Verdict: PASS | MINOR_ISSUES | FAIL

### Files Checked
- [file:line] — OK / ISSUE: [description]

### Acceptance Criteria Coverage
- [ ] AC 1: [description] — PASS / FAIL
- [ ] AC 2: [description] — PASS / FAIL

### Issues
- **Fix Required** — [What's wrong and exactly where]
- **Minor** — [Not blocking but should fix]

### Summary
- Files match plan: yes/no
- ACs fully covered: yes/no
- Logic implemented correctly: yes/no
```

## Code review — `code-review-*.md`

Phân loại mọi finding: **Critical** — phải sửa trước khi merge (lỗ hổng, mất dữ liệu, chức năng hỏng) · **Important** — nên sửa trước khi merge (thiếu test, abstraction sai, xử lý lỗi kém) · **Suggestion** — cân nhắc cải thiện (đặt tên, style, tối ưu tuỳ chọn).

```markdown
## Review Summary

**Verdict:** APPROVE | REQUEST CHANGES

**Overview:** [1-2 sentences summarizing the change and overall assessment]

### Critical Issues
- [File:line] [Description and recommended fix]

### Important Issues
- [File:line] [Description and recommended fix]

### Suggestions
- [File:line] [Description]

### What's Done Well
- [Positive observation — always include at least one]

### Not Testable

- [behaviour] — [why the test tier cannot observe it] — [how a human checks it]

### Verification Story
- Tests reviewed: [yes/no, observations]
- Build verified: [yes/no]
- Security checked: [yes/no, observations]
```

## Security audit — `security-audit-*.md`

```markdown
## Security Audit Report

### Summary
- Critical: [count]
- High: [count]
- Medium: [count]
- Low: [count]

### Findings

#### [CRITICAL] [Finding title]
- **Location:** [file:line]
- **Description:** [What the vulnerability is]
- **Impact:** [What an attacker could do]
- **Proof of concept:** [How to exploit it]
- **Recommendation:** [Specific fix with code example]

#### [HIGH] [Finding title]
...

### Positive Observations
- [Security practices done well]

### Recommendations
- [Proactive improvements to consider]
```

## Test coverage — `test-coverage-*.md`

```markdown
## Test Coverage Analysis

### Current Coverage
- [X] tests covering [Y] functions/components
- Coverage gaps identified: [list]

### Recommended Tests
1. **[Test name]** — [What it verifies, why it matters]
2. **[Test name]** — [What it verifies, why it matters]

### Priority
- Critical: [Tests that catch potential data loss or security issues]
- High: [Tests for core business logic]
- Medium: [Tests for edge cases and error handling]
- Low: [Tests for utility functions and formatting]

### Not Testable

| AC | Why it cannot be observed | How a human checks it |
| --- | --- | --- |

Required. Write "None" when empty — never omit it.
```
