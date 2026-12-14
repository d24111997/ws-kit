> Mẫu khi ghi `code-review-N.md` trong phiên Jack.

Phân loại mọi finding: **Critical** — phải sửa trước khi merge (lỗ hổng, mất dữ liệu, chức năng hỏng) · **Important** — nên sửa trước khi merge (thiếu test, abstraction sai, xử lý lỗi kém) · **Suggestion** — cân nhắc cải thiện (đặt tên, style, tối ưu tuỳ chọn).

## Review Summary

**Verdict:** Approve | Request changes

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
