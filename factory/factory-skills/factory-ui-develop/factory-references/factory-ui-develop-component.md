# Component

> Dùng khi tạo hoặc sửa component. Đọc cùng skill `factory-ui-develop`.

## Rules

**1. Một component một trách nhiệm.** Component làm hai việc thì tách.

**2. Props rõ ràng.** Không truyền một object mơ hồ để component tự trích phần nó cần.

**3. Không để logic dữ liệu trong component trình bày.** Component lớn thì tách container giữ dữ liệu và logic khỏi presentation chỉ hiển thị.

**4. Dùng component có sẵn của repo trước khi viết component mới.** Repo chưa có design system thì theo convention hiện có, không tự bịa hệ token mới.

**5. Cờ trạng thái đơn lẻ là bình thường.** Cờ biến thể loại trừ nhau, hoặc tổ hợp cờ tạo ra những trạng thái vô nghĩa, là dấu hiệu phải tách component.

**6. File của một component đặt cạnh nhau khi repo làm theo cách đó:** component, test, story, hook riêng, types.

**7. Danh sách lặp dùng khoá ổn định.** Không dùng chỉ số mảng làm khoá khi mục có thể bị chèn, xoá hoặc sắp xếp lại.

**8. Một input theo một hướng suốt vòng đời:** hoặc component giữ giá trị, hoặc nơi gọi giữ. Không đổi hướng giữa chừng.
