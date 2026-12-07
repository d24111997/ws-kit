# Tabletop — GĐ0 đến GĐ3

> Kịch bản tài liệu. Không mở phiên. Không phải pilot.

## Đầu vào

Người làm có một ý định thô: thêm màn hình danh sách đơn hàng.

## Bước

1. `factory-ori` đọc context và viết `direction.md` đủ 8 nội dung, route `GĐ1→GĐ2→GĐ3`, gates đề xuất.
2. `factory-ori` trình CỬA 1. Người làm duyệt làm. `direction.md` ghi `approved-do` và approval record không có `session`.
3. `factory-ori` tạo `order-01-danh-sach-don.md` và `factory-state.md` với `agent_map` Factory.
4. Người làm nhắc "mở GĐ1". `factory-ori` kiểm C1 đến C5, C7, C8; tạo `dispatch_ref`; tạo Stage Brief; kiểm Adapter; mở hoặc báo `manual-required`.
5. `factory-rei` làm UI mock. Chủ cửa `ui` duyệt. Ghi `ui-handover-{feature}.md` và block `## Trạng thái duyệt`.
6. Người làm nhắc "tiếp". `factory-progress` trả stage GĐ1 `approved`. `factory-ori` ghi `Gates` với `self-attested`.
7. Người làm nhắc "mở GĐ2". Lặp bước 4 cho `factory-bard`.
8. `factory-bard` tạo bộ SCN. Chủ cửa `scenario` duyệt tất cả. Ghi block duyệt và digest bộ SCN.
9. `factory-ori` ghi `Gates` GĐ2.
10. Người làm nhắc "mở GĐ3". `factory-jack` nhận Stage Brief, triage, chạy lifecycle hoặc evidence theo triage.
11. `factory-jack` ghi test run, report và Stage Report. `factory-ori` soát read-only và ghi `Gates` GĐ3.

## Cửa

- CỬA 1: người làm, `self-attested`.
- CỬA 2: chủ cửa `ui`, `self-attested`.
- CỬA 3: chủ cửa `scenario`, `self-attested`.
- GĐ3: TO dùng `lifecycle-gates`; NHỎ dùng `evidence-audit`; `approved_by` là `factory-ori`.

## Kết quả mong đợi

- State đúng agent Factory.
- Mỗi cửa có bằng chứng và assurance đúng.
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
| CỬA 1 không có `session`, không có hàng Gates |  |  |
| `agent_map` dùng ID Factory |  |  |
| Stage Brief có trước khi mở phiên |  |  |
| Mỗi `Gates` có assurance đúng cửa |  |  |
| Không có thao tác TMS |  |  |
