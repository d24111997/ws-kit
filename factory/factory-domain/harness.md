# Harness

## Là gì

**Harness** là công cụ mở và chạy phiên. **Adapter** là lớp tích hợp để Factory gọi Harness đã cấu hình cho môi trường đang chạy.

## Có năng lực gì

Factory yêu cầu Harness, qua Adapter, đáp ứng các năng lực sau. Tên dưới đây là tên năng lực, không phải tên lệnh bắt buộc.

| Năng lực | Adapter phải làm | Không được làm |
|---|---|---|
| `open` | Mở một phiên mới từ prompt, đúng agent và đúng thư mục làm việc suy từ `repo` + `branch` của Task. | Tự đổi agent, resume phiên cũ không được nhắc, mở thêm phiên khác. |
| `identify` | Trả Session ID do Harness sinh kèm kết quả mở. Không nhận ID do bên gọi cung cấp. | Đoán từ title hay log. Chọn dòng đầu, phiên mới nhất hoặc cắt output để đoán ID. |
| `inspect` | Đọc metadata của phiên vừa mở đúng một lần, chỉ đọc. Đối chiếu ID, agent và thư mục với lượt mở. | Đọc transcript, messages hay output của tool. Gọi lần hai hoặc dùng đường đọc khác. |
| `resume-session` | Resume đúng phiên khi bên gọi đưa `session_id`. Bên gọi tự giữ `session_id` trong bản ghi phiên của Task. | Tự thay bằng phiên khác, tự đoán phiên từ title hay log. Trộn phiên của Task này sang Task khác. |

Với `open`, `identify` và `inspect`, Adapter có thể gọi Harness nhiều lần bên trong, nhưng phải trả kết quả mở và đối chiếu trong cùng một lần gọi từ ORI.
