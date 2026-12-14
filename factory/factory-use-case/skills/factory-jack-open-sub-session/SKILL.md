---
name: factory-jack-open-sub-session
description: >-
  Jack mở phiên subagent mới đúng persona và đúng thư mục làm việc của Task qua Session Gateway khi spawn subagent lần đầu trong phiên triển khai. Không dùng khi mở phiên cho `assignee` của Task (dùng `factory-ori-open-primary-session` thay vào đó) hoặc khôi phục phiên đã lưu (dùng `factory-session-resume` thay vào đó).
---

# Skill: `factory-jack-open-sub-session`

## When to use

- Dùng khi Jack cần spawn subagent lần đầu trong phiên triển khai: một phiên subagent mới cho một persona.
- Không dùng khi mở phiên cho `assignee` của Task (dùng `factory-ori-open-primary-session` thay vào đó).
- Không dùng khi khôi phục phiên đã lưu (dùng `factory-session-resume` thay vào đó).

## Input

- Mã Task.
- Persona cần spawn và prompt giao việc cho subagent.
- Thư mục làm việc suy từ `repo` + `branch` của Task.
- [Task](../../../factory-entity/task.md) — trường, trạng thái và quan hệ của Task.
- [Phiên](../../../factory-entity/session.md) — phiên giữ `task_id`; một Task có thể có nhiều phiên.
- [Session Gateway](../../ports/session-gateway.md) — định nghĩa cổng do use case sở hữu.
- [Task Store](../../ports/task-store.md) — cổng dùng để ghi bản ghi phiên của Task.

## Output

- Phiên subagent mới đúng persona và đúng thư mục làm việc của Task.
- `session_id` của phiên subagent đã ghi vào bản ghi phiên của Task.
- Lý do dừng khi spawn lỗi hoặc chưa rõ phiên đã mở hay chưa.

## How it works

1. **Chuẩn bị lượt spawn.** Chốt persona, prompt giao việc cho subagent và thư mục làm việc suy từ `repo` + `branch` của Task. Sang bước sau khi đã có persona, prompt và thư mục làm việc.
2. **Mở phiên subagent mới qua Session Gateway.** Gọi thao tác `open_session` một lần với đúng persona, prompt và thư mục làm việc đã chuẩn bị. Sang bước sau khi nhận Session ID của phiên subagent.
3. **Lưu định danh phiên.** Ghi `session_id` nhận được vào bản ghi phiên của Task qua Task Store ngay sau spawn. Sang bước sau khi bản ghi phiên giữ đúng `session_id`.

## Don'ts

- Không tự đổi persona đã chốt cho lượt spawn.
- Không mở thêm phiên khác khi spawn lỗi hoặc chưa rõ phiên đã mở hay chưa.
- Không đoán `session_id` từ title hay log. Không chọn phiên mới nhất.
- Không đọc transcript, messages hoặc output của tool để tìm định danh.
- Không để subagent tự ghi bản ghi phiên. Chỉ Jack ghi bản ghi phiên.

## Rules

- Chỉ Jack ghi bản ghi phiên của Task.
- Ghi `session_id` vào bản ghi phiên ngay sau khi spawn subagent lần đầu.
- Thư mục làm việc suy từ `repo` + `branch` của Task.
- `open_session`: mở một phiên mới đúng agent yêu cầu và thư mục làm việc đã chuẩn bị.

## Stop and escalate

- Spawn lỗi, thiếu hoặc chưa rõ Session ID, hoặc chưa rõ phiên đã mở hay chưa: dừng và báo Master một lần. Không thử lại, không mở thêm phiên.
- Thiếu file thì dừng và báo Master.

## Verification

- [ ] Đã spawn đúng persona trong thư mục làm việc của Task. Chưa spawn đúng persona trong thư mục làm việc của Task thì chưa báo xong.
- [ ] Đã nhận Session ID của phiên subagent. Chưa nhận Session ID của phiên subagent thì chưa báo xong.
- [ ] Đã ghi Session ID vào bản ghi phiên của Task ngay sau spawn. Chưa ghi Session ID vào bản ghi phiên của Task ngay sau spawn thì chưa báo xong.
