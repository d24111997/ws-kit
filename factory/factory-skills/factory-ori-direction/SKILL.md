---
name: factory-ori-direction
description: >-
  Dùng skill này khi người làm đưa ý định thô, hỏi tư vấn, hoặc yêu cầu sửa bản định hướng.
  Skill viết tư vấn và bản định hướng để trình duyệt định hướng. Không tạo đơn, không mở phiên.
---

# Skill: `factory-ori-direction`

## Khi dùng

Dùng khi người làm đưa ý định thô, hỏi tư vấn về hướng hoặc route, hoặc trả lời bản định hướng đã trình.

Skill chỉ tư vấn và viết bản định hướng. Skill không tạo đơn, không sinh `dispatch_ref`, không mở phiên và không ghi `factory-state.json`. ORI nạp `factory-ori-create-orders` sau đó, chỉ khi `direction.json` đã có `approved-do` tin cậy.

## Tài liệu

- [Workflow](../../factory-references/factory-workflow.md) — duyệt định hướng, trạng thái và luật ghi.
- [Dữ liệu JSON](../../factory-references/factory-data.md) — schema `direction.json`, lệnh `factory-store.py`.
- [Mẫu định hướng](../../factory-templates/factory-direction-template.md) — 8 nội dung, route và các bước duyệt.

Thiếu file thì dừng và báo người làm.

## Đầu vào

- Ý định thô của người làm, nguyên văn hoặc tóm sát.
- Bối cảnh liên quan: hồ sơ, vault, source code. Chỉ đọc vừa đủ.
- `factory-state.json` nếu đã có việc chạy.
- Phản hồi của người làm khi trình lại ở bước duyệt định hướng.

## Đầu ra

- Tư vấn: hướng, route, đánh đổi, rủi ro.
- Câu hỏi còn mở, mỗi dòng một điểm chưa rõ.
- `direction.md` đủ 8 nội dung cho người đọc.
- `direction.json` có route, các bước duyệt đề xuất và kết quả duyệt định hướng: `approved-do`, `approved-no-do` hoặc yêu cầu sửa.

Khi phải dừng: thiếu nội dung bắt buộc, thiếu route, thiếu bước duyệt, thiếu kênh trao đổi hoặc kênh duyệt do tầng gọi cấp, không xác minh được nguồn duyệt, hoặc state lệch. Không ghi đè bản định hướng đã duyệt. Không tạo đơn.

## Các bước

1. Ghi ý định thô. Không diễn giải thành giải pháp.
2. Đọc bối cảnh theo index của repo và hồ sơ. Không quét cả thư mục. Không hỏi điều đã đọc được.
3. Đọc `factory-state.json` nếu đã có. Không suy trạng thái khi chưa có state.
4. Viết tư vấn: hướng chọn, route, đánh đổi, rủi ro và câu hỏi còn mở.
5. Viết bản định hướng cho người đọc theo `factory-direction-template.md`. Điền đủ 8 nội dung.
6. Ghi dữ liệu máy bằng script. Trong `artifact_root` tuyệt đối:
   `python3 factory-scripts/factory-store.py direction init --artifact-root <abs> --name <slug> --route '<route>' --task-thread '<T-xxx / TH-yy>'`.
   Script ghi `direction.json` với `status = awaiting-user`.
7. Kiểm đủ 9 mục bắt buộc trong `direction.md` và route cùng các bước duyệt trong `direction.json`. Thiếu thì bổ sung hoặc hỏi; không trình duyệt.
8. Trình duyệt định hướng theo §2 của workflow.
9. Theo quyết định của người làm, ghi nhận bằng script:
   - Yêu cầu sửa: cập nhật bản định hướng, trình lại; `direction.json` giữ `awaiting-user`.
   - Duyệt không làm: `direction approve --decision approved-no-do --approved-by '<người làm>' --quote '<nguyên văn>' --at <ISO8601> --channel '<nhãn kênh duyệt do tầng gọi khai>'`, dừng.
   - Duyệt làm: `direction approve --decision approved-do --approved-by '<người làm>' --quote '<nguyên văn>' --at <ISO8601> --channel '<nhãn kênh duyệt do tầng gọi khai>'`, trả "tiếp: create-orders".
   Nhãn kênh là metadata mờ để tra cứu. Thiếu nhãn thì dừng, không tự đặt. Script ghi bản ghi duyệt, không có `session`. Không tự đặt `approved-do` khi không xác định được lời duyệt qua kênh duyệt do tầng gọi cấp.
10. Ghi đầu ra và dừng. Không tạo đơn, không sinh `dispatch_ref`, không mở phiên.
