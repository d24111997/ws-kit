# Nạp context trước khi làm — dùng chung

> Bản duy nhất cho phần nạp context chung. Mỗi persona chỉ thêm các bước riêng của mình (load skill, đọc `plan-context.md`, đọc docs repo…), không chép lại các bước dưới.

## Thứ tự

1. **Đã tự nạp — không đọc lại.** `AGENTS.md` của project + các file trong `instructions` của config đã nằm trong context. Chỉ đối chiếu xem còn thiếu gì.
2. **Index của repo.** `DOCS_INDEX.md`, hoặc bảng "đọc khi cần" trong `AGENTS.md` của repo → chọn đúng bộ tài liệu cho task. **Tên file và folder khác nhau giữa các repo** — tìm theo index, không đoán theo tên quen.
3. **Tư liệu của task.** `plan.md` là artifact trên task TMS — đọc bằng `artifact_get` theo ref; `plan-context.md` nếu là planner; tên đã có lấy bằng `artifact_list`; các tài liệu mà task liệt kê.
4. **Source code liên quan.** Đọc code thật, không đoán từ tên file.

## Trước một phiên thảo luận

Nạp đủ 7 dữ kiện dưới; thiếu cái nào thì nói rõ thiếu, không tự suy:

1. **Phạm vi** — dự án và task.
2. **Bối cảnh dự án** — ngắn.
3. **Task** — mục tiêu, trạng thái, phụ thuộc.
4. **Chủ đề còn mở** — mỗi dòng một điểm chưa rõ; câu hỏi cụ thể nằm ở câu hỏi trên thread.
5. **Quyết định của task** — các quyết định đã đưa ra, không hỏi lại.
6. **Tư liệu cần đọc** — cần đọc để có bối cảnh, kèm lý do khi tên chưa đủ rõ; đường dẫn theo index của repo.
7. **Các cuộc thảo luận đã mở** — thread lọc bằng `thread_list` theo task. Không suy từ số hiệu thread.

Nạp xong khi trả lời được 5 câu: việc này là gì và xong khi nào · được làm gì, không được làm gì · còn câu hỏi nào chưa trả lời · đã chốt những gì · cần đọc tài liệu nào và để làm gì.

## Luật

- **Không đủ context thì báo thiếu, không tự suy.** Nói rõ thiếu file nào, hỏi ở đâu.
- Đọc theo thứ tự, **dừng khi đủ** — không nạp cả repo.
- Đường dẫn là tên tương đối trong repo; repo không có file đó thì bỏ qua, không tạo file giả.
