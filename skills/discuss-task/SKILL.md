---
name: discuss-task
description: Thảo luận có cấu trúc gắn với task của workspace — đọc task từ store TMS (MCP `task_get` · `decision_list`), dựng thread + câu hỏi trên TMS, khoá quyết định về task bằng `decision_record`. Use when a task needs clarification, when stress-testing a decision, or when the user answers a question on a TMS thread and the discussion must continue.
---

# Skill: `discuss-task`

> Dữ kiện phải nạp trước phiên: `references/context-loading.md` § "Trước một phiên thảo luận". Cách dùng TMS — tool, đường vào, key, mã lỗi — ở guide của TMS (`GET https://<tms-host>/guide`).

## Nguyên tắc

1. **Thảo luận trên thread TMS** Chat chỉ 1–2 dòng: thread nào, cụm nào đang mở.
2. **Quyết định thuộc về task.** Thảo luận giữ *vì sao* và *phương án đã loại*; điều đã chốt ghi về task bằng `decision_record` (store cấp `D-<n>`, `D-1`, `D-2`…).
3. **Chỉ thêm.** Không sửa comment đã gửi; lệch với quyết định thì quyết định đúng.
4. **Đọc toàn bộ trước khi xử lý.** Trước khi phân loại phản hồi, đọc **toàn bộ comment của thread** (`thread_get`, phân trang theo `comments_limit`) theo thứ tự `id`; grep không thay được việc đọc. Mọi comment của người làm — kể cả comment không trả lời câu nào — đều phải được phân loại: trả lời · câu hỏi ngược · ghi chú.
5. **Phương án đánh chữ in hoa `A · B · C · D`.** Người làm trả lời bằng chữ in hoa trong comment trả lời câu hỏi.
6. Agent **không** tự chốt quyết định, không tự đóng câu hỏi, không tự đóng task, không tự thêm khái niệm hay luật vào mô hình.

## Bước 1 — Nạp dữ kiện (không nạp cả repo)

Đọc theo thứ tự, dừng khi đủ:

1. Task `T-<n>` **từ store TMS**: `task_get` cho các mục cần (mục tiêu · phạm vi · chủ đề còn mở) — đọc theo mục, không kéo cả thân task; `decision_list` cho quyết định đã ban hành, đọc theo trang khi task nhiều quyết định.
2. `references/context-loading.md` § "Trước một phiên thảo luận" — dữ kiện phải có trước khi mở cụm.
3. Chỉ những tư liệu task liệt kê, và chỉ phần cần cho chủ đề đang hỏi.

Task chưa có trong store → dừng và báo người làm; không tự tạo task (chỉ `task_create` khi người làm bảo).

## Bước 2 — Xác định chỗ ghi

| Tình huống | Làm gì |
|---|---|
| Task chưa có cuộc thảo luận | `thread_create(title, tasks=[T-<n>])` → dựng khung theo `discuss-open-thread` |
| Người làm trả lời trên thread đang mở | `discuss-continue-task` — phân loại (Bước 4), chốt bằng `decision_record` + `comment_set_status` |
| Cần mở cuộc mới cho cùng task | `discuss-next-task` — `thread_create` mới, mở đầu bằng comment **Nối tiếp** |
| Không rõ ý người làm | Hỏi đúng một câu: tiếp thread này hay mở thread mới |

Hai đường vào: `discuss-continue-task` (tiếp thread đang mở) và `discuss-next-task` (mở thread mới).
File `discuss-<N>-t<n>.md` là dạng cũ: gặp trong repo cũ thì coi là **artifact lịch sử, không ghi thêm vào**.

## Bước 3 — Viết câu hỏi theo cụm

Mỗi cụm:

1. Nêu dữ kiện đã biết — không hỏi lại điều trả lời được bằng code/tài liệu.
2. Phân tích kỹ thuật nếu tự trả lời được.
3. Câu hỏi: phạm vi chạm tới · phương án `A/B/C/D` kèm hệ quả · **đề xuất** kèm lý do. Nhãn do **server** cấp (`cluster_no`.`question_no`, hoặc `Câu <n>` khi câu không thuộc cụm) — không tự đánh số, không viết nhãn vào thân.

Câu trong cùng cụm phải độc lập nhau; câu phụ thuộc → cụm sau.

## Bước 4 — Xử lý phản hồi

Phân loại trước khi ghi:

| Loại | Dấu hiệu | Làm gì |
|---|---|---|
| Đã chốt | Chọn `A/B/C…` hoặc nêu một giá trị cụ thể | `decision_record` (kèm `thread=TH-<n>`) → `comment_set_status(<id>,"answered")` → comment con ngắn `Đã chốt T-<n>/D-<k>` |
| Hỏi ngược | Hỏi lại, xin ý kiến, "nên kiểu nào" | Trả lời bằng comment con của chính câu đó; **không** tính là chốt; câu vẫn `open`; nêu lại phương án để người làm chọn |
| Chưa rõ | Trả lời lệch phạm vi câu hỏi | Ghi nhận nguyên văn + một câu hỏi làm rõ, cùng cụm |
| Câu hỏi xen giữa | Comment của người làm không trả lời câu nào, chỉ có ý hỏi | Trả lời bằng comment con ngay dưới comment đó; nếu thuộc thread cũ thì trả lời ở comment **Trả lời câu hỏi ở thread trước** của thread mới |
| Ghi chú | Comment của người làm là nhận xét/bổ sung | Ghi nhận; không suy thành phương án |
| Không trả lời | Câu không có comment trả lời và không phải ghi chú | Giữ `open` trên thread |

Không suy diễn phương án khi người làm chỉ nhận xét.

## Bước 5 — Khoá cụm, ghi về task, đồng bộ chủ đề

- **Chủ đề mới**: cuộc mở ra một điểm chưa rõ chưa có trong mục `Chủ đề còn mở` → thêm **một dòng chủ đề** (bằng lời; không câu hỏi, không link tới thread) ngay khi mở cụm, ghi bằng `task_update` trên đúng mục đó — không gửi lại cả thân task.
- **Chủ đề đã rõ** thì rút khỏi mục `Chủ đề còn mở` — cũng bằng `task_update`, xoá đúng nguyên văn dòng cũ (dòng không khớp hoặc khớp nhiều dòng là lỗi); dấu vết nằm ở `D-<k>` và ở comment chốt trên thread.
- **Câu hỏi** ở lại trong cụm của thread (comment `kind="question"`, `status` = `open`/`answered`/`dropped`) — không chép câu hỏi vào task.

- Khoá cụm → gọi **ngay** `decision_record` với một câu thi hành được, nguồn là `TH-<n>` + nhãn câu hỏi **đọc từ `thread_get` sau khi ghi** (số cụm do server cấp — không tự đánh số). Store cấp `D-<n>`, không đánh tay, không dùng lại số. Ghi xong: `comment_set_status(<id>,"answered")` + một comment con ngắn `Đã chốt T-<n>/D-<k>`.
- Thread **chỉ trỏ** `T-<n>/D-<k>`, không chép nội dung quyết định.
- Không tự đổi `status` của task; chỉ gọi `task_update` khi người làm bảo.

## Bước 6 — Đóng cuộc

Chỉ đóng khi checklist sau đủ:

- đã đọc toàn bộ thread; mọi comment của người làm đã được phân loại;
- mọi câu trong cụm đã phân loại: `answered` có `D-<k>`, `dropped` có comment lý do, hoặc còn `open`;
- quyết định đã khoá đã ghi về store (`decision_list` thấy đủ `D-<k>`);
- thread có `tasks` đúng task và title nêu chủ đề;
- danh sách `T-<n>/D-<k>` trên thread khớp `decision_list` của task;
- câu hỏi còn mở nằm trên thread với `status=open`.

Đóng xong: `"Tôi đã hết câu hỏi, chờ bạn xác nhận kết thúc thảo luận"` rồi im lặng.

## Không được

- Thay việc đọc toàn bộ thread bằng grep hoặc trích dòng.
- Tạo plan, sửa code, hoặc gọi `task_update` ngoài ba việc: trạng thái · ghi chú trạng thái · nội dung task — khi người làm chưa bảo.
- Tự đổi `status`, tự đóng task, tự đóng câu hỏi.
- Tự tạo task con hoặc task mới.
- Ghi quyết định chỉ trên thread mà không gọi `decision_record`.
- Hỏi từng câu trong chat rồi chép vào thread.
