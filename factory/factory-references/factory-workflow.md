# Factory — cách làm việc chung

> Sửa file này theo tinh thần: chưa gặp lỗi thì cứ làm cách bình thường; chỉ thêm điều cấm khi lỗi đó đã xảy ra thật.

File này mô tả cách làm việc chung của Factory. Khái niệm nằm trong [factory-domain](../factory-domain/README.md). Sáu trường hợp cụ thể nằm trong [factory-example-workflows](../factory-example-workflows/README.md).

## Các bước chung

**Bước 1 — Nêu ý định**

- **1.1** Master nêu việc với ORI.
- **1.2** Hai bên thảo luận xem việc cần làm gì.

**Bước 2 — Chia Task**

- **2.1** Master bảo ORI liệt kê danh sách Task để trình duyệt.
- **2.2** ORI trình danh sách đề xuất.
- **2.3** Master duyệt danh sách và bảo tạo.
- **2.4** ORI tạo cả danh sách cùng lúc, gồm Task tổng, Task thảo luận và mỗi stage một Task con — giao diện, kịch bản, triển khai tuỳ việc có cần stage đó hay không.
- **2.5** Ngay sau khi tạo, ORI chuyển Task tổng và Task thảo luận từ `todo` sang `doing`; các Task còn lại giữ `todo`, `assignee` ghi sẵn người sẽ làm.
- **2.6** ORI khai quan hệ chặn trong danh sách.

**Bước 3 — Thảo luận và chốt hướng**

- **3.1** Hai bên thảo luận tiếp trên Task thảo luận.
- **3.2** Master nói với ORI đóng Task thảo luận.
- **3.3** ORI đóng Task thảo luận thành `done` (duyệt hướng).

**Bước 4 — Chạy từng stage**

- **4.1** ORI hoặc Master mở phiên cho assignee của Task.
- **4.2** Assignee đọc Task và toàn bộ `input` (input đã gồm output/handover liên quan nếu có).
- **4.3** Người bắt đầu làm có thể đặt `doing` ở lần ghi đầu tiên.
- **4.4** Assignee của Task triển khai viết mã theo `input` đã đọc ở 4.2.
- **4.5** Assignee của Task triển khai gửi mã lên khi viết xong.
- **4.6** Assignee của Task triển khai ghi handover sau khi gửi mã lên.

**Bước 5 — Duyệt vật phẩm và bàn giao**

- **5.1** Trong stage, người duyệt duyệt từng vật phẩm trong `output` ngay khi có, chẳng hạn từng kịch bản hoặc từng màn hình.
- **5.2** Cuối stage, assignee ghi handover vào `output` của Task theo [Handover](../factory-domain/handover.md) (phần đã chốt trong stage; phần cần bổ sung).
- **5.3** Assignee đổi `assignee` cho người tiếp theo (thường là `approver` nếu Task có `approver`; trống thì Master quyết; bàn giao không đổi `approver`).

**Bước 6 — Đóng Task**

- **6.1** Đóng Task thành `done` khi Master hoặc `approver` của Task nói đạt/đóng trong lượt đó.
- **6.2** Ghi thiếu sót trên Task đã `done` vào handover của Task đang mở hoặc tạo Task mới.

**Bước 7 — Đóng việc lớn**

- **7.1** Master đóng Task tổng ở mốc Master chọn.

## Nguyên tắc

- Người vừa hành động ghi phần việc của mình vào Task; không ghi thay phần của người khác.
- Một Task có thể làm qua nhiều phiên. Đổi phiên không làm đổi `assignee`; vào phiên mới thì đọc `note` và các trường của Task trước khi làm tiếp.
- Không chuyển lời giữa các phiên.
