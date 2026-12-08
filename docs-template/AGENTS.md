---
title: AGENTS.md — Docs Repo Entry Point
date: <YYYY-MM-DD>
last_updated: <YYYY-MM-DD>
type: overview
tags:
  - agents
  - docs-repo
---

# AGENTS.md — Docs Repo Entry Point

> Hướng dẫn cho AI agent khi làm việc với docs repo này.
> Đây là docs repo của **một dự án** — chứa kiến trúc, quyết định, tài liệu kỹ thuật, test docs của dự án đó.

---

## 1. Cấu trúc

| Khu vực | Nội dung |
|---|---|
| `01_Project/` | Tổng quan dự án, tech stack |
| `02_Architecture/` | System architecture, DB schema, API contract, ADRs |
| `<khu vực testing>/` | Test docs của repo — **đặt tên theo dự án** (`testing/`, `00_Testing/`… tên tuỳ repo) và khai đúng tên ở đây |
| `plans/<task>/` (docs nội bộ; Factory Z dùng `artifact_root` **tuyệt đối**) | Artifact của task: `plan.md` · `plan-context.md` · report · `subagent-registry.json` · handover giữa giai đoạn · `direction.md` · `order-*.md` · `factory-state.md` (**chỉ ORI ghi**) · `handoff-<stage>-<dispatch_ref>.txt` (**absolute**; người duyệt là dữ liệu trong state) |
| `_templates/` | Template tài liệu (note, ADR, overview-doc) |
| `_diagrams/` | Sơ đồ (export) |
| `_Index.md` | MOC — danh sách toàn bộ file trong docs repo |

**Quy tắc:** docs repo chứa tài liệu của dự án. Code nằm ở repo code. Backlog · known issue · bug: kit không kèm template — dự án tự chọn chỗ lưu.

**Khu vực test docs:** điền tên khu vực testing của repo vào dòng `` `<khu vực testing>/` `` ở bảng trên **và** ở Documentation Map — agent của kit đọc `AGENTS.md` này để lấy đường dẫn, không tự đoán tên. Template test docs nằm trong kit (`references/*-template.md`), docs repo chỉ giữ file output đã điền.

---

## 2. Quy trình làm việc

- **Dùng TMS** — hướng dẫn ở `GET https://<tms-host>/guide` (công khai, markdown): tool, đường vào, key, mã lỗi.
- **Cách làm việc** — nhận task → làm rõ → các phase → chốt quyết định — do bộ agent + skill của `ws-kit` thực thi (`agents/` · `factory/factory-skills` · `skills/discuss-*`), không nằm trong docs repo.
- **Task · quyết định · thảo luận** sống trong store của TMS; docs repo giữ tài liệu của dự án.
- **Backlog · known issue · bug** — không có template trong kit; tự chọn chỗ lưu (TMS hoặc file trong docs repo).
- Không chép nội dung guide của TMS vào docs repo; đổi cách dùng TMS thì sửa guide.

## 3. Đọc gì trước tiên?

Khi mới vào docs repo, đọc theo thứ tự:

1. **`01_Project/`** — bối cảnh, mục tiêu, tech stack
2. **`02_Architecture/`** — kiến trúc tổng thể + các ADRs gần nhất
3. **`_Index.md`** — toàn bộ file trong docs repo (MOC)

## 4. Liên kết tới Project Repos

Mỗi project repo có `AGENTS.md` riêng — **phải đọc file đó** trước khi code.

| Dự án | Đường dẫn | Đọc tiếp |
|---|---|---|
| <BE> | `<đường dẫn repo BE>` | `AGENTS.md` ở root repo |
| <FE> | `<đường dẫn repo FE>` | `AGENTS.md` ở root repo |

### Khi làm task ở một project:
1. Đọc `AGENTS.md` của docs repo này → hiểu bối cảnh hệ thống
2. Đọc `AGENTS.md` của project → hiểu conventions, commands, workflow
3. Vào `docs/` của project → đọc các file hướng dẫn tương ứng
4. Tham chiếu docs repo này khi cần: architecture, ADRs, API contract, test docs

## 5. Documentation Map

| Nếu cần... | Đọc ở đây |
|---|---|
| Hiểu tổng quan hệ thống | `01_Project/` |
| Kiến trúc, DB schema, API contract | `02_Architecture/` |
| Quyết định kiến trúc (ADR) | `02_Architecture/ADRs/` |
| Test plans / scenarios / matrices | `<khu vực testing>/` của repo này — template gốc trong kit |
| Lỗi đã biết · việc định làm · bug | tuỳ dự án — TMS hoặc file (kit không kèm template) |
| Toàn bộ file trong docs repo | `_Index.md` (MOC) |

---

## 6. Conventions

- **ADRs** follow template tại `_templates/adr-template.md`
- **Notes** liên kết nội bộ bằng markdown link tương đối: `[tên](đường/dẫn.md)`
- Mỗi project repo có `AGENTS.md` riêng — không ghi conventions của project vào docs repo

### 📄 Timeless Writing (bắt buộc cho mọi tài liệu tổng quan)

**Định nghĩa: Timeless = câu văn đọc ở BẤT KỲ mốc thời gian nào vẫn ĐÚNG.**

- Mọi tài liệu **tổng quan** (`AGENTS.md`, `DOCS_INDEX.md`, SYSTEM_CONTEXT, ARCHITECTURE...) phải mô tả **vai trò + chức năng + tech** của mỗi thành phần — mô tả như 1 hệ thống đang tồn tại, không so sánh với quá khứ.
- **Khuyến khích** các tài liệu khác (spec, hướng dẫn, ghi chú kỹ thuật...) cũng viết theo lối timeless để tăng tuổi thọ nội dung; riêng file artifact (xem dưới) là ngoại lệ.
- **Cấm từ thời điểm tương đối** — "hiện tại", "bây giờ", "gần đây", "mới", "chưa", "đã xoá" (không kèm ngày), "trước đây", "hiện vẫn"... → câu này hết hạn ngay ngày hôm sau.
- **Sự kiện có thời gian → bắt buộc gắn mốc ngày cụ thể** (YYYY-MM-DD). VD đúng: `2026-09-02: đã xoá mock + BFF route` — đọc ngày 3/9 hay 10/9 vẫn hiểu đúng sự thật lịch sử. VD sai: `hiện tại đã xoá mock` — sang ngày 3/9 đọc là sai.
  - Cách viết: sự kiện có ngày tháng **ưu tiên ghi trong Changelog** của tài liệu. Nếu cần nhắc trong thân tài liệu → phải kèm mốc ngày.
- Lý do: câu không gắn mốc thời gian ("chưa tạo", "đã xoá", "mới deploy") hết hạn ngay khi code thay đổi; câu gắn mốc ngày hoặc mô tả vai trò thì đọc ở thời điểm nào cũng đúng.
- Ngoại lệ duy nhất: file **artifact** (record sinh tại thời điểm: report của task trong `plans/<task>/`, biên bản họp, nghiên cứu) là record lịch sử — ghi đúng trạng thái tại thời điểm đó.

### 📐 Template tài liệu tổng quan (Overview Doc Template)

- Mọi tài liệu tổng quan (overview/context/architecture) **bắt buộc follow template**: `_templates/overview-doc-template.md`.
- Cấu trúc chuẩn:
  1. **Frontmatter** — `title`, `date`, `last_updated`, `type`, `feature`, `tags`
  2. **Nội dung timeless** — mô tả vai trò + chức năng + tech (theo rule Timeless Writing ở trên)
  3. **Changelog cuối file** — sự kiện có ngày tháng, **theo thứ tự thời gian (mới nhất ở trên)**

---

## Changelog

| Date | Change |
|------|--------|
| 2026-11-26 | Skeleton còn `01_Project` · `02_Architecture` · `plans/` · `_templates/` · `_diagrams/` · `_Index.md` · `AGENTS.md`; bỏ `03_Flows` · `04_Research` · `05_Meeting_Note` · `07_Infra` · `10_Unclassified` khỏi skeleton |
| 2026-11-26 | Bỏ `00_TASKS_THIS_WEEK` · `06_Backlog` · `08_Behavior-spec` · `09_Known_Issues` · `12_bug`; Title_Case; bỏ template backlog/KI/bug |
| 2026-11-19 | Thêm §2 "Quy trình làm việc" — trỏ guide của TMS, không chép nội dung; đánh số lại §3–§6 |
| <YYYY-MM-DD> | Khởi tạo docs repo skeleton (từ ws-kit) |
