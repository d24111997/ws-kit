# Ghi report lên task TMS

> **Phạm vi:** persona ngoài phiên Jack. Trong phiên Jack, hành động Ghi report trong Rules của `factory-jack` thắng file này.

> Dùng chung cho các report: `impl-review-*` · `code-review-*` · `security-audit-*` · `test-coverage-*`. Mỗi persona chỉ đổi `<prefix>` và format nội dung của mình.

## Cách ghi

1. Gọi `artifact_list` theo ref của task. Lấy mọi tên đã có.
2. Lọc tên dạng `<prefix>-<N>.md`. Số kế tiếp là số lớn nhất đã có cộng một. Chưa có tên nào cùng tiền tố thì số là một.
3. Gọi `artifact_put` với ref của task, tên `<prefix>-<N>.md`, nội dung là chuỗi markdown.

## Luật

- **Chỉ ghi đúng report của mình.** Không sửa source code, không sửa `plan.md`, không sửa report của persona khác.
- Không ghi đè: store append-only; vẫn phải tăng số, không ghi lại cùng tên để "sửa" bản cũ.
- Task chưa có artifact `plan.md` (kiểm bằng `artifact_list`) ⇒ dừng, báo người làm; không tự chọn chỗ khác.
- Report là artifact của task. Không tạo file trong code repo.
- Task cũ còn mục `## Thư mục artifact`: đọc `plan.md` và ghi report ở thư mục đó (tương thích ngược), không di trú.
