# Task Store Adapter

Adapter này cài đặt port [Task Store](../factory-use-case/ports/task-store.md). Adapter này nối port đó với nơi lưu Task, artifact gắn với Task và lượt chạy test của Task ở tầng Infra.

## Ranh giới dữ liệu

- Phía trong: Task, quyết định, artifact và lượt chạy test ở dạng các trường của Entity và các thao tác của port.
- Phía ngoài: bản ghi của nơi lưu ở Infra. Một Task ở phía ngoài mang theo artifact của Task và các lượt chạy test của Task.
- Adapter chuyển dữ liệu qua lại giữa hai phía. Use case chỉ nhận và trả dữ liệu ở phía trong; dạng lưu riêng của phía ngoài không lọt vào use case.

## Bảng chuyển đổi theo thao tác

| Thao tác | Trong → Ngoài | Ngoài → Trong |
|---|---|---|
| Đọc Task theo mã | Mã Task → yêu cầu đọc bản ghi của Task ở nơi lưu | Bản ghi ngoài → Task đủ các trường của Entity; không thừa trường lưu riêng của nơi lưu |
| Tạo Task | Nội dung Task mới → tạo bản ghi mới ở nơi lưu | Bản ghi đã tạo và mã Task do store cấp → Task đã tạo |
| Sửa một trường của Task | Mã Task, trường cần sửa và giá trị mới → áp đúng trường đó lên bản ghi ngoài thành một lần ghi | Bản ghi sau sửa → Task sau khi sửa |
| Ghi quyết định của Task | Mã Task và nội dung quyết định → thêm quyết định vào nơi lưu của Task | Quyết định đã ghi và số thứ tự do store cấp |
| Đọc quyết định của Task | Mã Task → đọc các quyết định đã lưu của Task | Các bản ghi quyết định ngoài → danh sách quyết định của Task, giữ đúng số thứ tự đã cấp |
| Ghi artifact của Task | Mã Task, tên artifact và nội dung artifact → thêm một bản mới vào nơi lưu, giữ các bản cũ | Artifact đã ghi và số phiên bản (`rev`) do store cấp |
| Đọc artifact của Task | Mã Task, tên artifact và số phiên bản cần đọc nếu có → đọc đúng bản đó; không chỉ định thì đọc bản mới nhất | Nội dung artifact ngoài và số phiên bản đã đọc |
| Liệt kê artifact của Task | Mã Task → đọc danh mục artifact đã lưu của Task | Danh mục ngoài → danh sách artifact của Task theo tên và số phiên bản (`rev`) |
| Kiểm trùng lượt chạy test theo mã nội dung | Mã Task, mã nội dung và phạm vi của lượt sắp chạy → đối chiếu với các lượt đã lưu theo cùng mã nội dung và phạm vi bao phủ | Kết quả lượt chạy trùng theo mã nội dung nếu có |
| Ghi lượt chạy test mới | Mã Task và kết quả của lượt chạy thật → thêm lượt mới vào nơi lưu của Task | Lượt chạy đã ghi cho Task |
| Đọc các lượt chạy test gần nhất | Mã Task → đọc các lượt đã lưu của Task | Danh sách lượt ngoài → danh sách lượt gần nhất của Task, lượt mới nhất đứng trước |

## Quy tắc ranh giới

- Mã Task, số thứ tự quyết định và số phiên bản (`rev`) do store cấp. Adapter trả nguyên các định danh này, không tự đặt hay tự sửa.
- Adapter chỉ sửa đúng một trường được đưa và chỉ ghi lượt chạy test thật được đưa. Adapter không tự sửa nội dung thay người hành động.
- Kết quả kiểm trùng chỉ là thông tin cho bên gọi. Việc chạy hay không chạy và ghi hay không ghi lượt mới là quyết định của bên gọi theo quy tắc của port; adapter không tự quyết định thay.
- Không đọc được nơi lưu, hoặc bản ghi ngoài không đủ dữ liệu để tạo đúng dạng phía trong, thì adapter trả lỗi ở mức use case. Adapter không trả dữ liệu thiếu như thành công và không tạo bản ghi thay thế để che lỗi.

## Ranh giới với Infra

Ánh xạ cụ thể từng trường của Task sang nơi lưu, cách store cấp mã Task, số thứ tự quyết định và số phiên bản, cách lập mã nội dung và đối chiếu phạm vi bao phủ, và cách ghi lượt chạy test nằm ở binding ở tầng Infra. File này không nêu các việc cụ thể đó. Thay binding không đổi port này hay file adapter này.
