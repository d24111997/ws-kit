# Nạp context trước khi làm — dùng chung

> File này là bản duy nhất cho phần nạp context chung. Mỗi persona chỉ thêm các bước riêng của vai mình (load skill, đọc `plan-context.md`, đọc vault…), không chép lại các bước dưới.

## Thứ tự

1. `AGENTS.md` + `docs/general/*.md` (nếu có) — context chung của project.
2. `docs/backend/ARCHITECTURE.md` — module structure, Dependency Rule.
3. `docs/backend/CODING_RULES.md` — conventions, typing, response contract.
4. `docs/backend/BOUNDARIES.md` — Always / Ask / Never.
5. `docs/backend/DATABASE_CODING_RULES.md` — DB naming, indexing, migrations (nếu task động đến DB).
6. `docs/testing/TESTING_GUIDE.md` — test conventions, Classicist/Mockist.
7. `plan.md` ở folder hiện tại — yêu cầu, ACs, file mapping, logic chi tiết.
8. Source code liên quan — đọc code thật, không đoán từ tên file.

## Trước một phiên thảo luận

Nạp đủ 7 dữ kiện dưới; thiếu cái nào thì nói rõ thiếu, không tự suy:

1. **Phạm vi** — dự án và task.
2. **Bối cảnh dự án** — ngắn.
3. **Task** — mục tiêu, trạng thái, phụ thuộc.
4. **Chủ đề còn mở** — mỗi dòng một điểm chưa rõ; câu hỏi cụ thể nằm trong cụm của file thảo luận hoặc trong câu hỏi của thread.
5. **Quyết định của task** — các quyết định đã đưa ra, không hỏi lại.
6. **Tư liệu cần đọc** — cần đọc để có bối cảnh, kèm lý do khi tên chưa đủ rõ.
7. **Các cuộc thảo luận đã mở** — file khai `**Task:** T-<n>` ở header, hoặc thread lọc bằng `thread_list` theo task. Không suy từ số hiệu hay đuôi `-t<n>`.

Nạp xong khi trả lời được 5 câu: việc này là gì và xong khi nào · được làm gì, không được làm gì · còn câu hỏi nào chưa trả lời · đã chốt những gì · cần đọc tài liệu nào và để làm gì.

## Luật

- **Không đủ context thì báo thiếu, không tự suy.** Nói rõ thiếu file nào, hỏi ở đâu.
- Đọc theo thứ tự, **dừng khi đủ** — không nạp cả repo.
- Đường dẫn là tên tương đối trong repo; repo không có file đó thì bỏ qua, không tạo file giả.
