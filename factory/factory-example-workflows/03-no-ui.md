# Luồng 3 — Không có giao diện

> Nguồn: TH-92 comment 3018; sửa stage triển khai theo `T-269/D-19`.

**Việc ví dụ:** kiểm tra trùng mã nhân viên khi tạo hồ sơ. Mã Task dưới đây là ví dụ; kho Task cấp mã thật lúc ghi.

Định nghĩa bằng phần thiếu: việc không cần màn hình mới, nhưng có nhiều nhánh đúng và nhánh lỗi cần viết thành kịch bản trước khi làm mã.

**Bảng Task**

| Task | Việc | `assignee` lúc tạo | `approver` | Trạng thái lúc tạo | `output` | Đóng khi nào |
|---|---|---|---|---|---|---|
| Task 1 | Kiểm tra trùng mã nhân viên khi tạo hồ sơ | người làm | — | `doing` | — | người làm quyết mốc đóng |
| Task 2 | Thảo luận việc kiểm tra trùng mã | người làm | người làm | `doing` | file markdown tuỳ chọn ghi phần đã chốt | người làm nói kết thúc thảo luận |
| Task 3 | Bộ kịch bản cho kiểm tra trùng mã | Bard | người làm | `todo` | các file kịch bản + handover | người làm duyệt hết kịch bản |
| Task 4 | Triển khai kiểm tra trùng mã | Jack | người làm | `todo`, `blocked_by` Task 3 | mã đã gửi lên kèm handover là báo cáo đã xong | người làm kiểm mã |

**Các bước**

1. **Nảy sinh ý định, chưa có Task.** Người làm nêu việc với ORI trong phiên trao đổi. ORI và người làm bàn: việc này có cần làm không, có cần màn hình mới không, có nhiều nhánh lỗi cần kịch bản không. Cả hai chốt: không cần màn hình mới, cần kịch bản vì có nhiều nhánh lỗi.
2. **Liệt kê và tạo danh sách Task.** Người làm bảo ORI liệt kê danh sách Task. ORI đưa danh sách bốn Task trên. Người làm OK. ORI tạo cả bốn Task cùng lúc, đúng `assignee`, `approver` và trạng thái như bảng. Task 4 `blocked_by` Task 3.
3. **Thảo luận tiếp, đóng Task 2.** Người làm và ORI thảo luận tiếp theo danh sách đã tạo; có thể ghi một file markdown tuỳ chọn. Người làm nói kết thúc thảo luận. ORI đóng Task 2 thành `done`.
4. **Stage kịch bản.** ORI mở phiên cho Bard trên Task 3; Task 3 chuyển `doing`. Bard đọc Task 3, Task 1 và yêu cầu gốc trong kho. Không có file thiết kế để đọc. Bard viết kịch bản; người làm duyệt từng file kịch bản. Xong thì Bard trả `assignee` về người làm; người làm đóng Task 3 thành `done`.
5. **Stage triển khai.** Task 4 hết bị chặn. ORI mở phiên cho Jack trên Task 4; Task 4 chuyển `doing`. Jack đọc Task 4, kịch bản và handover của Task 3. Đọc xong, Jack làm mã theo quy trình của Jack, gửi mã lên, rồi mới ghi handover là báo cáo đã xong vào `output`. Jack trả `assignee` về người làm. Người làm kiểm mã; đạt thì đóng Task 4 thành `done`.
6. **Đóng việc lớn.** Người làm đóng Task 1 ở mốc người làm chọn cho việc này.

**Handover**

- Task 3 → Task 4: đã chốt gì trong stage kịch bản; bổ sung gì vào Task 4.
- Task 4 → người làm: báo cáo đã xong — việc đã làm, danh sách mã đã gửi lên, tình trạng mã.
- Không có handover nào từ stage giao diện, vì luồng này không có stage giao diện.
