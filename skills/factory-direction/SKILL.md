---
name: factory-direction
description: >-
  Dùng skill này khi người làm đưa ý định thô, hỏi tư vấn, hoặc yêu cầu sửa bản định hướng.
  Skill viết tư vấn và bản định hướng để trình CỬA 1. Không tạo đơn, không mở phiên.
---

# Skill: `factory-direction`

## Khi dùng

Dùng skill này khi người làm đưa ý định thô, hỏi tư vấn về hướng hoặc route, hoặc trả lời bản định hướng đã trình (duyệt làm, duyệt không làm, yêu cầu sửa).

Skill này chỉ tư vấn và viết bản định hướng. Skill không tạo đơn, không sinh `dispatch_ref`, không mở phiên và không ghi `factory-state.md`.

Mọi lời duyệt hoặc yêu cầu sửa đi qua skill này để ghi nhận vào `direction.md` trước. ORI nạp `factory-create-orders` sau đó, chỉ khi `direction.md` đã có `approved-do` tin cậy. Hai việc có thể trong cùng lượt; skill này không gọi skill khác.

Xem [Factory Z Components](../../references/factory-workflow.md#factory-z-components) để biết vai trò của các thành phần.

## Tài liệu

- [Factory workflow](../../references/factory-workflow.md) — quy tắc gốc, CỬA 1 và schema trạng thái.
- [Bản định hướng](../../references/direction-template.md) — mẫu 8 nội dung, route và `gates`.

Đọc đúng các file trên. Nếu loader trả vị trí skill, ghép `../../references/<file>.md` với thư mục skill. Nếu không, đọc reference đã cài. Thiếu file thì dừng và báo người làm.

## Đầu vào

- Ý định thô của người làm: nguyên văn hoặc tóm sát. Không diễn giải thành giải pháp.
- Bối cảnh liên quan: hồ sơ task hoặc thread, vault, source code. Chỉ đọc vừa đủ.
- `factory-state.md` nếu đã có việc chạy. GĐ0 có thể chưa có State.
- Phản hồi của người làm khi trình lại ở CỬA 1.

## Đầu ra

Khi hoàn thành:

- Tư vấn cho người làm: hướng, route, đánh đổi và rủi ro.
- Câu hỏi còn mở, mỗi dòng một điểm chưa rõ.
- Bản định hướng theo mẫu, đủ 8 nội dung, route đề xuất và `gates` đề xuất.
- Kết quả CỬA 1 ghi trong `direction.md`: `approved-do`, `approved-no-do` hoặc yêu cầu sửa.

Khi phải dừng:

- Lý do dừng: thiếu nội dung bắt buộc, thiếu route, thiếu `gates` đề xuất, không xác minh được nguồn duyệt, hoặc State lệch.
- Không ghi đè bản định hướng đã duyệt. Không tạo đơn.

## Các bước

1. Ghi ý định thô của người làm. Không diễn giải thành giải pháp.
2. Đọc bối cảnh theo index của repo và hồ sơ task. Không quét thư mục. Không hỏi điều đã đọc được.
3. Đọc `factory-state.md` nếu đã có. Không suy trạng thái khi chưa có State.
4. Viết tư vấn: hướng chọn, route, đánh đổi, rủi ro và câu hỏi còn mở.
5. Viết bản định hướng theo `direction-template.md`. Điền đủ 8 nội dung, route đề xuất và `gates` đề xuất.
6. Ghi bản định hướng vào `direction.md` trong `artifact_root`. `artifact_root` là đường dẫn tuyệt đối, do phạm vi cung cấp; không suy từ thư mục làm việc. Ghi `status: awaiting-user` theo mẫu.
7. Kiểm bản định hướng đủ 9 mục bắt buộc và có `gates` đề xuất. Thiếu mục hoặc thiếu `gates` thì bổ sung hoặc hỏi người làm; không trình duyệt.
8. Trình CỬA 1 theo mục **Đường đi và cửa duyệt** của [Factory workflow](../../references/factory-workflow.md#2-đường-đi-và-cửa-duyệt).
9. Theo quyết định của người làm, ghi nhận vào `direction.md` trước:
   - Yêu cầu sửa: cập nhật bản định hướng, ghi `awaiting-user`, rồi trình lại ở bước 8.
   - Duyệt không làm: ghi `approved-no-do`, ghi quyết định nếu có hồ sơ task, rồi dừng.
   - Duyệt làm: ghi `approved-do`, ghi quyết định nếu có hồ sơ task. Chỉ khi đó trả “tiếp: create-orders” cho ORI.
10. Ghi đầu ra và dừng. Không tạo đơn, không sinh `dispatch_ref`, không mở phiên, không gọi skill khác.
