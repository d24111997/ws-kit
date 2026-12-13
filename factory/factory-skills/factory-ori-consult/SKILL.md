---
name: factory-ori-consult
description: >-
  Dùng skill này khi Master đưa ý định thô, hỏi tư vấn hướng, hoặc đang thảo luận tiếp trên Task thảo luận.
  Skill tư vấn, đề xuất danh sách Task và chốt hướng với Master.
---

# Skill: `factory-ori-consult`

## When to use

Dùng trong hai trường hợp:

- Master đưa ý định thô, chưa có danh sách Task.
- Danh sách Task đã tạo; hai bên thảo luận tiếp trên Task thảo luận.

Hai bên thảo luận trong phiên này. Khi chốt hướng trên Task thảo luận thì ghi phần đã chốt vào Task thảo luận theo bước 5.

## Input

- Ý định thô của Master, nguyên văn hoặc tóm sát.
- Bối cảnh liên quan: hồ sơ, vault, source code.
- Task thảo luận trong kho nếu danh sách Task đã tạo.
- Phản hồi của Master trong lượt thảo luận này.
- [Cách làm việc chung](../../factory-references/factory-workflow.md) — các bước từ ý định đến đóng Task thảo luận.
- [Task](../../factory-domain/task.md) — trường, trạng thái và quan hệ của Task.

## Output

- Tư vấn: việc có cần làm không; có cần giao diện không; có cần kịch bản không; hướng chọn, đánh đổi, rủi ro.
- Câu hỏi còn mở, mỗi dòng một điểm chưa chốt.
- Danh sách Task đề xuất để Master duyệt: Task tổng, Task thảo luận và mỗi stage một Task con. Mỗi Task ghi `assignee`, `approver`, trạng thái lúc tạo, `blocked_by`, chỗ làm việc và `output` dự kiến.
- Phần đã chốt ghi vào Task thảo luận nếu Task đã tồn tại.

## How it works

1. **Tìm hiểu việc.** Giữ ý định thô nguyên văn làm căn cứ. Đọc bối cảnh liên quan vừa đủ theo index của repo và hồ sơ. Sang bước 2 khi đã đọc bối cảnh liên quan vừa đủ.
2. **Bàn với Master.** Bàn việc có cần làm không; có cần giao diện không; có cần kịch bản không; hướng đáng chọn và đánh đổi chính là gì. Ghi điểm chưa chốt thành câu hỏi mở. Sang bước 3 khi đã bàn các điểm trên.
3. **Viết tư vấn.** Viết hướng chọn, đánh đổi, rủi ro và câu hỏi còn mở. Sang bước 4 chỉ khi thảo luận đã xong theo bước 4. Thảo luận chưa xong thì kết lượt tại đây.
4. **Đề xuất danh sách Task.** Vào bước này khi xảy ra một trong hai trường hợp:
   - Master bảo trình phương án hoặc danh sách Task trong lượt này.
   - Thảo luận đã xong: hai bên đã bàn việc có cần làm không, có cần giao diện không, có cần kịch bản không, hướng đáng chọn và đánh đổi chính là gì; Master đã phản hồi các điểm đó; và agent đánh giá không còn điểm chưa bàn nào làm đổi hướng chọn hay cấu trúc danh sách. Agent tự vào bước này, không chờ Master bảo.
   Đề xuất danh sách Task theo mẫu của luồng liên quan trong [Sáu luồng ví dụ](../../factory-example-workflows/README.md) — mẫu danh sách Task theo trường hợp, đủ các trường ở Đầu ra, và trình Master duyệt. Vào bước này bằng yêu cầu của Master khi thảo luận chưa xong hết thì danh sách kèm các điểm còn mở. Master sửa thì sửa danh sách và trình lại. Sang bước 5 khi hai bên chốt hướng trên Task thảo luận.
5. **Ghi phần đã chốt.** Khi hai bên chốt hướng trên Task thảo luận, ghi phần đã chốt vào Task thảo luận.

Kết lượt: thảo luận chưa xong thì dừng ở Bước 3, tại phần tư vấn và câu hỏi còn mở, chờ Master phản hồi. Đã vào Bước 4 thì dừng tại danh sách Task vừa trình, chờ Master sửa hoặc duyệt.

## Don'ts

- Không diễn giải ý định thô thành giải pháp.
- Không quét cả thư mục.
- Không hỏi điều đã đọc được.

## Rules

- Chỉ đề xuất Task con cho stage mà việc thật sự cần.
- Vòng thảo luận không đặt trần.

## Stop and escalate

- Thiếu file thì dừng và báo Master.

## Example

- Master hỏi lần đầu về một việc còn mơ hồ: ORI trả tư vấn và câu hỏi còn mở rồi dừng. Chưa có danh sách Task.
- Các điểm cần làm hay không, giao diện, kịch bản, hướng chọn đã bàn xong và Master đã phản hồi: ORI tự vào Bước 4 và trình danh sách Task, kèm điểm còn mở để Master sửa trên danh sách.

## Verification

- [ ] Đã viết tư vấn gồm hướng chọn, đánh đổi, rủi ro và câu hỏi còn mở. Chưa viết đủ bốn phần này thì chưa báo xong.
- [ ] Đúng thời điểm trình danh sách: danh sách chỉ có trong lượt Master bảo trình phương án, hoặc lượt mà các điểm cần làm hay không, giao diện, kịch bản, hướng chọn và đánh đổi chính đã bàn xong với Master, Master đã phản hồi, và agent đánh giá không còn điểm chưa bàn nào đổi được hướng chọn hay cấu trúc danh sách. Có danh sách khi thiếu một trong các điểm đó, hoặc đã vào Bước 4 mà danh sách thiếu trường ở Đầu ra, thì chưa báo xong.
