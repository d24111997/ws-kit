# Đơn — `<order-id>` (`order-<id>.json`)

> Mẫu cho Factory. `factory-ori` tạo đơn sau khi người làm duyệt định hướng.
> `<order-id>` khớp `^order-([0-9]{2})-[a-z0-9-]+$`, ví dụ `order-01-khoi-tao`.
> Dữ liệu máy nằm trong `<artifact_root>/order-<id>.json` (schema `factory-order/v1`). `order-<id>.md` là view tùy chọn cho người đọc; script không parse.
> Order bất biến sau khi tạo. `factory-state.json` là bản chuẩn cho trạng thái sống.

## 1. Schema `factory-order/v1`

```json
{
  "schema": "factory-order/v1",
  "order": "order-01-khoi-tao",
  "direction": "/abs/artifact_root/direction.md",
  "direction_metadata": "/abs/artifact_root/direction.json",
  "route": "GĐ1→GĐ2→GĐ3",
  "objective": ["Dựng màn hình danh sách đơn hàng"],
  "scope": ["Màn hình danh sách", "Bộ lọc trạng thái"],
  "out_of_scope": ["API thanh toán"],
  "acceptance_criteria": [
    {"id": "AC1", "text": "Màn hình render danh sách"},
    {"id": "AC2", "text": "Bộ lọc trả đúng kết quả"}
  ],
  "references": {
    "ui_handover": ["/abs/artifact_root/ui-handover-orders.md"],
    "scenario": ["/abs/scenario/SCN-ORDR-001-MAIN.md"],
    "other": ["/abs/artifact_root/design.md"]
  },
  "repo_map": [
    {"stage": "GĐ1", "repo": "fe", "repo_root": "/abs/fe", "expected_workspace": "/abs/fe"},
    {"stage": "GĐ2", "repo": "docs", "repo_root": "/abs/docs", "expected_workspace": "/abs/docs"},
    {"stage": "GĐ3", "repo": "fe", "repo_root": "/abs/fe", "expected_workspace": "/abs/fe"}
  ],
  "depends_on": [],
  "supersedes": [],
  "created_at": "2026-12-08T10:05:00+07:00"
}
```

## 2. Trường và luật

| Trường | Luật |
|---|---|
| `order` | khớp `^order-([0-9]{2})-[a-z0-9-]+$` |
| `direction` | đường dẫn tuyệt đối tới `direction.md` |
| `direction_metadata` | đường dẫn tuyệt đối tới `direction.json` trong cùng thư mục |
| `route` | dãy con liên tiếp của `direction.route`, giữ thứ tự |
| `objective`, `scope` | mảng không rỗng, không placeholder |
| `out_of_scope` | mảng, có thể rỗng |
| `acceptance_criteria` | không rỗng; `id` duy nhất dạng `AC<n>`; `text` không rỗng, không placeholder |
| `references` | khóa `ui_handover`, `scenario`, `other`; mọi đường dẫn tuyệt đối, không placeholder |
| `repo_map` | đúng một hàng mỗi stage trong route; `repo_root` là directory tuyệt đối; `expected_workspace` tuyệt đối và nằm trong `repo_root` |
| `depends_on` | id order, không self; target tồn tại và không chu trình do `state init` kiểm |
| `supersedes` | id order hoặc rỗng |
| `created_at` | ISO8601 có timezone |

Không có `status`, `approvals`, `agent_map`, `stages`, `evidence` hay `payload_digest` trong order. Các trường đó thuộc State.

## 3. Ghi đơn

```bash
python3 factory-scripts/factory-store.py order write --artifact-root <abs> \
  --input <abs order JSON>
python3 factory-scripts/factory-store.py order show --order-file <abs order JSON>
```

- Script kiểm `direction.json` là `approved-do` và route đơn nằm trong route đã duyệt.
- File đích `<artifact_root>/order-<id>.json` chỉ được tạo mới.
- File đã có mà nội dung khớp 1:1 thì no-op. Lệch thì `order-conflict`; không ghi đè, không sửa.
- `state init` nhận từng `--order-file`. Không quét thư mục, không có registry trung tâm.

## 4. View Markdown tùy chọn

`order-<id>.md` chỉ để người đọc. Có thể chứa mục tiêu, phạm vi, AC, repo map và phụ thuộc. Không bắt buộc. Script không parse. Nếu view lệch JSON thì JSON là nguồn chuẩn.

## 5. Stage theo route

| Route | Stage | Approval | Evidence bắt buộc |
|---|---|---|---|
| `GĐ1→GĐ2→GĐ3` | GĐ1 → GĐ2 → GĐ3 | UI → all-scenarios → lifecycle | handover UI, toàn bộ scenario được duyệt, evidence GĐ3 |
| `GĐ2→GĐ3` | GĐ2 → GĐ3 | all-scenarios → lifecycle | scenario, evidence GĐ3 |
| `GĐ3` | GĐ3 | lifecycle | evidence theo triage |
| `GĐ1` | GĐ1 | UI | UI được duyệt, handover |
| `GĐ2` | GĐ2 | all-scenarios | người duyệt duyệt tất cả scenario |
| `direct` | direct | AC của đơn | người làm xác nhận AC |

Allowlist: GĐ1 dùng `factory-rei`; GĐ2 dùng `factory-bard`; GĐ3 và `direct` dùng `factory-jack`. Cấm `factory-ori` làm stage. Sai thì `blocked: agent-not-allowed`.
