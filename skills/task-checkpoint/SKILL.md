---
name: task-checkpoint
description: >-
  Ghi điểm dừng của session vào một task TMS, để session sau chỉ cần đọc task là
  đủ context để làm tiếp. Dùng khi người làm nói ghi nốt, chốt lại việc đã làm,
  hoặc cập nhật task trước khi kết thúc session. Không dùng để đóng task.
---

# Skill: `task-checkpoint`

## When to use

- Người làm muốn ghi lại việc đã làm trong session vào task, để session sau đọc task là làm tiếp được.
- Trước khi kết thúc một session dài, hoặc trước khi đổi máy, đổi agent.

Không dùng khi người làm nói đóng task hoặc đổi `status`; việc đó là lời chốt riêng.

## Input

- Mã task dạng `T-<n>`, nếu người làm đã nêu. Không có thì suy từ session.
- Task hiện tại trong store và danh sách quyết định của nó.
- Bằng chứng của session: trạng thái git, diff, log, file đã sửa, lệnh kiểm đã chạy.

## Output

- Đúng một mục mới trong task, tên `## Cập nhật điểm dừng <YYYY-MM-DD> — <việc>`, gồm sáu dòng: Đã làm · Kiểm chứng · Quyết định · Điểm còn mở · Việc tiếp theo · Câu mở phiên sau.
- `status_note` một dòng trỏ tới mục đó.
- Mã quyết định cho những gì người làm đã chốt trong session nhưng store chưa có.

## How it works

1. Xác định task. Tham số người làm kèm theo lệnh gọi, có thể rỗng:
   - Tham số có mã dạng `T-<n>` thì dùng mã đó.
   - Không có thì lấy mã task đã nêu trong session — tên session, hoặc câu trao đổi gần nhất. Chỉ tự chọn khi còn đúng một mã; hai mã trở lên hoặc không có mã nào thì hỏi, không đoán.
   - Luôn nói rõ đã ghi vào mã nào.
2. Đọc task từ store: `task_get` kèm `body_md`, và `decision_list`. Không lặp lại nội dung đã có trong thân task.
3. Thu bằng chứng từ chính session: `git status`, `git diff --stat`, `git log -1` của repo đang làm; file đã sửa; lệnh kiểm đã chạy và kết quả. Chỉ ghi việc có bằng chứng. Việc chỉ nói miệng thì ghi ở mục còn mở.
4. Ghi đúng một mục mới bằng `task_update`: `body_sections` với phép `append`; `append` tự tạo mục khi mục chưa có. Tên mục `Cập nhật điểm dừng <YYYY-MM-DD> — <việc>`; hậu tố `<việc>` để nhiều lần ghi trong cùng ngày hoặc cùng task không gộp vào một mục. Mục gồm sáu dòng, mỗi dòng một ý:
   - **Đã làm** — mỗi việc một dòng, kèm commit hoặc đường dẫn file.
   - **Kiểm chứng** — lệnh đã chạy và kết quả.
   - **Quyết định** — các `D-<k>` đã chốt trong session.
   - **Điểm còn mở** — việc chưa xong, chỗ chưa chốt.
   - **Việc tiếp theo** — bước kế tiếp, đủ cụ thể để người mới làm được.
   - **Câu mở phiên sau** — đúng một dòng: `Đọc task <mã> để nắm context.`
5. Câu nào người làm đã chốt trong session mà `decision_list` chưa có thì gọi `decision_record` trước khi ghi mục, để quyết định có mã thật.
6. Cập nhật `status_note`: một dòng, gồm ngày, việc vừa xong và việc tiếp theo.
7. Đọc lại bằng `task_get`: mục mới đủ sáu dòng, các mục cũ còn nguyên, không trùng nội dung.
8. Trả lời 2–3 dòng: mã task, mục đã ghi, câu dùng cho session sau.

## Constraints

- Không đóng task. Không đổi `status` trừ khi người làm nói đóng hoặc đạt.
- Mục mới là delta so với lần ghi trước, không chép lại thân task.
- Task đã dài thì cắt phần đã xong, chỉ giữ thứ cần để làm tiếp.
- Không ghi việc không có bằng chứng vào mục Đã làm.
