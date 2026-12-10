# Factory test-run log — `factory-test-runs.json`

> **Phạm vi: cài đặt của bản đang chạy, không phải mô tả Factory v0. Thay ở T-270.**

> Hợp đồng của Factory test-run recorder/checker. Chỉ dùng `factory-test-runs.py`. Không gọi registry của kit. File nằm trong `artifact_root`.

## Vì sao tách

Factory test-run log quyết định skip và retest. Bằng chứng chỉ tham chiếu kết quả. Session chỉ để resume. Ba kho không gộp.

## Schema `factory-test-runs/v1`

```json
{
  "schema": "factory-test-runs/v1",
  "order": "order-01-khoi-tao",
  "config": {
    "fingerprint_paths": ["src/", "tests/"],
    "exclude": ["*/__pycache__/*", "*.pyc"],
    "full_suite": "pytest -q",
    "scope_rule": "full bao phủ mọi phạm vi; một file bao phủ chính nó"
  },
  "runs": [
    {
      "fingerprint": "a1b2c3d4e5f6",
      "scope": "full",
      "result": "pass",
      "at": "2026-12-07T15:00:00+07:00",
      "duration_s": 12.4,
      "summary": "120 passed"
    }
  ],
  "last": {
    "fingerprint": "a1b2c3d4e5f6",
    "scope": "full",
    "result": "pass",
    "at": "2026-12-07T15:00:00+07:00",
    "duration_s": 12.4,
    "summary": "120 passed"
  }
}
```

`runs` mới nhất ở đầu, tối đa 10 mục. `last` là bản sao `runs[0]`, kể cả khi `result` là `fail`.

## Bốn khoá `config`

| Khoá | Nội dung |
|---|---|
| `fingerprint_paths` | Đường dẫn hoặc file đưa vào mã nội dung, tương đối từ gốc repo |
| `exclude` | Mẫu loại khỏi mã |
| `full_suite` | Lệnh chạy toàn bộ suite |
| `scope_rule` | Câu nói `full` và một file bao phủ gì |

`factory-jack` chốt bốn khoá lúc mở order. Persona không tự suy, không lấy giá trị của order khác.

## Ba lệnh, đúng thứ tự

```bash
python3 factory-scripts/factory-test-runs.py init --artifact-root <abs> --order <order-id> --config <abs.json>
python3 factory-scripts/factory-test-runs.py check --artifact-root <abs> --scope <scope>
python3 factory-scripts/factory-test-runs.py write --artifact-root <abs> --scope <scope> \
  --result pass|fail --duration <giây> --summary "<tổng kết>"
```

- `init` một lần khi mở order. Từ chối ghi đè và từ chối config thiếu khoá.
- `check` trước khi chạy. In đúng một dòng.
- `write` ngay sau khi chạy.

`check` quyết định theo mã thoát:

| Ra | Mã | Làm gì |
|---|---|---|
| `run` | 0 | Chạy test như đã định |
| `skip <scope>: mã <mã> = runs <at> <scope> <result>` | 10 | Không chạy, không ghi |
| `[factory-test-runs] …` | 1 | Lỗi tham số hoặc config; không chạy, không ghi |

## Scope

Đường dẫn tương đối từ gốc repo, không `./` đầu, không `/` cuối, không khoảng trắng.

| `scope` | Bao phủ |
|---|---|
| `full` | Mọi phạm vi |
| `<file>` | Chính nó và `<file>::<test>` |
| `<file>::<test>` | Chỉ chính nó |

Thư mục không bao phủ file trong nó. Bộ lọc chỉ theo tên không tạo được scope tiền tố thì ghi `full`.

## Luật bỏ qua

- Nếu **bất kỳ** mục `fail` cùng fingerprint có `scope_overlaps` với scope định chạy → `check` trả `run`, exit 0, không xét `pass`.
- Nếu không có `fail` chặn: mục `pass` đầu tiên cùng fingerprint, xét mới đến cũ, có `covers` → `skip`, exit 10.
- `full` giao với mọi scope; cùng `<prefix>:full` giao nhau; cùng file trước `::` giao nhau.
- Fingerprint băm nội dung file, không dùng `HEAD` hay `git diff`. Cùng nội dung cho cùng mã ở mọi nhánh và worktree.
- Bỏ qua thì không ghi gì.
- Không chạy lại để "xác minh độc lập". Gặp `skip` thì đọc `runs` và đọc code. Chỉ chạy lại khi mã đã đổi hoặc mục trước `fail`.

## Giới hạn

- `runs` tự khai, không có danh tính tác giả.
- `pass` không chứng minh đã chạy.
- Bước soát chỉ đối chiếu fingerprint, thời điểm, scope và artifact.
- `factory-test-runs.py` không gọi registry bên ngoài và không cần vị trí ngoài.
