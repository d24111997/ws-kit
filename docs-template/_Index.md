---
title: Docs repo — Map of Content (MOC)
date: <YYYY-MM-DD>
last_updated: <YYYY-MM-DD>
type: index
tags:
  - index
  - moc
---

# Docs repo — Map of Content (MOC)

> Đây là docs repo của **một dự án**: tài liệu dùng chung giữa các repo code của dự án đó.
> Code nằm ở repo code; task · quyết định · thảo luận nằm ở TMS.
>
> Bắt đầu từ [AGENTS.md](AGENTS.md) để hiểu cách repo này hoạt động.

---

## 📁 Folders

| Folder | Nội dung |
|--------|----------|
| `01_Project/` | Tổng quan dự án, tech stack |
| `02_Architecture/` | Kiến trúc, DB schema, API contract, ADRs |
| `<khu vực testing>/` | Test docs của repo — **dự án tự đặt tên** (`testing/`, `00_Testing/`… tên tuỳ repo) và khai ở `AGENTS.md` |
| `plans/<task>/` | Artifact của task (plan · report · registry · handover giữa các stage) |
| `_templates/` | Template tài liệu (note, ADR, overview-doc) |
| `_diagrams/` | Sơ đồ |

Không có folder cho backlog · known issue · bug — kit không kèm template cho ba loại này; dự án tự chọn chỗ lưu.

---

## 🗂️ Templates

- `_templates/_Index.md` — template tài liệu trong docs repo
- Template test docs: **bản gốc nằm trong kit** (`references/{scenario,validation-matrix,test-plan,traceability-matrix,e2e-test-case,e2e-index}-template.md`); docs repo chỉ giữ file output đã điền trong khu vực testing của nó

---

## Changelog

| Date | Change |
|------|--------|
| 2026-11-26 | Skeleton còn `01_Project` · `02_Architecture` · `plans/` · `_templates/` · `_diagrams/`; bỏ `03_Flows` · `04_Research` · `05_Meeting_Note` · `07_Infra` · `10_Unclassified` |
| 2026-11-26 | Bỏ `00_TASKS_THIS_WEEK` · `06_Backlog` · `08_Behavior-spec` · `09_Known_Issues` · `12_bug`; đổi tên folder sang Title_Case; docs repo là tài liệu của một dự án, không phải "shared brain" |
| 2026-11-19 | Thêm mục quy trình làm việc — trỏ guide của TMS |
| <YYYY-MM-DD> | Khởi tạo docs repo skeleton (từ ws-kit) |
