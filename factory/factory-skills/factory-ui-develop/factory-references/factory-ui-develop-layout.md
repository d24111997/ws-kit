# Layout

> Dùng khi làm layout, token hoặc responsive. Đọc cùng skill `factory-ui-develop`.

## Rules

**1. Token của repo.**

- **1.1** Màu, khoảng cách, bo góc, bóng và typography lấy từ token; không hardcode giá trị.
- **1.2** Hiệu ứng và màu trang trí chỉ dùng khi design system của repo có.

**2. Bảng màu.**

- **2.1** Dùng palette thật của project; không lấy tím hoặc xanh indigo làm màu chủ đạo.
- **2.2** Gradient rất nhẹ hoặc không.
- **2.3** Bo góc theo token, không bo mọi thứ.
- **2.4** Bóng nhẹ hoặc không; không bóng nhiều lớp.

**3. Khoảng cách và bố cục.**

- **3.1** Layout theo hệ thống lưới của repo.
- **3.2** Không padding lớn đều nhau ở mọi chỗ.
- **3.3** Không lưới thẻ đều nhau cho mọi nội dung; bố cục theo mức quan trọng của thông tin.
- **3.4** Không bê nguyên bố cục trang mẫu hoặc hero mẫu không khớp việc cần làm.

**4. Typography và heading.**

- **4.1** Cấp heading chọn theo cấu trúc nội dung; cỡ và kiểu chữ lấy từ token typography, không suy ngược từ cấp heading.
- **4.2** Mỗi trang một `h1`.
- **4.3** Không dùng kiểu chữ của heading cho nội dung không phải heading.
- **4.4** Nội dung giả phải thực tế và gần độ dài thật, để lộ lỗi tràn chữ và xuống dòng.
- **4.5** Không đặt chiều cao cố định cho hộp chứa chữ; hộp phải chịu được giãn dòng 1.5, giãn đoạn 2 lần và tăng khoảng chữ mà không mất nội dung.
- **4.6** Đoạn văn dài giữ độ dài dòng khoảng 45–75 ký tự, không chạy hết chiều rộng màn hình lớn.

**5. Chuyển động.**

- **5.1** Không chuyển động không cần thiết.
- **5.2** Chuyển động lớn tắt hoặc giảm khi người dùng bật thiết lập giảm chuyển động.

**6. Responsive.**

- **6.1** Theo breakpoint repo đã khai; repo chưa khai thì kiểm ở 320px, 768px, 1024px, 1440px.
- **6.2** Làm cho màn hình nhỏ trước, rồi mở rộng lên màn hình lớn.
- **6.3** Chữ không tràn, không chồng lớp khi co màn hình.

## Checks

Xem trên màn hình đã dựng, ở mọi breakpoint repo khai; repo chưa khai thì ở 320, 768, 1024 và 1440px.

- [ ] Ở mọi mốc, chữ không tràn và không chồng lớp.
- [ ] Nội dung dài thật không bị cắt.
- [ ] Mỗi trang một `h1`, và thứ bậc heading khớp với nội dung đọc lên.
- [ ] Bố cục theo mức quan trọng của thông tin, không phải lưới thẻ đều nhau.
- [ ] Màu, bo góc, bóng và nhịp khoảng cách khớp design system của repo.
- [ ] Tăng cỡ chữ và giãn dòng không làm mất hoặc cắt nội dung.
- [ ] Bật giảm chuyển động thì chuyển động lớn dừng hoặc giảm.
