# Tabletop — GĐ0 đến GĐ3

> Kịch bản tài liệu. Không mở phiên. Không phải pilot.

## Đầu vào

Người làm có một ý định thô: thêm màn hình danh sách đơn hàng.

## Bước

1. `factory-ori` đọc context và viết `direction.md` đủ 8 nội dung, route `GĐ1→GĐ2→GĐ3`, các bước duyệt đề xuất.
2. `factory-ori` trình duyệt định hướng. Người làm duyệt làm. `direction.md` ghi `approved-do` và bản ghi duyệt không có `session`.
3. `factory-ori` tạo `order-01-danh-sach-don.md` và `factory-state.md` với `agent_map` Factory.
4. Người làm nhắc "mở GĐ1". `factory-ori` kiểm C1 đến C5, C7, C8; tạo `dispatch_ref`; tạo Stage Brief; kiểm Adapter; mở hoặc báo `manual-required`.
5. `factory-rei` làm UI mock. Người duyệt `ui` duyệt. Ghi `ui-handover-{feature}.md` và block `## Trạng thái duyệt`.
6. Người làm nhắc "tiếp". `factory-progress` trả stage GĐ1 `approved`. `factory-ori` ghi `approvals` với `self-attested`.
7. Người làm nhắc "mở GĐ2". Lặp bước 4 cho `factory-bard`.
8. `factory-bard` tạo bộ SCN. Người duyệt `scenario` duyệt tất cả. Ghi block duyệt và digest bộ SCN.
9. `factory-ori` ghi `approvals` GĐ2.
10. Người làm nhắc "mở GĐ3". `factory-jack` nhận Stage Brief, triage, chạy lifecycle hoặc evidence theo triage.
11. `factory-jack` ghi test run, report và Stage Report. `factory-ori` soát read-only và ghi `approvals` GĐ3.

## Duyệt

- Duyệt định hướng: người làm, `self-attested`.
- Duyệt UI: người duyệt `ui`, `self-attested`.
- Duyệt scenario: người duyệt `scenario`, `self-attested`.
- GĐ3: TO dùng `lifecycle-approvals`; NHỎ dùng `evidence-audit`; `approved_by` là `factory-ori`.

## Kết quả mong đợi

- State đúng agent Factory.
- Mỗi bước duyệt có bằng chứng và assurance đúng.
- Không có TMS.
- Đơn chỉ `done` khi mọi stage `approved`.

## Điểm dừng

- Thiếu lời nhắc mở stage.
- Thiếu bằng chứng hoặc digest lệch.
- Đổi route hoặc phạm vi.

## Checklist

| Mục | Đạt | Không đạt |
|---|---|---|
| `direction.md` đủ 8 nội dung và route |  |  |
| Bước duyệt định hướng không có `session`, không có hàng `approvals` |  |  |
| `agent_map` dùng ID Factory |  |  |
| Stage Brief có trước khi mở phiên |  |  |
| Mỗi `approvals` có assurance đúng bước duyệt |  |  |
| Không có thao tác TMS |  |  |
