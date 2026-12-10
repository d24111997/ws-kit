# Task

Task là đơn vị công việc duy nhất của Factory. Không có đơn. Không có lượt giao. Không có định hướng như vật thể riêng.

## Trường

| Trường | Nghĩa | Khai lúc nào |
|---|---|---|
| `id` | Mã Task, duy nhất trong một kho | Lúc tạo |
| `title` | Một dòng nói Task là gì | Lúc tạo |
| `description` | Ý định, bối cảnh, ràng buộc | Lúc tạo; sửa được |
| `repo` | Kho mã hoặc repo tài liệu để làm việc | Lúc tạo |
| `branch` | Nhánh làm việc | Lúc tạo |
| `base` | Nhánh tách ra từ đâu | Lúc tạo |
| `assignee` | Người được giao làm Task. Đúng một người | Lúc tạo; đổi mỗi lần bàn giao |
| `approver` | Người duyệt. Một người; được trống | Lúc tạo |
| `links` | Quan hệ với Task khác: cha–con, chặn | Lúc tạo; sửa được |
| `input` | Tài liệu có thể làm thay đổi nội dung, cách làm hoặc `output`. Nhận `output` của Task trước khi có | Lúc tạo; điền thêm khi Task trước xong |
| `output` | Thứ Task trả lại | Dự kiến lúc tạo; chốt lúc bắt đầu |
| `acceptance_criteria` | Điều kiện trên `output` | Lúc tạo hoặc lúc bắt đầu |
| `status` | Trạng thái hiện tại | Lúc tạo, mặc định `todo` |
| `note` | Tình hình hiện tại. Ghi đè | Khi cần |

## Trạng thái

| Trạng thái | Nghĩa |
|---|---|
| `todo` | Chưa bắt đầu |
| `doing` | Đã bắt đầu làm |
| `done` | Đã làm xong. `output` có thể rỗng |
| `cancelled` | Không làm nữa |

`done` không đòi `output` khác rỗng. Task tìm hiểu đóng `done`, không đóng `cancelled`.

## Quan hệ

**Cha–con.** Khai ở phía con. Một Task có đúng một cha, hoặc không có cha. Không giới hạn số tầng.

**Chặn.** `blocked_by` / `blocks`, khai ở phía bị chặn. Task bị chặn vẫn giữ `todo` hoặc `doing`. Chờ không phải trạng thái.

## Assignee và approver

`assignee` là người được giao làm Task. Đúng một người. `approver` là người sẽ duyệt. Một người; được trống.

| Ai | Việc gì |
|---|---|
| Người làm | Quyết cuối. Đưa ý định. Chia Task. Duyệt ở chỗ cần |
| ORI | Chốt hướng với người làm. Tạo Task theo cách chia của người làm. Mở phiên |
| Rei | Giao diện |
| Bard | Kịch bản |
| Jack | Triển khai |

Sáu agent chuyên gia trong phiên của Jack — `planner`, `developer`, `impl-reviewer`, `test-engineer`, `code-reviewer`, `security-auditor` — không có Task riêng trong phiên Jack. Các agent này không có quyền duyệt.

Không có ma trận quyền. Assignee cũng đóng được Task của mình. Người vừa hành động ghi. Không có người chuyên ghi trạng thái.

## Chỗ làm việc

Chỗ làm việc gồm ba trường: `repo`, `branch`, `base`. Khai lúc tạo.

`worktree` không phải trường. Đường dẫn suy từ `repo` + `branch`. Đường dẫn đổi theo máy.

## Bàn giao

Bàn giao là hành vi đổi `assignee`. Bàn giao không phải file. Bàn giao không phải đối tượng.

`assignee` làm xong phần của mình thì trả `assignee` về `approver` (mặc định là người làm).

## Duyệt

Duyệt là hành vi. Duyệt không phải trường của Task.

Duyệt từng vật phẩm: trạng thái hoặc dấu OK nằm trên vật phẩm. Một Task có nhiều lần duyệt vật phẩm.

Duyệt cả Task: sau khi bàn giao về `approver`, `assignee` là người duyệt. Người duyệt nói OK rồi đóng Task. Task chuyển `done`. Một Task chỉ đóng một lần. Task thảo luận là ngoại lệ: ORI đóng theo lời người làm (xem mục Task thảo luận).

`approver` là người sẽ duyệt, không phải hành vi duyệt. `approver` không phải điều kiện đóng.

Chỗ chặn thật nằm ngoài Factory: mã dừng ở pull request; tài liệu dừng ở lời duyệt của người làm.

## Task thảo luận

Mọi danh sách Task đều có một Task thảo luận. Task thảo luận là con của Task tổng. Task thảo luận ngang hàng với các Task còn lại trong danh sách.

Danh sách tạo cùng lúc. Task tổng và Task thảo luận mang `doing`. Các Task còn lại mang `todo`.

Người làm nói với ORI: đóng Task thảo luận. ORI đóng Task thảo luận thành `done`. Đóng Task thảo luận là duyệt hướng.
