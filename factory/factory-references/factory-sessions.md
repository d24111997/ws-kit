# Session resume — `factory-sessions.json`

> **Phạm vi: cài đặt của bản đang chạy, không phải mô tả Factory v0. Thay ở T-270.**

> Chỉ `factory-jack` ghi file này, qua `factory-sessions.py`. Không dùng file này làm bằng chứng duyệt. File nằm trong `artifact_root`.

## Mục đích

Giữ `session_id`, `round` và `status` của subagent để resume. Không giữ bản ghi duyệt. Không giữ test run.

## Schema `factory-sessions/v1`

```json
{
  "schema": "factory-sessions/v1",
  "order": "order-01-khoi-tao",
  "subagents": {
    "factory-developer": {
      "session_id": "ses_abc123",
      "status": "active",
      "round": 1,
      "last_result": null,
      "notes": ""
    }
  }
}
```

## Luật

- Chỉ có `subagents`. Không có `approvals`, không có `runs`.
- Agent ID phải bắt đầu `factory-`.
- `session_id` khớp `^ses_[A-Za-z0-9]+$`.
- Status: `pending`, `active`, `done`, `fix-required`.
- Resume bằng `sessionID` đã lưu. Sau ba vòng `Fix Required` thì spawn mới và ghi lý do vào `notes`.
- Không dùng registry của kit. Không đọc session cache của kit. Không chia sẻ file với kit.

## Lệnh

```bash
python3 factory-scripts/factory-sessions.py init --artifact-root <abs> --order <order-id>
python3 factory-scripts/factory-sessions.py record --artifact-root <abs> \
  --agent factory-developer --session-id ses_abc123 --status active --round 1
python3 factory-scripts/factory-sessions.py show --artifact-root <abs>
```

`init` từ chối ghi đè. `record` cập nhật theo agent.
