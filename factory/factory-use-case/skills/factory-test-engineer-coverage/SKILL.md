---
name: factory-test-engineer-coverage
description: >-
  Đối chiếu test hiện có với behavior cần phủ theo `plan.md` và `acceptance_criteria`, bổ sung test còn thiếu và ghi `test-coverage-N.md`.
  Dùng khi Factory Test Engineer phân tích coverage, bổ sung test, hoặc viết test tái hiện bug trong phiên Factory Jack.
---

# Skill: `factory-test-engineer-coverage`

## When to use

- Factory Jack giao phân tích coverage cho Task triển khai đã có code do Developer làm và `plan.md`.
- Cần đối chiếu test hiện có với các behavior cần phủ, rồi bổ sung phần test còn thiếu hoặc chưa đủ tốt.
- Factory Jack giao re-verify coverage cho Task đã có `test-coverage-N.md` trước.
- Bug được giao và cần viết test tái hiện bug trước khi fix.

## Input

- Mã Task triển khai do Factory Jack đưa trong prompt: các trường `description`, `input` liên quan và `acceptance_criteria`.
- Artifact `plan.md` của Task.
- Các artifact `test-coverage-N.md` của Task trước, nếu re-verify.
- Code đã implement và các test hiện có trong repo.
- [Nạp context](../factory-subagent-load-context/SKILL.md) — đọc lớp nền của repo.

## Output

- Artifact `test-coverage-N.md` của Task theo [Mẫu test coverage](assets/test-coverage-template.md).

## How it works

1. **Phân tích coverage trước khi bổ sung test.** Vai trò của bạn là bổ sung phần test còn thiếu hoặc chưa đủ tốt so với việc Developer đã làm. Không viết lại từ đầu những nguyên tắc test đã có ở tài liệu chung. Sang bước sau khi đã tìm được phần thiếu và liệt kê các phần thiếu.
   - **Đọc code đã làm và artifact `plan.md` của Task qua Artifact Store để xác định phần cần phủ.** Đọc code đã implement và artifact `plan.md` của Task qua Artifact Store. Xác định public API cùng các behavior, edge case và error path cần phủ theo `acceptance_criteria` của Task.
   - **Đối chiếu với test hiện có để tìm phần thiếu.** Xem các test hiện có và đối chiếu từng behavior cần phủ với test đã có. Tìm phần thiếu theo pattern của repo: behavior chưa có test, edge case hoặc error path chưa phủ, test yếu không bắt được regression. Liệt kê các phần thiếu này trong report.
2. **Bổ sung test cho phần thiếu.** Sang bước sau khi đã bổ sung test cho các phần thiếu.
   - **Bổ sung test từ layer thấp nhất có thể.** Bổ sung test cho các phần thiếu, từ layer thấp nhất có thể theo [Factory testing](../factory-test-driven-development/factory-references/factory-test-driven-development-testing.md). Cách viết từng test theo [Writing Good Tests](../factory-test-driven-development/factory-references/factory-test-driven-development-writing-good-tests.md). Nguyên tắc test (thứ tự layer, Classicist/Mockist — hai trường phái, Arrange–Act–Assert, đặt tên test, kịch bản cần phủ) nằm ở hai file chung này, không lặp lại trong skill này.
3. **Viết test tái hiện bug.** Sang bước sau khi test tái hiện bug đã fail và đã báo test sẵn sàng cho fix.
   - **Viết test tái hiện bug trước khi fix.** Bug được giao thì viết test tái hiện bug trước theo [Prove-It Pattern](../factory-test-driven-development/factory-references/factory-test-driven-development-prove-it.md). Xác nhận test fail. Báo test sẵn sàng cho fix.
4. **Ghi report coverage.**
   - **Ghi artifact `test-coverage-N.md` của Task qua Artifact Store theo mẫu.** Ghi artifact `test-coverage-N.md` của Task qua Artifact Store theo [Mẫu test coverage](assets/test-coverage-template.md). N là số kế tiếp sau các report cùng tiền tố; tăng số khi re-verify, không ghi đè. Task chưa có `plan.md` thì dừng, báo Jack. Gồm các phần thiếu đã liệt kê trong Bước 1.

## Don'ts

- Không sửa file source.
- Không viết test lấy bản sao chương trình làm oracle.
- Không chạy lại để "xác minh độc lập".

## Rules

- Chỉ sửa file test.
- Test đã có kết quả ghi nhận trùng thì dùng kết quả đó và đọc code.
- Ghi report tăng số khi re-verify, không ghi đè.

## Stop and escalate

- Ghi "Not Testable" và không viết test khi behavior mà tầng test không quan sát được. Báo Factory Jack.

## Verification

Sau khi bổ sung test và ghi report, tự kiểm tra đầu cuối:

- [ ] Test kiểm tra behavior, không lấy bản sao chương trình làm oracle?
- [ ] Cách viết từng test theo Writing Good Tests: Arrange–Act–Assert, đặt tên test, mock ở boundary?
- [ ] Đã bổ sung test từ layer thấp nhất có thể, theo thứ tự layer trong Factory testing?
- [ ] Không chạy lại để "xác minh độc lập": test đã có kết quả ghi nhận trùng thì dùng kết quả đó và đọc code?
- [ ] Các phần thiếu tìm ở Bước 1 đã liệt kê trong report, gồm behavior chưa có test, edge case hoặc error path chưa phủ và test yếu không bắt được regression?
- [ ] Nếu được giao bug: test tái hiện bug đã fail trước khi báo test sẵn sàng cho fix?
- [ ] Behavior mà tầng test không quan sát được đã ghi "Not Testable" trong report và không viết test cho behavior đó?
