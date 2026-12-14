# UI state

> Dùng khi giữ state hiển thị, loading, empty, error. Đọc cùng skill `factory-ui-develop`.

## Rules

**1. Chọn cách giữ state đơn giản nhất mà việc cần.**

- **1.1** State cục bộ trong component cho việc riêng của nó.
- **1.2** Nâng state lên component cha khi 2–3 component con dùng chung.
- **1.3** Context cho giá trị đọc nhiều, viết ít: theme, đăng nhập, ngôn ngữ.
- **1.4** URL cho bộ lọc, phân trang và giá trị cần chia sẻ bằng liên kết.
- **1.5** State máy chủ cho dữ liệu từ API cần lưu đệm và đồng bộ lại.
- **1.6** Kho toàn cục khi các cách trên không đủ.
- **1.7** Không giữ state suy ra được: không chép props vào state, không giữ bản thứ hai của dữ liệu đã có nguồn.

**2. Không truyền props qua nhiều tầng.** Props đi qua từ 3 tầng trở lên mới tới component con thì ghép bằng composition (children hoặc slot), đưa phần dùng chung vào context, hoặc tách component trung gian — không nâng state lên cao hơn nữa, vì như vậy chuỗi truyền còn dài thêm.

**3. Có đủ các trạng thái khi dữ liệu có thể chậm, rỗng hoặc lỗi.**

- **3.1** Loading chọn theo phạm vi: vùng nội dung lớn thì khung xương giữ chỗ; thao tác ngắn thì busy state tại chỗ và có thông báo.
- **3.2** Empty phân biệt ba trường hợp: chưa có dữ liệu, bộ lọc không ra kết quả, không có quyền xem. Mỗi trường hợp nêu việc làm tiếp theo.
- **3.3** Error nêu việc đã lỗi và cách thử lại.
- **3.4** Trong lúc gửi, khoá nút gửi và hiện tiến trình cho tới khi có kết quả, để không bấm hai lần.

**4. Cập nhật lạc quan chỉ cho thao tác hoàn tác được an toàn.** Đổi UI ngay khi người dùng thao tác; máy chủ trả lỗi thì hoàn lại trạng thái cũ và báo lỗi. Thao tác không hoàn tác được thì chờ kết quả rồi mới đổi UI. Gửi thất bại không được xoá dữ liệu người dùng đã nhập.

**5. Dữ liệu giả ở stage giao diện.**

- **5.1** Phản ánh đúng shape API dự kiến.
- **5.2** Không gọi API thật; gọi API thật thuộc stage triển khai theo plan.
- **5.3** Giữ bằng state, context hoặc lưu cục bộ.

Chi tiết tách container và presentation ở [Component](factory-ui-develop-component.md).

## Checks

- [ ] Mỗi vùng dữ liệu có đủ loading, empty và error khi dữ liệu có thể chậm, rỗng hoặc lỗi.
- [ ] Empty nói được chưa có gì và việc làm tiếp theo, và phân biệt chưa có dữ liệu với lọc không ra kết quả, với không có quyền xem.
- [ ] Error nói được việc đã lỗi và cách thử lại.
- [ ] Lúc chậm, màn hình không trắng.
- [ ] Bấm gửi hai lần không tạo ra hai bản ghi.
- [ ] Gửi thất bại không làm mất nội dung đã nhập.
- [ ] Bộ lọc và phân trang giữ được sau khi tải lại, sau khi back và forward, và URL chia sẻ được.
