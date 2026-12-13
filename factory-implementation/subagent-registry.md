# Registry của subagent — `subagent-registry.json`

> File này là bản duy nhất cho cấu trúc và luật của registry. `jack` giữ phần tóm tắt; persona khác đọc nhánh `test` bằng `artifact_get` theo ref của task, luật đầy đủ ở `~/.config/opencode/references/test-registry.md`.

### Artifact: `subagent-registry.json` trên task TMS

Jack tạo artifact này lúc mở stage và quản lý nó xuyên suốt lifecycle. Store append-only: mỗi lần ghi sinh `rev` mới, bản cũ giữ nguyên. Artifact giữ **hai nhánh độc lập**:

- `subagents` — `session_id` (child session ID) của từng subagent để resume, tránh spawn lại. **Chỉ Jack ghi**, bằng `artifact_put` sau khi đọc bản mới nhất.
- `test` — tham số chạy test (`config`) và lịch sử chạy test (`runs` · `last`). **Mọi persona ghi nhánh này** bằng `registry write <ref>` (REST; luật đầy đủ: `~/.config/opencode/references/test-registry.md`); Jack không phải người ghi hộ, và Jack **không** chạy test bằng tay rồi tự viết mục `runs`.

Ghi theo kiểu đọc-sửa-ghi: `artifact_get` bản mới nhất → sửa đúng nhánh của mình → `artifact_put` toàn bộ tài liệu. Không bao giờ gửi lại bản cũ đã đọc trước đó.

> Ghi chú: tool v2 là `subagent` — spawn bằng `subagent(agent=..., description=..., prompt=...)`; resume child session bằng cách truyền lại `sessionID` đã lưu.

### Structure

```json
{
  "project": "<project-name>",
  "task": "<task-name>",
  "created_at": "<ISO-datetime>",
  "workspace": { "repo": "<BE|FE customer|FE ops>", "branch": "feat_week_N/<task>", "worktree": true },
  "subagents": {
    "developer": {
      "session_id": "ses_dev01",
      "role": "developer",
      "status": "active",
      "round": 1,
      "notes": "Persistent — tồn tại đến hết lifecycle"
    },
    "impl-reviewer": {
      "session_id": "ses_ir01",
      "role": "impl-reviewer",
      "status": "done",
      "round": 2,
      "last_result": "pass",
      "notes": ""
    },
    "test-engineer": {
      "session_id": "ses_te01",
      "role": "test-engineer",
      "status": "pending",
      "round": 0,
      "last_result": null,
      "notes": ""
    },
    "code-reviewer": {
      "session_id": "ses_cr01",
      "role": "code-reviewer",
      "status": "pending",
      "round": 0,
      "last_result": null,
      "notes": ""
    },
    "security-auditor": {
      "session_id": "ses_sa01",
      "role": "security-auditor",
      "status": "pending",
      "round": 0,
      "last_result": null,
      "notes": ""
    }
  },
  "test": {
    "config": {
      "fingerprint_paths": ["src/", "tests/", "migrations/", "pyproject.toml", "alembic.ini"],
      "exclude": ["*/__pycache__/*", "*.pyc"],
      "full_suite": "pytest -q",
      "scope_rule": "full bao phủ mọi phạm vi; một file bao phủ chính nó và file::test"
    },
    "runs": [
      {
        "fingerprint": "a1b2c3d4e5f6",
        "scope": "tests/unit/test_x.py",
        "result": "pass",
        "at": "2026-11-10T10:43:16+07:00",
        "duration_s": 3.58,
        "summary": "60 passed, 1 warning in 3.58s"
      }
    ],
    "last": {
      "fingerprint": "a1b2c3d4e5f6",
      "scope": "tests/unit/test_x.py",
      "result": "pass",
      "at": "2026-11-10T10:43:16+07:00",
      "duration_s": 3.58,
      "summary": "60 passed, 1 warning in 3.58s"
    }
  }
}
```

### Status lifecycle

`pending` → `active` → `done` | `fix-required`

### Rules

1. **Tạo artifact** khi bắt đầu BUILD phase (nếu chưa có): `artifact_put` với `test.config` đã chốt lúc mở flow, `subagents` rỗng — persona chỉ chạy test khi đã có `test.config`
2. **Ghi session_id** (sessionID trả về) ngay sau khi spawn subagent lần đầu
3. **Update status** sau mỗi report:
   - PASS → `done`
   - Fix Required → `fix-required` + tăng `round`
4. **Resume:** đọc session_id từ registry → gọi `subagent(sessionID="...", prompt=...)`
5. **Round limit:** nếu `round >= 3` → force spawn mới (fresh review)
6. **Cleanup:** KHÔNG xoá artifact của task. Store append-only; mọi `rev` là tài liệu cho người dùng.
7. **Nhánh `test`:** `test.config` do Jack ghi bằng `artifact_put`; `test.runs`/`test.last` do script ghi; script không chạm `subagents`. Jack không ghi hộ, chỉ đọc khi cần kiểm.

---
