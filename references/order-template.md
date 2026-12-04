# Đơn — `<order-id>`

> **Mẫu dùng thử** cho Factory Z. Ô tạo đơn sau khi người làm duyệt định hướng; PM bàn giao từng stage.
> `<order-id>` khớp `^order-[0-9]{2}-[a-z0-9-]+$` (ví dụ `order-01-khoi-tao`).
>
> Mẫu này **không** bắt buộc test đỏ trước, **không** bắt buộc id đơn trùng id task TMS. Đơn là artifact trong `plans/<task>/`.
>
> Frontmatter `status` là **ảnh chụp lúc tạo**; `factory-state.md` là bản chuẩn. PM **không sửa** file đơn sau khi tạo.

```yaml
---
order: <order-id>
direction: plans/<task>/direction.md
route: <GĐ1→GĐ2→GĐ3 | GĐ2→GĐ3 | GĐ1 | GĐ2 | GĐ3 | đi thẳng>
status: draft            # ảnh chụp lúc tạo; state là nguồn, file không cập nhật
depends_on: []           # ví dụ: [order-01-khoi-tao]
---
```

## 1. Liên kết định hướng đã duyệt

- Định hướng: `plans/<task>/direction.md`
- Quyết định duyệt: `<approved-do + tuyến>`
- Thời điểm duyệt: `<ISO8601>`

## 2. Mục tiêu

> Kết quả người dùng thấy được khi đơn xong. Không mô tả cách làm.

- `<...>`

## 3. Phạm vi

- `<...>`

## 4. Ngoài phạm vi

- `<...>`

## 5. Kết quả / tiêu chí nghiệm thu

> Tiêu chí đo được; PM dùng để xác nhận `done` cùng evidence từng stage.

- AC1: `<...>`
- AC2: `<...>`

## 6. Tham chiếu UI/scenario

> Chỉ điền phần có thật theo tuyến; không tạo trước cửa tương ứng.

- UI handover: `plans/<task>/ui-handover-<feature>.md` (tuyến có GĐ1)
- Scenario: `<testing>/<feature>/scenario/SCN-*.md` (tuyến có GĐ2)
- Khác: `<...>`

## 7. Repo

> Mỗi stage có thể ở một repo khác nhau: GĐ2 thường ở docs repo, GĐ3 ở code repo/worktree.

| Stage | Repo | Repo root | Workspace dự kiến |
|---|---|---|---|
| `<GĐ1/GĐ2/GĐ3/direct>` | `<tên repo trong AGENTS.md>` | `<đường dẫn tuyệt đối>` | `<repo/worktree của stage>` |

PM `realpath` cả workspace lẫn repo root **của stage hiện tại**; workspace phải nằm trong root đó. Không dùng một root chung cho mọi stage.

## 8. Phụ thuộc / thứ tự

- `depends_on`: `<order-id...>` — trim, exact, không self, target phải tồn tại, không chu trình.
- Chỉ bàn giao khi **mọi** phụ thuộc `done`.
- Phụ thuộc bị `cancelled` → đơn này `blocked` lý do `dependency-cancelled`; PM hỏi người làm.

## 9. Tuyến

- Tuyến của đơn: `<...>` — phải là đoạn con của tuyến định hướng đã duyệt, giữ thứ tự.
- Stage: derive từ tuyến (xem §14).

## 10. Branch / base / worktree (Jack xác nhận)

> Ô/PM **không** tự chốt. **Jack xác nhận** repo (như §7) · branch · base branch · worktree (có/không) trước khi làm GĐ3.

- Repo: `<như §7 — repo của stage GĐ3>`
- Branch: `<Jack xác nhận>`
- Base branch: `<Jack xác nhận>`
- Worktree: `<có/không + đường dẫn — Jack xác nhận>`

## 11. Bàn giao

> Mỗi lần một stage. PM ghi handover vào `factory-state.md`.

| Stage | Vai trò | Agent id (từ `agent_map`) | Gate | Workspace | Session | Trạng thái |
|---|---|---|---|---|---|---|
| `<GĐ1/GĐ2/GĐ3/direct>` | `<rei/bard/jack>` | `<id người làm chốt>` | `<UI/all-scenarios/lifecycle/direct>` | `<theo §7>` | `<id hoặc manual + thread TMS>` | `<pending...>` |

**Allowlist:** GĐ1 → `rei`; GĐ2 → `bard`; GĐ3/`direct` → Jack. Id Jack (`jack`/`jack-gpt`) do người làm chốt **một lần** trong `factory-state.md` `agent_map`; order chỉ ghi vai, không tự đưa id lạ. Cấm `o`/`pm`; sai → `blocked` `agent-not-allowed`.

## 12. Chặn

- Lý do: `<missing-info | dependency | dependency-cancelled | permission | technical | gate-rejected | session-failed | session-timeout | stage-order | agent-not-allowed | unverified-report | missing-evidence | directory-not-allowed>`
- Chủ sở hữu: `<PM | GĐ agent | người làm>`
- Next check: `<điều kiện mở chặn>`
- PM **không tự mở chặn**; phải có evidence hoặc người làm quyết.
- Gate `approved`: CỬA 1/2/3 + `direct` cần phê duyệt người làm **xác minh trực tiếp**; GĐ3 do PM xác nhận evidence theo triage, **không thêm cửa người làm**. TMS không xác thực mạnh tác giả.

## 13. Kết thúc

- Đơn `done` **chỉ khi tất cả stage bắt buộc** `approved` + evidence từng stage.
- Stage `approved` không làm đơn `done` nếu còn stage khác.
- Đơn `cancelled` do người làm/Ô quyết; ghi lý do.
- Định hướng chỉ `closed` khi mọi đơn `done`/`cancelled`; PM ghi, Ô chỉ đề nghị.

## 14. Stage theo tuyến

| Tuyến | Stage | Gate | Evidence bắt buộc |
|---|---|---|---|
| `GĐ1→GĐ2→GĐ3` | GĐ1 → GĐ2 → GĐ3 (3 stage) | UI → all-scenarios → lifecycle | handover UI · toàn bộ scenario được duyệt · evidence theo triage GĐ3 |
| `GĐ2→GĐ3` | GĐ2 → GĐ3 (2 stage) | all-scenarios → lifecycle | scenario · evidence GĐ3 |
| `GĐ3` | GĐ3 (1 stage) | lifecycle | evidence theo triage NHỎ/TO của Jack |
| `GĐ1` | GĐ1 (1 stage) | UI | UI được duyệt · `ui-handover-{feature}.md` |
| `GĐ2` | GĐ2 (1 stage) | all-scenarios | người làm approve tất cả scenario · `SCN-*.md` |
| `đi thẳng` | `direct` (1 stage) | AC của đơn | người làm xác nhận AC |

**Luật stage:** mỗi stage có trạng thái `pending` · `in-progress` · `gate-waiting` · `approved` · `rejected` · `blocked`. Stage `approved` chuyển sang stage kế tiếp; đơn vẫn chưa `done`. Gate bị từ chối → quay lại đúng stage, lặp đến khi người làm quyết.
