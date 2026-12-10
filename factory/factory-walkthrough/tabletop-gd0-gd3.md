# Tabletop — GĐ0 đến GĐ3

> **Phạm vi: kịch bản tabletop của bản đang chạy — không sửa ở T-271. Xử lý ở T-270 cùng agent, skill và harness.**

> Kịch bản tài liệu. Không mở phiên. Không phải pilot.

## Đầu vào

Người làm có một ý định thô: thêm màn hình danh sách đơn hàng.

## Bước

1. `factory-ori` đọc context và viết `direction.md` đủ 8 nội dung, route `GĐ1→GĐ2→GĐ3`, các bước duyệt đề xuất.
2. `factory-ori` trình duyệt định hướng. Người làm duyệt làm. `direction.md` ghi `approved-do` và bản ghi duyệt không có `session`.
3. `factory-ori` tạo `order-01-danh-sach-don.md` và `factory-state.md` với `agent_map` Factory.
4. Người làm nhắc "mở GĐ1". `factory-ori` kiểm C1 đến C5, C7, C8; tạo `dispatch_ref`; tạo Stage Brief; kiểm Adapter; mở hoặc báo `manual-required`.
5. `factory-rei` làm UI mock. Người duyệt `ui` duyệt. Ghi `ui-handover-{feature}.md`; `state approve` ghi biên bản duyệt vào `approvals.md`.
6. Người làm nhắc "tiếp". `factory-ori-progress` trả stage GĐ1 `approved`. `factory-ori` ghi `approvals`.
7. Người làm nhắc "mở GĐ2". Lặp bước 4 cho `factory-bard`.
8. `factory-bard` tạo bộ SCN. Người duyệt `scenario` duyệt tất cả. `state approve` ghi biên bản duyệt vào `approvals.md`.
9. `factory-ori` ghi `approvals` GĐ2.
10. Người làm nhắc "mở GĐ3". `factory-jack` nhận Stage Brief, triage, chạy lifecycle hoặc đường intent-driven theo triage.
11. `factory-jack` ghi test run, report và Stage Report. `factory-ori` soát read-only và ghi `approvals` GĐ3.

## Người duyệt

- Duyệt định hướng: người làm.
- Duyệt UI: người duyệt `ui`.
- Duyệt scenario: người duyệt `scenario`.
- GĐ3: `approved_by` là `factory-ori`, dựa trên bộ report PASS và test-run log.

## Kết quả mong đợi

- State đúng agent Factory.
- Mỗi bước duyệt có artifact và hàng `approvals` đúng.
- Không có TMS.
- Đơn chỉ `done` khi mọi stage `approved`.

## Điểm dừng

- Thiếu lời nhắc mở stage.
- Thiếu artifact tham chiếu.
- Đổi route hoặc phạm vi.

## Checklist

| Mục | Đạt | Không đạt |
|---|---|---|
| `direction.md` đủ 8 nội dung và route |  |  |
| Bước duyệt định hướng không có `session`, không có hàng `approvals` |  |  |
| `agent_map` dùng ID Factory |  |  |
| Stage Brief có trước khi mở phiên |  |  |
| Mỗi `approvals` có artifact tham chiếu còn tồn tại |  |  |
| Không có thao tác TMS |  |  |
