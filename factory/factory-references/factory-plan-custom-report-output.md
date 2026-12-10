# Ghi report vào folder artifact

> **Phạm vi: dùng trong skill `factory-plan-custom` và các agent soát trong phiên Jack. Tên gọi và phạm vi chốt ở T-271; nội dung rà soát ở T-270 cùng chủ sở hữu.**

> Dùng cho `impl-review-*`, `code-review-*`, `security-audit-*`, `test-coverage-*`. Mỗi persona chỉ đổi prefix và nội dung.

## Cách ghi

Chạy trong folder artifact của task. Đường dẫn lấy từ `artifact_root` trong `factory-state.json`.

```bash
plan_dir="<artifact_root>"
count=$(ls -1 "$plan_dir"/<prefix>-*.md 2>/dev/null | wc -l | tr -d ' ')
next=$((count + 1))
cat > "$plan_dir/<prefix>-$next.md" << 'OUTPUT'
<nội dung report>
OUTPUT
```

## Luật

- Chỉ ghi đúng file report của mình. Không sửa source, `plan.md` hay report của persona khác.
- Không ghi đè file đã có. Luôn tăng số.
- Folder không có `plan.md` thì dừng và báo người làm. Không tự chọn chỗ khác.
- Report nằm trong `artifact_root`, không nằm trong code repo.
- Stage giao diện chưa có `plan.md` vẫn dùng `artifact_root` đã khai trong state.
- Tên report giữ nguyên: `impl-review-N.md`, `test-coverage-N.md`, `code-review-N.md`, `security-audit-N.md`.
