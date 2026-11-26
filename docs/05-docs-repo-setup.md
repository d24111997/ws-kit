# 05 — Docs Repo Setup

> **Docs repo** (trước gọi là vault) = repo/folder markdown của một dự án. Mở bằng editor bất kỳ (VS Code, Zed, terminal); agent đọc/ghi bằng filesystem path.

---

## 1. Tạo docs repo

- **Copy skeleton từ kit** (có sẵn taxonomy + template):
  ```bash
  cp -R <clone-kit>/docs-template "<dự án>/<tên-folder>"
  ```
- **Hoặc chỉ tham khảo** `docs-template/` rồi tự dựng folder theo mức phù hợp — kit không bắt buộc dùng đúng skeleton.
- Tên folder do dự án đặt (`inngo-vault`, `hris-docs`, `tms-docs`…) — kit không quy định.

Skeleton gồm: `01_Project` · `02_Architecture` · `plans/` (artifact theo task) · `_templates/` (note · ADR · overview-doc) · `_diagrams/` · `_Index.md` · `AGENTS.md`. Khu vực test docs do dự án tự đặt tên và khai ở `AGENTS.md` (kit không áp đặt).

## 2. Mở và làm việc

- Mở thư mục bằng editor bất kỳ — cây markdown thuần, không có định dạng riêng.
- Template dùng placeholder `<YYYY-MM-DD>`: điền ngày bằng tay hoặc snippet của editor. Không phụ thuộc template engine.
- Liên kết nội bộ dùng **markdown link tương đối** (`[tên](đường/dẫn.md)`).
- Frontmatter (`title`, `date`, `last_updated`, `type`, `feature`, `tags`) là dữ liệu cho máy đọc: `_Index.md` và dashboard đọc frontmatter của từng file.

## 3. Template test docs

Template test docs (`scenario` · `validation-matrix` · `test-plan` · `traceability-matrix` · `e2e-test-case` · `e2e-index`) có sẵn trong kit: `references/{scenario,validation-matrix,test-plan,traceability-matrix,e2e-test-case,e2e-index}-template.md`. Docs repo giữ file output đã điền trong **khu vực testing của nó** — tên do `AGENTS.md` của repo khai (repo chưa khai → hỏi người làm); skill và agent đọc template từ kit.

Strategy test (layer, Classicist/Mockist, môi trường) ở `references/testing-strategy.md` của kit — docs repo không cần bản sao.

## 4. Git (tuỳ chọn)

Docs repo **không bắt buộc** là git repo. Muốn có lịch sử tài liệu thì:

```bash
cd "<dự án>/<tên-folder>"
git init -b main
git add -A && git commit -m "init: docs skeleton"
```

Không commit `.env`, key, dump — `docs-template/` đã ship `.gitignore`.

## 5. Docs repo đã có sẵn

Repo tài liệu đã tồn tại (ví dụ `hris-docs`) dùng được ngay vai trò này, không cần tạo mới hay chuyển đổi:

1. Clone/mở repo bằng editor.
2. Nếu trong repo còn `.obsidian/` từ trước: thêm `.obsidian/` vào `.gitignore` nếu không muốn commit cấu hình editor.
3. `_Index.md`/dashboard của repo đọc frontmatter từng file; quy ước trường (`id`, `status`, `area`, `updated`…) do repo đó khai trong `AGENTS.md` của nó.
4. Repo đang giữ bản copy template test docs: giữ nguyên tới khi có đợt dọn; bản đúng là bản trong kit.

## 6. Agent đọc/ghi docs repo thế nào

- Bằng **filesystem path** — không có MCP obsidian, không có `write_note`/`read_note`.
- Đường dẫn con giữ **tương đối** với root docs repo (`plans/<task>/...`, `<khu-vực-testing>/{feature}/...`), không ghép path tuyệt đối trong prompt. Khu vực testing lấy theo `AGENTS.md` của repo.
- Task · quyết định · thảo luận sống ở TMS (`docs/07-task-store.md`); docs repo chỉ giữ tài liệu.

---

## Ghi chú

- Docs repo mới = **cấu trúc + template**, không có nội dung dự án cũ. Bắt đầu bằng `01_Project/` + `_Index.md`.
- Docs repo không có định dạng riêng: đổi kit hay đổi editor đều không ảnh hưởng nội dung.
