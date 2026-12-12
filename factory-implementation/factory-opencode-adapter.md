# OpenCode — Adapter mở phiên cho Factory

Tài liệu này chỉ dùng cho ORI trong lượt mở phiên khi Harness là OpenCode. Đây không phải tài liệu OpenCode chung.

ORI không gọi OpenCode trực tiếp. ORI gọi Adapter `factory-implementation/factory-opencode-open.py`. Adapter làm ba năng lực trong một lần gọi: mở phiên (`open`), lấy Session ID (`identify`) và đọc metadata (`inspect`).

## Gọi Adapter

```bash
python3 factory-implementation/factory-opencode-open.py \
  --workdir "<absolute workspace>" \
  --agent "<agent>" \
  --title "<mã Task> — <title Task>" \
  --prompt "<mã Task>. Đọc Task từ kho trước khi làm. ..."
```

- `--workdir`: thư mục làm việc suy từ `repo` + `branch` của Task.
- `--agent`: agent của `assignee` trong kit, ví dụ `factory-jack`.
- `--title`: title phiên, phải chứa mã Task.
- `--prompt`: prompt mở phiên, phải chứa mã Task và yêu cầu đọc Task từ kho.

Adapter từ chối workspace không phải directory, hoặc agent, title hay prompt rỗng. Khi đó Adapter không mở phiên.

## Việc Adapter làm

1. **`open`:** chạy lệnh mở phiên trong `--workdir`, foreground. Nội dung `--prompt` là prompt của phiên.
2. **`identify`:** đọc output NDJSON. Tìm khoá `sessionID` hoặc `session_id` trong mọi dòng, kể cả object hoặc array lồng nhau. Bỏ giá trị rỗng và trùng.
3. **Kiểm số ID:** cần đúng một ID phân biệt, khớp `^ses_[A-Za-z0-9]+$`. Nhiều ID trả `session-ambiguous`. Không có ID hợp lệ trả `session-unverified` hoặc `open-failed`. Không chọn dòng đầu, không chọn phiên mới nhất, không cắt output để đoán.
4. **`inspect`:** đọc metadata đúng một lần bằng endpoint theo ID, trong workspace đã duyệt. So bốn trường: `data.id`, `data.agent`, `data.location.directory` và `data.title`. Lệch một trường là `session-unverified`.

ORI đọc trường `session` trong JSON output. ORI không tự parse NDJSON. Adapter không ghi vào kho Task.

## Lệnh bên trong Adapter

```bash
opencode run --agent "<agent>" \
  --title "<mã Task> — <title Task>" \
  --format json \
  "<prompt>"
```

`--format json` trả NDJSON. Endpoint theo ID trả `{data: {...}}`. Adapter chỉ dùng endpoint theo ID:

```bash
cd "$WORKSPACE" && opencode api get /api/session/<validated-session-id>
```

Lệnh đọc chỉ đọc. Không thêm flag, header, body hay param. Không đọc `messages` hay output của tool. Không dùng endpoint danh sách session.

## Kết quả và hành động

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

## Giới hạn

Áp chính sách ở [Factory harness](factory-harness.md): foreground, không chạy nền, không poll, không dùng cờ bỏ qua kiểm tra. Không dùng cơ chế phiên cha cho phiên primary.

Cờ cấm của lệnh mở phiên: `--auto`, `--server`, `--standalone`, `--fork`, `--archived`, `-c`, `--continue`, `-w`, `--worktree`, `--file`, `--session`.
