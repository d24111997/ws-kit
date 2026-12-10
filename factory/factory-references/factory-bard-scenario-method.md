# Phương pháp viết scenario

> **Phạm vi: chỉ Bard dùng. Tên gọi và phạm vi chốt ở T-271; nội dung rà soát ở T-270 cùng Bard.**

> Factory Bard đọc file này cho stage kịch bản. Năm bước và quy tắc timeless.

## Năm bước

1. **Liệt kê action.** Main action, prerequisite, post-action, recovery.
2. **Happy path.** Mỗi action một scenario happy path.
3. **Biến thể.** Từ happy path sinh: input sai, vi phạm business rule, FE chặn, edge case, recovery.
4. **Tổ chức.** Gom theo nhóm. Đặt tên `SCN-{FEAT}-{NNN}-{GROUP}.md`. Mỗi file một scenario.
5. **Review.** Ghi coverage note để người làm xem.

## Cấu trúc

- Context: môi trường và precondition.
- Scenario: Given, When, Then, And. Một trigger duy nhất.
- Nhiều nhánh trong một file: mỗi nhánh là heading `#### Nhánh A — <tên>` đặt trước khối Given/When/Then.
- Notes: business rule, edge case.
- Linked: matrix và test case nếu có.

## Timeless

- Mô tả behavior mong muốn, không mô tả code hiện tại.
- Không dùng từ chỉ thời điểm: hiện tại, hiện trạng, backlog, sẽ bổ sung, mock cũ.
- Không tham chiếu thread, phiên, stage hay quyết định tạm thời.
- Không dùng text nút, text thông báo, kích thước pixel hay mock ID cụ thể.
- Giữ được: enum domain, tên field kỹ thuật, cross-ref SCN, pattern hiển thị ổn định.
- Viết từ góc nhìn actor. Actor chỉ thấy kết quả quan sát được.

## Kiểm trước khi nộp

Đọc lại bộ SCN. Tìm các từ dễ lỗi thời. Nếu còn, sửa. Chỉ trình người duyệt scenario khi bộ scenario đã sạch.
