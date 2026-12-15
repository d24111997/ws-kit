# Luồng 6 — Chỉ thảo luận, không làm tiếp

> Nguồn: TH-92 comment 3026, duyệt ở `T-269/D-22`.

**Việc ví dụ:** tìm hiểu có nên thêm bộ lọc trạng thái cho trang đơn hàng. Sau thảo luận, Master quyết chưa làm việc này, chỉ cần ghi lại phần đã tìm hiểu. Mã Task dưới đây là ví dụ; Task Store cấp mã thật lúc ghi.

**Bảng Task**

| Task | Việc | Phạm vi repo | `assignee` lúc tạo | `approver` | Trạng thái lúc tạo | `output` | Đóng khi nào |
|---|---|---|---|---|---|---|---|
| Task 1 | Tìm hiểu thêm bộ lọc trạng thái cho trang đơn hàng | Repo của việc | Master | — | `doing` | — | Master đóng khi việc đã quyết xong |
| Task 2 | Thảo luận việc bộ lọc | Repo của việc | Master | Master | `doing` | rỗng, hoặc một file tìm hiểu tuỳ chọn | Master nói kết thúc thảo luận |

**Các bước**

1. **Nảy sinh ý định, chưa có Task.** Master nêu việc với ORI trong phiên trao đổi. ORI và Master bàn việc này có cần làm không, cần tìm hiểu thêm gì không.
2. **Liệt kê và tạo danh sách Task.** Master bảo ORI liệt kê danh sách Task. ORI đưa danh sách hai Task trên. Master OK. ORI tạo cả hai Task cùng lúc, đúng `assignee`, `approver` và trạng thái như bảng. Không có Task cho Rei, Bard hay Jack.
3. **Thảo luận tiếp.** Master và ORI thảo luận tiếp theo danh sách đã tạo. Phần đã chốt có thể ghi vào một file tìm hiểu là `output` tuỳ chọn của Task 2; quyết không làm gì tiếp thì `output` của Task 2 để rỗng.
4. **Kết thúc thảo luận.** Master nói kết thúc thảo luận. ORI đóng Task 2 thành `done`.
5. **Đóng việc lớn.** Master đóng Task 1 khi việc đã quyết xong. Luồng này kết thúc ở đây: không có stage giao diện, không có stage kịch bản, không có stage triển khai.

**Handover**

- Không có handover. Phần đã chốt nằm trong Task 2 và file tìm hiểu nếu có.
