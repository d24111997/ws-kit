# Đơn — `<order-id>`

> Mẫu cho Factory. `factory-ori` tạo đơn sau khi người làm duyệt định hướng.
> `<order-id>` khớp `^order-([0-9]{2})-[a-z0-9-]+$`, ví dụ `order-01-khoi-tao`.
> Đơn là artifact trong `artifact_root`, đường dẫn tuyệt đối.
> Frontmatter `status` là ảnh chụp lúc tạo. `factory-state.md` là bản chuẩn. ORI không sửa đơn sau khi tạo.

```yaml
---
order: <order-id>
direction: <artifact_root>/direction.md
route: <GĐ1→GĐ2→GĐ3 | GĐ2→GĐ3 | GĐ1 | GĐ2 | GĐ3 | direct>
status: draft
depends_on: []
supersedes: []
gates:
  ui: <người làm>
  scenario: <người làm>
  tech: factory-ori
  direct: <người làm>
---
```

## 1. Liên kết định hướng đã duyệt

- Định hướng: `<artifact_root>/direction.md`
- Quyết định duyệt: `<approved-do + route>`
- Thời điểm duyệt: `<ISO8601>`

## 2. Mục tiêu

- `<...>`

## 3. Phạm vi

- `<...>`

## 4. Ngoài phạm vi

- `<...>`

## 5. Kết quả / tiêu chí nghiệm thu

- AC1: `<...>`
- AC2: `<...>`

## 6. Tham chiếu UI/scenario

- UI handover: `<artifact_root>/ui-handover-<feature>.md`
- Scenario: `<đường dẫn tuyệt đối tới bộ SCN>`
- Khác: `<...>`

Chỉ điền phần có thật theo route. Không tạo trước cửa tương ứng.

## 7. Repo

| Stage | Repo | Repo root | Workspace dự kiến |
|---|---|---|---|
| `<GĐ1/GĐ2/GĐ3/direct>` | `<tên repo>` | `<đường dẫn tuyệt đối>` | `<repo hoặc worktree của stage>` |

ORI dùng `realpath` cho workspace và repo root của stage hiện tại. Workspace phải nằm trong root đó. Không dùng một root chung cho mọi stage.

## 8. Phụ thuộc / thứ tự

- `depends_on`: `<order-id...>` — trim, exact, không self, target tồn tại, không chu trình.
- Chỉ bàn giao khi mọi phụ thuộc `done`.
- Phụ thuộc `cancelled` thì đơn này `blocked: dependency-cancelled`.

## 9. Route

- Route của đơn: `<...>` — đoạn con của route định hướng đã duyệt, giữ thứ tự.
- Stage: lấy từ route theo §14.

## 10. Branch / base / worktree (Jack xác nhận)

- Repo: `<như §7>`
- Branch: `<factory-jack xác nhận>`
- Base branch: `<factory-jack xác nhận>`
- Worktree: `<có/không + đường dẫn — factory-jack xác nhận>`

## 11. Bàn giao

| Stage | Vai trò | Agent id | Gate | `gate_owner` | Workspace | `dispatch_ref` | `session_verified` | Session | Trạng thái |
|---|---|---|---|---|---|---|---|---|---|
| `<GĐ1/GĐ2/GĐ3/direct>` | `<factory-rei/factory-bard/factory-jack>` | `<id trong agent_map>` | `<ui/scenario/tech/direct>` | `<theo gates>` | `<theo §7>` | `<d-NN-stage_token-random8>` | `<true/false>` | `<session thật>` | `<pending...>` |

Allowlist: GĐ1 dùng `factory-rei`; GĐ2 dùng `factory-bard`; GĐ3 và `direct` dùng `factory-jack`. Cấm `factory-ori` làm stage. Sai thì `blocked: agent-not-allowed`.

`payload_digest` do ORI tính lại từ artifact không có approval fields, theo `factory-workflow.md` §5.1. Lệch thì `stale-evidence`.

## 12. Chặn

- Lý do: `<missing-info | dependency | dependency-cancelled | permission | agent-not-allowed | directory-not-allowed | unverified-report | missing-evidence | wrong-owner | gate-not-ready | stale-evidence | state-evidence-mismatch | duplicate-trigger | duplicate-dispatch | dispatch-ambiguous | session-unverified | dispatch-failed | session-not-ready | scope-change-rejected | manual-required>`
- Chủ sở hữu: `<factory-ori | stage agent | người làm>`
- Next check: `<điều kiện mở chặn>`
- ORI không tự mở chặn. Phải có evidence hoặc người làm quyết.

Gate `approved`: CỬA 1/2/3 dùng `self-attested`; GĐ3 TO dùng `lifecycle-gates`; GĐ3 NHỎ dùng `evidence-audit`; `direct` dùng `human-direct`.

## 13. Kết thúc

- Đơn `done` chỉ khi mọi stage bắt buộc `approved` và có evidence.
- Stage `approved` không làm đơn `done` khi còn stage khác.
- Đơn `cancelled` do người làm hoặc ORI quyết; ghi lý do.
- Direction chỉ `closed` khi mọi đơn `done` hoặc `cancelled`. Chỉ ORI ghi.

## 14. Stage theo route

| Route | Stage | Gate | Evidence bắt buộc |
|---|---|---|---|
| `GĐ1→GĐ2→GĐ3` | GĐ1 → GĐ2 → GĐ3 | UI → all-scenarios → lifecycle | handover UI, toàn bộ scenario được duyệt, evidence GĐ3 |
| `GĐ2→GĐ3` | GĐ2 → GĐ3 | all-scenarios → lifecycle | scenario, evidence GĐ3 |
| `GĐ3` | GĐ3 | lifecycle | evidence theo triage |
| `GĐ1` | GĐ1 | UI | UI được duyệt, handover |
| `GĐ2` | GĐ2 | all-scenarios | chủ cửa duyệt tất cả scenario |
| `direct` | direct | AC của đơn | người làm xác nhận AC |

Stage có trạng thái `pending`, `in-progress`, `gate-waiting`, `approved`, `rejected`, `blocked`. Gate bị từ chối thì quay lại đúng stage.
