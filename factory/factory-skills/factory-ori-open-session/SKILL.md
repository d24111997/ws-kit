---
name: factory-ori-open-session
description: >-
  Dùng skill này khi Master nhắc mở phiên cho một Task cụ thể, ví dụ "mở Task T-270" hoặc "tiếp Task này".
  Skill mở phiên mới đúng agent và thư mục làm việc của Task, hoặc báo lý do dừng.
---

# Skill: `factory-ori-open-session`

## When to use

Dùng khi cần mở **phiên cho một Task cụ thể**.

Mở phiên chỉ cần mã Task. Prompt mở phiên chứa mã Task và yêu cầu người vào phiên đọc Task từ kho.

## Input

- Mã Task do Master nhắc trong lượt này.
- [Cách làm việc chung](../../factory-references/factory-workflow.md) — bước chạy từng stage, mở phiên cho `assignee` của Task.
- [Task](../../factory-domain/task.md) — trường, trạng thái và quan hệ của Task.

## Output

- Phiên mới đúng agent của `assignee` và đúng thư mục làm việc của Task; hoặc lý do dừng.
- Trường hợp không có Adapter: agent, thư mục làm việc và prompt mở phiên để Master tự mở phiên.

## How it works

1. **Đọc Task.** Lấy mã Task từ lời nhắc của Master. Đọc từ kho: `title`, `status`, `assignee`, `blocked_by`, `repo`, `branch`. Sang bước 2 khi đã lấy được mã Task và đã đọc Task từ kho.
2. **Kiểm điều kiện mở phiên.** Kiểm các điều kiện sau. Sang bước 3 khi Task đủ điều kiện mở phiên và `assignee` cần mở phiên mới.
   - Task đã `done` hoặc `cancelled` thì báo và dừng.
   - Mọi Task trong `blocked_by` đã `done` và chưa `cancelled` thì hết chặn. Task chặn đã `cancelled` thì báo Master quyết. Còn Task chặn chưa xong thì báo chờ kèm mã Task chặn. Dừng.
   - `assignee` là Rei, Bard hay Jack thì mở phiên bằng agent tương ứng của người đó trong Factory.
   - `assignee` là `ORI` thì không mở phiên mới: việc làm luôn trong phiên ORI này. `assignee` là `Master` thì không mở phiên agent; báo Master tiếp tục việc của mình.
3. **Xác định thư mục làm việc.** Lấy `repo` và `branch` của Task. Thư mục làm việc suy từ `repo` + `branch` của Task. Sang bước 4 khi thư mục làm việc tồn tại.
4. **Dựng prompt mở phiên.** Prompt gồm mã Task, title Task và yêu cầu đọc Task từ kho:

   ```text
   Task <mã>: <title>.
   Đọc Task từ kho trước khi làm. Làm phần của <assignee> trong Task; ghi quyết định đã chốt, tình hình hiện tại và kết quả vào Task khi bàn giao hoặc khi xong.
   ```

   Title phiên là `<mã Task> — <title Task>`. Sang bước 5 khi đã dựng prompt và title phiên.
5. **Kiểm Adapter.** Kiểm Adapter đã cấu hình cho harness đang chạy. Sang bước 6 khi có Adapter. Sang bước 7 khi chưa có Adapter.
   - Chưa có Adapter: báo cần mở thủ công. Đưa Master ba thứ: agent, thư mục làm việc ở bước 3 và prompt ở bước 4. Dừng.
6. **Mở và đối chiếu phiên.** Gọi Adapter với agent, thư mục, title và prompt ở trên.
   - Đối chiếu theo [Phiên](../../factory-domain/session.md) — phiên giữ `task_id`; một Task có thể có nhiều phiên. Adapter trả kết quả mở đúng một phiên và thông tin đối chiếu khớp agent, thư mục và title: báo mã phiên cho Master rồi dừng.
   - Thiếu kết quả, nhiều phiên, thông tin lệch hoặc lỗi: dừng và báo lý do một lần.
   - Chưa rõ phiên đã mở hay chưa: dừng và báo Master.
7. **Mở thủ công khi không có Adapter.** Trường hợp này thay cho bước 6 khi chưa có Adapter ở bước 5.
   - ORI đưa agent, thư mục làm việc và prompt rồi dừng. Master mở phiên mới bằng đúng agent và thư mục đó.
   - Mở thủ công vẫn là phiên của `assignee` của Task.

Master hỏi tiến độ thì dùng skill `factory-ori-progress`.

## Don'ts

- Không tự tạo thư mục ngoài thỏa thuận.
- Không tự tìm cách mở phiên ngoài Adapter.
- Không tự coi Task bị chặn bởi Task đã `cancelled` là hết chặn.
- Không thử lại khi mở phiên lỗi hoặc chưa rõ phiên đã mở hay chưa.
- Không mở phiên khác khi Adapter trả thiếu kết quả, nhiều phiên, thông tin lệch hoặc lỗi.
- Không đề nghị mở thêm khi chưa rõ phiên đã mở hay chưa.
- Không theo dõi phiên sau khi mở.
- Không đánh thức phiên khi phiên xong.

## Rules

- Chỉ dùng Adapter đã cấu hình cho harness đang chạy.

## Stop and escalate

- Thiếu file thì dừng và báo Master.
- Thiếu mã Task, hoặc Master nhắc chung chung không chỉ Task nào, thì dừng và hỏi lại.
- Thư mục làm việc chưa tồn tại thì dừng và báo Master cần tạo thư mục trước.

## Verification

- [ ] Đã đọc `title`, `status`, `assignee`, `blocked_by`, `repo`, `branch` của Task và xác định thư mục làm việc tồn tại. Chưa đọc đủ sáu trường này hoặc thư mục chưa tồn tại thì chưa báo xong.
- [ ] Đã mở đúng một phiên khớp `assignee`, thư mục làm việc và title, hoặc đã đưa agent, thư mục làm việc và prompt cho Master mở thủ công. Chưa mở được phiên và chưa đưa đủ ba thứ này thì chưa báo xong.
