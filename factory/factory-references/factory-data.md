# Dữ liệu Factory — nguồn chuẩn JSON

> Mọi dữ kiện mà script đọc hoặc ghi nằm trong JSON. Markdown chỉ dành cho người đọc. Mỗi dữ kiện có đúng một nguồn chuẩn tại một thời điểm.

## 1. Bản đồ nguồn chuẩn

| Dữ kiện | Nguồn chuẩn | Writer | Reader | Bản sao không chuẩn |
|---|---|---|---|---|
| Route đã duyệt, các bước duyệt đề xuất, quyết định duyệt định hướng | `direction.json` | ORI qua `factory-store.py` | create-orders, Stage Brief, progress | `direction.md` |
| Nội dung định hướng cho người đọc | `direction.md` | ORI | Người làm, agent | — |
| Dữ liệu máy của order | `order-<id>.json` | ORI qua `factory-store.py` | Stage Brief, evidence, handoff, progress | `order-<id>.md` view tùy chọn |
| Trạng thái sống, handover, blocked, changes, bản ghi duyệt | `factory-state.json` | Chỉ ORI qua `factory-store.py` | ORI, progress, handoff, evidence | `factory-state.md` tóm tắt tùy chọn |
| Evidence bytes, digest, provenance | `factory-evidence.json` | Chỉ `factory-evidence.py` | ORI, progress, audit | Hàng `approvals` trong State là bản ghi transition |
| Session subagent GĐ3 | `factory-sessions.json` | Chỉ `factory-jack` qua `factory-sessions.py` | Jack | — |
| Test run và `test.config` | `factory-test-runs.json` | Stage agent qua `factory-test-runs.py` | Jack, ORI | Log test thô |
| Stage Brief | File text sinh ra | `factory-handoff.py`, renderer | Stage agent | — |
| Plan, report, UI handover, SCN | Markdown | Chủ artifact | Người đọc, reviewer | Digest/provenance trong evidence JSON |

Quy ước:

- Schema id: `factory-direction/v2`, `factory-order/v1`, `factory-state/v3`, `factory-evidence/v2`, `factory-sessions/v1`, `factory-test-runs/v1`.
- Tên khóa `snake_case`. Mảng giữ thứ tự nghiệp vụ. Mảng evidence giữ thứ tự đường dẫn.
- Không parse `direction.md`, `order-<id>.md` hoặc `factory-state.md` để điều phối.
- Không có dual-read hay dual-write. Có file Markdown cũ mà thiếu JSON tương ứng thì lỗi `missing-canonical`; không đọc file cũ.

## 2. `direction.json` — `factory-direction/v2`

```json
{
  "schema": "factory-direction/v2",
  "name": "persistent-json",
  "status": "awaiting-user",
  "created_by": "factory-ori",
  "route": "GĐ1→GĐ2→GĐ3",
  "approvers": {
    "ui": "người làm",
    "scenario": "người làm",
    "tech": "factory-ori",
    "direct": "người làm"
  },
  "task_thread": "T-237 / TH-82",
  "approval": null,
  "updated_at": "2026-12-08T10:00:00+07:00"
}
```

Luật:

- `status`: `draft`, `awaiting-user`, `approved-do`, `approved-no-do`.
- `route`: stage nối bằng `→`, không trùng stage. `direct` đứng một mình.
- `approvers`: đủ bốn khóa khi `approved-do`. `tech` là `factory-ori`.
- `approval`: chỉ có khi đã duyệt. Gồm `decision`, `quote`, `source = direct-session`, `channel` (nhãn kênh duyệt do tầng gọi khai), `assurance = self-attested`, `approved_by`, `at`. Không có `session`.
- `approval.channel`: bắt buộc; là nhãn kênh duyệt; trim; 1..128 ký tự; không ký tự điều khiển; không allowlist; không cấp quyền; không chọn kênh trao đổi. Bản ghi đã duyệt cũ có `factory-chat` vẫn đọc được; bản ghi đã duyệt thiếu `channel` bị từ chối, không có giá trị mặc định.
- Sau `approved-do`, `direction.json` bất biến. `direction_status` sống trong State.
- `direction.md` là bản biên tập cho người đọc. Không script nào parse file này.

Lệnh:

```bash
python3 factory-scripts/factory-store.py direction init --artifact-root <abs> \
  --name <slug> --route 'GĐ1→GĐ2→GĐ3' --task-thread '<T-xxx / TH-yy>' \
  [--approver <approval>=<người duyệt> ...]
python3 factory-scripts/factory-store.py direction approve --artifact-root <abs> \
  --decision approved-do --approved-by '<người làm>' --quote '<nguyên văn>' \
  --at <ISO8601> --channel '<nhãn kênh duyệt do tầng gọi khai>' [--expected-sha256 <hex>]
python3 factory-scripts/factory-store.py direction show --artifact-root <abs>
```

Lỗi: `direction-status`, `approval-invalid`, `route-invalid`, `stale-direction`, `schema-invalid`, `path-invalid`.

## 3. `order-<id>.json` — `factory-order/v1`

```json
{
  "schema": "factory-order/v1",
  "order": "order-01-khoi-tao",
  "direction": "/abs/artifact_root/direction.md",
  "direction_metadata": "/abs/artifact_root/direction.json",
  "route": "GĐ1→GĐ2→GĐ3",
  "objective": ["Dựng màn hình danh sách đơn hàng"],
  "scope": ["Màn hình danh sách", "Bộ lọc trạng thái"],
  "out_of_scope": ["API thanh toán"],
  "acceptance_criteria": [
    {"id": "AC1", "text": "Màn hình render danh sách"},
    {"id": "AC2", "text": "Bộ lọc trả đúng kết quả"}
  ],
  "references": {
    "ui_handover": ["/abs/artifact_root/ui-handover-orders.md"],
    "scenario": ["/abs/scenario/SCN-ORDR-001-MAIN.md"],
    "other": ["/abs/artifact_root/design.md"]
  },
  "repo_map": [
    {"stage": "GĐ1", "repo": "fe", "repo_root": "/abs/fe", "expected_workspace": "/abs/fe"},
    {"stage": "GĐ2", "repo": "docs", "repo_root": "/abs/docs", "expected_workspace": "/abs/docs"},
    {"stage": "GĐ3", "repo": "fe", "repo_root": "/abs/fe", "expected_workspace": "/abs/fe"}
  ],
  "depends_on": [],
  "supersedes": [],
  "created_at": "2026-12-08T10:05:00+07:00"
}
```

Luật:

- Không có `status`, `approvals`, `agent_map` hay trường trạng thái sống trong order. Các trường đó thuộc State.
- `route` là dãy con liên tiếp của `direction.route`, giữ thứ tự. Không rỗng.
- `objective`, `scope` không rỗng. `out_of_scope` có thể rỗng.
- `acceptance_criteria` không rỗng. `id` duy nhất, dạng `AC<n>`. `text` không rỗng, không placeholder.
- `references`: mọi đường dẫn tuyệt đối, không placeholder. Stage Brief lọc theo stage.
- `repo_map`: đúng một hàng cho mỗi stage trong route. `repo_root` là directory tuyệt đối. `expected_workspace` tuyệt đối, nằm trong `repo_root`.
- `depends_on`: id order tồn tại, không self, không chu trình. `supersedes`: id order tồn tại hoặc rỗng.
- Order bất biến. `order write` chỉ tạo file mới. File đã có mà nội dung khớp 1:1 thì no-op; lệch thì `order-conflict`.
- `order-<id>.md` là view tùy chọn cho người đọc. Không bắt buộc. Không parse.

Lệnh:

```bash
python3 factory-scripts/factory-store.py order write --artifact-root <abs> \
  --input <abs order JSON>
python3 factory-scripts/factory-store.py order show --order-file <abs order JSON>
```

## 4. `factory-state.json` — `factory-state/v3`

Giữ sáu bảng: `orders`, `stages`, `handover`, `blocked`, `approvals`, `changes`.

```json
{
  "schema": "factory-state/v3",
  "artifact_root": "/abs/artifact_root",
  "direction": "/abs/artifact_root/direction.md",
  "direction_metadata": "/abs/artifact_root/direction.json",
  "direction_status": "ordered",
  "agent_map": {
    "GĐ1": "factory-rei", "GĐ2": "factory-bard",
    "GĐ3": "factory-jack", "direct": "factory-jack"
  },
  "approvers": {
    "ui": "người làm", "scenario": "người làm",
    "tech": "factory-ori", "direct": "người làm"
  },
  "channels": {"exchange": "session-chat", "approval": "session-chat"},
  "revision": 1,
  "updated_at": "2026-12-08T10:10:00+07:00",
  "orders": [
    {
      "order": "order-01-khoi-tao",
      "file": "/abs/artifact_root/order-01-khoi-tao.json",
      "status": "queued",
      "owner": "factory-ori",
      "waiting_on": "",
      "next": "",
      "blocked_reason": null,
      "updated_at": "2026-12-08T10:10:00+07:00"
    }
  ],
  "stages": [
    {
      "order": "order-01-khoi-tao",
      "stage": "GĐ1",
      "status": "pending",
      "owner": "factory-rei",
      "session": "",
      "workspace": "",
      "dispatch_ref": "",
      "dispatch_mode": "",
      "session_verified": false,
      "approval": "ui",
      "approver": "người làm",
      "waiting_on": "",
      "updated_at": "2026-12-08T10:10:00+07:00"
    }
  ],
  "handover": [],
  "blocked": [],
  "approvals": [],
  "changes": []
}
```

Luật:

- State là nguồn chuẩn cho trạng thái sống và bản ghi duyệt. Chỉ ORI ghi.
- `orders`: một hàng cho mỗi `order-<id>.json`. Giữ trạng thái sống và con trỏ file. Không lặp route, AC, `depends_on`, evidence hay digest.
- `stages`: đúng một hàng cho mỗi stage trong route của từng order. Giữ trạng thái, owner, session, workspace, dispatch, approval, approver.
- `approval` suy từ stage: `GĐ1 → ui`, `GĐ2 → scenario`, `GĐ3 → tech`, `direct → direct`.
- `approvers` là nguồn chuẩn cho người duyệt hiện hành.
- `channels`: `exchange` và `approval` là nhãn kênh trao đổi và kênh duyệt do State khai. `state init` ghi mặc định `session-chat` cho cả hai. Không xác thực và không cấp quyền. State cũ thiếu `channels` vẫn đọc được; nếu có thì phải là object với hai trường string không rỗng.
- `approvals`: bảng bản ghi duyệt rút gọn, nguồn chuẩn cho transition. Gồm `order`, `stage`, `approval`, `result`, `evidence`, `payload_digest`, `revision`, `at`. Assurance, owner, session và provenance nằm trong evidence JSON.
- `handover`, `blocked`, `approvals`, `changes` append-only. Không sửa hàng cũ.
- `direction_status`: `ordered`, `closed`. Chỉ `ordered → closed`.
- `revision` tăng 1 sau mỗi lần ghi. `updated_at` ISO8601 có timezone.
- `factory-state.md` sinh từ State bằng `state render`. Không phải nguồn chuẩn. Không parse.

Lệnh:

```bash
python3 factory-scripts/factory-store.py state init --artifact-root <abs> \
  --direction-file <abs direction.json> --order-file <abs order JSON> \
  [--order-file <abs> ...] [--render]
python3 factory-scripts/factory-store.py state handover --artifact-root <abs> \
  --order <id> --stage <stage> --session-id <ses_...> --workspace <abs> \
  --dispatch-ref <d-NN-token-xxxxxxxx> --dispatch-mode cli|manual \
  --at <ISO8601> --expect-revision <n> [--next <text>] [--waiting-on <text>]
python3 factory-scripts/factory-store.py state approve --artifact-root <abs> \
  --order <id> --stage <stage> --approval <approval> --result approved|rejected \
  --evidence <abs> [--evidence <abs> ...] --at <ISO8601> --expect-revision <n> \
  [--next <text>] [--waiting-on <text>]
python3 factory-scripts/factory-store.py state block --artifact-root <abs> \
  --order <id> --stage <stage> --reason <code> --owner <who> \
  --next-check <text> --at <ISO8601> --expect-revision <n> \
  [--next <text>] [--waiting-on <text>]
python3 factory-scripts/factory-store.py state change --artifact-root <abs> \
  --order <id> --scope <text> --route-delta <text> --invalidated-approvals <text> \
  --decision-source <text> --new-order <id> --status <text> \
  --at <ISO8601> --expect-revision <n>
python3 factory-scripts/factory-store.py state order-transition --artifact-root <abs> \
  --order <id> --to <status> --at <ISO8601> --expect-revision <n> \
  [--next <text>] [--waiting-on <text>]
python3 factory-scripts/factory-store.py state close-direction --artifact-root <abs> \
  --at <ISO8601> --expect-revision <n>
python3 factory-scripts/factory-store.py state render --artifact-root <abs>
python3 factory-scripts/factory-store.py state show --artifact-root <abs>
```

Không có lệnh `state set-stage` hay `state set-field`. Không có tham số `--approved` hay `--session-verified` tự do.

Duyệt và `done`:

- `state approve` append hàng `approvals`, đặt stage `approved|rejected`, đặt order `waiting-approval`. Không đặt `done`; từ chối order `done`/`cancelled`. Hàng evidence phải có `order` khớp `--order` và `at` của bước duyệt không sớm hơn `evidence.at`.
- `done` chỉ do `state order-transition --to done`. Script soát lại mọi stage: evidence row, owner, session, assurance và digest. Thiếu hoặc lệch thì `blocked`, không `done`.
- `state approve` idempotent theo khóa (approval, stage, result, evidence, payload_digest). Hàng `approved` cũ khác nội dung thì `duplicate-approval`.
- `state handover` từ chối order `blocked`; order phải được `order-transition` trước khi mở stage.
- `state block` và `state order-transition` từ chối order `done`/`cancelled`. Chỉ `waiting-approval → done` được phép; `done → done` là no-op.
- `state close-direction` chỉ `ordered → closed`. Gọi lại khi đã `closed` là no-op, không tăng `revision`.
- `state approve` so `--at` muộn hơn strict so với `handover.at` gần nhất.
- `state approve` retry trả 0 khi hàng `approvals` hiện có cùng danh tính và tham chiếu evidence row ở đúng revision gốc (hoặc revision hiện tại). Nếu hàng đó mang revision khác, không tham chiếu được evidence row, thì `state-evidence-mismatch`; không nhận ngầm.
- `state handover` từ chối order `done`/`cancelled` (`scope-change-rejected`) và stage `approved` (`duplicate-trigger`), không đổi bytes hay revision. Mở lại scope đã duyệt dùng order mới + `changes.invalidated_approvals`, không mở lại stage bằng handover.

## 5. Routing, chuẩn hóa và lỗi

| Input | Chuẩn hóa | Lỗi |
|---|---|---|
| `order` | trim, khớp `^order-([0-9]{2})-[a-z0-9-]+$`, lấy hai chữ số | `order-invalid` |
| `stage` | exact `GĐ1\|GĐ2\|GĐ3\|direct` | `stage-invalid` |
| `route` | stage nối bằng `→`; không trùng; `direct` một mình | `route-invalid` |
| Order route | dãy con liên tiếp của `direction.route`; bộ route hợp lệ: `GĐ1→GĐ2→GĐ3`, `GĐ2→GĐ3`, `GĐ1`, `GĐ2`, `GĐ3`, `direct` | `route-not-approved` |
| `approval` | exact `ui\|scenario\|tech\|direct` | `approval-invalid` |
| `assurance` | exact bốn giá trị; khớp bảng duyệt | `assurance-invalid` |
| `artifact_root` | tuyệt đối, `lstat`, directory, không symlink, `realpath` | `path-invalid` |
| `workspace` | tuyệt đối, bỏ `/` cuối, `realpath`, nằm trong `repo_root` của stage | `directory-not-allowed` |
| `dispatch_ref` | exact regex; duy nhất trong State | `duplicate-dispatch` |
| `session` | exact `^ses_[A-Za-z0-9]+$`; khác `manual` khi ghi bản ghi duyệt | `session-unverified` |
| `payload_digest` | script tính; không nhận cờ caller | `stale-evidence` |
| `revision` | `--expect-revision` phải bằng `state.revision` | `revision-mismatch` |
| JSON | UTF-8, object, đúng `schema`, không NUL, không placeholder ở trường bắt buộc | `schema-invalid` |
| File | regular file, không symlink, trong trusted root | `path-invalid` |

Mã trong `blocked_reason` giữ bảng hiện có ở `factory-workflow.md` §8.

## 6. Writer, atomicity và lock

| File | Writer | Version | Atomicity |
|---|---|---|---|
| `direction.json` | ORI qua `factory-store.py` | `updated_at`; `--expected-sha256` tùy chọn | temp + `fsync` + `os.replace` + `fsync` dir |
| `order-<id>.json` | ORI qua `factory-store.py` | `created_at` | atomic create (`os.link`); không ghi đè |
| `factory-state.json` | Chỉ ORI qua `factory-store.py` | `revision` tăng 1 | lock `.lock`, temp + `fsync` + `os.replace` |
| `factory-evidence.json` | Chỉ `factory-evidence.py` | top-level `revision` | lock `.lock` + temp riêng cùng thư mục + `fsync` file + `os.replace` + `fsync` dir |
| `factory-sessions.json` | Chỉ `factory-jack` | không revision | temp + `os.replace` |
| `factory-test-runs.json` | Stage agent | không revision | temp + `os.replace` |
| `factory-state.md` | `state render` | không | temp + `fsync` + `os.replace` + `fsync` dir |
| `handoff-<stage>-<dispatch_ref>.txt` | `factory-handoff.py write` | không | `O_EXCL` + `link` |

Ranh giới một người ghi:

| File | Người ghi duy nhất |
|---|---|
| `direction.json`, `order-<id>.json`, `factory-state.json` | `factory-ori` qua `factory-store.py` |
| `factory-evidence.json` | `factory-evidence.py` |
| `factory-sessions.json` | `factory-jack` qua `factory-sessions.py` |
| `factory-test-runs.json` | Stage agent qua `factory-test-runs.py` |
| `factory-state.md` | `factory-store.py state render` |

Luật chung:

- Mỗi lần ghi một file là atomic. Không có transaction nhiều file.
- State write là điểm commit cho trạng thái. Evidence ghi xong mà State lỗi thì evidence tồn tại nhưng stage chưa `approved`; ORI dừng, đọc lại và ghi lại State.
- `order write` ghi xong mà `state init` lỗi thì file order là dữ liệu trơ. Chạy lại `state init` với file khớp. Không xoá, không sửa order.
- Lock chỉ tuần tự hoá writer dùng script. Lock không xác thực danh tính. Single-writer là ranh giới quy trình, không phải kiểm soát mật mã.
- `revision` chỉ phát hiện lệch. Không gọi là CAS. Không có rollback nhiều file.

Thứ tự ghi State: đọc `revision`, so `--expect-revision`, lấy lock, đọc lại, ghi. Lệch thì `revision-mismatch` và không ghi. Trước khi ghi evidence: đọc State revision. State đổi sau khi đọc thì evidence có thể thấp hơn; được ghi tiếp. Evidence cao hơn State thì từ chối `state-evidence-mismatch`.

## 7. Stage Brief từ JSON

`factory-prepare-stage-brief-data.py` nhận `--order-file <order-<id>.json>` và `--state-file <factory-state.json>`. Script:

1. `lstat` hai file. Từ chối symlink. Kiểm schema.
2. Đọc `direction.json` từ `state.direction_metadata`. Kiểm `approved-do` và approval.
3. Kiểm order khớp `--order`; route hợp lệ.
4. Chọn đúng một hàng `state.stages` theo order + stage.
5. Kiểm `dispatch_ref` khớp order token và stage token.
6. `agent = state.agent_map[stage]`. `stage.owner` phải khớp nếu có.
7. `approval` suy từ stage; `approver = stage.approver` hoặc `state.approvers[approval]`; cả hai có thì phải khớp.
8. `workspace`: `stage.workspace`, nếu rỗng thì `order.repo_map[stage].expected_workspace`; cả hai có thì `realpath` phải bằng. Workspace nằm trong `repo_root`.
9. `artifacts`: lọc `order.references` theo stage. GĐ1 `ui_handover + other`; GĐ2 `scenario + other`; GĐ3/direct `ui_handover + scenario + other`. Đường dẫn tuyệt đối, `realpath` trong `artifact_root` hoặc `repo_root`.
10. `task_thread` từ `direction.task_thread`; `scope = "; ".join(order.scope)`; `done_when = "; ".join(f"{ac.id}: {ac.text}")`; `context` từ `order.objective`.
    Script kiểm `order_path.stem == order id` và `realpath(--order-file) == realpath(state.orders[].file)`; lệch thì dừng.
11. `exchange_channel` và `approval_channel` lấy từ `state.channels`. Thiếu, sai kiểu, rỗng hoặc placeholder thì dừng.

`factory-handoff.py ref` đọc `factory-state.json` và kiểm `dispatch_ref` chưa có trong `stages` và `handover`.

## 8. Evidence và artifact có duyệt

- `factory-evidence.json` giữ nguyên tên, schema `factory-evidence/v2`, CLI và top-level `order`.
- `factory-evidence.py record-approval` đọc State và Order JSON. `approved_by` lấy `state.approvers[approval]`; `session` lấy `state.stages[{order,stage}].session`; `repo_root` lấy `order.repo_map[stage].repo_root`.
- `payload_digest` luôn do script tính. Từ chối `--approved-by`, `--verified-by`, `--digest`, `--payload-digest`, `--raw-digest`, `--diagnostic-digest`.
- Ngoại lệ hẹp: digest đọc artifact Markdown (UI handover, SCN, direct AC) và bỏ đúng block `## Trạng thái duyệt` cùng bốn khóa frontmatter. Đây là chỗ duy nhất đọc Markdown; chỉ phục vụ integrity, không đọc trạng thái, route, AC hay quyết định.
- State `approvals` giữ reference/transition. Evidence JSON giữ bytes, digest, assurance và provenance. Không dùng evidence JSON để tự đặt stage; không dùng State `approvals` để tính lại digest.
- `factory-evidence.py` giữ lock `.lock` quanh cả lần đọc, kiểm, append và ghi. Ghi atomic: temp riêng cùng thư mục, `fsync` file, `os.replace`, `fsync` thư mục.
- `record-approval` idempotent theo khóa: cùng approval, result, evidence, `payload_digest`, assurance, session thì trả 0, không append, không tăng revision. Cùng danh tính evidence mà nội dung khác thì `duplicate-approval`, không ghi. Nhờ vậy retry sau lỗi ghi State không tạo hàng trùng.

## 9. Giới hạn multi-order

`factory-evidence.json`, `factory-sessions.json` và `factory-test-runs.json` vẫn là một file cho mỗi `artifact_root`, top-level `order`. State nhiều order được, nhưng ba runtime store này chỉ phục vụ một order. Cần một order cho mỗi `artifact_root` khi ghi evidence/session/test-run. Muốn nhiều order song song thì tách `artifact_root`. Không đổi tên, CLI hay schema.
