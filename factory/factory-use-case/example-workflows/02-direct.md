# Luồng 2 — Đi thẳng

> Nguồn: TH-92 comment 3017; nhánh chỉ thảo luận tách thành file riêng theo `T-269/D-20`.

**Việc ví dụ:** sửa câu chữ thông báo lỗi khi lưu đơn thiếu mã hàng. Mã Task dưới đây là ví dụ; Task Store cấp mã thật lúc ghi.

Định nghĩa bằng phần thiếu: việc không cần màn hình mới, không cần kịch bản mới. Chỉ cần sửa mã và kiểm mã.

**Bảng Task**

| Task | Việc | Phạm vi repo | `assignee` lúc tạo | `approver` | Trạng thái lúc tạo | `output` | Đóng khi nào |
|---|---|---|---|---|---|---|---|
| Task 1 | Sửa câu chữ thông báo lỗi khi lưu đơn thiếu mã hàng | Repo của việc | Master | — | `doing` | — | Master quyết mốc đóng |
| Task 2 | Thảo luận việc sửa thông báo lỗi | Repo của việc | Master | Master | `doing` | file markdown tuỳ chọn ghi phần đã chốt | Master nói kết thúc thảo luận |
| Task 3 | Sửa câu lỗi và thêm chỉ dẫn | Repo của việc | Jack | Master | `todo` | mã đã gửi lên kèm handover là báo cáo đã xong | Master kiểm mã |

**Các bước**

1. **Nảy sinh ý định, chưa có Task.** Master nêu việc với ORI trong phiên trao đổi. ORI và Master bàn: việc này có cần làm không, có cần màn hình mới không, có cần kịch bản mới không. Cả hai chốt: không cần màn hình mới, không cần kịch bản mới.
2. **Liệt kê và tạo danh sách Task.** Master bảo ORI liệt kê danh sách Task. ORI đưa danh sách ba Task trên. Master OK. ORI tạo cả ba Task cùng lúc, đúng `assignee`, `approver` và trạng thái như bảng. Task 3 không chờ Task nào; `input` của Task 3 là yêu cầu gốc và Task 1 trong Task Store.
3. **Thảo luận tiếp, đóng Task 2.** Master và ORI thảo luận tiếp theo danh sách đã tạo; có thể ghi một file markdown tuỳ chọn. Master nói kết thúc thảo luận. ORI đóng Task 2 thành `done`.
4. **Stage triển khai.** ORI mở phiên cho Jack trên Task 3; Task 3 chuyển `doing`. Jack đọc Task 3, Task 1 và yêu cầu gốc. Đọc xong, Jack làm mã theo quy trình của Jack, gửi mã lên, rồi mới ghi handover là báo cáo đã xong vào `output`. Jack trả `assignee` về Master. Master kiểm mã; đạt thì đóng Task 3 thành `done`.
5. **Đóng việc lớn.** Master đóng Task 1 ở mốc Master chọn cho việc này.

**Handover**

- Task 3 → Master: báo cáo đã xong — việc đã làm, danh sách mã đã gửi lên kèm commit ID, test đã chạy và kết quả.
