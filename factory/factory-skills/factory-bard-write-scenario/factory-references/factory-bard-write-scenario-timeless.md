# Luật timeless cho scenario

> Reference của skill `factory-bard-write-scenario`. Đọc trước khi viết file đầu tiên và trước khi nộp.

## Viết gì

- Viết behavior mong muốn, không viết code hiện tại.
- Viết từ góc nhìn actor. Actor chỉ thấy kết quả quan sát được.
- Chỉ viết path suy ra từ precondition, input, rule hoặc quyết định đã chốt của feature. Không bịa tình huống để phủ đủ loại scenario.
- Mỗi scenario một trigger.
- Scenario kể chuyện, không phải test case: không status code, không payload, không id kỹ thuật.
- Không phụ thuộc số lượng hiện tại: không liệt kê số đếm hay danh sách cố định. Giữ số khi con số chính là luật.
- Scenario viết với các từ ngữ chung như "nội dung chi tiết", "các" , "những" chữ không đặc tả, ghi rõ số lượng. Điều này giúp khi thay đổi tiểu tiết không phải cập nhật scenario. 

## Không viết gì

- Từ chỉ thời điểm: hiện tại, hiện trạng, backlog, sẽ bổ sung, mock cũ.
- Tham chiếu thread, phiên hay quyết định tạm thời.
- Tên hàm, tên biến, tên component.
- Text nút, text thông báo, kích thước pixel, giá trị số, mock ID cụ thể.
- Scenario hợp thức hoá bug FE hoặc behavior sai hiện tại. Gặp thì báo Master; scenario chỉ mô tả behavior mong muốn.

## Được giữ

- Enum domain.
- Tên field kỹ thuật.
- Cross-ref SCN.
- Pattern hiển thị ổn định.

## Ví dụ

| Thay vì | Viết |
|---|---|
| Hiện tại hệ thống hiển thị danh sách | Hệ thống hiển thị danh sách |
| Bấm nút "Lưu nháp" | Bấm nút lưu nháp |
| Hộp thông báo "Lưu thành công" hiện 3 giây | Hệ thống báo lưu thành công |
| Component `EmployeeTable` hiển thị danh sách | Danh sách nhân viên hiển thị |
| POST trả về 200 kèm id mới | Hồ sơ được tạo |
| Trạng thái `status = 2` | Trạng thái đã duyệt |
