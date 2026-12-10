# Tabletop — mở thủ công

> **Phạm vi: kịch bản tabletop của bản đang chạy — không sửa ở T-271. Xử lý ở T-270 cùng agent, skill và harness.**

> Kịch bản tài liệu. Không mở phiên. Không phải pilot.

## Đầu vào

Adapter thiếu năng lực `inspect`. Người làm sẽ tự mở phiên GĐ1.

## Bước

1. `factory-ori` kiểm C1 đến C5, C7, C8.
2. `factory-ori` sinh `dispatch_ref`.
3. `factory-ori` chuẩn bị dữ liệu và render draft.
4. `factory-ori` ghi Stage Brief chính thức.
5. `factory-ori` kiểm Adapter C6. Thiếu `inspect` nên báo `manual-required`.
6. `factory-ori` gửi đường dẫn tuyệt đối của Stage Brief cho người làm.
7. Người làm mở phiên, chọn đúng agent và workspace, dán prompt.
8. Người làm gửi lại Session ID thật, workspace và xác nhận prompt khớp brief.
9. `factory-ori` dùng `factory-ori-check-manual-evidence` để kiểm ba mục.
10. Đủ ba mục thì ghi `dispatch_mode=manual`, `prompt_file`, session thật. Thiếu thì `manual-required`.

## Người duyệt

Bước duyệt UI vẫn do người duyệt `ui` duyệt trong phiên thủ công.

## Kết quả mong đợi

- Stage Brief tồn tại trước khi người làm mở phiên.
- Không trả `session-verified` cho đường thủ công.
- Không ghi `approvals` khi chưa bind session thật.

## Điểm dừng

- Chưa rõ phiên đã mở hay chưa.
- Thiếu Session ID hoặc workspace lệch.
- Prompt không khớp Stage Brief.

## Checklist

| Mục | Đạt | Không đạt |
|---|---|---|
| Brief có trước bước kiểm Adapter |  |  |
| C6 chạy sau khi ghi brief |  |  |
| Có đường dẫn tuyệt đối của brief |  |  |
| Kiểm đủ ba bằng chứng thủ công |  |  |
| Không trả `session-verified` |  |  |
