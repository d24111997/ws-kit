---
title: "Luật cứng khi làm việc với TMS"
date: <YYYY-MM-DD>
last_updated: <YYYY-MM-DD>
type: guide
feature: tms
tags:
  - tms
  - must-read
---

# Luật cứng — TMS

> File này được nạp **sẵn** vào mọi phiên của project (`opencode.jsonc` → `instructions`), nên nó chỉ giữ phần phải có hiệu lực **trước** lời gọi tool đầu tiên.
> Cách dùng TMS đầy đủ — danh sách tool, đường vào, key, mã lỗi — ở `GET https://<tms-host>/guide` (công khai, markdown). Cách làm việc do agent + skill của `ws-kit` thực thi, không nằm trong guide.

## 1. Điều agent không được làm

- Tự chốt quyết định.
- Tự đóng câu hỏi.
- Tự đóng task.
- Tự tuyên bố đủ dữ kiện để bắt đầu.
- Tự thêm khái niệm hay luật vào mô hình.

`status` / `status_note` chỉ sửa khi người làm bảo.

## 2. Ghi ở đâu

| Việc | Chỗ ghi |
|---|---|
| Mục tiêu · phạm vi · phụ thuộc · chủ đề chưa rõ · đầu ra | task trong store: thân là `body_md`; sửa mục bằng `body_sections` (nhiều mục trong một lời gọi, một transaction), thay cả thân bằng `body_md` |
| Số hiệu task | store cấp qua `task_create` — không đánh tay |
| Quyết định | `decision_record`; số do store cấp; nội dung đã ban hành thì không sửa |
| Lý do quyết định · phương án đã loại · diễn biến hỏi–đáp | file thảo luận trong repo, hoặc thread của TMS |
| Trạng thái | task trong store: `status` + `status_note`, ghi qua `task_update` |

## 3. Luật ghi

- **Quyết định** đã ban hành thì không sửa nội dung; bị thay thì ghi thêm "đã bị thay bởi `T-<n>/D-<n>`". Không xoá quyết định.
- **Thảo luận** chỉ được thêm, không sửa phần đã viết. Lệch với quyết định thì quyết định đúng.
- **`status_note`** là câu về hiện tại (đang ở đâu · chờ ai · còn thiếu gì), không phải nhật ký tiến độ.
- **`Đầu ra`** là danh sách dòng có ô đánh dấu: `- [ ] <đường dẫn · PR · slide> — <cái gì>`; `[x]` chỉ khi đã kiểm thật.
- **Một lời gọi `task_update` sửa một trường**: đổi cả `status` lẫn một mục của thân thì phải hai lời gọi. Nhiều máy cùng ghi thì gửi `expected_updated_at` — lệch, store không ghi và báo lại.
- **Cha liệt kê task con**; con không khai cha.
