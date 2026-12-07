---
name: factory-direction
description: >-
  Dùng skill này khi người làm đưa ý định thô, hỏi tư vấn, hoặc yêu cầu sửa bản định hướng.
  Skill viết tư vấn và bản định hướng để trình CỬA 1. Không tạo đơn, không mở phiên.
---

# Skill: `factory-direction`

## Khi dùng

Dùng khi người làm đưa ý định thô, hỏi tư vấn về hướng hoặc route, hoặc trả lời bản định hướng đã trình.

Skill chỉ tư vấn và viết bản định hướng. Skill không tạo đơn, không sinh `dispatch_ref`, không mở phiên và không ghi `factory-state.md`. ORI nạp `factory-create-orders` sau đó, chỉ khi `direction.md` đã có `approved-do` tin cậy.

## Tài liệu

- [Workflow](../../factory-references/factory-workflow.md) — CỬA 1, trạng thái và luật ghi.
- [Mẫu định hướng](../../factory-templates/factory-direction-template.md) — 8 nội dung, route và gates.

Thiếu file thì dừng và báo người làm.

## Đầu vào

- Ý định thô của người làm, nguyên văn hoặc tóm sát.
- Bối cảnh liên quan: hồ sơ, vault, source code. Chỉ đọc vừa đủ.
- `factory-state.md` nếu đã có việc chạy.
- Phản hồi của người làm khi trình lại ở CỬA 1.

## Đầu ra

- Tư vấn: hướng, route, đánh đổi, rủi ro.
- Câu hỏi còn mở, mỗi dòng một điểm chưa rõ.
- `direction.md` đủ 8 nội dung, route đề xuất và gates đề xuất.
- Kết quả CỬA 1 ghi trong `direction.md`: `approved-do`, `approved-no-do` hoặc yêu cầu sửa.

Khi phải dừng: thiếu nội dung bắt buộc, thiếu route, thiếu gates, không xác minh được nguồn duyệt, hoặc state lệch. Không ghi đè bản định hướng đã duyệt. Không tạo đơn.

## Các bước

1. Ghi ý định thô. Không diễn giải thành giải pháp.
2. Đọc bối cảnh theo index của repo và hồ sơ. Không quét cả thư mục. Không hỏi điều đã đọc được.
3. Đọc `factory-state.md` nếu đã có. Không suy trạng thái khi chưa có state.
4. Viết tư vấn: hướng chọn, route, đánh đổi, rủi ro và câu hỏi còn mở.
5. Viết bản định hướng theo `factory-direction-template.md`. Điền đủ 8 nội dung, route và gates.
6. Ghi vào `direction.md` trong `artifact_root` tuyệt đối. Ghi `status: awaiting-user`.
7. Kiểm đủ 9 mục bắt buộc và có gates. Thiếu thì bổ sung hoặc hỏi; không trình duyệt.
8. Trình CỬA 1 theo §2 của workflow.
9. Theo quyết định của người làm, ghi nhận vào `direction.md` trước:
   - Yêu cầu sửa: cập nhật bản định hướng, ghi `awaiting-user`, trình lại.
   - Duyệt không làm: ghi `approved-no-do`, dừng.
   - Duyệt làm: ghi `approved-do`, thêm approval record của CỬA 1 (không có `session`), trả "tiếp: create-orders".
10. Ghi đầu ra và dừng. Không tạo đơn, không sinh `dispatch_ref`, không mở phiên.
