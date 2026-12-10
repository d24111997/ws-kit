# Scenario

Scenario là một câu chuyện mô tả một trường hợp.

Bard viết scenario trong stage kịch bản. Người làm duyệt từng scenario. Stage triển khai đọc scenario để làm mã.

Mỗi scenario gồm năm phần:

- **Tên câu chuyện:** một dòng đặt tên trường hợp.
- **Actor:** người thực hiện hành động trong câu chuyện.
- **Precondition:** điều kiện phải có trước khi câu chuyện bắt đầu.
- **Bước thực hiện:** actor làm gì, theo thứ tự.
- **Kết quả mong đợi:** hệ thống trả lại gì khi các bước xong.

Scenario không có trường Task liên quan. Task kịch bản mang scenario trong `output` của nó.
