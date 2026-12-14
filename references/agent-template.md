# Primary Agent Template — Workspace Kit

File này là chuẩn biên tập cho primary agent trong kit.
Mẫu áp cho agent ở `agents/` và mọi agent trong `factory/factory-use-case/agents/`, kể cả agent `mode: subagent` của Factory. Agent `mode: subagent` ngoài Factory không dùng mẫu này.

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

- <Mã Task hoặc nguồn việc nhận trong prompt mở phiên.>
- [Tên tài liệu đọc trước](<đường link mẫu>) — <gloss ngắn về nội dung tài liệu>.

## Output

- <Sản phẩm và chỗ đặt> (theo [mẫu <tên mẫu>](<link tới mẫu>) nếu có).

## How it works

1. **<Tên bước một.** <Việc phải làm. Sang bước sau khi <điều kiện>.>
2. **<Tên bước hai.** <Việc phải làm. Sang bước sau khi <điều kiện>.>

## Don'ts

- Không làm: <việc của agent khác hoặc của người làm>
- Không ghi vào và không đọc vào: <chỗ cấm>
- Không tự quyết: <việc cần người làm hoặc người duyệt quyết>

## Rules

- <Quy tắc luôn đúng riêng của agent này.>

## Stop and escalate

- Dừng và hỏi <người nhận leo thang> khi: <điều kiện dừng>
- Báo bị chặn gồm: lý do; người quyết; việc cần người đó làm tiếp.

## Verification

- [ ] Đã <kiểm một tiêu chí đã có trong Rules, Output hoặc bước cuối>. Chưa <kiểm tiêu chí đó> thì chưa báo xong.
- [ ] Đã <kiểm tiêu chí thứ hai đã có trong Rules, Output hoặc bước cuối>. Chưa <kiểm tiêu chí đó> thì chưa báo xong.
```

## Why these sections

| Mục | Mục trả lời câu hỏi | Lý do |
|---|---|---|
| Đoạn mở đầu | Agent là ai. Agent phải tạo kết quả gì cho ai. Xong khi nào. | Vai trò và mục tiêu đi cùng nhau trong một câu. Tách hai mục sẽ lặp ý. |
| Input | Agent nhận những thứ gì được. Agent đọc tài liệu nào trước, link nằm ở đâu trong How it works. | Input chỉ chứa danh từ thuần. Việc đọc và thứ tự đọc nằm ở Bước 1 của How it works. |
| Output | Agent trả sản phẩm gì, theo mẫu nào nếu có. | Mục này tạo điểm dừng. Nội dung đặc tả handover hoặc report ngoài mẫu nằm ở bước ghi trong How it works. |
| How it works | Agent làm theo bước số phẳng nào. Bước nào phải xong trước để sang bước sau. Skill nào nạp ở bước nào. | Trình tự nằm ở một chỗ duy nhất. Bảng chọn đường thành sub-bullet dưới bước tương ứng. |
| Don'ts | Agent không làm gì, không ghi vào đâu, không tự quyết gì. | Mục này chặn việc agent ôm việc của người khác và tự quyết việc của người làm. |
| Rules | Agent này luôn tuân theo quy tắc đứng nào. | Mục này chỉ giữ quy tắc riêng có rủi ro thật. Luật chung nằm ở tài liệu chung và chỉ link tới, không chép lại. |
| Stop and escalate | Agent dừng khi nào. Agent hỏi ai. Agent báo bị chặn thế nào. | Mục này chứa nhánh ngoại lệ, gồm lỗi hay gặp và cách xử lý. Agent không đoán và không thử lại vô hạn. |
| Verification | Agent đã tự rà lại các tiêu chí có sẵn chưa. | Mục này chống báo xong khi chưa kiểm. Chỉ dùng tiêu chí đã có trong Rules, Output hoặc bước cuối. |

## Content placement rules

- Luật chung của hệ nằm ở tài liệu chung của hệ đó. Thân agent chỉ link tới luật chung.
- Khái niệm nằm ở tài liệu khái niệm của hệ. Thân agent chỉ dùng tên trường và tên khái niệm cần thiết.
- Thủ tục chi tiết nằm ở skill. Thân agent không chép thủ tục của skill.
- Phương pháp nằm ở file method hoặc reference của chủ sở hữu. Thân agent chỉ link tới.
- Chi tiết cách lưu và chạy nằm ở tài liệu cài đặt của hệ. Thân agent chỉ ghi lệnh agent phải chạy trong phiên của mình.
- Ví dụ chuẩn nằm ở bộ ví dụ của hệ hoặc trong skill.
- Mỗi hành vi chỉ có một chỗ mô tả. Lệch thì sửa một chỗ, không để hai bản.
- Tài liệu tra cứu link ngay tại bước cần đọc trong How it works. Input chỉ chứa danh từ: thứ nhận được và tài liệu đọc trước kèm link và gloss ngắn.

Ví dụ áp cho Factory: mục Input là mã Task và toàn bộ `input`.
Mục Output là vật phẩm trong `output` kèm handover.
Các primary agent ngoài Factory điền hai mục này theo nguồn việc thật của mình.

