# Luồng 1 — Có giao diện, đi hết

> Nguồn: TH-92 comment 3016; sửa stage triển khai theo `T-269/D-19`.

**Việc ví dụ:** thêm bộ lọc trạng thái cho trang đơn hàng. Mã Task dưới đây là ví dụ; Task Store cấp mã thật lúc ghi.

**Bảng Task**

| Task | Việc | Phạm vi repo | `assignee` lúc tạo | `approver` | Trạng thái lúc tạo | `output` | Đóng khi nào |
|---|---|---|---|---|---|---|---|
| Task 1 | Thêm bộ lọc trạng thái cho trang đơn hàng | Repo của việc | Master | — | `doing` | — | Master quyết mốc đóng |
| Task 2 | Thảo luận việc bộ lọc | Repo của việc | Master | Master | `doing` | file markdown tuỳ chọn ghi phần đã chốt | Master nói kết thúc thảo luận |
| Task 3 | Thiết kế giao diện bộ lọc | Repo của việc | Rei | Master | `todo` | file thiết kế + handover | Master duyệt giao diện |
| Task 4 | Bộ kịch bản cho bộ lọc | Repo của việc | Bard | Master | `todo`, `blocked_by` Task 3 | các file kịch bản + handover | Master duyệt hết kịch bản |
| Task 5 | Triển khai bộ lọc | Repo của việc | Jack | Master | `todo`, `blocked_by` Task 4 | mã đã gửi lên kèm handover là báo cáo đã xong | Master kiểm mã |

**Các bước**

1. **Nảy sinh ý định, chưa có Task.** Master nêu việc với ORI trong phiên trao đổi. ORI và Master bàn: việc này có cần làm không, có cần giao diện không, có cần kịch bản không.
2. **Liệt kê và tạo danh sách Task.** Master bảo ORI liệt kê danh sách Task. ORI đưa danh sách năm Task trên. Master OK. ORI tạo cả năm Task cùng lúc, đúng `assignee`, `approver` và trạng thái như bảng. Task 4 `blocked_by` Task 3; Task 5 `blocked_by` Task 4.
3. **Thảo luận tiếp, đóng Task 2.** Master và ORI thảo luận tiếp theo danh sách đã tạo; có thể ghi một file markdown tuỳ chọn. Master nói kết thúc thảo luận. ORI đóng Task 2 thành `done`.
4. **Stage giao diện.** ORI mở phiên cho Rei trên Task 3; Task 3 chuyển `doing`. Rei trao đổi với Master trong phiên đó, làm file thiết kế, ghi handover. Rei trả `assignee` của Task 3 về Master. Master duyệt giao diện; đạt thì đóng Task 3 thành `done`.
5. **Stage kịch bản.** Task 4 hết bị chặn. ORI mở phiên cho Bard trên Task 4; Task 4 chuyển `doing`. Bard đọc Task 4, yêu cầu gốc trong Task Store, file thiết kế và handover của Task 3. Bard viết kịch bản; Master duyệt từng file kịch bản. Xong thì Bard trả `assignee` về Master; Master đóng Task 4 thành `done`.
6. **Stage triển khai.** Task 5 hết bị chặn. ORI mở phiên cho Jack trên Task 5; Task 5 chuyển `doing`. Jack đọc Task 5, file thiết kế và handover của Task 3, kịch bản và handover của Task 4. Đọc xong, Jack làm mã theo quy trình của Jack, gửi mã lên, rồi mới ghi handover là báo cáo đã xong vào `output`. Jack trả `assignee` về Master. Master kiểm mã; đạt thì đóng Task 5 thành `done`.
7. **Đóng việc lớn.** Master đóng Task 1 ở mốc Master chọn cho việc này.

**Handover**

- Task 3 → Task 4: đã chốt gì trong stage giao diện; bổ sung gì vào Task 4.
- Task 4 → Task 5: đã chốt gì trong stage kịch bản; bổ sung gì vào Task 5.
- Task 5 → Master: báo cáo đã xong — việc đã làm, danh sách mã đã gửi lên kèm commit ID, test đã chạy và kết quả.
