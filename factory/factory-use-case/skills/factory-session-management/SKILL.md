---
name: factory-session-management
description: >-
  Quản lý phiên qua Session Gateway: mở phiên mới, nhận Session ID, kiểm tra phiên vừa mở và khôi phục đúng phiên đã lưu.
  Dùng khi ORI mở phiên cho một Task và khi Jack khôi phục phiên subagent trong phiên triển khai.
---

# Skill: `factory-session-management`

## When to use

- Dùng khi ORI mở phiên mới cho `assignee` của một Task.
- Dùng khi Jack khôi phục phiên subagent đã lưu trong bản ghi phiên của Task.
- Không dùng để theo dõi phiên sau khi mở hoặc đánh thức phiên khi phiên xong.

## Input

- Mã Task của phiên cần mở hoặc cần khôi phục.
- Agent yêu cầu, prompt mở phiên, title phiên và `repo` + `branch` của Task khi mở phiên mới.
- `session_id` trong bản ghi phiên của Task khi khôi phục phiên.
- [Task](../../../factory-entity/task.md) — trường, trạng thái và quan hệ của Task.
- [Phiên](../../../factory-entity/session.md) — phiên giữ `task_id`; một Task có thể có nhiều phiên.
- [Session Gateway](../../ports/session-gateway.md) — định nghĩa cổng do use case sở hữu.

## Output

- Phiên mới đúng agent và đúng thư mục làm việc của Task, kèm Session ID và kết quả đối chiếu khi mở phiên mới.
- Phiên đã khôi phục đúng `session_id` đã lưu khi khôi phục phiên.
- Lý do dừng khi kết quả mở thiếu, lệch hoặc chưa rõ phiên đã mở hay chưa.

## How it works

1. **Xác định việc quản lý phiên.** Chọn đúng một việc: mở phiên mới cho Task (`open`, `identify`, `inspect`) hoặc khôi phục phiên đã lưu (`resume-session`). Sang bước sau khi đã chọn việc.
2. **Mở phiên mới.** Chỉ làm bước này khi việc là mở phiên mới. Suy thư mục làm việc từ `repo` + `branch` của Task. Gọi Session Gateway một lần với prompt, agent, title và thư mục làm việc đã chuẩn bị. Session Gateway trả kết quả mở và đối chiếu trong cùng một lần gọi. Sang bước sau khi nhận Session ID và kết quả đối chiếu khớp agent, thư mục và title.
3. **Lưu định danh phiên.** Ghi Session ID nhận được vào bản ghi phiên của Task. Sang bước sau khi bản ghi phiên đã giữ đúng Session ID.
4. **Khôi phục phiên đã lưu.** Chỉ làm bước này khi việc là khôi phục phiên. Lấy `session_id` từ bản ghi phiên của Task. Đưa đúng `session_id` đó cho Session Gateway để khôi phục đúng phiên. Sang bước sau khi đã khôi phục đúng phiên có `session_id` đã lưu.

## Don'ts

- Không tự đổi agent, không khôi phục phiên cũ không được nhắc, không mở thêm phiên khác.
- Không đoán Session ID từ title hay log. Không chọn dòng đầu, phiên mới nhất hoặc cắt output để đoán ID.
- Không đọc transcript, messages hay output của tool. Không kiểm tra phiên lần hai và không dùng đường đọc khác để kiểm tra lại.
- Không tự thay bằng phiên khác, không tự đoán phiên từ title hay log. Không trộn phiên của Task này sang Task khác.

## Rules

- Bên gọi suy thư mục làm việc từ `repo` + `branch` của Task trước khi mở phiên mới.
- Bên gọi giữ `session_id` trong bản ghi phiên của Task.
- `session_id`: định danh phiên do hệ thống phiên sinh khi mở phiên mới.
- Với `open`, `identify` và `inspect`, bên gọi nhận kết quả mở và đối chiếu trong cùng một lần gọi Session Gateway.

## Stop and escalate

- Kết quả mở thiếu Session ID, có nhiều Session ID, thông tin đối chiếu lệch hoặc chưa rõ phiên đã mở hay chưa: dừng và báo Master một lần. Không thử lại, không mở thêm phiên.
- Chưa có `session_id` trong bản ghi phiên của Task khi cần khôi phục phiên: dừng và báo người giao việc. Không tự đoán phiên.
- Thiếu file thì dừng và báo Master.

## Verification

- [ ] Đã suy thư mục làm việc từ `repo` + `branch` của Task trước khi mở phiên mới. Chưa suy thư mục làm việc thì chưa báo xong.
- [ ] Đã mở đúng một phiên khớp agent, thư mục làm việc và title, hoặc đã khôi phục đúng phiên có `session_id` đã lưu. Chưa mở hoặc chưa khôi phục đúng phiên thì chưa báo xong.
- [ ] Đã lưu Session ID của phiên mới vào bản ghi phiên của Task. Chưa lưu Session ID thì chưa báo xong.
