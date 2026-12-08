---
name: factory-discuss
description: >-
  Dùng skill này khi cần thảo luận có cấu trúc mà không dùng TMS.
  Skill dựng cụm câu hỏi, phương án A/B/C/D và ghi quyết định vào artifact của Factory.
---

# Skill: `factory-discuss`

## Khi dùng

Dùng khi người làm cần làm rõ yêu cầu, khi có điểm chưa chắc, hoặc khi cần chốt một lựa chọn trong GĐ0 đến GĐ3.

Skill chỉ thảo luận và ghi nhận. Skill không tự chốt quyết định. Không tạo task hay thread bên ngoài.

## Tài liệu

- [Trao đổi](../../factory-references/factory-discuss.md)
- [Workflow](../../factory-references/factory-workflow.md)

Thiếu file thì dừng và báo người làm.

## Đầu vào

- `direction.json`, `order-<id>.json`, `factory-state.json`, `factory-evidence.json` nếu có.
- Artifact và source code liên quan.
- Câu hỏi hoặc phản hồi của người làm.

## Đầu ra

- Cụm câu hỏi có dữ kiện, phân tích, phương án `A/B/C/D`, đề xuất.
- Quyết định đã ghi vào `direction.json` hoặc `factory-evidence.json` mục `history`.
- Biên bản `factory-discuss-<n>.md` nếu người làm muốn lưu.

Khi phải dừng: thiếu context, không xác định được người trả lời, hoặc người làm chưa trả lời.

## Các bước

1. Nạp context theo index của repo và artifact. Không quét cả repo.
2. Liệt kê dữ kiện đã biết. Không hỏi lại.
3. Chia vấn đề thành cụm. Mỗi cụm có dữ kiện, phân tích, câu hỏi, phương án `A/B/C/D` và đề xuất.
4. Trình trong chat. Chờ người làm trả lời.
5. Ghi nguyên văn lời người làm, nguồn `direct-chat`, actor, thời điểm và assurance.
6. Không tự chốt. Không tự đóng câu hỏi. Không ghi TMS.
7. Nếu người làm muốn lưu biên bản, ghi `factory-discuss-<n>.md` append-only trong `artifact_root`.
