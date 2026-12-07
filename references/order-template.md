# Đơn — `<order-id>`

> **Mẫu dùng thử** cho Factory Z. ORI tạo đơn sau khi người làm duyệt định hướng; ORI mở từng phiên giai đoạn khi người làm nhắc, và là người ghi `factory-state.md`.
> `<order-id>` khớp `^order-[0-9]{2}-[a-z0-9-]+$` (ví dụ `order-01-khoi-tao`).
>
> Mẫu này **không** bắt buộc test đỏ trước, **không** bắt buộc id đơn trùng id task TMS. Đơn là artifact trong `artifact_root` (tuyệt đối, state khai).
>
> Frontmatter `status` là **ảnh chụp lúc tạo**; `factory-state.md` là bản chuẩn. ORI **không sửa** file đơn sau khi tạo.

```yaml
---
order: <order-id>
direction: <artifact_root>/direction.md
route: <GĐ1→GĐ2→GĐ3 | GĐ2→GĐ3 | GĐ1 | GĐ2 | GĐ3 | đi thẳng>
status: draft            # ảnh chụp lúc tạo; state là nguồn, file không cập nhật
depends_on: []           # ví dụ: [order-01-khoi-tao]
supersedes: []           # order bị đơn này thay thế (nếu có)
gates:                   # chủ cửa theo stage; đổi chủ = đổi dữ liệu state
  ui: <người làm>
  scenario: <người làm>
  tech: ori
  direct: <người làm>
---
```

## 1. Liên kết định hướng đã duyệt

- Định hướng: `<artifact_root>/direction.md`
- Quyết định duyệt: `<approved-do + route>`
- Thời điểm duyệt: `<ISO8601>`

## 2. Mục tiêu

> Kết quả người dùng thấy được khi đơn xong. Không mô tả cách làm.

- `<...>`

## 3. Phạm vi

- `<...>`

## 4. Ngoài phạm vi

- `<...>`

## 5. Kết quả / tiêu chí nghiệm thu

> Tiêu chí đo được; ORI dùng để xác nhận `done` cùng evidence từng stage.

- AC1: `<...>`
- AC2: `<...>`

## 6. Tham chiếu UI/scenario

> Chỉ điền phần có thật theo route; không tạo trước cửa tương ứng.

- UI handover: `<artifact_root>/ui-handover-<feature>.md` (route có GĐ1)
- Scenario: `<testing>/<feature>/scenario/SCN-*.md` (route có GĐ2)
- Khác: `<...>`

## 7. Repo

> Mỗi stage có thể ở một repo khác nhau: GĐ2 thường ở docs repo, GĐ3 ở code repo/worktree.

| Stage | Repo | Repo root | Workspace dự kiến |
|---|---|---|---|
| `<GĐ1/GĐ2/GĐ3/direct>` | `<tên repo trong AGENTS.md>` | `<đường dẫn tuyệt đối>` | `<repo/worktree của stage>` |

**ORI** `realpath` cả workspace lẫn repo root **của stage hiện tại**; workspace phải nằm trong root đó. Không dùng một root chung cho mọi stage. ORI không kiểm workspace thay Jack.

## 8. Phụ thuộc / thứ tự

- `depends_on`: `<order-id...>` — trim, exact, không self, target phải tồn tại, không chu trình.
- Chỉ bàn giao khi **mọi** phụ thuộc `done`.
- Phụ thuộc bị `cancelled` → đơn này `blocked` lý do `dependency-cancelled`; ORI hỏi người làm.

## 9. Route

- Route của đơn: `<...>` — phải là đoạn con của route định hướng đã duyệt, giữ thứ tự.
- Stage: derive từ route (xem §14).

## 10. Branch / base / worktree (Jack xác nhận)

> ORI **không** tự chốt. **Jack xác nhận** repo (như §7) · branch · base branch · worktree (có/không) trước khi làm GĐ3.

- Repo: `<như §7 — repo của stage GĐ3>`
- Branch: `<Jack xác nhận>`
- Base branch: `<Jack xác nhận>`
- Worktree: `<có/không + đường dẫn — Jack xác nhận>`

## 11. Bàn giao

> Mỗi lần một stage. **ORI** ghi handover vào `factory-state.md`; schema stage brief nằm trong `skills/factory-handoff`.

| Stage | Vai trò | Agent id (từ `agent_map`) | Gate | `gate_owner` | Workspace | `dispatch_ref` | `session_verified` | Session | Trạng thái |
|---|---|---|---|---|---|---|---|---|---|
| `<GĐ1/GĐ2/GĐ3/direct>` | `<rei/bard/jack>` | `<id người làm chốt>` | `<ui/scenario/tech/direct>` | `<theo gates>` | `<theo §7>` | `<d-NN-stage_token-random8>` | `<true/false>` | `<id thật; manual phải bind>` | `<pending...>` |

**Allowlist:** GĐ1 → `rei`; GĐ2 → `bard`; GĐ3/`direct` → Jack. Id Jack (`jack`/`jack-gpt`) do người làm chốt **một lần** trong `factory-state.md` `agent_map`; order chỉ ghi vai, không tự đưa id lạ. Cấm `ori`; sai → `blocked` `agent-not-allowed`.

**Payload digest:** `payload_digest` do ORI tính lại từ artifact sans approval fields (xem `factory-workflow.md` §5). Lệch → `stale-evidence`, không chuyển giai đoạn.

## 12. Chặn

- Lý do: `<missing-info | dependency | dependency-cancelled | permission | agent-not-allowed | directory-not-allowed | unverified-report | missing-evidence | wrong-owner | gate-not-ready | stale-evidence | state-evidence-mismatch | duplicate-trigger | duplicate-dispatch | dispatch-ambiguous | session-unverified | dispatch-failed | session-not-ready | scope-change-rejected | manual-required>`
- Chủ sở hữu: `<ORI | Rei/Bard/Jack | người làm>`
- Next check: `<điều kiện mở chặn>`
- ORI **không tự mở chặn**; phải có evidence hoặc người làm quyết.
- Gate `approved`: CỬA 1/2/3 pilot ghi `assurance: self-attested` (agent **ghi nhận** lời duyệt trực tiếp; người làm đã chấp nhận rủi ro, **không** phải independent verification); GĐ3 TO = `lifecycle-gates`; GĐ3 NHỎ = `evidence-audit`; `direct` = `human-direct`. Không thêm cửa người làm cho GĐ3. TMS không xác thực mạnh tác giả.

## 13. Kết thúc

- Đơn `done` **chỉ khi tất cả stage bắt buộc** `approved` + evidence từng stage.
- Stage `approved` không làm đơn `done` nếu còn stage khác.
- Đơn `cancelled` do người làm/ORI quyết; ghi lý do.
- Định hướng chỉ `closed` khi mọi đơn `done`/`cancelled`; **chỉ ORI ghi** `state.direction.status`, sau khi xác nhận.

## 14. Stage theo route

| Route | Stage | Gate | Evidence bắt buộc |
|---|---|---|---|
| `GĐ1→GĐ2→GĐ3` | GĐ1 → GĐ2 → GĐ3 (3 stage) | UI → all-scenarios → lifecycle | handover UI · toàn bộ scenario được duyệt · evidence theo triage GĐ3 |
| `GĐ2→GĐ3` | GĐ2 → GĐ3 (2 stage) | all-scenarios → lifecycle | scenario · evidence GĐ3 |
| `GĐ3` | GĐ3 (1 stage) | lifecycle | evidence theo triage NHỎ/TO của Jack |
| `GĐ1` | GĐ1 (1 stage) | UI | UI được duyệt · `ui-handover-{feature}.md` |
| `GĐ2` | GĐ2 (1 stage) | all-scenarios | người làm approve tất cả scenario · `SCN-*.md` |
| `đi thẳng` | `direct` (1 stage) | AC của đơn | người làm xác nhận AC |

**Luật stage:** mỗi stage có trạng thái `pending` · `in-progress` · `gate-waiting` · `approved` · `rejected` · `blocked`. Stage `approved` chuyển sang stage kế tiếp; đơn vẫn chưa `done`. Gate bị từ chối → quay lại đúng stage, lặp đến khi chủ cửa quyết.

**GĐ3 và `đi thẳng` không đổi:** `GĐ3` giữ triage NHỎ/TO + lifecycle hiện hữu, **không thêm cửa người làm**; `đi thẳng` dùng stage `direct` với AC + người làm xác nhận trực tiếp, không thành lifecycle. Route không UI vẫn hợp lệ.
