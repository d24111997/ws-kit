# Ghi report trong phiên Jack

> Chủ sở hữu: các agent soát trong phiên Jack dùng chung theo skill `factory-jack-implement-task`. Mỗi persona chỉ đổi prefix và nội dung.

> Dùng cho `impl-review-*`, `code-review-*`, `security-audit-*`, `test-coverage-*`.

## Cách ghi

Ghi report vào cùng chỗ với `plan.md` mà Jack đưa đường dẫn trong prompt. Tên file là `<prefix>-<N>.md`, với `<N>` là số tiếp theo sau các report cùng prefix đã có ở chỗ đó: chưa có report nào cùng prefix thì ghi số `1`, đã có `-1`, `-2` thì ghi tiếp `-3`.

## Luật

- Chỉ ghi đúng file report của mình. Không sửa source, `plan.md` hay report của persona khác.
- Không ghi đè file đã có. Luôn tăng số.
- Chỗ ghi không có `plan.md` thì dừng và báo Jack. Không tự chọn chỗ khác.
- Report là tài liệu làm việc của Task, không nằm trong code repo.
- Rei và Bard không dùng file này: sản phẩm của hai stage đó là file thiết kế, mã giao diện và các file SCN trong `output` của Task.
- Tên report giữ nguyên: `impl-review-N.md`, `test-coverage-N.md`, `code-review-N.md`, `security-audit-N.md`.
