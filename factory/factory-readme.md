# Factory Z — gói độc lập

Gói này chạy quy trình Factory Z cho GĐ0 đến GĐ3 và `direct`. Gói tự mô tả đủ vai, cửa, bằng chứng và công cụ. Gói không cần TMS. Gói không cần skill hay reference bên ngoài `factory/`.

## Mục tiêu

- Một người làm đưa ý định thô. Factory ORI viết bản định hướng. Người làm duyệt CỬA 1.
- Factory tạo đơn và trạng thái. Mỗi stage chạy trong một phiên riêng khi người làm nhắc.
- Gate GĐ3 do Factory sở hữu. Bằng chứng nằm trong `artifact_root`.
- Copy riêng thư mục `factory/` vẫn đọc và kiểm được.

## Cây file

| Thư mục | Nội dung |
|---|---|
| `factory-agents/` | 10 agent Factory: ORI, Rei, Bard, Jack, Developer, Planner, Impl Reviewer, Test Engineer, Code Reviewer, Security Auditor. |
| `factory-references/` | Workflow, stage, harness, discuss, evidence, session, test-run, context, report, testing, checklist, method. |
| `factory-templates/` | Mẫu direction, order, UI handover, scenario. |
| `factory-skills/` | 13 skill: 6 skill lõi Factory, 6 skill phương pháp GĐ3, 1 skill discuss. |
| `factory-scripts/` | Validator, evidence recorder, session recorder, test-run recorder. |
| `factory-tests/` | Test tĩnh cho bốn script. |
| `factory-fixtures/` | Fixture đúng/sai cho validator và parser. |
| `factory-profiles/` | Hai profile mẫu, hướng dẫn cài agent và chuyển profile. |
| `factory-walkthrough/` | Sáu kịch bản tabletop. Tabletop là tài liệu, không phải pilot. |

## Đọc theo thứ tự

1. `factory-references/factory-workflow.md` — luật chung, cửa, trạng thái.
2. `factory-references/factory-stages.md` — GĐ0 đến GĐ3 và `direct`.
3. `factory-references/factory-harness.md` — hợp đồng mở và xác minh phiên.
4. `factory-references/factory-evidence.md`, `factory-sessions.md`, `factory-test-runs.md` — ba kho runtime.
5. `factory-agents/factory-ori.md` và `factory-agents/factory-jack.md` — hai vai điều phối.

## Dùng profile

- `factory-profiles/factory-opencode.jsonc` là ví dụ merge model/permissions và chỉ trỏ `factory/factory-skills`. File này không nạp thân agent. Cài 10 file Markdown theo `factory-profiles/factory-agents-install.md`.
- `factory-profiles/factory-opencode-min.jsonc` chỉ có ORI, Jack và Developer. Profile này chặn GĐ3 TO khi thiếu reviewer. Không hạ TO xuống NHỎ hoặc `direct`.
- Không nạp đồng thời `skills/` của kit và `factory/factory-skills/`. Sáu ID skill lõi trùng tên với bản cũ. Xem `factory-profiles/factory-profiles.md`.

## Lệnh kiểm tĩnh

Chạy từ gốc repo chứa `factory/`:

```bash
python3 -m unittest discover -s factory/factory-skills/factory-handoff/factory-tests -p 'test_*.py'
python3 -m unittest discover -s factory/factory-tests -p 'test_*.py'
python3 factory/factory-scripts/factory-check.py --root factory
python3 factory/factory-scripts/factory-check.py --root factory --self-test
python3 -m py_compile factory/factory-skills/factory-handoff/factory-scripts/*.py factory/factory-scripts/*.py
```

Copy riêng gói sang thư mục tạm rồi chạy lại validator với `--root` trỏ bản copy. Kỳ vọng exit 0.

## Giới hạn

- Validator chỉ đọc cây `factory/` và fixture. Validator không kiểm hành vi agent, không mở phiên, không gọi mạng.
- Gói không chạy pilot. Tabletop chỉ là tài liệu.
- Gói không ghi TMS. Quyết định nằm trong `direction.md` và `factory-evidence.json`.
- Gói không đọc registry hay session cache của kit.
- CỬA 1/2/3 dùng `self-attested`. GĐ3 TO dùng `lifecycle-gates`. GĐ3 NHỎ dùng `evidence-audit`. `direct` dùng `human-direct`.
