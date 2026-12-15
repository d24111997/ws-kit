# Factory — dữ liệu kho Task và Adapter OpenCode

Tài liệu cài đặt của binding đang dùng, gồm hai phần: Task giữ ở đâu trong kho Task, và ORI mở phiên qua Adapter OpenCode như thế nào.

Khái niệm không đổi ở đây: mô tả Factory nằm trong [factory-entity](../factory/factory-entity/README.md); port Session Gateway nằm ở [session-gateway](../factory/factory-use-case/ports/session-gateway.md); adapter nằm ở [session-gateway-adapter](../factory/factory-adapter/session-gateway-adapter.md). Port Task Store nằm ở [task-store](../factory/factory-use-case/ports/task-store.md); adapter nằm ở [task-store-adapter](../factory/factory-adapter/task-store-adapter.md).

### Adapter cụ thể của binding này

Binding này cài đặt các thao tác của hai port như sau. Ánh xạ trường cụ thể của từng cài đặt nằm ở các phần dưới đây và ở hai file registry.

| Thao tác của port | Cài đặt cụ thể ở binding này |
|---|---|
| Đọc Task, tạo Task, sửa một trường của Task | Lệnh TMS ở mục Đọc và ghi bằng lệnh TMS |
| Ghi và đọc quyết định của Task | Lệnh TMS ở mục Đọc và ghi bằng lệnh TMS |
| Ghi, đọc và liệt kê artifact của Task | Lệnh artifact của TMS ở bảng Ánh xạ các trường sang TMS |
| Kiểm trùng, ghi và đọc lượt chạy test | Script `registry` qua artifact `subagent-registry.json`; luật đầy đủ ở [test-registry](test-registry.md). Script tự tính mã nội dung từ nội dung thật khi kiểm trùng và khi ghi. |
| Mở phiên mới | Script `factory-infra/factory-opencode-open.py` ở Phần 2 |
| Khôi phục phiên | Tool `subagent` của Harness với đúng `session_id` đã lưu; xem mục Resume phiên ở Phần 2 |

## Phần 1 — Dữ liệu: nối Task sang kho Task

### Kho Task

- Kho dùng trong workspace này là **TMS**. ORI, Rei, Bard và Jack đọc và ghi Task qua các lệnh của tầng gọi cấp (MCP `tms_*`). Agent dùng tên lệnh mà tầng gọi cấp cho phiên của mình.
- Factory không quy định kho. Nơi không dùng TMS thì kho đó phải giữ đủ các trường của Task. Chỗ giữ từng trường đổi theo kho, nhưng không được mất trường nào.
- Không có kho trạng thái riêng ngoài Task. Trạng thái nằm trên Task trong kho.
- Người vừa hành động ghi phần của mình; không có người chuyên ghi trạng thái.

### Ánh xạ các trường sang TMS

Task Factory tạo mới mang các mục `body_md` chuẩn trong bảng dưới. Task có thân tự do từ trước: đọc `description` là toàn bộ `body_md` trừ các mục chuẩn nhận diện được.

| Trường domain | Chỗ giữ trong TMS | Quy ước |
|---|---|---|
| `id` | Trường native `id` (ref `T-<id>`) | Kho cấp lúc tạo |
| `title` | Trường native `title` | Một dòng |
| `description` | `body_md` mục `## Mô tả` | Ý định, bối cảnh, ràng buộc |
| `repo` | `body_md` mục `## Chỗ làm việc`, dòng `- repo: ...` | Đường dẫn repo hoặc tên repo chung của workspace |
| `branch` | `body_md` mục `## Chỗ làm việc`, dòng `- branch: ...` | Nhánh làm việc |
| `base` | `body_md` mục `## Chỗ làm việc`, dòng `- base: ...` | Nhánh tách ra từ đâu |
| `assignee` | Trường native `assignee` | Đúng một người. Chỗ lưu chuẩn là tên theo bảng Người của domain: `Master`, `ORI`, `Rei`, `Bard`, `Jack`. Giá trị dạng agent id (`factory-ori`, `factory-rei`, `factory-bard`, `factory-jack`) được hiểu tương đương khi đọc; map sang agent của phiên theo cả hai dạng |
| `approver` | `body_md` mục `## Người duyệt`, dòng `- approver: ...` | Một người; trống ghi `- approver: —` |
| `links` cha–con | Trường native `parent_id` | Khai ở phía con. Một nguồn sự thật duy nhất ở cột native; không ghi quan hệ cha vào `body_md` |
| `links` chặn | `body_md` mục `## Liên kết`, dòng `- blocked_by: T-<n>, ...` | Trống ghi `- blocked_by: —`. Khai ở phía bị chặn. Lý do ghi body: migration V3 của TMS đã gỡ cột `blocked_by` |
| `input` | `body_md` mục `## Đầu vào` | Danh sách tài liệu, file và Task trước. Điền thêm khi Task trước xong |
| `output` | `body_md` mục `## Output` | Dự kiến lúc tạo; chốt lúc bắt đầu. Xong thì ghi danh sách file, commit hoặc link đã trả lại. Handover là một file trong danh sách này, của chính Task này |
| `artifact` | Object artifact gắn task trong TMS | Đọc/ghi bằng `artifact_put` · `artifact_get`; liệt kê bằng `artifact_list`; append-only |
| `acceptance_criteria` | `body_md` mục `## AC` | Điều kiện trên `output` |
| `status` | Trường native `status` | `todo` / `doing` / `done`. Xem mục Trạng thái `cancelled` |
| `note` | Trường native `status_note` | Tình hình hiện tại. Ghi đè |

`links` có hai quan hệ con: cha–con giữ ở cột native `parent_id`; chặn giữ ở mục `## Liên kết` của `body_md`. Quan hệ `blocks` suy ngược từ `blocked_by` của Task khác; không khai hai phía.

Tài liệu của stage triển khai là **artifact trên task TMS**. Tên cố định: `plan-context.md`, `plan.md`, `impl-review-N.md`, `test-coverage-N.md`, `code-review-N.md`, `security-audit-N.md`, `subagent-registry.json`. `.md` là chuỗi markdown; `.json` là đối tượng. `rev` do store cấp. Persona đọc bằng `artifact_get` theo ref của Task, ghi bằng `artifact_put`, liệt kê tên đã có bằng `artifact_list`; Task mới **không** khai mục `## Thư mục artifact`. Task cũ còn mục `## Thư mục artifact`: persona đọc file ở thư mục đó (tương thích ngược), không di trú. Danh sách artifact liệt kê vào `## Output` khi bàn giao.

Thiếu sót triển khai hiện còn: lệnh ghi Task qua MCP chưa có tham số đặt cha, dù kho TMS đã có cột `parent_id`. Bổ sung tham số này ở tầng kho là việc riêng ngoài gói Factory; trong lúc thiếu, không dùng `body_md` thay thế cột native.

Task của stage khác stage triển khai (giao diện, kịch bản) dùng cùng quy ước `plans/<task>/` cho thư mục tài liệu của chính nó; không ghi vào thư mục của Task triển khai. Đường dẫn file handover ghi vào `## Output` của chính Task đó, theo [Handover](../factory/factory-entity/handover.md).

### Trạng thái `cancelled`

TMS chỉ có ba trạng thái: `todo`, `doing`, `done`. Task không làm nữa đóng như sau:

1. Đặt `status` thành `done`.
2. Ghi `status_note` bắt đầu bằng `Huỷ — ` rồi viết lý do.

Đọc Task là `cancelled` khi `status_note` bắt đầu bằng `Huỷ — `. `done` thường không có dấu này. Khi TMS thêm trạng thái `cancelled`, sửa mapping ở mục này và ở bảng Ánh xạ các trường sang TMS.

### Đọc và ghi bằng lệnh TMS

- **Đọc một Task:** `task_get` theo ref. Mặc định trả metadata và `body_md`. Chỉ lấy vài mục thì dùng `sections`. Cần quyết định đã ghi thì dùng `decision_list` có phân trang.
- **Tạo danh sách Task:** `task_create` từng Task với `project`, `title`, `status` và `body_md` theo các mục chuẩn. Tạo cả danh sách cùng lúc, đúng `assignee` và trạng thái đã chốt.
- **Sửa một trường:** `task_update`, mỗi lần đúng một trường: `assignee` khi bàn giao, `status` khi chuyển trạng thái, `status_note` khi ghi `note`, `body_sections` khi sửa một mục trong `body_md`. Các phép trên mục áp theo thứ tự trong một transaction.
- **Đóng Task thảo luận:** ORI đặt `status` thành `done` khi Master bảo đóng.

### Session và handover khi nối

- Phiên giữ `task_id`: title phiên chứa mã Task, prompt mở phiên chứa mã Task. Cách mở phiên và kiểm Adapter nằm ở Phần 2 dưới đây và skill `factory-ori-open-primary-session`.
- Handover lưu thành một file trong `output` của chính Task của stage, được liệt kê ở mục `## Output` kèm đường dẫn cụ thể. `## Đầu vào` của Task đọc tiếp ghi đường dẫn đó. Nơi lưu khác sau này (ví dụ bản ghi trong kho Task) vẫn dùng được khi Task vẫn trỏ tới được handover. Xem [Handover](../factory/factory-entity/handover.md).
- Báo cáo của sáu subagent trong phiên Jack (plan, impl-review, test-coverage, code-review, security-audit) là artifact trên task, tên `<prefix>-N.md`, liệt kê ở `## Output` khi Task triển khai xong. Chúng là sản phẩm Jack đọc để làm tiếp và để bàn giao về người duyệt; không có hàng duyệt riêng ghi vào kho.

### Registry của subagent — `subagent-registry.json`

Bản ghi phiên và sổ test run là **một artifact** trên task: `subagent-registry.json`. Một Task đúng một artifact loại này, không có file thứ hai cho test run. Store append-only: mỗi lần ghi sinh `rev` mới; ghi theo kiểu đọc-sửa-ghi.

| Nhánh | Nội dung | Ai ghi |
|---|---|---|
| `subagents` | mỗi persona một mục: `session_id`, `role`, `status`, `round`, `last_result`, `notes` | Chỉ Jack, bằng `artifact_put`, ngay sau mỗi lần spawn hoặc resume |
| `test.config` | 4 khoá chốt lúc mở flow: `fingerprint_paths`, `exclude`, `full_suite`, `scope_rule` | Jack, bằng `artifact_put`, lúc mở flow |
| `test.runs` · `test.last` | mỗi lần chạy thật: `fingerprint`, `scope`, `result`, `at`, `duration_s`, `summary`; mới nhất ở đầu, tối đa 10 | Người chạy test, qua `registry write <ref>` ngay sau khi chạy |

Luật đầy đủ, khuôn từng khoá và thuật toán bỏ qua trùng nằm ở hai file đã có trong kit:

- [`subagent-registry.md`](subagent-registry.md) — cấu trúc file, vòng đời `status`, luật ba vòng, resume.
- [`test-registry.md`](test-registry.md) — `test.config`, ba lệnh `registry config|check|write`, quy ước `scope`, luật bỏ qua.

Ba điều binding cần nhớ:

- Trước khi chạy test, gọi `registry check <ref>`: trả `run` thì chạy; trả `bỏ qua …` thì không chạy, không ghi.
- `fail` ở cùng mã nội dung chặn mọi lần bỏ qua.
- Script đọc key máy từ `TMS_API_KEY` hoặc `TMS_API_KEY_FILE` (mặc định `~/.secrets/tms-api-key`), gốc REST từ `TMS_BASE_URL` (mặc định `https://tms.markp.space`); cấu hình ở [`docs/09-new-machine.md`](../docs/09-new-machine.md) §3. Script nguồn trong kit là `factory-infra/registry`, cài vào `~/.config/opencode/bin/registry`. Persona gọi theo đường dẫn cài, chạy từ gốc code repo nơi test chạy, không chạy từ docs repo.

## Phần 2 — Mở phiên qua Adapter OpenCode

Phần này dùng cho ORI trong lượt mở phiên khi Harness là OpenCode. Đây không phải tài liệu OpenCode chung.

ORI không gọi OpenCode trực tiếp. ORI gọi script `factory-infra/factory-opencode-open.py`, là cài đặt cụ thể của Session Gateway Adapter cho thao tác mở phiên mới. Script làm ba năng lực trong một lần gọi: mở phiên (`open`), lấy Session ID (`identify`) và đọc metadata (`inspect`). Thao tác khôi phục phiên dùng ở phiên Jack có cài đặt cụ thể khác — xem mục Resume phiên bên dưới.

### Chính sách mở phiên

- Mở phiên chỉ cần mã Task. Prompt mở phiên chứa mã Task và yêu cầu người vào phiên đọc Task từ kho Task. Title phiên chứa mã Task để đối chiếu ngược. Không có file brief riêng và không có mã lượt giao.
- Chạy foreground và giới hạn output. Không chạy nền, không chuyển hướng output, không chờ cố định. Không poll hoặc đánh thức phiên sau khi mở.
- Không dùng cờ bỏ qua kiểm tra của Harness.
- Biết trước thiếu năng lực thì báo cần mở thủ công. Không gọi Adapter để mở phiên.
- Sau khi gọi, chỉ nhận thành công khi Adapter trả đúng một Session ID và metadata khớp agent, thư mục và title đã gửi. Thiếu ID, nhiều ID, phiên chưa sẵn sàng hoặc metadata lệch đều không phải thành công.
- Không xác minh được thì dừng. Không thử lại, không mở thêm phiên, không tự đổi agent hay thư mục. Chỉ đề nghị mở thủ công khi chắc chắn chưa có phiên.

### Gọi Adapter

```bash
python3 factory-infra/factory-opencode-open.py \
  --workdir "<absolute workspace>" \
  --agent "<agent>" \
  --title "<mã Task> — <title Task>" \
  --prompt "<mã Task>. Đọc Task từ kho trước khi làm. ..."
```

- `--workdir`: thư mục làm việc suy từ `repo` + `branch` của Task.
- `--agent`: agent của `assignee` trong kit, ví dụ `factory-jack`.
- `--title`: title phiên, phải chứa mã Task.
- `--prompt`: prompt mở phiên, phải chứa mã Task và yêu cầu đọc Task từ kho.

Người gọi không truyền `--model`. Adapter tự đọc model của phiên gọi — xem mục Kế thừa model bên dưới.

Adapter từ chối workspace không phải directory, hoặc agent, title hay prompt rỗng. Khi đó Adapter không mở phiên.

### Kế thừa model của phiên gọi

Phiên do Adapter mở dùng model của phiên đang gọi Adapter. Cơ chế này chỉ áp dụng cho phiên do Adapter mở; phiên Master tự mở thủ công không thuộc phạm vi này.

1. Đọc biến môi trường `OPENCODE_SESSION_ID` của tiến trình gọi. Biến thiếu hoặc không khớp `^ses_[A-Za-z0-9]+$` thì bỏ qua bước này.
2. Đọc metadata phiên gọi bằng đúng endpoint `opencode api get /api/session/<id>` của Adapter, chỉ đọc.
3. Ghép chuỗi model từ trường `data.model`: `providerID/id`, thêm `#variant` khi `variant` có giá trị và khác `default`.
4. Truyền `--model "<chuỗi model>"` vào lệnh mở phiên.

Luật:

- Model của phiên gọi thắng model riêng đã khai cho agent đích.
- Không đọc được model của phiên gọi — Adapter chạy ngoài một phiên, ID sai pattern, gọi API lỗi hoặc metadata thiếu model — thì Adapter không truyền `--model`. Phiên mới dùng model mặc định. Trường hợp này không phải lỗi và không chặn việc mở phiên.
- Variant `default` không được ghi vào chuỗi: OpenCode hiểu `default` là không phủ biến thể, nên `provider/model#default` tương đương `provider/model`.
- Adapter không so model khi xác minh phiên mới. `session-verified` vẫn chỉ dựa trên bốn trường `id`, `agent`, `location.directory`, `title`.
- `--dry-run` đọc model giống lượt mở thật nhưng không mở phiên; kết quả có thêm trường `model` và `--model` nằm trong `command` để kiểm.

### Việc Adapter làm

1. **`open`:** chạy lệnh mở phiên trong `--workdir`, foreground, kèm `--model` của phiên gọi khi đọc được. Nội dung `--prompt` là prompt của phiên.
2. **`identify`:** đọc output NDJSON. Tìm khoá `sessionID` hoặc `session_id` trong mọi dòng, kể cả object hoặc array lồng nhau. Bỏ giá trị rỗng và trùng.
3. **Kiểm số ID:** cần đúng một ID phân biệt, khớp `^ses_[A-Za-z0-9]+$`. Nhiều ID trả `session-ambiguous`. Không có ID hợp lệ trả `session-unverified` hoặc `open-failed`. Không chọn dòng đầu, không chọn phiên mới nhất, không cắt output để đoán.
4. **`inspect`:** đọc metadata đúng một lần bằng endpoint theo ID, trong workspace đã duyệt. So bốn trường: `data.id`, `data.agent`, `data.location.directory` và `data.title`. Lệch một trường là `session-unverified`.

ORI đọc trường `session` trong JSON output. ORI không tự parse NDJSON. Adapter không ghi vào kho Task.

### Resume phiên — năng lực thứ tư

`resume-session` không thuộc script Adapter, vì Adapter chỉ mở phiên primary cho ORI. Năng lực này dùng ở phiên Jack cho subagent, qua tool `subagent` của Harness:

1. Đọc `session_id` của persona trong nhánh `subagents` của artifact `subagent-registry.json` trên task (bằng `artifact_get`, bản mới nhất).
2. Gọi `subagent(sessionID="<session_id>", prompt="<việc tiếp>")` — truyền lại đúng ID đã lưu.
3. Sau khi nhận report, Jack cập nhật `status`, `round`, `last_result` của mục đó.

Luật:

- `round` đã đủ ba vòng `Fix Required` thì không resume; spawn subagent mới và ghi lý do vào `notes`.
- Không resume bằng title, bằng log hay bằng cách chọn phiên gần nhất. Không trộn `session_id` của Task này sang Task khác.
- Subagent chỉ làm việc trên snapshot code của lượt trước; resume không cho phép đổi phạm vi.

### Lệnh bên trong Adapter

```bash
opencode run --agent "<agent>" \
  --title "<mã Task> — <title Task>" \
  --model "<provider>/<model>[#<variant>]" \
  --format json \
  "<prompt>"
```

Dòng `--model` chỉ có khi Adapter đọc được model của phiên gọi. `--format json` trả NDJSON. Endpoint theo ID trả `{data: {...}}`. Adapter chỉ dùng endpoint theo ID:

```bash
cd "$WORKSPACE" && opencode api get /api/session/<validated-session-id>
```

Lệnh đọc chỉ đọc. Không thêm flag, header, body hay param. Không đọc `messages` hay output của tool. Không dùng endpoint danh sách session.

### Kết quả và hành động

| `status` | Exit | Nghĩa | ORI làm |
|---|---|---|---|
| `session-verified` | 0 | Đúng một Session ID, metadata khớp | Báo Session ID cho Master, dừng |
| `session-unverified` | 1 | ID sai pattern, inspect lỗi hoặc metadata lệch | Dừng; báo lý do một lần |
| `session-unverified` | 4 | Không có Session ID và lệnh mở chạy thành công | Dừng; báo lý do một lần |
| `session-ambiguous` | 1 | Có nhiều Session ID phân biệt | Dừng; chờ Master đối soát |
| `open-failed` | 4 | Không chạy được OpenCode, đầu vào sai, hoặc không có ID và lệnh mở lỗi | Dừng; báo lý do một lần |
| `blocked` | 4 | Agent, title hoặc prompt rỗng | Dừng; báo lý do một lần |

Tùy chọn `--dry-run` chỉ in lệnh, không mở phiên. Kết quả là `status=dry-run`, exit 0. Đây không phải xác minh.

Exit khác 0 không chứng minh phiên chưa mở. Adapter có thể đã tạo phiên trước khi lỗi. Khi chưa rõ, ORI dừng để Master đối soát. Không thử lại, không mở phiên khác, không tự chuyển sang mở thủ công.

### Giới hạn

Không dùng cơ chế phiên cha cho phiên primary.

Cờ cấm của lệnh mở phiên: `--auto`, `--server`, `--standalone`, `--fork`, `--archived`, `-c`, `--continue`, `-w`, `--worktree`, `--file`, `--session`.
