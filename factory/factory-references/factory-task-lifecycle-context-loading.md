# Nạp context trước khi làm

> **Phạm vi: dùng trong skill `factory-task-lifecycle` và các agent chuyên gia của Jack. Tên gọi và phạm vi chốt ở T-271; nội dung rà soát ở T-270 cùng chủ sở hữu.**

> Bản duy nhất cho phần nạp context chung của Factory. Mỗi persona thêm bước riêng của mình.

## Thứ tự

1. **Đã tự nạp.** Hướng dẫn của repo và file trong `instructions` của profile đã có trong context. Chỉ đối chiếu xem còn thiếu gì.
2. **Index của repo.** Đọc `DOCS_INDEX.md`, hoặc bảng "đọc khi cần" trong file hướng dẫn của repo. Tên file khác nhau giữa các repo. Tìm theo index, không đoán theo tên quen.
3. **Tư liệu của order.** `direction.json`, `order-<id>.json`, `direction.md`, `plan.md` và artifact trong `artifact_root`. `direction.md` và view Markdown chỉ để người đọc.
4. **Source code liên quan.** Đọc code thật, không đoán từ tên file.

## Trước một phiên thảo luận

Nạp đủ 5 dữ kiện. Thiếu cái nào thì nói rõ thiếu, không tự suy:

1. **Phạm vi:** order và stage.
2. **Bối cảnh:** repo, mục tiêu, ràng buộc.
3. **Trạng thái:** `factory-state.json`, stage hiện tại, phụ thuộc.
4. **Quyết định đã chốt:** `direction.json` (route, approvers, approval) và `factory-state.json` (approvals, changes). Không hỏi lại.
5. **Tài liệu cần đọc:** theo index của repo, kèm lý do.

Nạp xong khi trả lời được: việc này là gì và xong khi nào; được làm gì, không được làm gì; còn câu hỏi nào; đã chốt gì; cần đọc gì.

## Luật

- Không đủ context thì báo thiếu, không tự suy.
- Đọc theo thứ tự và dừng khi đủ. Không nạp cả repo.
- Đường dẫn tương đối trong repo. Repo không có file thì bỏ qua, không tạo file giả.
- Không dùng file hướng dẫn toàn cục của máy làm nguồn cho gói.
