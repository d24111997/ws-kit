# Ghi report vào folder chứa `plan.md`

> Dùng chung cho các report: `impl-review-*` · `code-review-*` · `security-audit-*` · `test-coverage-*`. Mỗi persona chỉ đổi `<prefix>` và format nội dung của mình.

## Cách ghi

```bash
# Chạy trong folder artifact của task (đường dẫn lấy từ task TMS — mục `## Artifact folder`)
plan_dir=.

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
- Folder artifact của task là **`plans/<task>/`** (tên chữ thường: `plans/t117/`): ưu tiên trong **docs repo** của dự án; chưa có docs repo thì trong **prj folder** (`<NN>-<dự án>/plans/<task>/`). Không tạo trong code repo. Giai đoạn chưa có `plan.md` (GĐ1) dùng đúng folder này.
- Đường dẫn đó chốt **một lần** rồi ghi vào task TMS — mục `## Artifact folder` trong `body_md`. Persona đọc từ task, không suy lại luật. Task chưa có mục đó (task cũ, GĐ1) ⇒ dùng mặc định: `plans/<task>/` trong docs repo của dự án.
