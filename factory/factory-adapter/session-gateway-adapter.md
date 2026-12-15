# Session Gateway Adapter

Adapter này nối port [Session Gateway](../factory-use-case/ports/session-gateway.md) với triển khai chi tiết của hệ thống phiên ở tầng Infra.

## Ranh giới dữ liệu

- Phía trong: prompt mở phiên, agent yêu cầu, thư mục làm việc và `session_id` ở các thao tác của port; Session ở dạng các trường của Entity Phiên.
- Phía ngoài: hồ sơ phiên và cách gọi của hệ thống phiên ở Infra. Kết quả mở phiên từ hệ thống ngoài kèm định danh phiên do hệ thống đó sinh.
- Adapter chuyển dữ liệu qua lại giữa hai phía. Use case không biết cách gọi hay dạng hồ sơ riêng của phía ngoài.

## Bảng chuyển đổi theo thao tác

| Thao tác | Trong → Ngoài | Ngoài → Trong |
|---|---|---|
| Mở phiên mới | Prompt mở phiên, agent yêu cầu và thư mục làm việc → yêu cầu mở phiên theo cách gọi của hệ thống phiên ngoài | Hồ sơ phiên ngoài → Session kèm định danh phiên do hệ thống phiên sinh; chỉ trả thành công khi hồ sơ khớp định danh, agent và thư mục của lượt mở |
| Khôi phục phiên | `session_id` đã lưu được đưa → yêu cầu khôi phục đúng định danh đó ở hệ thống phiên ngoài | Hồ sơ phiên ngoài → đúng phiên có `session_id` đã đưa |

## Quy tắc ranh giới

- Định danh phiên khi mở mới do hệ thống phiên ngoài sinh. Adapter cần đúng một định danh để trả thành công; adapter không nhận định danh do bên gọi cấp khi mở mới và không suy đoán định danh từ thông tin phụ.
- Adapter đối chiếu định danh, agent và thư mục làm việc với lượt mở trong cùng một lần gọi của use case. Chưa đối chiếu được thì trả trạng thái chưa xác minh; adapter không tự mở thêm phiên và không thay bằng phiên khác.
- Khôi phục chỉ đúng `session_id` được đưa. Adapter không trộn phiên và không thay bằng phiên khác.
- Việc giữ `session_id` trong bản ghi phiên là việc của bên gọi. Adapter không giữ thay và không quyết định mở mới hay khôi phục thay use case; adapter thực hiện đúng thao tác được gọi.
- Lỗi phía hệ thống phiên ngoài được trả về mức use case. Adapter không che lỗi bằng cách trả một phiên không khớp lượt mở.

## Ranh giới với Infra

Cách gọi hệ thống phiên, cách nhận diện định danh từ kết quả mở và cách đọc hồ sơ phiên để đối chiếu nằm ở binding ở tầng Infra. File này không nêu tên công cụ, lệnh hay dạng hồ sơ riêng. Thay binding không đổi port này hay file adapter này.
