---
name: factory-ori-check-manual-evidence
description: Kiểm bằng chứng mở thủ công một phiên Factory. Chỉ dùng khi người làm đã tự mở phiên. Không trả `session-verified`, không mở phiên, không ghi trạng thái.
---

# Skill: `factory-ori-check-manual-evidence`

## Khi dùng

Chỉ dùng khi người làm đã tự mở phiên ngoài bàn giao tự động. Dùng khi ORI cần kiểm bằng chứng do người làm cung cấp.

Không dùng cho phiên do Adapter mở. Không dùng khi Adapter đã trả `session-verified`.

Skill chỉ kiểm bằng chứng và báo kết quả. Không mở, resume hoặc thử lại phiên. Không ghi `factory-state.json`, `handover` hoặc `approvals`.

## Quy trình

1. Kiểm người làm đã cung cấp Session ID thật của phiên vừa mở. Không suy Session ID từ tiêu đề, log hay danh sách phiên.
2. Đối chiếu workspace trong bằng chứng với Stage Brief đã duyệt. Báo từng mục không khớp.
3. Kiểm người làm xác nhận prompt đã dùng khớp Stage Brief và hiển thị đúng `dispatch_ref`.

Không dùng API danh sách chung để thay bằng chứng. Skill này không bao giờ trả `session-verified`.

## Kết quả

| Trường hợp | Kết quả |
|---|---|
| Đủ ba bằng chứng | Báo "Đủ bằng chứng mở thủ công" kèm Session ID và workspace. Không sinh trạng thái khác. |
| Thiếu hoặc lệch bằng chứng | `manual-required` kèm danh sách mục chưa đạt. |
