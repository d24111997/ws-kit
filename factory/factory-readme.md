# Factory — gói độc lập

Gói này mô tả và chạy cách làm việc Factory theo Task. Khái niệm nằm trong `factory-domain/`. Cách làm việc chung nằm trong `factory-references/factory-workflow.md`. Gói không phụ thuộc kênh giao tiếp nào; tầng gọi chọn kênh. Gói không cần skill hay reference bên ngoài `factory/`.

## Mục tiêu

- Người làm đưa ý định thô. ORI chốt hướng với người làm và tạo danh sách Task.
- Mỗi stage ứng với một Task. Một Task có thể chạy qua nhiều phiên.
- Bàn giao là đổi `assignee`. Người duyệt đóng Task.
- Copy riêng thư mục `factory/` vẫn đọc và kiểm được.

## Cây file

| Thư mục | Nội dung |
|---|---|
| `factory-agents/` | 10 agent Factory: ORI, Rei, Bard, Jack, Developer, Planner, Impl Reviewer, Test Engineer, Code Reviewer, Security Auditor. |
| `factory-domain/` | Khái niệm Factory: Task, stage, phiên, handover, scenario. |
| `factory-example-workflows/` | Sáu luồng ví dụ theo trường hợp. |
| `factory-references/` | Cách làm việc chung, phương pháp theo chủ sở hữu, và cài đặt bản đang chạy (dữ liệu JSON, harness, session, test-run — thay ở T-270). |
| `factory-skills/` | 12 skill: 6 skill lõi Factory, 6 skill phương pháp triển khai. Không còn skill discuss. |
| `factory-scripts/` | `factory-store.py` (direction/order/state JSON — bản đang chạy, thay ở T-270), validator, session recorder, test-run recorder. |
| `factory-tests/` | Test hành vi cho store, session, test-run và validator. |
| `factory-profiles/` | Hai profile mẫu, hướng dẫn cài agent và chuyển profile. |
| `factory-walkthrough/` | Sáu kịch bản tabletop, bản ghi lịch sử. Không phải hợp đồng sống. |

## Đọc theo thứ tự

1. `factory-domain/README.md` — khái niệm Task, stage, phiên, handover, scenario.
2. `factory-references/factory-workflow.md` — cách làm việc chung.
3. `factory-example-workflows/README.md` — sáu trường hợp cụ thể.
4. `factory-references/factory-harness.md` — hợp đồng mở và xác minh phiên; phần adapter là cài đặt bản đang chạy, thay ở T-270.
5. `factory-references/factory-sessions.md`, `factory-test-runs.md` — hai kho runtime của bản đang chạy, thay ở T-270.
6. `factory-agents/factory-ori.md` và `factory-agents/factory-jack.md` — hai agent điều phối.

## Dùng profile

- `factory-profiles/factory-opencode.jsonc` là ví dụ merge model/permissions và chỉ trỏ `factory/factory-skills`. File này không nạp thân agent. Cài 10 file Markdown theo `factory-profiles/factory-agents-install.md`.
- `factory-profiles/factory-opencode-min.jsonc` chỉ có ORI, Jack và Developer. Profile này chặn việc chạy triển khai đầy đủ khi thiếu reviewer.
- Không nạp đồng thời `skills/` của kit và `factory/factory-skills/`. Chỉ nạp factory/factory-skills khi chạy Factory. Không nạp thêm cây skill khác có cùng ID. Xem `factory-profiles/factory-profiles.md`.

## Lệnh kiểm tĩnh

Chạy từ gốc repo chứa `factory/`:

```bash
python3 -m unittest discover -s factory/factory-skills/factory-ori-handoff/factory-tests -p 'test_*.py'
python3 -m unittest discover -s factory/factory-tests -p 'test_*.py'
python3 factory/factory-scripts/factory-check.py --root factory
python3 -m py_compile factory/factory-skills/factory-ori-handoff/factory-scripts/*.py factory/factory-scripts/*.py
```

Copy riêng gói sang thư mục tạm rồi chạy lại validator với `--root` trỏ bản copy. Kỳ vọng exit 0.

## Giới hạn

- Validator chỉ đọc cây `factory/`. Validator chỉ bắt lỗi tĩnh: liên kết hỏng/thoát gói, cụm lệnh nguy hiểm, cờ bị cấm, và agent khai model/quyền. Validator không kiểm hành vi agent, không mở phiên, không gọi mạng.
- Gói không chạy pilot. Tabletop chỉ là tài liệu. `factory-walkthrough/*.md` giữ nguyên làm bản ghi lịch sử; nội dung trong đó không phải hợp đồng hiện hành.
- Task do kho Task của bên triển khai lưu. Factory mô tả Task trong `factory-domain/`; cách lưu thuộc phần cài đặt.
- Gói không đọc registry hay session cache của kit.
- Người duyệt nằm ở trường `approver` của Task. Assignee làm xong phần của mình thì bàn giao về người duyệt.
