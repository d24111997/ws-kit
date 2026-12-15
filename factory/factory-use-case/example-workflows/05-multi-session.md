# Luồng 5 — Nhiều phiên trong một stage

> Nguồn: TH-92 comment 3020; sửa stage triển khai theo `T-269/D-19`, sửa người mở phiên mới theo `T-269/D-23`.

**Việc ví dụ:** cùng việc thêm bộ lọc trạng thái cho trang đơn hàng như Luồng 1. Stage triển khai dài nên phiên của Jack phải mở hai lần. Mã Task dưới đây là ví dụ; Task Store cấp mã thật lúc ghi.

Luồng này không đổi bảng Task so với Luồng 1. Nó chỉ nói một stage chạy qua nhiều phiên thì giữ thông tin ở đâu và phiên sau đọc gì. Ví dụ dưới đây đặt ở stage triển khai; cách giữ thông tin áp dụng cho cả ba stage.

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
4. **Stage giao diện và stage kịch bản chạy xong.** ORI mở phiên cho Rei trên Task 3, rồi mở phiên cho Bard trên Task 4, theo đúng các bước của Luồng 1. Task 3 và Task 4 lần lượt `done`. Task 5 hết bị chặn.
5. **Phiên thứ nhất của stage triển khai.** ORI mở phiên cho Jack trên Task 5; Task 5 chuyển `doing`. Jack đọc Task 5, file thiết kế và handover của Task 3, kịch bản và handover của Task 4. Jack làm được một phần thì phiên hết khả năng làm tiếp. Jack ghi tình hình hiện tại vào `note` của Task 5: đã chốt gì, còn lại gì, đang dở ở đâu. Jack không đổi `assignee`, không đổi trạng thái, không trả Task về Master. Task 5 vẫn `doing`, `assignee` vẫn là Jack.
6. **Phiên thứ hai của stage triển khai.** ORI mở hoặc Master tự mở phiên mới cho Jack trên cùng Task 5. Jack đọc Task 5 trước khi làm tiếp: `note` cho tình hình hiện tại, mô tả cho việc cần làm, `input` cho phải đọc gì, `output` cho phải trả gì, điều kiện đạt cho mốc xong. Jack đọc thêm các sản phẩm đang có trong Task Store và mã đã gửi lên nếu có. Cần thêm chi tiết của phiên trước thì đọc lại hội thoại của phiên đó trong kho phiên. `assignee` giữ nguyên là Jack, vì đổi phiên không phải bàn giao.
7. **Đóng stage triển khai.** Jack làm xong, gửi mã lên, ghi handover là báo cáo đã xong vào `output`. Jack trả `assignee` về Master. Master kiểm mã; đạt thì đóng Task 5 thành `done`.
8. **Đóng việc lớn.** Master đóng Task 1 ở mốc Master chọn cho việc này.

**Handover**

- Giữa hai phiên của cùng một Task: không có handover riêng. Phiên sau đọc `note` của Task và các trường của Task như bước 6.
- Handover của Task 5 vẫn chỉ viết một lần ở cuối stage triển khai: Task 5 → Master, báo cáo đã xong — việc đã làm, danh sách mã đã gửi lên kèm commit ID, test đã chạy và kết quả.
- Đổi phiên không đổi `assignee`, không sinh Task mới, không sinh vật thể mới.
