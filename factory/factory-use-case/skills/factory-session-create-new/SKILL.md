---
name: factory-session-create-new
description: >-
  Mở phiên mới đúng agent và đúng thư mục làm việc của Task qua Session Gateway, nhận Session ID và đối chiếu kết quả trong cùng một lần gọi.
  Dùng khi ORI mở phiên cho một Task và khi Jack spawn subagent lần đầu cần phiên mới. Không dùng khi khôi phục phiên đã lưu (dùng `factory-session-resume` thay vào đó).
---

# Skill: `factory-session-create-new`

## When to use

- Dùng khi cần mở phiên mới cho `assignee` của một Task: ORI mở phiên cho Task; Jack khi spawn subagent lần đầu cần phiên mới.
- Không dùng khi cần khôi phục phiên đã lưu (dùng `factory-session-resume` thay vào đó).

## Input

- Mã Task của phiên cần mở.
- Agent yêu cầu, prompt mở phiên, title phiên và `repo` + `branch` của Task.
- [Task](../../../factory-entity/task.md) — trường, trạng thái và quan hệ của Task.
- [Phiên](../../../factory-entity/session.md) — phiên giữ `task_id`; một Task có thể có nhiều phiên.
- [Session Gateway](../../ports/session-gateway.md) — định nghĩa cổng do use case sở hữu.

## Output

- Phiên mới đúng agent và đúng thư mục làm việc của Task, kèm Session ID và kết quả đối chiếu.
- Lý do dừng khi kết quả mở thiếu, lệch hoặc chưa rõ phiên đã mở hay chưa.

## How it works

1. **Xác định việc mở phiên mới.** Xác nhận việc cần làm là mở phiên mới cho Task, không phải khôi phục phiên đã lưu. Sang bước sau khi đã xác định việc mở phiên mới.
2. **Mở phiên mới.** Suy thư mục làm việc từ `repo` + `branch` của Task. Gọi Session Gateway một lần (thao tác `open_session`) với prompt, agent, title và thư mục làm việc đã chuẩn bị. Sang bước sau khi nhận Session ID và kết quả đối chiếu khớp agent, thư mục và title.
3. **Lưu định danh phiên.** Ghi Session ID nhận được vào bản ghi phiên của Task. Sang bước sau khi bản ghi phiên giữ đúng Session ID.

## Don'ts

- Không tự đổi agent, không khôi phục phiên cũ không được nhắc, không mở thêm phiên khác.
- Không đoán Session ID từ title hay log. Không chọn dòng đầu, phiên mới nhất hoặc cắt output để đoán ID.
- Không đọc transcript, messages hay output của tool. Không kiểm tra phiên lần hai và không dùng đường đọc khác để kiểm tra lại.

## Rules

- Bên gọi suy thư mục làm việc từ `repo` + `branch` của Task trước khi mở phiên mới.
- Bên gọi giữ `session_id` trong bản ghi phiên của Task.
- `session_id`: định danh phiên do hệ thống phiên sinh khi mở phiên mới.
- `open_session`: mở phiên mới đúng agent và thư mục làm việc đã chuẩn bị, trả Session kèm định danh phiên và kết quả đối chiếu trong một lần gọi.
- Bên gọi nhận kết quả mở và đối chiếu trong cùng một lần gọi Session Gateway.

## Stop and escalate

- Kết quả mở thiếu Session ID, có nhiều Session ID, thông tin đối chiếu lệch hoặc chưa rõ phiên đã mở hay chưa: dừng và báo Master một lần. Không thử lại, không mở thêm phiên.
- Thiếu file thì dừng và báo Master.

## Verification

- [ ] Đã suy thư mục làm việc từ `repo` + `branch` của Task trước khi mở phiên mới. Chưa suy thư mục làm việc thì chưa báo xong.
- [ ] Đã mở đúng một phiên khớp agent, thư mục làm việc và title. Chưa mở đúng một phiên khớp agent, thư mục làm việc và title thì chưa báo xong.
- [ ] Đã lưu Session ID của phiên mới vào bản ghi phiên của Task. Chưa lưu Session ID thì chưa báo xong.
