# Chạy test — bắt buộc (registry + script `registry`)

> **File này là bản duy nhất.** 6 persona — `jack` · `developer` · `impl-reviewer` · `test-engineer` · `code-reviewer` · `security-auditor` — trỏ về đây, không chép lại nội dung.
>
> Không chứa giá trị của repo nào: mọi giá trị đến từ nhánh `test` của file registry.
>
> 🔴 Thuật toán — mã nội dung, luật bỏ qua, kiểm `scope` — nằm **duy nhất** trong script `registry` (nguồn trong kit: `factory-infra/registry`, cài vào `~/.config/opencode/bin/registry` theo `docs/09-new-machine.md`). Persona **không** chép lại, không tự suy, không viết mã bằng tay.
>
> Script đọc và ghi artifact `subagent-registry.json` của task qua REST TMS.

Script là cài đặt cụ thể ở binding này cho nhóm thao tác lượt chạy test của [Task Store Adapter](../factory/factory-adapter/task-store-adapter.md). Adapter ở Factory chỉ yêu cầu chuyển đổi qua lại và giữ các định danh do store cấp; cách lập mã nội dung, đối chiếu phạm vi bao phủ và cách ghi lượt nằm ở script này.

### 1. Nơi ghi

Registry của task là **artifact `subagent-registry.json` trên task TMS** — đúng một artifact cho một task, không có file registry thứ hai, không có bản trong doc repo. Hai nhánh độc lập: `subagents` (session để resume — **chỉ Jack ghi**, bằng `artifact_put`) và `test` (tham số + lịch sử chạy test — **mọi persona ghi** qua script, REST).

Bốn khoá `test.config` là **toàn bộ** tham số của luật, do Jack chốt lúc mở flow. Persona **không** tự suy ra, **không** lấy giá trị của task khác làm mặc định.

| Khoá (`test.config.<khoá>`) | Nội dung |
|---|---|
| `fingerprint_paths` | danh sách đường dẫn / file đưa vào mã nội dung — **tương đối từ gốc repo** |
| `exclude` | danh sách mẫu `find -path` bị loại khỏi mã |
| `full_suite` | lệnh chạy toàn bộ suite của task |
| `scope_rule` | câu nói `full` và một file bao phủ những gì |

Ví dụ cho một task Python — **chỉ là ví dụ**, thay bằng `test.config` của task đang làm:

```json
"test": {
  "config": {
    "fingerprint_paths": ["src/", "tests/", "migrations/", "pyproject.toml", "alembic.ini"],
    "exclude": ["*/__pycache__/*", "*.pyc"],
    "full_suite": "pytest -q",
    "scope_rule": "full bao phủ mọi phạm vi; một file bao phủ chính nó và file::test"
  }
}
```

### 2. Ba lệnh — đúng thứ tự này

```bash
~/.config/opencode/bin/registry config <ref>                                       # Jack, lúc mở BUILD
~/.config/opencode/bin/registry check <ref> <scope>                                # TRƯỚC khi chạy test
~/.config/opencode/bin/registry write <ref> <scope> pass|fail <giây> "<tổng kết>"  # NGAY sau khi chạy
```

Cấu hình REST của script:

| Biến | Nội dung |
|---|---|
| `TMS_BASE_URL` | gốc REST của TMS, mặc định `https://tms.markp.space` |
| `TMS_API_KEY` | key máy; ưu tiên biến này |
| `TMS_API_KEY_FILE` | file key, mặc định `~/.secrets/tms-api-key`; dùng khi không có `TMS_API_KEY` |

Thiếu cả hai nguồn key ⇒ exit 1, không ghi.

`check` in ra **đúng một dòng**, và quyết định theo mã thoát:

| Ra | Mã | Làm gì |
|---|---|---|
| `run` | 0 | chạy test như đã định |
| `bỏ qua <scope>: mã <mã> = runs[i] <at> <scope> <result>` | 10 | **không chạy, không ghi**; báo lại đúng dòng đó |
| `[registry] …` | 1 | lỗi tham số / `test.config` / JSON ⇒ **không chạy, không ghi**, báo người làm |

`write` tự tính mã, tự kiểm `scope` + `result`, tự **đọc bản mới nhất rồi ghi lại toàn bộ** (chỉ sửa nhánh `test`), và **từ chối ghi** khi `test.config` thiếu, `scope` sai quy ước, registry không phải object JSON, hoặc TMS trả lỗi. Nó **không** sửa `subagents`.

`registry fingerprint <ref>` in mã nội dung — chỉ để soi khi chẩn đoán, không bắt buộc trong luồng chạy.

🔴 Ba lệnh chạy từ **gốc code repo nơi test chạy** (`git rev-parse --show-toplevel`); `scope` và mã nội dung tính theo repo đó. Registry nằm trên task TMS; truyền `<ref>` của task, không truyền đường dẫn file. Không chạy lệnh từ docs repo: trong docs repo các `fingerprint_paths` (`src/`, `tests/`…) không tồn tại ⇒ mã nội dung = SHA1 của chuỗi rỗng (`da39a3ee5e6b`) cho mọi lần ⇒ mọi scope bị `bỏ qua`. Dấu hiệu: stderr in `[registry] không thấy <path>`. Task nhiều repo: chạy lệnh trong repo tương ứng với `<prefix>` của `scope`.

### 3. `scope`

Đường dẫn tương đối từ gốc repo, không `./` đầu, không `/` cuối, **không khoảng trắng**.

| `scope` | Lần chạy | Bao phủ |
|---|---|---|
| `full` | lệnh `full_suite` của task | mọi phạm vi (task nhiều repo: cả hai) |
| `<prefix>:full` | full của một repo trong task nhiều repo (`be:full`, `fe:full`) | mọi scope cùng `<prefix>` |
| `<file>` | một file | chính nó và `<file>::<test>` |
| `<file>::<test>` | một test | chỉ chính nó |

Bộ lọc chỉ chọn theo **tên** (không phải đường dẫn) không tạo được scope tiền tố ⇒ ghi `full`: chạy rộng hơn thực tế là hướng an toàn, không bao giờ bỏ qua nhầm. Thư mục (`tests/unit`) **không** bao phủ file trong nó — cố ý như vậy.

### 4. Luật bỏ qua (script đã cài — dùng, không cần hiểu)

- Bỏ qua khi: cùng `fingerprint` **và** mục trước `result = pass` **và** scope của mục đó bao phủ scope định chạy.
- `fail` ở cùng mã chặn mọi lần bỏ qua.
- Băm **nội dung**, không dùng `HEAD`/`git diff`: cùng nội dung ⇒ cùng mã, ở mọi nhánh, mọi worktree, mọi agent. Chỉ đổi comment cả dòng ⇒ mã không đổi. `test.config` trỏ path không tồn tại ⇒ script cảnh báo, xem lại config.
- Bỏ qua thì **không ghi gì**: `runs` chỉ chứa lần chạy thật.
- `write` gọi lại với cùng `fingerprint` + `scope` + `result` thì in `ok … (đã có, không ghi)` và **không** POST — không sinh `rev` mới.
- 🔴 **Không chạy lại để "xác minh độc lập".** Reviewer thứ hai gặp `bỏ qua` thì đọc `test.runs` + đọc code; chỉ chạy lại khi mã đã đổi hoặc mục trước `fail`.

### 5. Cấu trúc `subagent-registry.json`

| Khoá | Ai ghi | Nội dung |
|---|---|---|
| `project` · `task` · `created_at` | Jack, lúc tạo artifact | danh tính task |
| `workspace` | Jack, lúc tạo artifact | nơi làm việc: repo · branch · có worktree hay không |
| `subagents` | Jack, sau mỗi lần spawn | mỗi persona: `session_id` · `status` · `round` · `last_result` · `notes` |
| `test.config` | Jack, lúc mở flow | 4 khoá ở §1 |
| `test.runs` | mọi persona, qua `registry write` | mỗi mục: `fingerprint` · `scope` · `result` · `at` · `duration_s` · `summary` — mới nhất ở đầu, tối đa 10 |
| `test.last` | script, khi ghi | bản sao `test.runs[0]`, kể cả khi `result` là `fail` |

- Mỗi lần ghi sinh `rev` mới; bản cũ giữ nguyên (append-only).
- Một task đúng một artifact loại `subagent-registry.json`, một worktree. Không thêm khoá nhận diện worktree.
- `subagents` và `test` độc lập: persona chỉ đọc `subagents`, chỉ ghi `test`.
