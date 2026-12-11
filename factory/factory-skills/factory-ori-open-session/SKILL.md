---
name: factory-ori-open-session
description: >-
  Dùng skill này khi người làm nhắc mở phiên cho một Task cụ thể, ví dụ "mở Task T-270" hoặc "tiếp Task này".
  Skill mở phiên mới đúng agent và thư mục làm việc của Task, hoặc báo lý do dừng.
---

# Skill: `factory-ori-open-session`

## Khi dùng

Dùng khi cần mở **phiên cho một Task cụ thể**.

Mở phiên chỉ cần mã Task. Prompt mở phiên chứa mã Task và yêu cầu người vào phiên đọc Task từ kho.

## Tài liệu

- [Cách làm việc chung](../../factory-references/factory-workflow.md) — bước chạy từng stage, mở phiên cho `assignee` của Task.
- [Phiên](../../factory-domain/session.md) — phiên giữ `task_id`; một Task có thể có nhiều phiên.
- [Task](../../factory-domain/task.md) — trường, trạng thái và quan hệ của Task.

Thiếu file thì dừng và báo người làm.

## Đầu vào

- Mã Task do người làm nhắc trong lượt này.

## Đầu ra

- Phiên mới đúng agent của `assignee` và đúng thư mục làm việc của Task; hoặc lý do dừng.
- Trường hợp không có Adapter: agent, thư mục làm việc và prompt mở phiên để người làm tự mở phiên.

## Các bước

1. **Đọc Task.** Lấy mã Task từ lời nhắc của người làm. Thiếu mã, hoặc nhắc chung chung không chỉ Task nào, thì dừng và hỏi lại. Đọc từ kho: `title`, `status`, `assignee`, `blocked_by`, `repo`, `branch`.
2. **Kiểm điều kiện mở phiên:**
   - Task đã `done` hoặc `cancelled` thì báo và dừng.
   - Mọi Task trong `blocked_by` đã `done` và chưa `cancelled` thì hết chặn. Task chặn đã `cancelled` thì báo người làm quyết, không tự coi là hết chặn. Còn Task chặn chưa xong thì báo chờ kèm mã Task chặn. Dừng.
   - `assignee` là Rei, Bard hay Jack thì mở phiên bằng agent tương ứng của người đó trong Factory.
   - `assignee` là `ORI` thì không mở phiên mới: việc làm luôn trong phiên ORI này. `assignee` là `người làm` thì không mở phiên agent; báo người làm tiếp tục việc của mình.
3. **Xác định thư mục làm việc.** Lấy `repo` và `branch` của Task. Thư mục làm việc suy từ `repo` + `branch` của Task. Thư mục phải tồn tại; chưa có thì dừng và báo người làm cần tạo thư mục trước. Không tự tạo thư mục ngoài thỏa thuận.
4. **Dựng prompt mở phiên.** Prompt gồm mã Task, title Task và yêu cầu đọc Task từ kho:

   ```text
   Task <mã>: <title>.
   Đọc Task từ kho trước khi làm. Làm phần của <assignee> trong Task; ghi quyết định đã chốt, tình hình hiện tại và kết quả vào Task khi bàn giao hoặc khi xong.
   ```

   Title phiên là `<mã Task> — <title Task>`.
5. **Kiểm Adapter.** Chỉ dùng Adapter đã cấu hình cho harness đang chạy. Không tự tìm cách mở phiên ngoài Adapter.
   - Chưa có Adapter: báo cần mở thủ công. Đưa người làm ba thứ: agent, thư mục làm việc ở bước 3 và prompt ở bước 4. Dừng.
   - Có Adapter: sang bước 6.
6. **Mở và đối chiếu phiên.** Gọi Adapter với agent, thư mục, title và prompt ở trên.
   - Adapter trả kết quả mở đúng một phiên và thông tin đối chiếu khớp agent, thư mục và title: báo mã phiên cho người làm rồi dừng.
   - Thiếu kết quả, nhiều phiên, thông tin lệch hoặc lỗi: dừng và báo lý do một lần. Không thử lại, không mở phiên khác.
   - Chưa rõ phiên đã mở hay chưa: dừng và báo người làm. Không đề nghị mở thêm, không thử lại.

Sau khi mở phiên xong, ORI dừng. Không theo dõi phiên, không đánh thức phiên khi phiên xong. Người làm hỏi tiến độ thì dùng skill `factory-ori-progress`.

## Mở thủ công

- ORI đưa agent, thư mục làm việc và prompt rồi dừng. Người làm mở phiên mới bằng đúng agent và thư mục đó.
- Mở thủ công vẫn là phiên của `assignee` của Task.
