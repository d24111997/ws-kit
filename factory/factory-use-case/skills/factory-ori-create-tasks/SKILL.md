---
name: factory-ori-create-tasks
description: >-
  Dùng skill này khi Master đã duyệt danh sách Task và bảo tạo.
  Skill tạo cả danh sách Task trong Task Store cùng lúc.
---

# Skill: `factory-ori-create-tasks`

## When to use

Dùng khi Master đã duyệt danh sách Task đề xuất và bảo tạo.

## Input

- Danh sách Task đã duyệt: Task tổng, Task thảo luận và các Task con, kèm `assignee`, `approver`, `blocked_by`, chỗ làm việc, `input`, `output` dự kiến và `acceptance_criteria` của từng Task.
- Project đích trong Task Store.
- [Cách làm việc chung](../../references/workflow.md) — bước chia Task.

## Output

- Các Task trong Task Store với mã thật do Task Store cấp.
- Báo cáo cho Master: mã của từng Task.

## How it works

1. **Kiểm danh sách trước lần ghi đầu tiên.** Kiểm các điểm sau. Sang bước 2 khi danh sách đạt mọi điểm kiểm và không thiếu mục.
   - Có đúng một Task tổng và một Task thảo luận. Task thảo luận là con của Task tổng.
   - Mỗi stage đúng một Task con của Task tổng.
   - `assignee` đúng một người. `approver` một người hoặc trống.
   - `blocked_by` chỉ tới Task trong danh sách, không trỏ chính nó, không tạo vòng.
2. **Ghi nội dung từng Task.** Ghi nội dung từng Task trong danh sách đã duyệt vào Task Store. Sang bước 3 khi nội dung từng Task đã ghi vào Task Store.
   - Handover của mỗi stage thuộc `output` của chính Task của stage đó; Task đọc tiếp tham chiếu tới handover đó trong `input` của nó. Xem [Handover](../../../factory-entity/handover.md).
3. **Tạo Task tổng và các Task con.** Tạo Task tổng trước, rồi Task thảo luận và các Task con theo thứ tự stage, gắn quan hệ cha–con đã khai. Sang bước 4 khi mọi Task đã tạo và đã gắn quan hệ cha–con.
4. **Gắn quan hệ chặn.** Gắn quan hệ chặn bằng mã thật của Task chặn ở phía bị chặn. Sang bước 5 khi quan hệ chặn đã gắn bằng mã thật.
5. **Chuyển trạng thái khởi đầu.** Chuyển Task tổng và Task thảo luận sang `doing`. Sang bước 6 khi hai Task này đã sang `doing`.
6. **Đọc lại để kiểm.** Đọc lại vài Task để kiểm `assignee`, trạng thái, quan hệ cha–con và quan hệ chặn. Sang bước 7 khi đã đọc lại và đối chiếu các mục này.
7. **Báo mã Task và dừng.** Báo mã các Task cho Master rồi dừng.

## Don'ts

- Không tự thêm Task.
- Không tự đổi người giữ Task.

## Rules

- Mọi Task tạo ở trạng thái `todo`.

## Stop and escalate

- Thiếu mục nào trong danh sách đã duyệt thì dừng và hỏi Master.

## Verification

- [ ] Đã tạo mọi Task trong danh sách đã duyệt và đưa Task tổng, Task thảo luận sang `doing`. Chưa tạo đủ Task hoặc chưa đưa hai Task này sang `doing` thì chưa báo xong.
- [ ] Đã đọc lại vài Task để kiểm `assignee`, trạng thái, quan hệ cha–con và quan hệ chặn. Chưa đọc lại đủ bốn mục này thì chưa báo xong.
