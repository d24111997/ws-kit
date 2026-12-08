# Factory Z — gói độc lập

Gói này chạy quy trình Factory Z cho GĐ0 đến GĐ3 và `direct`. Gói tự mô tả đủ vai, bước duyệt, bằng chứng và công cụ. Gói không phụ thuộc kênh giao tiếp nào; tầng gọi chọn kênh. Gói không cần skill hay reference bên ngoài `factory/`.

## Mục tiêu

- Một người làm đưa ý định thô. Factory ORI viết bản định hướng. Người làm duyệt định hướng.
- Factory tạo đơn và trạng thái. Mỗi stage chạy trong một phiên riêng khi người làm nhắc.
- Duyệt GĐ3 do Factory sở hữu. Bằng chứng nằm trong `artifact_root`.
- Copy riêng thư mục `factory/` vẫn đọc và kiểm được.

## Cây file

| Thư mục | Nội dung |
|---|---|
| `factory-agents/` | 10 agent Factory: ORI, Rei, Bard, Jack, Developer, Planner, Impl Reviewer, Test Engineer, Code Reviewer, Security Auditor. |
| `factory-references/` | Workflow, dữ liệu JSON, stage, harness, evidence, session, test-run, context, report, testing, checklist, method. |
| `factory-templates/` | Mẫu direction, order, UI handover, scenario. |
| `factory-skills/` | 12 skill: 6 skill lõi Factory, 6 skill phương pháp GĐ3. Không còn skill discuss. |
| `factory-scripts/` | `factory-store.py` (direction/order/state JSON), validator, evidence recorder, session recorder, test-run recorder. |
| `factory-tests/` | Test hành vi cho store, evidence, session, test-run và validator. |
| `factory-profiles/` | Hai profile mẫu, hướng dẫn cài agent và chuyển profile. |
| `factory-walkthrough/` | Sáu kịch bản tabletop, bản ghi lịch sử của giai đoạn Markdown. Không phải hợp đồng sống. |

## Đọc theo thứ tự

1. `factory-references/factory-workflow.md` — luật chung, bước duyệt, trạng thái.
2. `factory-references/factory-data.md` — schema JSON, writer, lệnh `factory-store.py`.
3. `factory-references/factory-stages.md` — GĐ0 đến GĐ3 và `direct`.
4. `factory-references/factory-harness.md` — hợp đồng mở và xác minh phiên.
5. `factory-references/factory-evidence.md`, `factory-sessions.md`, `factory-test-runs.md` — ba kho runtime.
6. `factory-agents/factory-ori.md` và `factory-agents/factory-jack.md` — hai vai điều phối.

## Dùng profile

- `factory-profiles/factory-opencode.jsonc` là ví dụ merge model/permissions và chỉ trỏ `factory/factory-skills`. File này không nạp thân agent. Cài 10 file Markdown theo `factory-profiles/factory-agents-install.md`.
- `factory-profiles/factory-opencode-min.jsonc` chỉ có ORI, Jack và Developer. Profile này chặn GĐ3 TO khi thiếu reviewer. Không hạ TO xuống NHỎ hoặc `direct`.
- Không nạp đồng thời `skills/` của kit và `factory/factory-skills/`. Chỉ nạp factory/factory-skills khi chạy Factory. Không nạp thêm cây skill khác có cùng ID. Xem `factory-profiles/factory-profiles.md`.

## Lệnh kiểm tĩnh

Chạy từ gốc repo chứa `factory/`:

```bash
python3 -m unittest discover -s factory/factory-skills/factory-handoff/factory-tests -p 'test_*.py'
python3 -m unittest discover -s factory/factory-tests -p 'test_*.py'
python3 factory/factory-scripts/factory-check.py --root factory
python3 -m py_compile factory/factory-skills/factory-handoff/factory-scripts/*.py factory/factory-scripts/*.py
```

Copy riêng gói sang thư mục tạm rồi chạy lại validator với `--root` trỏ bản copy. Kỳ vọng exit 0.

## Giới hạn

- Validator chỉ đọc cây `factory/`. Validator chỉ bắt lỗi tĩnh: liên kết hỏng/thoát gói, cụm lệnh nguy hiểm, cờ bị cấm, và agent khai model/quyền. Validator không kiểm hành vi agent, không mở phiên, không gọi mạng.
- Gói không chạy pilot. Tabletop chỉ là tài liệu. `factory-walkthrough/*.md` giữ nguyên làm bản ghi lịch sử; mô tả Markdown trong đó không phải hợp đồng hiện hành.
- Factory lưu kết quả điều phối trong `direction.json` và `factory-evidence.json`. Tầng gọi chọn kênh trao đổi và kênh duyệt, ví dụ TMS, Telegram hoặc chat.
- Gói không đọc registry hay session cache của kit.
- Duyệt định hướng, duyệt UI, duyệt scenario dùng `self-attested`. GĐ3 TO dùng `lifecycle-approvals`. GĐ3 NHỎ dùng `evidence-audit`. `direct` dùng `human-direct`.
