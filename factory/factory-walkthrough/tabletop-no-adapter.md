# Tabletop — không có Adapter

> **Phạm vi: kịch bản tabletop của bản đang chạy — không sửa ở T-271. Xử lý ở T-270 cùng agent, skill và harness.**

> Kịch bản tài liệu. Không mở phiên. Không phải pilot.

## Đầu vào

Harness không có Adapter. Factory chỉ có tài liệu.

## Bước

1. `factory-ori` kiểm C1 đến C5, C7, C8.
2. `factory-ori` tạo Stage Brief canonical.
3. `factory-ori` kiểm C6. Không có Adapter nên thiếu cả ba năng lực.
4. `factory-ori` báo `manual-required`.
5. `factory-ori` không gọi lệnh mở phiên. Không thử Adapter.
6. `factory-ori` in đường dẫn Stage Brief cho người làm.
7. Người làm mở phiên thủ công. `factory-ori-check-manual-evidence` kiểm.

## Người duyệt

Không nới điều kiện duyệt. Bước duyệt của stage vẫn giữ nguyên.

## Kết quả mong đợi

- Không có lệnh mở phiên nào được chạy.
- Stage Brief vẫn được tạo.
- Trạng thái là `manual-required`, không phải lỗi mơ hồ.

## Điểm dừng

- Cố gọi Adapter khi biết thiếu năng lực.
- Tự chuyển sang `direct` hoặc NHỎ.

## Checklist

| Mục | Đạt | Không đạt |
|---|---|---|
| Nhận diện thiếu Adapter trước khi mở |  |  |
| Brief vẫn được tạo |  |  |
| Không chạy lệnh mở phiên |  |  |
| Không nới điều kiện duyệt |  |  |
| Báo `manual-required` rõ |  |  |
