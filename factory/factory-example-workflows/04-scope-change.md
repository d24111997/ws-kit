# Luồng 4 — Đổi phạm vi giữa đường

> Nguồn: TH-92 comment 3019, duyệt ở `T-269/D-21`; sửa stage triển khai theo `T-269/D-19`.

**Việc ví dụ:** thêm bộ lọc trạng thái cho trang đơn hàng, cùng việc với Luồng 1, nhưng phát sinh thêm một trạng thái khi đang viết kịch bản. Mã Task dưới đây là ví dụ; kho Task cấp mã thật lúc ghi.

**Bảng Task**

| Task | Việc | `assignee` lúc tạo | `approver` | Trạng thái lúc tạo | `output` | Đóng khi nào |
|---|---|---|---|---|---|---|
| Task 1 | Thêm bộ lọc trạng thái cho trang đơn hàng | người làm | — | `doing` | — | người làm quyết mốc đóng |
| Task 2 | Thảo luận việc bộ lọc | người làm | người làm | `doing` | file markdown tuỳ chọn ghi phần đã chốt | người làm nói kết thúc thảo luận |
| Task 3 | Thiết kế giao diện bộ lọc | Rei | người làm | `todo` | file thiết kế + handover | người làm duyệt giao diện |
| Task 4 | Bộ kịch bản cho bộ lọc | Bard | người làm | `todo`, `blocked_by` Task 3 | các file kịch bản + handover | người làm duyệt hết kịch bản |
| Task 5 | Triển khai bộ lọc | Jack | người làm | `todo`, `blocked_by` Task 4 | mã đã gửi lên kèm handover là báo cáo đã xong | người làm kiểm mã |
| Task 6 | Thiết kế bổ sung cho trạng thái trả hàng | Rei | người làm | `todo`, chỉ có ở nhánh b | file thiết kế bổ sung + handover | người làm duyệt phần bổ sung |

**Các bước**

1. **Nảy sinh ý định, chưa có Task.** Người làm nêu việc với ORI trong phiên trao đổi. ORI và người làm bàn: việc này có cần làm không, có cần giao diện không, có cần kịch bản không.
2. **Liệt kê và tạo danh sách Task.** Người làm bảo ORI liệt kê danh sách Task. ORI đưa danh sách năm Task đầu như Luồng 1. Người làm OK. ORI tạo cả năm Task cùng lúc, đúng `assignee`, `approver` và trạng thái như bảng. Task 4 `blocked_by` Task 3; Task 5 `blocked_by` Task 4.
3. **Thảo luận tiếp, đóng Task 2.** Người làm và ORI thảo luận tiếp theo danh sách đã tạo; có thể ghi một file markdown tuỳ chọn. Người làm nói kết thúc thảo luận. ORI đóng Task 2 thành `done`.
4. **Stage giao diện chạy xong.** ORI mở phiên cho Rei trên Task 3; Task 3 chuyển `doing`. Rei làm file thiết kế, ghi handover ghi rõ bộ lọc có bốn trạng thái: đang chờ, đang giao, đã xong, đã huỷ. Rei trả `assignee` về người làm. Người làm duyệt; đóng Task 3 thành `done`.
5. **Stage kịch bản phát hiện thiếu.** Task 4 hết bị chặn. ORI mở phiên cho Bard trên Task 4; Task 4 chuyển `doing`. Bard đọc file thiết kế và handover của Task 3. Khi viết kịch bản, Bard thấy thiếu trạng thái trả hàng. Bard ghi phát hiện này vào mục bổ sung trong handover của Task 4 và báo người làm ngay trong phiên.
6. **Người làm quyết.** Hai nhánh, người làm chọn một:
   - **Nhánh a — bảo Jack làm luôn phần phát sinh.** Người làm sửa mô tả và điều kiện đạt của Task 5, thêm trạng thái trả hàng là trạng thái thứ năm. Không tạo Task mới. Task 3 giữ `done` và giữ nguyên file thiết kế đã duyệt.
   - **Nhánh b — giao Rei làm thiết kế bổ sung.** ORI tạo Task 6 là con của Task 1, `assignee` là Rei, `approver` là người làm, trạng thái `todo`. Task 5 thêm `blocked_by` Task 6. Task 3 giữ `done`; phần thiết kế mới nằm trong Task 6.
7. **Đóng các phần đang mở.** Ở nhánh a: Bard xong thì trả `assignee` của Task 4 về người làm; người làm đóng Task 4 thành `done`. Ở nhánh b: sau bước 6, ORI mở phiên cho Rei trên Task 6; Task 6 chuyển `doing`. Rei làm file thiết kế bổ sung, ghi handover. Rei trả `assignee` về người làm. Người làm duyệt; đóng Task 6 thành `done`. Bard xong thì trả `assignee` của Task 4 về người làm; người làm đóng Task 4 thành `done`.
8. **Stage triển khai.** Task 5 hết bị chặn. ORI mở phiên cho Jack trên Task 5; Task 5 chuyển `doing`. Jack đọc Task 5, file thiết kế và handover của Task 3, kịch bản và handover của Task 4 và, ở nhánh b, file thiết kế bổ sung của Task 6. Đọc xong, Jack làm mã theo quy trình của Jack, gửi mã lên, rồi mới ghi handover là báo cáo đã xong. Jack trả `assignee` về người làm. Người làm kiểm mã; đạt thì đóng Task 5 thành `done`.
9. **Đóng việc lớn.** Người làm đóng Task 1 ở mốc người làm chọn cho việc này.

**Không có:** đơn mới, mục thay đổi riêng, duyệt lại bước cũ. Task đã `done` không mở lại.

**Handover**

- Task 4 ghi phát hiện thiếu trạng thái vào handover của chính Task 4.
- Nhánh b: Task 6 → Task 5: đã chốt gì trong phần thiết kế bổ sung; bổ sung gì vào Task 5.
- Task 5 → người làm: báo cáo đã xong — việc đã làm, danh sách mã đã gửi lên, tình trạng mã.
