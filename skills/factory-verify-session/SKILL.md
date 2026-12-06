---
name: factory-verify-session
description: Đối soát độc lập một phiên Factory Z đã mở ngoài luồng tự động. Không mở phiên, không kiểm bằng chứng mở thủ công, không ghi trạng thái.
---

# Skill: `factory-verify-session`

## Khi dùng

Dùng khi cần đối soát độc lập một phiên đã mở cho đúng một lượt bàn giao.

Chỉ dùng khi Adapter chưa trả `session-verified` cho `dispatch_ref` đó. Nếu Adapter đã trả `session-verified`, dùng kết quả đó và không đối soát lại.

Skill này chỉ đọc và trả kết quả. Không mở, resume hoặc thử lại phiên. Không đọc transcript, messages hay output của tool. Không ghi `factory-state.md`, `Handover` hoặc `Gates`. Không đổi Route hoặc phạm vi.

## Quy trình

1. Xác định Stage Brief và `dispatch_ref` của lượt bàn giao cần đối soát. Không suy `dispatch_ref` từ tiêu đề phiên hoặc log.
2. Kiểm tra Adapter đã cấu hình có công bố đường `inspect` riêng cho phiên đã mở, chỉ đọc và được phép. Nếu không, dừng và giải thích lý do. Không gọi `open` và không tự tạo đường đọc khác.
3. Đọc metadata một lần theo đúng đường `inspect` đã khai. Áp dụng quy tắc `identify` và `inspect` trong [Factory harness](../../references/factory-harness.md#năng-lực-bắt-buộc). Không mở, resume hoặc thử lại phiên. Không đoán Session ID từ tiêu đề, log hoặc dòng đầu.
4. Đối chiếu Session ID, agent, workspace và dấu hiệu neo `dispatch_ref` với lượt bàn giao đã duyệt. Không suy agent, workspace hoặc title từ lệnh hay log.

## Kết quả trả về

| Trường hợp | Kết quả |
|---|---|
| Đúng một phiên khớp Session ID, agent, workspace và dấu hiệu neo | `session-verified` kèm Session ID |
| Thiếu Session ID chính xác, metadata không khớp hoặc không có đường đọc độc lập | `session-unverified` kèm lý do: thiếu, không khớp hoặc không đối soát độc lập được |
| Không phân biệt được phiên nào đúng | `dispatch-ambiguous` |
