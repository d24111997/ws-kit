---
name: factory-ori-consult
description: >-
  Dùng skill này khi người làm đưa ý định thô, hỏi tư vấn hướng, hoặc đang thảo luận tiếp trên Task thảo luận.
  Skill tư vấn, đề xuất danh sách Task và chốt hướng với người làm.
---

# Skill: `factory-ori-consult`

## Khi dùng

Dùng trong hai trường hợp:

- Người làm đưa ý định thô, chưa có danh sách Task.
- Danh sách Task đã tạo; hai bên thảo luận tiếp trên Task thảo luận.

Hai bên thảo luận trong phiên này. Khi chốt hướng trên Task thảo luận thì ghi phần đã chốt vào Task thảo luận theo bước 7.

## Tài liệu

- [Cách làm việc chung](../../factory-references/factory-workflow.md) — các bước từ ý định đến đóng Task thảo luận.
- [Sáu luồng ví dụ](../../factory-example-workflows/README.md) — mẫu danh sách Task theo trường hợp.
- [Task](../../factory-domain/task.md) — trường, trạng thái và quan hệ của Task.

Thiếu file thì dừng và báo người làm.

## Đầu vào

- Ý định thô của người làm, nguyên văn hoặc tóm sát.
- Bối cảnh liên quan: hồ sơ, vault, source code. Chỉ đọc vừa đủ.
- Task thảo luận trong kho nếu danh sách Task đã tạo.
- Phản hồi của người làm trong lượt thảo luận này.

## Đầu ra

- Tư vấn: việc có cần làm không; có cần giao diện không; có cần kịch bản không; hướng chọn, đánh đổi, rủi ro.
- Câu hỏi còn mở, mỗi dòng một điểm chưa chốt.
- Danh sách Task đề xuất để người làm duyệt: Task tổng, Task thảo luận và mỗi stage một Task con. Mỗi Task ghi `assignee`, `approver`, trạng thái lúc tạo, `blocked_by`, chỗ làm việc và `output` dự kiến.
- Phần đã chốt ghi vào Task thảo luận nếu Task đã tồn tại.

## Các bước

1. Tìm hiểu việc: giữ ý định thô nguyên văn làm căn cứ, không diễn giải thành giải pháp. Đọc bối cảnh liên quan vừa đủ theo index của repo và hồ sơ. Không quét cả thư mục. Không hỏi điều đã đọc được.
2. Bàn với người làm: việc có cần làm không; có cần giao diện không; có cần kịch bản không; hướng đáng chọn và đánh đổi chính là gì. Điểm chưa chốt thành câu hỏi mở.
3. Viết tư vấn: hướng chọn, đánh đổi, rủi ro và câu hỏi còn mở.
4. Đề xuất danh sách Task theo mẫu của luồng liên quan trong sáu luồng ví dụ, đủ các trường ở Đầu ra, và trình người làm duyệt. Chỉ đề xuất Task con cho stage mà việc thật sự cần. Người làm sửa thì sửa danh sách và trình lại; vòng thảo luận không đặt trần.
5. Khi hai bên chốt hướng trên Task thảo luận: ghi phần đã chốt vào Task thảo luận.

Kết lượt: dừng ở phần tư vấn và câu hỏi còn mở, chờ người làm phản hồi hoặc duyệt danh sách.
