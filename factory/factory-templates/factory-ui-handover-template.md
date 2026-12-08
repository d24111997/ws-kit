# Handover GĐ1 sang GĐ2 — `[Tên tính năng]`

> Factory Rei ghi file này trong `artifact_root` sau khi người duyệt `ui` duyệt.
> Tên file: `ui-handover-{feature}.md`.

## 1. Tính năng

`[Mô tả 2-3 câu: tính năng làm gì, cho ai, flow chính]`

## 2. Component tree

```text
[PageName]
├── [ComponentA]
├── [ComponentB]
└── [ComponentC]
```

### State đã xử lý

| Component | Loading | Empty | Error | Ghi chú |
|---|---|---|---|---|
| `[Component]` | `[Skeleton]` | `[Empty]` | `[Error]` | `[Edge case]` |

## 3. User flow

```text
1. Người dùng vào [route] và thấy [màn hình]
2. Người dùng [hành động] và thấy [phản hồi]
```

## 4. API contract dự kiến

| Method | Path | Request | Response | Ghi chú |
|---|---|---|---|---|
| `GET` | `/api/v1/...` | `{ params }` | `{ data }` | `[mô tả]` |

## 5. Mock data

```text
[FeatureType]
  id
  [field]
```

## 6. Ghi chú UX

- `[Luồng phụ, responsive, edge case]`

## Trạng thái duyệt

```yaml
status: awaiting-approval
approved_by: <người duyệt ui>
approval_source: direct-session
session: <session thật>
assurance: self-attested
payload_digest: <sha256 nội dung bỏ block này>
at: <ISO8601>
```

`payload_digest` tính trên nội dung file sau khi bỏ đúng block `## Trạng thái duyệt`. Block này là H2 cuối. Không hash `approved_by`, `approval_source`, `session`, `at`, `assurance`. `idle` hoặc file tồn tại không phải `approved`.
