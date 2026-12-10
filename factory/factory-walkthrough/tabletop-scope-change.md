# Tabletop — đổi phạm vi giữa stage

> **Phạm vi: kịch bản tabletop của bản đang chạy — không sửa ở T-271. Xử lý ở T-270 cùng agent, skill và harness.**

> Kịch bản tài liệu. Không mở phiên. Không phải pilot.

## Đầu vào

Đang ở GĐ2, người làm yêu cầu thêm một màn hình ngoài order.

## Bước

1. `factory-bard` dừng phần bị ảnh hưởng và ghi impact vào artifact.
2. `factory-bard` báo người làm trong phiên stage.
3. `factory-ori` đọc impact và trình delta ở bước duyệt định hướng.
4. Người làm duyệt delta. `factory-ori` ghi `Changes`: scope, route delta, invalidated approvals, decision source.
5. `factory-ori` tạo order mới cho phần đổi.
6. Order cũ đánh dấu `superseded` hoặc `cancelled`.
7. Chỉ mở lại bước duyệt mất hiệu lực. Bước duyệt không ảnh hưởng giữ nguyên.
8. Không sửa `direction.md` hay `order-*.md`.

## Người duyệt

Bước duyệt định hướng cho delta. Các bước duyệt cũ mất hiệu lực phải duyệt lại.

## Kết quả mong đợi

- Lịch sử được giữ.
- Order mới có route là đoạn con của route đã duyệt.
- Bước duyệt không ảnh hưởng không bị mở lại.

## Điểm dừng

- Người làm không duyệt delta.
- Delta đổi route ngoài tập đã duyệt.
- Cố sửa file đã bất biến.

## Checklist

| Mục | Đạt | Không đạt |
|---|---|---|
| Ghi impact append-only |  |  |
| Delta trình ở bước duyệt định hướng |  |  |
| Ghi `Changes` đủ cột |  |  |
| Order cũ `superseded` hoặc `cancelled` |  |  |
| Chỉ mở lại bước duyệt mất hiệu lực |  |  |
| Không sửa direction hoặc order cũ |  |  |
