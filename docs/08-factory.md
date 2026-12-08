# 08 — Factory

> Factory chạy quy trình nhiều giai đoạn (GĐ0–GĐ3 và `direct`) trên OpenCode và TMS.
> Gói `factory/` là nguồn duy nhất; trang này là điểm vào, chi tiết gói ở `factory/factory-readme.md`.

---

## 1. Factory là gì

- **ORI viết bản định hướng.** Người làm đưa ý định thô; Factory ORI viết bản định hướng và xin duyệt.
- **Mỗi stage một phiên.** Mỗi giai đoạn chạy trong một phiên riêng, chỉ mở khi người làm nhắc.
- **Bước duyệt GĐ3 do Factory giữ.** Quyền quyết định thuộc Factory, không thuộc tầng gọi.
- **Bằng chứng nằm trong `artifact_root`.** Định hướng, đơn, trạng thái, handover cùng một chỗ.

Đọc thêm: `factory/factory-readme.md`.

## 2. Gói factory/

| Thư mục | Nội dung |
|---|---|
| `factory-agents/` | 10 agent Factory. |
| `factory-profiles/` | Hai profile mẫu và hướng dẫn cài agent. |
| `factory-references/` | Workflow, dữ liệu, stage, harness, evidence, session, testing. |
| `factory-scripts/` | Store, validator, recorder, install-check. |
| `factory-skills/` | 12 skill: 6 lõi Factory, 6 phương pháp GĐ3. |
| `factory-templates/` | Mẫu direction, order, UI handover, scenario. |
| `factory-tests/` | Test hành vi cho script. |
| `factory-walkthrough/` | Kịch bản tabletop, bản ghi lịch sử. |

## 3. Cài agent

1. Tạo `.opencode/agents/` trong stage root của project.
2. Copy hoặc symlink 10 file `factory/factory-agents/factory-*.md` vào đó.
3. Khai `model` cho từng agent trong profile, không khai trong file agent.
4. Kiểm bằng `factory/factory-scripts/factory-install-check.py`.

Hướng dẫn đầy đủ: `factory/factory-profiles/factory-agents-install.md`.

## 4. Profile

- Xem `factory/factory-profiles/factory-profiles.md` và `docs/examples/opencode-factory.jsonc`.
- Chỉ nạp `factory/factory-skills`.
- Không nạp đồng thời `skills/` của kit; hai cây trùng ID skill.

## 5. Kênh trao đổi

- Gói không phụ thuộc kênh.
- Tầng gọi chọn kênh: TMS, chat, hoặc kênh khác.
- Gói không đọc registry của kit.

## 6. TMS

- Task, thread, quyết định nằm ở TMS.
- Artifact nằm trong `artifact_root`.
- Nối client với TMS: `docs/07-task-store.md`.

## 7. Mở phiên

- Chỉ ORI mở phiên stage khi người làm nhắc.
- Lệnh mẫu: `opencode run --agent factory-ori --title <stage> --format json`.
- Xác minh bằng `opencode api get /api/session/<id>`.
- Chi tiết: `factory/factory-skills/factory-handoff/SKILL.md` và `factory/factory-references/factory-sessions.md`.

## 8. Pilot direct

- `direct` chạy một phiên, không có bước duyệt GĐ3.
- Dùng để thử nhanh.
- Không thay GĐ3 cho task TO.

## 9. Kiểm

```bash
python3 scripts/kit-check.py
python3 scripts/kit-check.py --self-test
python3 factory/factory-scripts/factory-check.py --root factory
python3 -m pytest factory/factory-tests factory/factory-skills/factory-handoff/factory-tests -q
```

`pytest` chạy 203 test; `kit-check --self-test` chứng minh luật của checker.

## Changelog

| Date | Change |
|---|---|
| 2026-12-08 | Tạo file |
