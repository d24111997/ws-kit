# Khung nội dung task — backlog · known issue · bug

> **Bản nháp** — kit chưa kèm cơ chế nào dùng file này. Dự án muốn áp dụng thì chép quy ước vào `AGENTS.md` của mình.

> Ba loại này sống trong **TMS**, không phải file trong docs repo. Khi tạo task, giữ đúng các khối dưới đây trong `body_md` — TMS cắt `body_md` theo tiêu đề `## ` thành `body_sections`, nên tên khối phải khớp. Không kiểm lúc tạo; đối chiếu lại khi hậu kiểm.

## Chọn loại

| Loại | Tag | Khi nào |
|---|---|---|
| Backlog | `backlog` | Việc định làm, chưa nằm trong kế hoạch hiện tại |
| Known issue | `known-issue` | Vấn đề đã tồn tại trên hệ thống, đã biết |
| Bug | `bug` | Hành vi sai so với kỳ vọng |

- `tags` giữ loại + layer (`be` · `fe` · `infra`…) nếu cần.
- `area` giữ module/feature. `status` · `assignee` · `blocked_by` dùng đúng trường của TMS — không chép lại vào thân.
- Priority/severity không có trường riêng: ghi một dòng ngay dưới tiêu đề, hoặc trong `status_note`.

## Backlog

Giữ hai khối:

```markdown
## Yêu cầu
<làm gì, cho ai, xong khi nào>

## Lưu ý
<ràng buộc, phụ thuộc, thứ đã cân nhắc và loại>
```

## Known issue

Giữ năm khối:

```markdown
## Context
<chỗ nào, từ khi nào, điều kiện>

## Issue
<vấn đề là gì — hiện tượng và nguyên nhân nếu đã biết>

## Status
<open · mitigated · accepted — kèm mốc ngày>

## Ảnh hưởng
<ai/chỗ nào bị ảnh hưởng, mức độ>

## Hướng xử lý
<đã làm gì, còn lại gì, hoặc quyết định chấp nhận>
```

## Bug

Giữ bốn khối:

```markdown
## Mô tả
<hành vi thực tế so với kỳ vọng, ảnh hưởng>

## Các bước tái hiện
1. <bước>
2. <bước>

## Kết quả điều tra
<log, vị trí code, nguyên nhân — bỏ khối này nếu chưa điều tra>

## Kỳ vọng
<hành vi đúng>
```

## Hậu kiểm

So `body_sections` của task với danh sách trên: thiếu khối nào thì bổ sung qua `task_update` (`body_sections`, `op: append`). Không đổi tên khối — đổi tên là mất khả năng sửa theo mục.
