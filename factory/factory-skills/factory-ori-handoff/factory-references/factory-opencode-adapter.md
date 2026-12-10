# OpenCode — Adapter cho Factory handoff

Tài liệu này chỉ dùng cho ORI trong lượt handoff khi Harness là OpenCode. Đây không phải tài liệu OpenCode chung.

ORI không gọi OpenCode trực tiếp. ORI gọi Adapter `factory-scripts/factory-opencode-dispatch.py`. Adapter làm ba năng lực trong một lần gọi: mở phiên (`open`), lấy Session ID (`identify`) và đọc metadata (`inspect`). Adapter không có chế độ chỉ `inspect` cho phiên đã mở.

## Gọi Adapter

```bash
python3 factory-skills/factory-ori-handoff/factory-scripts/factory-opencode-dispatch.py \
  --workspace "<absolute workspace>" \
  --agent "<agent>" \
  --title "<stage> — d-<NN>-<stage_token>-<random8>" \
  --handoff "<absolute Stage Brief path>"
```

- `--workspace`: đường dẫn tuyệt đối của `stages[].workspace`, hoặc `repo_map[stage].expected_workspace` trong order JSON.
- `--agent`: agent của stage trong `agent_map`, ví dụ `factory-jack`.
- `--title`: tiêu đề phiên, phải chứa `dispatch_ref`.
- `--handoff`: đường dẫn tuyệt đối của Stage Brief. File phải là regular file, không symlink. Không có trần kích thước.

Adapter từ chối workspace không phải directory, handoff không hợp lệ, hoặc agent hay title rỗng. Khi đó Adapter không mở phiên.

## Việc Adapter làm

1. **`open`:** chạy lệnh mở phiên trong `--workspace`, foreground. Nội dung Stage Brief là prompt.
2. **`identify`:** đọc output NDJSON. Tìm khoá `sessionID` hoặc `session_id` trong mọi dòng, kể cả object hoặc array lồng nhau. Bỏ giá trị rỗng và trùng.
3. **Kiểm số ID:** cần đúng một ID phân biệt, khớp `^ses_[A-Za-z0-9]+$`. Nhiều ID trả `dispatch-ambiguous`. Không có ID hợp lệ trả `session-unverified` hoặc `dispatch-failed`. Không chọn dòng đầu, không chọn phiên mới nhất, không cắt output để đoán.
4. **`inspect`:** đọc metadata đúng một lần bằng endpoint theo ID, trong workspace đã duyệt. So bốn trường: `data.id`, `data.agent`, `data.location.directory` và `data.title`. Lệch một trường là `session-unverified`.

ORI đọc trường `session` trong JSON output. ORI không tự parse NDJSON. Adapter không ghi state.

## Lệnh bên trong Adapter

```bash
opencode run --agent "<agent>" \
  --title "<stage> — d-<NN>-<stage_token>-<random8>" \
  --format json \
  "$(cat -- "$HANDOFF_PATH")"
```

`--format json` trả NDJSON. Endpoint theo ID trả `{data: {...}}`. Adapter chỉ dùng endpoint theo ID:

```bash
cd "$WORKSPACE" && opencode api get /api/session/<validated-session-id>
```

Lệnh đọc chỉ đọc. Không thêm flag, header, body hay param. Không đọc `messages` hay output của tool. Không dùng endpoint danh sách session.

## Kết quả và hành động

| `status` | Exit | Nghĩa | ORI làm |
|---|---|---|---|
| `session-verified` | 0 | Đúng một Session ID, metadata khớp | Sang bước 8a của skill handoff |
| `session-unverified` | 1 | ID sai pattern, inspect lỗi hoặc metadata lệch | Dừng; bước 9 |
| `session-unverified` | 4 | Không có Session ID và lệnh mở chạy thành công | Dừng; bước 9 |
| `dispatch-ambiguous` | 1 | Có nhiều Session ID phân biệt | Dừng; bước 9 |
| `dispatch-failed` | 4 | Không chạy được OpenCode, đầu vào sai, hoặc không có ID và lệnh mở lỗi | Dừng; bước 9 |
| `blocked` | 4 | Agent hoặc title rỗng | Dừng; bước 9 |

Tùy chọn `--dry-run` chỉ in lệnh, không mở phiên. Kết quả là `status=dry-run`, exit 0. Đây không phải xác minh.

Exit khác 0 không chứng minh phiên chưa mở. Adapter có thể đã tạo phiên trước khi lỗi. Khi chưa rõ, ORI dừng để người làm đối soát. Không thử lại, không mở phiên khác, không tự chuyển sang mở thủ công.

## Giới hạn

Áp chính sách ở [Factory harness](../../../factory-references/factory-harness.md): foreground, không chạy nền, không poll, không dùng cờ bỏ qua kiểm tra. Không dùng cơ chế phiên cha cho phiên primary.

Cờ cấm của lệnh mở phiên: `--auto`, `--server`, `--standalone`, `--fork`, `--archived`, `-c`, `--continue`, `-w`, `--worktree`, `--file`, `--session`.
