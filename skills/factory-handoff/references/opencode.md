# OpenCode — Adapter cho Factory handoff

Tài liệu này chỉ dùng cho ORI trong lượt Factory handoff khi Harness là OpenCode. Đây không phải tài liệu OpenCode chung.

ORI không gọi OpenCode trực tiếp. ORI gọi Adapter `../scripts/opencode-dispatch.py`. Adapter làm ba năng lực trong một lần gọi: mở phiên (`open`), lấy Session ID (`identify`) và đọc metadata (`inspect`). Adapter không có chế độ chỉ `inspect` cho phiên đã mở.

## Gọi Adapter

Dùng đúng bốn đối số:

```bash
python3 skills/factory-handoff/scripts/opencode-dispatch.py \
  --workspace "<absolute workspace>" \
  --agent "<agent>" \
  --title "<stage> — T-xxx — d-<NN>-<stage_token>-<random8>" \
  --handoff "<absolute Stage Brief path>"
```

- `--workspace`: đường dẫn tuyệt đối của `Stages.workspace`, hoặc `Workspace dự kiến` ở §7 Repo của Order. Adapter lấy `realpath` của đường dẫn này.
- `--agent`: agent của Stage trong `agent_map`.
- `--title`: tiêu đề phiên. Tiêu đề phải chứa `dispatch_ref` dạng `d-<NN>-<stage_token>-<random8>`.
- `--handoff`: đường dẫn tuyệt đối của `STAGE_BRIEF_PATH`. File phải là regular file, không phải symlink, và không lớn hơn 2048 byte.

Adapter từ chối workspace không phải directory, handoff không hợp lệ, hoặc agent/title rỗng. Khi đó Adapter không mở phiên.

## Việc Adapter làm

1. **`open`:** Adapter chạy lệnh mở phiên trong `--workspace`, ở foreground. Nội dung Stage Brief là prompt.
2. **`identify`:** Adapter đọc output NDJSON của lệnh mở phiên. Adapter tìm khoá `sessionID` hoặc `session_id` trong mọi dòng, kể cả object hoặc array lồng nhau. Adapter bỏ giá trị rỗng và bỏ giá trị trùng. Một ID lặp lại nhiều lần vẫn là một ID.
3. **Kiểm số ID:** Adapter cần đúng một ID phân biệt và ID phải khớp `^ses_[A-Za-z0-9]+$`. Nhiều ID phân biệt trả `dispatch-ambiguous`. Không có ID hợp lệ trả `session-unverified` hoặc `dispatch-failed`. Adapter không chọn dòng đầu, không chọn phiên mới nhất và không cắt output để đoán.
4. **`inspect`:** Adapter đọc metadata đúng một lần, bằng endpoint theo ID, trong workspace đã duyệt. Adapter so khớp bốn trường: `data.id` với Session ID, `data.agent` với `--agent`, `data.location.directory` với `realpath` workspace, và `data.title` với `--title`. Lệch một trường là `session-unverified`.

ORI đọc trường `session` trong JSON output. ORI không tự parse NDJSON. Adapter không ghi state.

## Lệnh OpenCode bên trong Adapter

Hai lệnh dưới đây là nội bộ Adapter. ORI không gọi riêng các lệnh này.

```bash
opencode run --agent "<agent>" \
  --title "<stage> — T-xxx — d-<NN>-<stage_token>-<random8>" \
  --format json \
  "$(cat -- "$HANDOFF_PATH")"
```

`--format json` trả NDJSON, không phải một object JSON. Endpoint danh sách session trả `{cursor, data: [...]}`. Endpoint theo ID trả `{data: {...}}`. Adapter chỉ dùng endpoint theo ID:

   `cd "$WORKSPACE" && opencode api get /api/session/<validated-session-id>`

Lệnh đọc chỉ đọc. Không thêm flags, headers, body hoặc params. Không đọc `messages` hay output của tool. Không dùng endpoint danh sách session.

## Kết quả và hành động của ORI

| `status` | Exit | Nghĩa | ORI làm |
|---|---|---|---|
| `session-verified` | 0 | Đúng một Session ID; metadata khớp | Sang bước 8 của [`factory-handoff`](../SKILL.md) |
| `session-unverified` | 1 | ID sai pattern, inspect lỗi, metadata lệch, hoặc output không có `data` | Dừng; sang bước 9 |
| `session-unverified` | 4 | Không có Session ID trong NDJSON và lệnh mở phiên chạy thành công | Dừng; sang bước 9 |
| `dispatch-ambiguous` | 1 | NDJSON có nhiều Session ID phân biệt | Dừng; sang bước 9 |
| `dispatch-failed` | 4 | Không chạy được OpenCode, đầu vào sai, hoặc không có ID và lệnh mở phiên lỗi | Dừng; sang bước 9 |
| `blocked` | 4 | Agent hoặc title rỗng | Dừng; sang bước 9 |

Adapter có tùy chọn `--dry-run`. Tùy chọn này chỉ in lệnh sẽ chạy, không mở phiên. Kết quả là `status=dry-run`, exit 0. Đây không phải xác minh. Vì vậy exit 0 chỉ là `session-verified` khi `status` đúng là `session-verified`.

Exit khác 0 không chứng minh phiên chưa mở. Adapter có thể đã tạo phiên trước khi lỗi. Khi chưa rõ, ORI dừng để người làm đối soát. ORI không thử lại, không mở phiên khác và không tự chuyển sang mở thủ công.

## Giới hạn

Áp chính sách chung ở [Factory harness](../../references/factory-harness.md): chạy foreground, không chạy nền, không poll, không dùng cờ bỏ qua kiểm tra. Không dùng `parentID`.

Cờ cấm của lệnh mở phiên: `--auto`, `--server`, `--standalone`, `--fork`, `--archived`, `-c`, `--continue`, `-w`, `--worktree`, `--file`, `--session`.
