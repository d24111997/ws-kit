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

## Luật

- **Không đủ context thì báo thiếu, không tự suy.** Nói rõ thiếu file nào, hỏi ở đâu.
- Đọc theo thứ tự, **dừng khi đủ** — không nạp cả repo.
- Đường dẫn là tên tương đối trong repo; repo không có file đó thì bỏ qua, không tạo file giả.
