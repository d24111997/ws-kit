# Factory — cách làm việc chung

> **Phạm vi: mô tả Factory v0 — chốt ở T-271.**

File này mô tả cách làm việc chung của Factory. Khái niệm nằm trong [factory-domain](../factory-domain/README.md). Sáu trường hợp cụ thể nằm trong [factory-example-workflows](../factory-example-workflows/README.md).

## Các bước chung

1. **Nêu ý định.** Người làm nêu việc với ORI. Hai bên bàn việc có cần làm không, có cần giao diện không, có cần kịch bản không.
2. **Chia Task.** Người làm bảo ORI liệt kê danh sách Task. Danh sách luôn có Task tổng và Task thảo luận. Mỗi stage một Task con. ORI tạo cả danh sách cùng lúc. Task tổng và Task thảo luận mang `doing`. Task còn lại mang `todo`; `assignee` ghi sẵn người sẽ làm. Quan hệ chặn khai ở bước này.
3. **Thảo luận và chốt hướng.** Hai bên thảo luận tiếp trên Task thảo luận. Người làm nói với ORI đóng Task thảo luận; ORI đóng Task thảo luận thành `done`. Đóng Task thảo luận là duyệt hướng.
4. **Chạy từng stage.** ORI hoặc người làm mở phiên cho assignee của Task. Assignee đọc Task, `input` và handover có liên quan. Stage triển khai đọc handover trước, làm mã, gửi mã lên, rồi mới ghi handover.
5. **Duyệt vật phẩm và bàn giao.** Trong stage, người duyệt duyệt từng vật phẩm trong `output` ngay khi có, chẳng hạn từng kịch bản hoặc từng màn hình. Assignee làm xong phần của mình thì trả `assignee` về `approver` (mặc định là người làm).
6. **Đóng Task.** Sau khi bàn giao, `assignee` là người duyệt. Người duyệt đóng Task thành `done`. Task đã `done` không mở lại. Thiếu sót trên Task đã `done` ghi vào handover của Task đang mở hoặc tạo Task mới.
7. **Đóng việc lớn.** Người làm đóng Task tổng ở mốc người làm chọn.

## Nguyên tắc

- Không có ma trận quyền. Assignee cũng đổi và đóng được Task của mình.
- Người vừa hành động ghi. Không có người chuyên ghi trạng thái.
- Một Task có nhiều phiên. Đổi phiên không đổi `assignee`. Phiên sau đọc `note` và các trường của Task.
- Chờ Task khác là quan hệ chặn. Chờ người là `assignee` đã chuyển. Chờ thứ ngoài Factory ghi vào `note`.
- Chỗ chặn thật nằm ngoài Factory: mã dừng ở pull request; tài liệu dừng ở lời duyệt của người làm.
- Luật chỉ ghi khi chặn một lỗi đã xảy ra. Không có lỗi thì chỉ ghi chỉ dẫn.
