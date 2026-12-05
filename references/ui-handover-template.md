# Khung handover GĐ1 → GĐ2 (UI Mock)

> Rei ghi handover theo khung này ở Step 6 của skill/prompt. Bard đọc đúng khung để viết scenario GĐ2; LiuLiu/Anna đọc mục 3–5 khi cần user flow và contract.
> File đặt trong folder artifact của task (`plans/<task>/`; GĐ1 chưa có plan) — luật: `references/report-output.md`.
>
Copy nội dung dưới đây thành file `ui-handover-{feature}.md`, điền các field trong `[]`.

```markdown
# Handover: [Tên tính năng]

**Ngày:** [YYYY-MM-DD]
**GĐ1 UI Mock bởi:** Rei
**Chuyển tiếp:** GĐ2 (Bard) → GĐ3 (Jack)

---

## 1. Tính năng

[Mô tả ngắn 2-3 câu: tính năng này làm gì, cho ai, flow chính]

---

## 2. Component Tree

Các page/component đã tạo:

```
[PageName]
├── [ComponentA]        # [Mô tả vai trò]
├── [ComponentB]        # [Mô tả vai trò]
│   ├── [ComponentB1]
│   └── [ComponentB2]
└── [ComponentC]
```

#### States đã xử lý
| Component | Loading | Empty | Error | Notes |
|-----------|---------|-------|-------|-------|
| [Comp] | Skeleton / Spinner | [Empty state] | [Error state] | [Edge cases] |

---

## 3. User Flow

```
1. User vào [route] → thấy [màn hình gì]
2. User [hành động] → [phản hồi UI]
3. ...
```

---

## 4. API Contract Expectation

Các endpoint FE cần (mock đã dùng, BE chưa có — đề xuất cho GĐ3):

| Method | Path | Request | Response | Ghi chú |
|--------|------|---------|----------|---------|
| `GET` | `/api/v1/...` | `{ params }` | `{ data }` | [mô tả] |
| `POST` | `/api/v1/...` | `{ body }` | `{ data }` | [mô tả] |

---

## 5. Mock Data Structure

```typescript
// types.ts — các type đã dùng trong mock
interface [FeatureType] {
  id: string;
  // ... các field
}
```

---

## 6. UX Flow Notes

- [Luồng phụ, xử lý đặc biệt, responsive breakpoints, v.v.]
- [Các edge case đã phát hiện trong lúc làm UI]

## 7. Trạng thái duyệt

> Namespace duyệt **tách khỏi payload**: không đưa các field dưới vào `payload_digest`.

```yaml
status: awaiting-approval   # draft | awaiting-approval | approved
approved_by: [chủ cửa ui]
approval_source: direct-session
session: [id phiên thật; manual phải bind]
assurance: self-attested
payload_digest: [sha256 nội dung bỏ block này]
at: [ISO8601]
```

> `payload_digest` tính trên nội dung file **sau khi bỏ** block `## 7. Trạng thái duyệt` (xem `factory-workflow.md` §5). `idle` hoặc file tồn tại không phải `approved`.
