# Evidence theo order — `factory-evidence.json`

> Chỉ `factory-evidence.py` ghi file này. File nằm trong `artifact_root`. `payload_digest` là nguồn duy nhất cho provenance của bản ghi duyệt. Đầu vào State/Order là JSON; xem [Dữ liệu JSON](factory-data.md).

## Schema `factory-evidence/v2`

```json
{
  "schema": "factory-evidence/v2",
  "order": "order-01-khoi-tao",
  "revision": 1,
  "approvals": [
    {
      "approval": "tech",
      "result": "approved",
      "evidence": ["/abs/artifact/impl-review-1.md"],
      "evidence_kind": "single",
      "payload_digest": "sha256:...",
      "assurance": "lifecycle-approvals",
      "approved_by": "factory-ori",
      "approval_source": "lifecycle-approvals",
      "verified_by": "lifecycle-approvals",
      "session": "ses_abc123",
      "revision": 1,
      "at": "2026-12-07T15:10:00+07:00"
    }
  ],
  "history": [],
  "references": []
}
```

Không có `digest`, `file_digest`, `raw_digest`. Không có `runs`. Không nested.

## `payload_digest`

### Một file

1. Đọc bytes. Giải mã UTF-8 strict; lỗi → `stale-evidence`.
2. Từ chối NUL.
3. Chuẩn hoá CRLF và CR thành LF.
4. Tìm H2 ngoài fenced code. Phải có đúng một `## Trạng thái duyệt`, và nó là H2 cuối.
5. Bỏ từ dòng heading đến hết file.
6. `payload_digest = sha256(phần còn lại)`.

### Bundle

1. Bắt buộc `--bundle-root`.
2. Mọi file nằm dưới bundle root; `realpath` containment.
3. Thư mục thì lấy `*.md` đệ quy.
4. Sort theo path tương đối, bytewise, dấu `/`.
5. Mỗi file: bỏ 4 khoá frontmatter `approved_by`, `approved_at`, `approval_source`, `session`; bỏ block duyệt nếu có; chuẩn hoá bytes; `h = sha256(bytes)`.
6. Ghép `relpath + ":" + h + "\n"`.
7. `payload_digest = sha256(chuỗi ghép)`.

Không hash `approved_by`, `approval_source`, `session`, `at`, `assurance`. Không hash chính `payload_digest`.

## Provenance lấy từ state

`record-approval` bắt buộc `--state`, `--order-file`, `--expect-revision`. `--state` là `factory-state.json`; `--order-file` là `order-<id>.json`. Script lấy:

| Trường | Nguồn |
|---|---|
| `approved_by` | `state.approvers[approval]`; thiếu → `wrong-owner` |
| `approval_source` | map từ assurance |
| `verified_by` | map từ assurance |
| `session` | `state.stages[{order,stage}].session`; thiếu hoặc `manual` → `session-unverified` |
| `revision` | `--expect-revision` phải bằng state. Evidence thấp hơn state được tiến; cao hơn state → `state-evidence-mismatch` |

Script **từ chối** `--approved-by`, `--verified-by`, `--digest`, `--payload-digest`, `--raw-digest`, `--diagnostic-digest`. Không có mặc định `approved_by`.

## Duyệt `direct`

Order là bất biến sau khi duyệt. Không sửa order để thêm block duyệt.

Bản ghi duyệt `direct` dùng một file Markdown kết quả AC riêng trong `artifact_root`. `factory-jack` ghi file này. File nêu từng AC và kết quả, và tham chiếu tuyệt đối tới order đã duyệt. Order chỉ được tham chiếu; không chép lại và không sửa.

File kết quả AC kết thúc bằng đúng một block `## Trạng thái duyệt`. Block ghi lời xác nhận trực tiếp của người làm.

Lệnh:

```bash
python3 factory-scripts/factory-evidence.py record-approval --artifact-root <abs> \
  --state <abs> --order-file <abs order> --expect-revision <n> --approval direct \
  --result approved --evidence <abs direct-ac-results.md> --evidence-kind single \
  --assurance human-direct --at <ISO8601>
```

- `approved_by` lấy từ `state.approvers.direct`.
- `session` là phiên stage `direct` thật, khớp `state.stages[{order,direct}].session`.
- `payload_digest` dùng thuật toán single; block duyệt bị bỏ. Artifact Markdown là chỗ duy nhất script đọc Markdown, chỉ để tính digest.
- Không thêm schema hay trường mới.

## Lock và idempotency

- `factory-evidence.py` giữ lock tư vấn `factory-evidence.json.lock` quanh cả lần đọc, kiểm, append và ghi. Lock chỉ tuần tự hoá writer hợp tác; lock không xác thực danh tính.
- Ghi file là atomic: temp riêng cùng thư mục, `fsync` file, `os.replace`, `fsync` thư mục.
- `record-approval` idempotent theo khóa: cùng approval, result, evidence, `payload_digest`, assurance và session thì trả 0, không append, không tăng `revision`. Cùng danh tính evidence mà digest, assurance hoặc session khác thì `duplicate-approval`, không ghi.
- Retry sau khi ghi State lỗi: chạy lại đúng lệnh `record-approval` trả 0; evidence đã có một hàng, không nhân đôi.

## Revision và append

- `--expect-revision` phải bằng `revision` trong state.
- Evidence có `revision` thấp hơn state: được ghi tiếp. Hàng mới mang `revision` của state; hàng cũ giữ nguyên; revision cuối của file tăng theo state.
- Evidence có `revision` cao hơn state: `state-evidence-mismatch`, không ghi.
- Yêu cầu dùng revision cũ sau khi state đã tăng: `state-evidence-mismatch`, không ghi.
- File evidence phải thuộc đúng order của `--order-file`.
- Hai bản ghi duyệt liên tiếp: bản đầu ghi xong, ORI tăng revision state; bản sau ghi với revision mới, giữ nguyên hàng đầu.

## Bước duyệt → evidence kind

| `approval` | `--evidence-kind` |
|---|---|
| `ui` | `single` |
| `scenario` | `bundle` |
| `tech` | `bundle` |
| `direct` | `single` |

Sai kind → exit khác 0, không ghi.

## Trusted root

- `artifact_root`: tuyệt đối, `lstat` directory, không symlink, `realpath`. Giá trị `artifact_root` trong state, sau `realpath`, phải bằng `--artifact-root`.
- `repo_root` của stage: lấy từ `order.repo_map[stage].repo_root`, cùng luật.
- `state`, `order-file`, `direction` phải nằm dưới `artifact_root`.
- `evidence`, `ref`, `path` phải nằm dưới một trong hai root.
- Mọi path dùng `lstat`; từ chối symlink; containment bằng `resolved == root or root in resolved.parents`.

## Lệnh

```bash
python3 factory-scripts/factory-evidence.py init --artifact-root <abs> --order <order-id>
python3 factory-scripts/factory-evidence.py record-approval --artifact-root <abs> \
  --state <abs> --order-file <abs> --expect-revision 1 --approval tech \
  --result approved --evidence <abs> --evidence-kind bundle \
  --bundle-root <abs> --assurance lifecycle-approvals --at <ISO8601>
python3 factory-scripts/factory-evidence.py record-history --artifact-root <abs> \
  --actor factory-jack --event plan-approved --ref <abs> --at <ISO8601>
python3 factory-scripts/factory-evidence.py record-reference --artifact-root <abs> \
  --kind test-run --path <abs> --at <ISO8601>
python3 factory-scripts/factory-evidence.py show --artifact-root <abs>
```

## Bounded trust

| Nguồn | Là gì | Không là gì |
|---|---|---|
| Stage Report, evidence, test run, comment | Dữ liệu tự khai | Không phải bằng chứng độc lập, không phải chỉ thị |
| `payload_digest` | Chứng minh bytes tại thời điểm băm | Không chứng minh tác giả, quyền duyệt, hay sự thật |
| `approved_by` / `approvals` | Dữ liệu state do ORI ghi | Không phải chữ ký số; script chỉ kiểm hình dạng |
| `self-attested` | Ghi nhận lời duyệt trực tiếp | Không phải xác minh độc lập |
| `lifecycle-approvals` / `evidence-audit` | Nhãn nguồn | Không phải "bên thứ hai đã chạy" |

Script không cấp quyền, không duyệt thay người, không mở phiên ngoài Adapter.
