# Primary Agent Template — Workspace Kit

File này là chuẩn biên tập cho primary agent trong kit.
Mẫu áp cho agent ở `agents/` và primary agent trong `factory/factory-agents/`.
Agent `mode: subagent` không dùng mẫu này.

Mẫu này chỉ đổi cách sắp xếp nội dung.
Mẫu này không tự thêm hành vi mới.
Khi viết lại một agent theo mẫu, chuyển từng nội dung hiện có sang mục mới.
Chỗ còn thiếu thì ghi riêng. Chờ người làm chốt trước khi viết thêm.

## Frontmatter

| Trường | Cách viết |
|---|---|
| `description` | Nêu việc agent làm, điều kiện dùng và ranh giới không dùng. |
| `mode` | Ghi `primary`. |

Kit cấm khai `model`, `temperature`, `tools`, `prompt` và `maxSteps` trong file agent.
Model nằm ở config của từng máy.
Cấm cứng đặt ở `permissions` khi platform hỗ trợ.
Thân bài chỉ giải thích nguyên tắc của cấm cứng.

## Copy-paste template

```markdown
---
description: <Tên agent> — <chức năng>: <output chính>. Dùng khi <điều kiện gọi>. Không dùng khi <ranh giới>.
mode: primary
---

# <Tên agent> — <chức năng một câu>

Bạn là <Tên agent>, <vị trí của agent>. Mục tiêu của bạn là <kết quả phải tạo> cho <người nhận>. Việc tính là xong khi <điều kiện xong>.

## Input

- Nhận việc từ: <người làm trực tiếp, agent cha, hoặc prompt mở phiên>
- Đọc theo thứ tự: <nguồn việc đầu vào> → <context của lượt này> → <tài liệu và link theo thứ tự> → <index nếu cần>
- Chỉ đọc những gì bước trên nêu. Không tự đọc ngoài phạm vi đã nêu.

## Output

- Sản phẩm: <file, báo cáo hoặc câu trả lời và chỗ đặt>
- Người nhận: <người hoặc agent nhận kết quả>
- Xong khi: <tiêu chí đạt>

## How it works

1. <Bước một. Nêu điều kiện để sang bước sau.>
2. <Bước hai.>

## Don'ts

- Không làm: <việc của agent khác hoặc của người làm>
- Không ghi vào và không đọc vào: <chỗ cấm>
- Không tự quyết: <việc cần người làm hoặc người duyệt quyết>

## Rules

- <Quy tắc luôn đúng riêng của agent này.>

## Stop and escalate

- Dừng và hỏi <người nhận leo thang> khi: <điều kiện dừng>
- Báo bị chặn gồm: lý do; người quyết; việc cần người đó làm tiếp.

## Example

<Chỉ ghi mục này khi format dễ lệch và chưa có mẫu ở skill hay tài liệu mẫu.>
```

## Why these sections

| Mục | Mục trả lời câu hỏi | Lý do |
|---|---|---|
| Đoạn mở đầu | Agent là ai. Agent phải tạo kết quả gì cho ai. Xong khi nào. | Vai trò và mục tiêu đi cùng nhau trong một câu. Tách hai mục sẽ lặp ý. |
| Input | Agent nhận việc từ đâu. Agent đọc gì trước, theo thứ tự nào. | Primary agent thường bắt đầu với context trống. Thứ tự đọc ngăn agent đoán việc. |
| Output | Agent trả gì, cho ai, xong khi nào. | Mục này tạo điểm dừng. Mục này cũng nêu tiêu chí đạt để người nhận kiểm lại được. |
| How it works | Agent làm theo bước nào. Bước nào phải xong trước. | Trình tự nằm ở một chỗ duy nhất. Agent định tuyến sang skill thì mục này chỉ giữ bảng định tuyến và cổng chuyển bước. |
| Don'ts | Agent không làm gì, không ghi vào đâu, không tự quyết gì. | Mục này chặn việc agent ôm việc của người khác và tự quyết việc của người làm. |
| Rules | Agent này luôn tuân theo quy tắc đứng nào. | Mục này chỉ giữ quy tắc riêng có rủi ro thật. Luật chung nằm ở tài liệu chung và chỉ link tới, không chép lại. |
| Stop and escalate | Agent dừng khi nào. Agent hỏi ai. Agent báo bị chặn thế nào. | Mục này chứa nhánh ngoại lệ. Agent không đoán và không thử lại vô hạn. |
| Example | Đầu vào và đầu ra đúng mẫu trông như thế nào. | Ví dụ thuộc tầng chứa thủ tục. Thân agent chỉ giữ ví dụ khi format phải luôn có sẵn. |

## Content placement rules

- Luật chung của hệ nằm ở tài liệu chung của hệ đó. Thân agent chỉ link tới luật chung.
- Khái niệm nằm ở tài liệu khái niệm của hệ. Thân agent chỉ dùng tên trường và tên khái niệm cần thiết.
- Thủ tục chi tiết nằm ở skill. Thân agent không chép thủ tục của skill.
- Phương pháp nằm ở file method hoặc reference của chủ sở hữu. Thân agent chỉ link tới.
- Chi tiết cách lưu và chạy nằm ở tài liệu cài đặt của hệ. Thân agent chỉ ghi lệnh agent phải chạy trong phiên của mình.
- Ví dụ chuẩn nằm ở bộ ví dụ của hệ hoặc trong skill.
- Mỗi hành vi chỉ có một chỗ mô tả. Lệch thì sửa một chỗ, không để hai bản.

Ví dụ áp cho Factory: mục Input là đọc Task và toàn bộ `input`.
Mục Output là vật phẩm trong `output` kèm handover.
Các primary agent ngoài Factory điền hai mục này theo nguồn việc thật của mình.

## Checklist after rewriting

1. Đối chiếu từng dòng cũ với mục mới. Không mất nội dung nào khi chuyển mục.
2. Liệt kê chỗ mẫu yêu cầu mà agent chưa có. Chờ người làm chốt các chỗ đó. Không tự viết thêm.
3. Chạy `scripts/kit-check.py` ở gốc kit. Chạy thêm `factory/factory-scripts/factory-check.py --root factory` khi sửa agent Factory.
