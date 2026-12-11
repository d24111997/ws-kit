---
name: factory-bard-write-scenario
description: >-
  Viết scenario cho feature, mỗi scenario kể một path cụ thể của một action từ góc nhìn actor.
  Dùng khi Bard làm stage kịch bản.
---

# Skill: `factory-bard-write-scenario`

## When to use

- Bard đã nhận Task kịch bản và đã làm rõ feature, action và các quyết định cần cho scenario.
- Cần viết thêm scenario cho feature bị ảnh hưởng sau khi Master xác nhận.

## References

- [Scenario](../../factory-domain/scenario.md) — năm phần một scenario phải kể.
- [Mẫu scenario](assets/scenario-template.md) — khuôn file, dựng mỗi SCN từ đây.
- [Luật timeless](factory-references/factory-bard-write-scenario-timeless.md) — đọc trước khi viết file đầu tiên và trước khi nộp.
- [Tên file và cách xếp thư mục](factory-references/factory-bard-write-scenario-structure.md) — đọc khi đặt tên file hoặc gom nhóm.

Thiếu file thì dừng và báo Master.

## Input

- Task kịch bản: `description`, `input`, `output`, `acceptance_criteria`. Đọc toàn bộ `input`.
- Trong `input`: yêu cầu/spec; quyết định đã chốt trong thảo luận; file thiết kế và handover của stage giao diện nếu có; component, validation và API contract nếu có.

## Output

- Bộ `SCN-{FEAT}-{NNN}-{GROUP}.md` trong `output` của Task. Mỗi file là một câu chuyện kể một trường hợp của một action, dựng từ [Mẫu scenario](assets/scenario-template.md); mẫu thể hiện đủ năm phần theo [Scenario](../../factory-domain/scenario.md) qua frontmatter, Context và Scenario.

## How it works

1. **Liệt kê action cần viết từ input và quyết định đã chốt.** Action là việc actor làm và có trigger rõ. Tìm action từ yêu cầu/spec, file thiết kế và handover, component, validation và API contract trong input. Phân loại action:
   - **Main action:** hành động chính của feature.
   - **Prerequisite action:** action phải xong trước để main action chạy được, kể cả action chỉ ở FE.
   - **Post-action:** xem kết quả sau main action.
   - **Recovery:** xử lý khi action bị gián đoạn.
   Không tính là action: auth của feature khác, worker pipeline, lỗi cấu hình.
2. **Kể happy path.** Với mỗi action, viết path thành công cơ bản nhất: precondition và input hợp lệ, một trigger, kết quả actor quan sát được. Nếu action là FE, ghi thay đổi giao diện quan sát được. Không viết thành test case: không endpoint, status code, payload hay id kỹ thuật.
3. **Chỉ kể thêm path khác khi input hoặc quyết định đã chốt cho thấy feature có điều kiện tạo ra path đó.** Từ happy path, sinh variation từ các điều kiện thật của feature:
   - **Invalid input:** input sai; gom các input sai có cùng cách xử lý thành một scenario.
   - **Business rule:** rule bị vi phạm và tạo hành vi quan sát khác.
   - **FE validation block:** rule ở FE chặn trước khi gửi request.
   - **Edge case:** biên, trạng thái, rỗng, tìm thấy hoặc không tìm thấy phát sinh từ dữ liệu và state của feature.
   - **Error recovery:** action bị gián đoạn bởi mất kết nối, tải lại trang hoặc lỗi tạm thời, rồi actor thử lại hoặc hệ thống khôi phục.
   - **Happy path variation:** cùng action vẫn thành công nhưng precondition hoặc cách thực hiện khác.

   Mỗi path khác được kể như một scenario độc lập. Không bịa path để đủ danh mục. Tôn trọng thứ tự validation: rule đứng trước đã chặn thì không viết path của rule sau như thể nó vẫn xảy ra trong cùng lần thực hiện.
4. **Đặt tên và xếp thư mục.** Theo [Tên file và cách xếp thư mục](factory-references/factory-bard-write-scenario-structure.md). Xếp `type` của frontmatter: `happy-path` cho path thành công; `negative` cho invalid input, business rule và FE validation block; `edge-case` cho edge case; `error-recovery` cho phục hồi sau gián đoạn.
5. **Soát trước khi nộp.** Đọc lại bộ SCN theo [Luật timeless](factory-references/factory-bard-write-scenario-timeless.md); kiểm đủ năm phần qua mẫu; kiểm câu chuyện đứng từ góc nhìn actor; báo Master nếu gặp bug FE thay vì viết behavior sai thành scenario. Chỉ nộp khi bộ scenario sạch.

## Verification

- [ ] Mỗi action đã chốt có ít nhất một happy path.
- [ ] Đủ các thành phần của scenario: tên câu chuyện, actor, precondition, bước thực hiện, kết quả mong đợi.
- [ ] Mỗi file theo template: frontmatter, Context, Scenario, Notes, Linked.
- [ ] Mỗi scenario kể một trường hợp; mỗi nhánh trong file, nếu có, đủ Given/When/Then.
- [ ] Mỗi variation truy được tới input, rule, precondition hoặc quyết định đã chốt của feature; không có path bịa để đủ loại.
- [ ] Tên file đúng `SCN-{FEAT}-{NNN}-{GROUP}.md`, số liên tục, không trùng.
- [ ] Không còn từ chỉ thời điểm, tên hàm/biến/component, text nút, kích thước pixel, giá trị số, mock ID.
- [ ] Thứ tự validation đúng: rule đứng trước chặn thì scenario của rule sau không xảy ra trong cùng lần thực hiện.
