---
name: factory-ori-verify-session
description: Đối soát độc lập một phiên Factory đã mở ngoài luồng tự động. Không mở phiên, không kiểm bằng chứng mở thủ công, không ghi trạng thái.
---

# Skill: `factory-ori-verify-session`

## Khi dùng

Dùng khi cần đối soát độc lập một phiên đã mở cho đúng một lượt bàn giao.

Chỉ dùng khi Adapter chưa trả `session-verified` cho `dispatch_ref` đó. Nếu Adapter đã trả, dùng kết quả đó và không đối soát lại.

Skill chỉ đọc và trả kết quả. Không mở, resume hoặc thử lại phiên. Không đọc transcript, messages hay output của tool. Không ghi `factory-state.json`, `handover` hoặc `approvals`. Không đổi route hay phạm vi.

## Quy trình

1. Xác định Stage Brief và `dispatch_ref` của lượt cần đối soát. Không suy `dispatch_ref` từ tiêu đề phiên hoặc log.
2. Kiểm Adapter có đường `inspect` riêng cho phiên đã mở, chỉ đọc và được phép. Không có thì dừng và giải thích. Không gọi `open`. Không tự tạo đường đọc khác.
3. Đọc metadata một lần theo đúng đường `inspect`. Áp dụng `identify` và `inspect` trong [Factory harness](../../factory-references/factory-harness.md). Không đoán Session ID từ tiêu đề, log hoặc dòng đầu.
4. Đối chiếu Session ID, agent, workspace và dấu hiệu neo `dispatch_ref` với lượt bàn giao đã duyệt. Không suy agent, workspace hay title từ lệnh hoặc log.

## Kết quả

| Trường hợp | Kết quả |
|---|---|
| Đúng một phiên khớp Session ID, agent, workspace và dấu hiệu neo | `session-verified` kèm Session ID |
| Thiếu Session ID chính xác, metadata lệch hoặc không có đường đọc độc lập | `session-unverified` kèm lý do |
| Không phân biệt được phiên nào đúng | `dispatch-ambiguous` |
