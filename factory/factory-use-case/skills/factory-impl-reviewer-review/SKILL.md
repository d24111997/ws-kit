---
name: factory-impl-reviewer-review
description: >-
  Đối chiếu triển khai với `plan.md`: file, acceptance criteria, logic, convention và boundaries, rồi ghi `impl-review-N.md`.
  Dùng khi Factory Impl Reviewer soát implementation trong phiên Factory Jack.
---

# Skill: `factory-impl-reviewer-review`

## When to use

- Factory Jack giao soát triển khai cho Task triển khai đã có artifact `plan.md` của Task hoặc snapshot do Jack đưa.
- Cần kiểm tra code có khớp `plan.md` hay không.

## Input

- Mã Task triển khai và các trường `description`, `acceptance_criteria`.
- Artifact `plan.md` của Task hoặc snapshot do Jack đưa.
- Các artifact `impl-review-N.md` của Task trước, nếu re-verify.
- File source trong danh sách thêm mới và sửa của plan.

## Output

- Artifact `impl-review-N.md` của Task theo [mẫu impl-review](assets/impl-review-template.md).

## How it works

1. **Đọc đầu vào.** Sang bước sau khi đã đọc xong Task triển khai, `plan.md` hoặc snapshot, các report trước nếu re-verify và file source trong danh sách của plan.
   - **Đọc Task triển khai và artifact `plan.md` của Task qua Artifact Store hoặc snapshot do Jack đưa.**
     - `description`, `acceptance_criteria` của Task triển khai
   - **Đọc các artifact `impl-review-N.md` của Task trước** nếu re-verify.
   - **Đọc toàn bộ file source trong danh sách thêm mới và sửa của plan.**
     - Đọc code thật, không chỉ grep.
2. **Soát file mapping.** Sang bước sau khi đã soát xong file mapping.
   - **Kiểm tra mọi file thêm mới đã tạo.**
   - **Kiểm tra mọi file sửa đã sửa đúng.**
   - **Kiểm tra mọi file xóa đã xóa.**
   - **Kiểm tra không file nào ngoài danh sách bị đổi.**
3. **Soát acceptance criteria.** Sang bước sau khi đã verify cụ thể từng AC.
   - **Kiểm tra mọi AC trong plan đã implement.**
   - **Verify cụ thể từng AC.**
   - **Dùng kết quả test đã có kết quả ghi nhận trùng.**
     - Dùng kết quả đó và đọc code.
4. **Soát logic.** Sang bước sau khi đã soát xong logic.
   - **Kiểm tra data flow đúng plan.**
   - **Kiểm tra pseudocode và logic chi tiết được follow.**
   - **Kiểm tra input normalization và async state được xử lý.**
   - **Kiểm tra error path và edge case được xử lý.**
5. **Soát convention.** Sang bước sau khi đã soát xong convention.
   - **Kiểm tra naming, index, type hint đúng convention.**
   - **Kiểm tra test approach đúng Classicist hoặc Mockist theo plan.**
6. **Soát boundaries.** Sang bước sau khi đã soát xong boundaries.
   - **Kiểm tra Always đã làm.**
   - **Kiểm tra Ask đã hỏi.**
   - **Kiểm tra Never không bị vi phạm.**
7. **Ghi report.**
   - **Ghi artifact `impl-review-N.md` của Task qua Artifact Store theo [mẫu impl-review](assets/impl-review-template.md).**
     - **Ghi report.** N là số kế tiếp sau các report cùng tiền tố; tăng số khi re-verify, không ghi đè.

## Don'ts

- Không sửa file nào.
- Không chạy lại để "xác minh độc lập".

## Rules

- Chỉ ghi report.
- Ghi report tăng số khi re-verify, không ghi đè.

## Stop and escalate

- Ghi `UNVERIFIED` kèm lý do khi không chắc một AC.

## Verification

Sau khi soát, tự kiểm tra đầu cuối:

- [ ] Từng AC đã verify cụ thể — không có chỗ nào kết luận "Có vẻ OK"?
- [ ] Đã đọc code thật, không chỉ grep?
- [ ] Test đã có kết quả ghi nhận trùng thì đã dùng kết quả đó và đọc code?
- [ ] Verdict ghi theo mẫu (`Approve | Request changes`), mọi issue phân loại rõ **Fix Required** / **Minor** để Factory Jack gom issue?
