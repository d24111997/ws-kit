---
name: discuss-next-task
description: Mở một cuộc thảo luận mới cho task — đọc phản hồi ở thread trước, ghi quyết định về task bằng `decision_record`, tạo thread mới theo hình dạng ở `discuss-open-thread`. Use when the user answers on a TMS thread and the discussion moves to a new thread.
---

# Skill: `discuss-next-task`

> Đây là **đường vào "mở cuộc mới"** của bộ máy `discuss-task`. Luật thảo luận, cách hỏi, cách ghi quyết định nằm ở skill `discuss-task`; hình dạng thread ở `discuss-open-thread`. Skill này chỉ quy định phần **mở thread**.

## Khi dùng

Người làm đã trả lời trên thread hiện tại và cuộc chuyển sang thread mới (không tiếp trong thread đang mở).

## Bước 1 — Nạp

- Đọc `discuss-task` để lấy luật chung (Nguyên tắc · Bước 3 · Bước 4 · Không được).
- Đọc **toàn bộ thread** trước bằng `thread_get`; không grep thay cho việc đọc.
- Đọc task **từ store**: `task_get` cho các mục cần — không kéo cả thân task; `decision_list` đọc theo trang khi nhiều quyết định.

## Bước 2 — Phân loại phản hồi và ghi quyết định về task

Theo `discuss-task` Bước 4: mỗi câu đã chốt gọi `decision_record` **kèm `thread=TH-<n>`** — store cấp `D-<k>`; sau đó `comment_set_status(<id>,"answered")` + comment con `Đã chốt T-<n>/D-<k>`. Chủ đề mới thêm **một dòng** vào mục `Chủ đề còn mở` (không kèm câu hỏi, không kèm link) bằng `task_update` trên đúng mục đó; chủ đề đã rõ thì rút bằng cách xoá đúng nguyên văn dòng cũ. Không gửi lại cả thân task.

## Bước 3 — Tạo thread mới

- `thread_create(title, tasks=[T-<n>])` → nhận `TH-<m>`; title theo mẫu `<T-n> — <chủ đề ngắn>: <vế 1>, <vế 2>, …`.
- Comment cấp 1 đầu tiên: **Nối tiếp** — phản hồi đã nhận ở thread trước (trích ngắn) · danh sách `T-<n>/D-<k>` đã khoá · chỗ còn treo · lý do mở thread.
- Comment kế: **Trả lời câu hỏi ở thread trước** — câu người làm hỏi ngược, chép nguyên văn + đáp án, đặt ngay sau Nối tiếp.
- Câu chưa trả lời ở thread trước: nêu lại nguyên câu, để `open` ở thread mới hoặc trỏ về `TH-<n>` cũ — không tự đóng.
- Cụm câu hỏi tiếp theo dựng theo `discuss-open-thread` Bước 5.
- Không chép nội dung quyết định sang thread mới.

## Bước 4 — Cập nhật task

- Không sửa mục `Thảo luận` của task; thread mới khai `tasks` đúng task.
- Không đổi `status` của task (chỉ `task_update` khi người làm bảo).

## Bước 5 — Kiểm

- [ ] Đã đọc toàn bộ thread trước (mọi comment, không grep); mọi comment của người làm đã được phân loại.
- [ ] Mỗi câu đã phân loại: `answered` có `D-<k>`, `dropped` có comment lý do, hoặc còn `open`.
- [ ] Quyết định đã khoá đã ghi về store (`decision_list` thấy `D-<k>`).
- [ ] Thread mới chỉ trỏ `T-<n>/D-<k>`, không chép nội dung quyết định.
- [ ] Thread mới có `tasks` đúng task; dòng `## Thảo luận` trong task không đổi.
- [ ] Tiêu đề đúng mẫu `<T-n> — …`; `topic` nhất quán với thread trước nếu cùng cuộc.
- [ ] Chat 1–2 dòng.

## Không được

- Sửa comment của thread cũ.
- Tự mở thread mới khi người làm chọn tiếp trong thread đang mở.
- Tạo plan, sửa code, tự đổi status, tự đóng task.
