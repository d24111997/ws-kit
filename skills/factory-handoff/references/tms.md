# TMS integration details

TMS là **kênh tham chiếu**, không phải runtime mở phiên:

- `task_thread` trong stage brief trỏ task/thread TMS liên quan; agent phụ trách giai đoạn đọc bối cảnh ở đó, không suy session id từ TMS.
- Sau khi phiên đã verify, trạng thái chuyển stage ghi về `factory-state.md`; ghi chú tiến độ (nếu có) về task TMS là việc của người/agent giữ task, không phải của adapter.
- Harness chỉ có TMS (không có runtime phiên) → không có năng lực `open`: dùng `manual-required` + bind phiên thật, hoặc viết adapter riêng.
