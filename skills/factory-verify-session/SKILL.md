---
name: factory-verify-session
description: Verify a Factory Z Session — xác minh phiên đã mở đúng dispatch_ref, agent/workspace và stage brief; trả verified/unverified/ambiguous; không mở/retry/resume phiên, không ghi state/gates.
---

# Skill: `factory-verify-session`

## Khi dùng

Dùng khi cần xác minh một phiên **đã mở** cho một dispatch. Không dùng để mở phiên; việc mở/ghi state thuộc `factory-handoff`.

Nếu adapter đã trả `session-verified` cho đúng dispatch, dùng nguyên kết quả đó — không cần gọi skill này. Trong automatic handoff, verification là phần **bên trong** adapter trước khi trả về Ô, không phải bước gọi skill sau khi đã nhận ID.

## Tiêu chí xác minh

- **ID exact, đúng một.** Chỉ chấp nhận ID harness trả exact, singular và nonempty; cấm đoán từ dòng đầu/dòng mới nhất, title, log hay lịch sử. Pattern do adapter khai; ngoài pattern → `session-unverified`.
- **Bằng chứng gắn dispatch này.** So metadata với stage brief và `dispatch_ref` đang dispatch: session id exact, agent/workspace đã duyệt, dấu hiệu neo `dispatch_ref` do adapter khai. Không suy agent/workspace/title từ lệnh/log.
- **Inspect tối đa một lần, read-only.** Không đọc transcript, messages hay tool output; không gọi inspect lần hai.
- **Kết quả canonical:** `session-verified`, `session-unverified` hoặc `dispatch-ambiguous`. Thiếu, lệch hoặc không phân biệt được → unverified/ambiguous; không claim.
- **Không mở, không retry, không resume phiên; không ghi state/gates.**

## Hai đường xác minh

1. **Bên trong adapter, trước khi trả về** — adapter có thể dùng nhiều subcall nội bộ; verification phải xong trước khi trả `session-verified`. Đây là đường automatic handoff.
2. **Độc lập, khi cần kiểm một phiên đã mở ngoài automatic handoff** — chỉ adapter hiện có được inspect **đúng một lần** nếu được phép và khả dụng; nếu không, fail closed (`session-unverified`/`manual-required`), không tự tạo đường inspect khác. Đây **không** phải bước verify thứ hai sau khi Ô đã nhận ID trong automatic handoff.

## Bằng chứng manual

- Bằng chứng do người làm cung cấp: **session ID thật**, **workspace đúng**, và **người làm xác nhận prompt đã dán khớp stage brief** (hiển thị `dispatch_ref`).
- Đây **không** phải automatic verified; không áp một API danh sách chung. Thiếu bằng chứng → `manual-required`, không ghi `Gates`.

## Không làm

- ❌ Mở phiên, retry, resume hay mở phiên thứ hai.
- ❌ Ghi `factory-state.md`, `Handover`, `Gates` hoặc đổi route/scope.
- ❌ Đọc transcript/messages/tool output của phiên.
