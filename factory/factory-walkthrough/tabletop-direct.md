# Tabletop — `direct`

> **Phạm vi: kịch bản tabletop của bản đang chạy — không sửa ở T-271. Xử lý ở T-270 cùng agent, skill và harness.**

> Kịch bản tài liệu. Không mở phiên. Không phải pilot.

## Đầu vào

Một việc nhỏ, AC rõ, không cần UI hay scenario: sửa thông điệp lỗi trong một màn hình.

## Bước

1. `factory-ori` viết direction với route `direct`.
2. Người làm duyệt định hướng. Ghi `approved-do`.
3. `factory-ori` tạo order `direct` và state.
4. Người làm nhắc mở `direct`.
5. `factory-jack` xác nhận AC, phạm vi và repo.
6. `factory-jack` làm thay đổi, chạy test, lint, type-check, build theo việc.
7. Ghi test run qua `factory-test-runs.py`.
8. Người làm xác nhận trực tiếp.
9. `factory-ori` ghi `approvals` với `approved_by` là người làm và `--evidence` là file kết quả AC.

## Người duyệt

`direct`: người làm xác nhận AC.

## Kết quả mong đợi

- Không mở lifecycle đầy đủ.
- AC được xác nhận trực tiếp.
- Hàng `approvals` có đúng một artifact tham chiếu.

## Điểm dừng

- AC không rõ.
- Việc chạm vùng nhạy cảm thì chuyển TO.
- Người làm chưa xác nhận.

## Checklist

| Mục | Đạt | Không đạt |
|---|---|---|
| Route là `direct` |  |  |
| AC rõ và có trong order |  |  |
| Test run được ghi |  |  |
| `approvals` có `approved_by` là người làm và artifact tham chiếu |  |  |
| Không nới điều kiện duyệt GĐ3 nào |  |  |
