# Ghi report vào folder chứa `plan.md`

> Dùng chung cho các report: `impl-review-*` · `code-review-*` · `security-audit-*` · `test-coverage-*`. Mỗi persona chỉ đổi `<prefix>` và format nội dung của mình.

## Cách ghi

```bash
# Tìm folder chứa plan.md
plan_dir=$(dirname $(find . -name "plan.md" -maxdepth 1 2>/dev/null))

# Đếm số file <prefix>-*.md hiện có
count=$(ls -1 "$plan_dir"/<prefix>-*.md 2>/dev/null | wc -l | tr -d ' ')
next=$((count + 1))

# Ghi output
cat > "$plan_dir/<prefix>-$next.md" << 'OUTPUT'
<nội dung report>
OUTPUT
```

## Luật

- **Chỉ ghi đúng file report của mình.** Không sửa source code, không sửa `plan.md`, không sửa report của persona khác.
- Không ghi đè file đã có — luôn tăng số.
- Folder không có `plan.md` ⇒ dừng, báo người làm; không tự chọn chỗ khác.
