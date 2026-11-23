---
name: discuss-continue-task
description: Tiếp tục thảo luận trên thread đang mở — phân loại phản hồi, khoá quyết định về task bằng `decision_record`, thêm cụm câu hỏi tiếp. Use when the user answers a question on the current TMS thread and the discussion continues there.
---

# Skill: `discuss-continue-task`

> Đây là **đường vào "tiếp cuộc đang mở"** của bộ máy `discuss-task`. Luật thảo luận, cách hỏi, cách ghi quyết định nằm ở skill `discuss-task`; hình dạng thread ở `discuss-open-thread`. Skill này chỉ quy định phần **xử lý phản hồi trên thread đang mở**.

## Khi dùng

Người làm đã trả lời một câu hỏi trên thread và cuộc tiếp tục trong thread đó (không mở thread mới).

## Bước 1 — Nạp

- Đọc `discuss-task` để lấy luật chung.
- Đọc **toàn bộ thread** đang mở bằng `thread_get` (phân trang `comments_limit`); không grep thay cho việc đọc.
- Đọc task **từ store**: `task_get` cho các mục cần — không kéo cả thân task; `decision_list` đọc theo trang khi nhiều quyết định.

## Bước 2 — Phân loại phản hồi và ghi quyết định về task

Theo `discuss-task` Bước 4: mỗi câu đã chốt gọi `decision_record` **kèm `thread=TH-<n>`** — store cấp `D-<k>`; sau đó `comment_set_status(<id>,"answered")` + một comment con ngắn `Đã chốt T-<n>/D-<k>`. Chủ đề mới thêm **một dòng** vào mục `Chủ đề còn mở` (không kèm câu hỏi, không kèm link) bằng `task_update` trên đúng mục đó; chủ đề đã rõ thì rút bằng cách xoá đúng nguyên văn dòng cũ. Không gửi lại cả thân task.

## Bước 3 — Ghi tiếp trên thread

- Đã chốt: `decision_record(thread=TH-<n>)` → `comment_set_status(<id>,"answered")` → comment con `Đã chốt T-<n>/D-<k>`.
- Hỏi ngược: comment con trả lời ngay dưới câu đó; câu vẫn `open`.
- Tiền đề sai: `comment_set_status(<id>,"dropped")` + comment con nói vì sao bỏ.
- Còn ambiguity → comment cấp 1 `## Cụm <N+1> — <nhánh>` + câu hỏi con (`kind="question"`, kèm `topic`).
- Câu chưa trả lời: giữ `open`, không tự đóng.

## Bước 4 — Kiểm

- [ ] Đã đọc toàn bộ thread (mọi comment, không grep); mọi comment của người làm đã được phân loại.
- [ ] Mỗi câu đã phân loại: `answered` có `D-<k>`, `dropped` có comment lý do, hoặc còn `open`.
- [ ] Quyết định đã khoá đã ghi về store (`decision_list` thấy `D-<k>`).
- [ ] Thread chỉ trỏ `T-<n>/D-<k>`, không chép nội dung quyết định.
- [ ] Câu treo còn `open` trên thread hoặc có comment làm rõ.
- [ ] Chat 1–2 dòng.

## Không được

- Mở thread mới (đó là việc của `discuss-next-task`).
- Sửa comment đã gửi.
- Tạo plan, sửa code, tự đổi status, tự đóng task.
