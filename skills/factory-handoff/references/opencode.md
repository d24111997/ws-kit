# OpenCode implementation details

Adapter mẫu: [`../scripts/opencode-dispatch.py`](../scripts/opencode-dispatch.py) — mở phiên, `identify`, `inspect` trong một lượt. Chỉ dùng khi Harness là OpenCode. Adapter này không có chế độ chỉ `inspect` cho phiên đã mở.

- Dấu hiệu neo: `--title` chứa `dispatch_ref`; khi mở phiên độc lập, không dùng `parentID`.
- Cờ cấm: `--auto`, `--server`, `--standalone`, `--fork`, `--archived`, `-c`, `--continue`, `-w`, `--worktree`, `--file`.

```bash
opencode run --agent "<agent>" \
  --title "<stage> — T-xxx — d-<NN>-<stage_token>-<random8>" \
  --format json \
  "$(cat -- "$HANDOFF_PATH")"
```

- **`identify`:** `--format json` là NDJSON, không phải một object; `sessionID` có thể nằm ở nhiều dòng hoặc trong object lồng. Adapter gom `sessionID` distinct và nonempty; phải có **đúng một**; validate `^ses_[A-Za-z0-9]+$`; fail-closed nếu 0/>1/trùng/unexpected; không lấy dòng đầu/newest. Caller dùng `session` trong JSON output, không tự parse NDJSON.
- **`inspect`:** đúng một lần, trong workspace đã duyệt, default server. Endpoint danh sách session trả `{cursor, data: [...]}`, còn endpoint theo id trả `{data: {...}}` — adapter đọc đúng shape theo id:

   `cd "$WORKSPACE" && opencode api get /api/session/<validated-session-id>`

  Không extra flags/headers/body/params, không `messages`/tools. Khớp exact: `data.id` = session, `data.agent` = agent đã đưa vào `open`, `data.location.directory` = `realpath` workspace, `data.title` = `--title` đã đưa vào `open` (chứa `dispatch_ref`).
- Khi xác minh thành công, Adapter trả `session-verified` kèm Session ID. Adapter không ghi state. Ô ghi trạng thái theo bước 8 của [`factory-handoff`](../SKILL.md). Không retry, không đọc lần hai, không tự chuyển sang mở thủ công nếu chưa biết phiên đã mở hay chưa.
- **Exit code:** 0 = `session-verified`; 1 = `session-unverified`/`dispatch-ambiguous`; 4 = `dispatch-failed`/`blocked`. Exit khác 0 **không** chứng minh phiên chưa mở — adapter có thể đã tạo phiên trước khi lỗi; không relaunch khi chưa đối soát.
