# Dữ liệu Factory — nối sang kho Task

> File này là phần cài đặt: nối mô tả Factory v0 trong [factory-domain](../factory/factory-domain/README.md) vào kho đang dùng. Khái niệm không đổi ở đây. Bảng ánh xạ 14 trường sang TMS là hợp đồng nối của T-270.

## Kho Task

- Kho dùng trong workspace này là **TMS**. ORI, Rei, Bard và Jack đọc và ghi Task qua các lệnh của tầng gọi cấp (MCP `tms_*`). Agent dùng tên lệnh mà tầng gọi cấp cho phiên của mình.
- Factory không quy định kho. Nơi không dùng TMS thì kho đó phải giữ đủ 14 trường của Task. Chỗ giữ từng trường đổi theo kho, nhưng không được mất trường nào.
- Không có kho trạng thái riêng ngoài Task. Trạng thái nằm trên Task trong kho.
- Người vừa hành động ghi phần của mình. ORI tạo cả danh sách Task lúc chia việc. Assignee đổi và đóng được Task của mình. Không có người chuyên ghi trạng thái.

## Ánh xạ 14 trường sang TMS

Task Factory tạo mới mang các mục `body_md` chuẩn trong bảng dưới. Task có thân tự do từ trước: đọc `description` là toàn bộ `body_md` trừ các mục chuẩn nhận diện được.

| Trường domain | Chỗ giữ trong TMS | Quy ước |
|---|---|---|
| `id` | Trường native `id` (ref `T-<id>`) | Kho cấp lúc tạo |
| `title` | Trường native `title` | Một dòng |
| `description` | `body_md` mục `## Mô tả` | Ý định, bối cảnh, ràng buộc |
| `repo` | `body_md` mục `## Chỗ làm việc`, dòng `- repo: ...` | Đường dẫn repo hoặc tên repo chung của workspace |
| `branch` | `body_md` mục `## Chỗ làm việc`, dòng `- branch: ...` | Nhánh làm việc |
| `base` | `body_md` mục `## Chỗ làm việc`, dòng `- base: ...` | Nhánh tách ra từ đâu |
| `assignee` | Trường native `assignee` | Đúng một người. Chỗ lưu chuẩn là tên theo bảng Người của domain: `Master`, `ORI`, `Rei`, `Bard`, `Jack`. Giá trị dạng agent id (`factory-ori`, `factory-rei`, `factory-bard`, `factory-jack`) được hiểu tương đương khi đọc; map sang agent của phiên theo cả hai dạng |
| `approver` | `body_md` mục `## Người duyệt`, dòng `- approver: ...` | Một người; trống ghi `- approver: —` |
| `links` cha–con | Trường native `parent_id` | Khai ở phía con. Một nguồn sự thật duy nhất ở cột native; không ghi quan hệ cha vào `body_md` |
| `links` chặn | `body_md` mục `## Liên kết`, dòng `- blocked_by: T-<n>, ...` | Trống ghi `- blocked_by: —`. Khai ở phía bị chặn. Lý do ghi body: migration V3 của TMS đã gỡ cột `blocked_by` |
| `input` | `body_md` mục `## Đầu vào` | Danh sách tài liệu, file và Task trước. Điền thêm khi Task trước xong |
| `output` | `body_md` mục `## Output` | Dự kiến lúc tạo; chốt lúc bắt đầu. Xong thì ghi danh sách file, commit hoặc link đã trả lại. Handover là một file trong danh sách này |
| `acceptance_criteria` | `body_md` mục `## AC` | Điều kiện trên `output` |
| `status` | Trường native `status` | `todo` / `doing` / `done`. Xem mục Trạng thái `cancelled` |
| `note` | Trường native `status_note` | Tình hình hiện tại. Ghi đè |

`links` có hai quan hệ con: cha–con giữ ở cột native `parent_id`; chặn giữ ở mục `## Liên kết` của `body_md`. Quan hệ `blocks` suy ngược từ `blocked_by` của Task khác; không khai hai phía.

Chỗ tài liệu của Task triển khai (quy ước tầng cài đặt, không phải trường domain thứ 15): mục `body_md` chuẩn `## Thư mục artifact` giữ một dòng đường dẫn cụ thể trong doc repo/vault của dự án (theo quy ước của repo đó, ví dụ `plans/<task>/` trong vault TMS) tới thư mục chứa tài liệu làm việc của stage triển khai (plan, report, hai file runtime). Thư mục không nằm trong code repo: artifact không commit lên code repo, cùng lắm lưu ở doc repo. Jack chốt thư mục khi bắt đầu và ghi vào đúng mục này; mọi persona đọc đường dẫn từ đây, không suy từ chỗ khác. Khi kho tài liệu có thật (ví dụ TMS giữ tài liệu), mục này giữ tham chiếu tới kho thay cho đường dẫn; persona vẫn chỉ đọc mục này. Các file trong thư mục được liệt kê vào `## Output` khi bàn giao.

Thiếu sót triển khai hiện còn: lệnh ghi Task qua MCP chưa có tham số đặt cha, dù kho TMS đã có cột `parent_id`. Bổ sung tham số này ở tầng kho là việc riêng ngoài gói Factory; trong lúc thiếu, không dùng `body_md` thay thế cột native.

## Trạng thái `cancelled`

TMS chỉ có ba trạng thái: `todo`, `doing`, `done`. Task không làm nữa đóng như sau:

1. Đặt `status` thành `done`.
2. Ghi `status_note` bắt đầu bằng `Huỷ — ` rồi viết lý do.

Đọc Task là `cancelled` khi `status_note` bắt đầu bằng `Huỷ — `. `done` thường không có dấu này. Khi TMS thêm trạng thái `cancelled`, sửa mapping ở mục này và ở bảng Ánh xạ 14 trường sang TMS.

## Đọc và ghi bằng lệnh TMS

- **Đọc một Task:** `task_get` theo ref. Mặc định trả metadata và `body_md`. Chỉ lấy vài mục thì dùng `sections`. Cần quyết định đã ghi thì dùng `decision_list` có phân trang.
- **Tạo danh sách Task:** `task_create` từng Task với `project`, `title`, `status` và `body_md` theo các mục chuẩn. Tạo cả danh sách cùng lúc, đúng `assignee` và trạng thái đã chốt.
- **Sửa một trường:** `task_update`, mỗi lần đúng một trường: `assignee` khi bàn giao, `status` khi chuyển trạng thái, `status_note` khi ghi `note`, `body_sections` khi sửa một mục trong `body_md`. Các phép trên mục áp theo thứ tự trong một transaction.
- **Đóng Task thảo luận:** Master bảo ORI đóng Task thảo luận; ORI đặt `status` thành `done`. Đóng Task thảo luận là duyệt hướng.

## Session và handover khi nối

- Phiên giữ `task_id`: title phiên chứa mã Task, prompt mở phiên chứa mã Task. Cách mở phiên và kiểm Adapter nằm trong [Factory harness](factory-harness.md) và skill `factory-ori-open-session`.
- Handover hiện lưu thành một file trong `output` của Task và được liệt kê trong mục `## Output` của Task. Phần domain chỉ chốt nội dung hai phần của handover; nơi lưu khác sau này (ví dụ bản ghi trong kho Task) vẫn dùng được khi Task vẫn trỏ tới được handover và Task đọc tiếp đưa handover vào `## Đầu vào` theo cách chia đã duyệt. Xem [Handover](../factory/factory-domain/handover.md).
- Báo cáo của sáu subagent trong phiên Jack (plan, impl-review, test-coverage, code-review, security-audit) là file trong thư mục artifact, được liệt kê ở `## Output` khi Task triển khai xong. Chúng là sản phẩm Jack đọc để làm tiếp và để bàn giao về người duyệt; không có hàng duyệt riêng ghi vào kho.
