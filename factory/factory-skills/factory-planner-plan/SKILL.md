---
name: factory-planner-plan
description: >-
  Lập plan triển khai chi tiết từ Task triển khai và `plan-context.md` do Factory Jack giao.
  Dùng khi Factory Planner viết `plan.md` trong phiên Factory Jack.
---

# Skill: `factory-planner-plan`

## When to use

- Factory Jack giao lập plan cho Task triển khai đã có `plan-context.md`.
- Cần tạo `plan.md` chi tiết để Developer, reviewer và tester làm theo.

## Input

- Task triển khai theo mã Jack đưa: `description`, `input`, `output` dự kiến, `acceptance_criteria`. Handover của stage trước nếu có nằm trong `input`.
- `plan-context.md` do Factory Jack viết.
- Thư mục artifact của Task triển khai do Factory Jack chốt.

## Output

- Sản phẩm: `plan.md` theo [Mẫu plan](assets/plan-template.md).

## How it works

### Bước 1 — Thu thập bối cảnh (Context Gathering)

Trước khi viết bất kỳ chữ nào trong plan, phải đọc đủ các nguồn sau. Nếu thiếu nguồn nào, dừng lại và ghi câu hỏi.

#### 1.1. Đọc đầu vào của Task triển khai
- Task triển khai trong kho Task theo mã Jack đưa — `description`, `input`, `output` dự kiến và `acceptance_criteria`
- Handover của stage trước nếu có, trong `input` của Task
- `plan-context.md` — quyết định đã chốt
- Prompt của Factory Jack khi giao việc

#### 1.2. Đọc project context
Dùng skill `factory-subagent-load-context` để đọc lớp nền của repo.

#### 1.3. Load các skill hỗ trợ phù hợp
Dựa vào tính chất task, load skill tương ứng:
- `factory-ui-develop` — nếu task có UI mới hoặc sửa UI
- Các skill khác nếu thấy phù hợp

#### 1.4. Xác định project(s) bị ảnh hưởng & đọc docs tương ứng

- Xác định project(s) bị ảnh hưởng từ Task triển khai. Chưa rõ task ảnh hưởng repo nào → ghi câu hỏi cho Factory Jack.
- Với mỗi project bị ảnh hưởng: dùng skill `factory-subagent-load-context` để đọc lớp nền của repo đó.
- Đọc thêm tài liệu theo tính chất task khi cần, bao gồm nhưng không giới hạn trong: flows/API contract nếu API thay đổi, DB schema/migration nếu DB thay đổi, ADR liên quan tới quyết định của task, các boundaries của repo nếu có, design system nếu chạm UI. 
- Chỉ đọc docs của project bị ảnh hưởng; không đọc tràn lan.
- Nếu task yêu cầu sửa tài liệu, đọc thêm phần tương ứng trong docs repo.

#### 1.5. Đọc source code có liên quan
Đọc các file source code liên quan trực tiếp để hiểu code hiện tại:
- Routes / Components / Services / Models hiện tại
- Đặc biệt là các file sẽ bị sửa — phải đọc trước để biết cấu trúc và conventions của codebase

### Bước 2 — Xác định thay đổi

Xác định chính xác:

#### 2.1. Liệt kê file bị ảnh hưởng
Danh sách cụ thể:
- Đường dẫn tuyệt đối từ gốc project
- Tên class / function / component cụ thể
- Số dòng tham khảo (nếu cần)
- Phân loại: 🟢 thêm mới / 🟡 sửa / 🔴 xoá

#### 2.2. Vạch luồng dữ liệu
- Input → Processing → Output
- Các service/API calls liên quan
- Error paths

#### 2.3. Áp convention vào thiết kế

Convention đã đọc ở Bước 1.2 và 1.4 qua skill `factory-subagent-load-context`; bước này áp convention vào nội dung plan:

##### Expected trong plan.md

Không dẫn chiếu suông. Plan phải **dùng đúng convention ngay trong thiết kế**:

| Sai | Đúng |
|---|---|
| `FK tuân thủ DATABASE_CODING_RULES.md` | `FK: fk_{table}_{parent}` |
| `Button theo DESIGN_SYSTEM.md` | `variant="destructive" (Xoá), variant="outline" (Huỷ)` |
| `Form validate theo CODING_RULES.md` | `Dùng zod schema với refine()` |

Nếu convention định nghĩa pattern cụ thể (tên FK, index, button variant, error format...), dùng pattern đó trực tiếp. Người đọc plan không phải tự tra.

#### 2.4. Xác định docs cần cập nhật sau code
- Có Flow doc nào cần cập nhật sau khi code không?
- Có API Contract / DB Schema nào cần sửa không?
- Có mục lục tài liệu nào của repo cần cập nhật không?

#### 2.5. Kiểm tra boundaries
- **Always**: mục nào tự động làm (gen-docs? update timestamp?)
- **Ask First**: có thay đổi nào cần hỏi trước không? (dependency mới? DB schema? breaking change?)
- **Never**: có vi phạm rule nào không? (commit secret? skip test? push main?)

### Bước 3 — Viết Plan

#### 3.1 Chọn thư mục artifact

- Dùng thư mục artifact của Task triển khai do Factory Jack chốt và giao.

#### 3.2 Tạo `plan.md` theo mẫu

Xem [plan-template.md](assets/plan-template.md). Tạo `plan.md` theo cấu trúc đó.


### Bước 4 — Báo cáo plan cho Factory Jack

Sau khi tạo xong `plan.md`, báo Factory Jack rằng plan đã tạo tại thư mục artifact của Task triển khai.

## Constraints

- **KHÔNG code**
- **KHÔNG commit / push**
- **KHÔNG thay đổi** plan sau khi đã được duyệt mà không báo lại, trừ khi phát hiện lỗi hiển nhiên (typo, sai logic hiển nhiên).
- **Viết cụ thể**: Không dùng "tương tự như", "xem code", "làm như cũ". Nếu cần tham khảo, ghi rõ file:line.
- **Đường dẫn tuyệt đối**: Luôn dùng từ gốc project (VD: `src/features/{module}/components/{Component}.tsx`, không phải `./components/...`).
- **Tên chính xác**: Dùng đúng tên hàm/class/component từ codebase (không tự đặt tên khác).
- **AFK over HITL**: Thiết kế slice sao cho AI tự làm được nhiều nhất. HITL chỉ cho những quyết định thực sự cần human.
- **Estimate mỗi slice**: Nếu slice quá to (>1h code), bẻ nhỏ ra.

## Common errors and stop conditions

- Nếu phát hiện ra điều cần thay đổi plan → dừng và báo lại để chờ quyết định.

### Khi phát hiện thiếu context trong lúc làm
1. Dừng lại. Đọc thêm tài liệu/source code cần thiết.
2. Nếu vẫn không rõ → ghi câu hỏi cho Factory Jack. Không tự suy diễn.

### Khi Factory Jack bảo plan thiếu hoặc sai
1. Không tranh luận. Hỏi Factory Jack cụ thể phần nào thiếu/sai.
2. Sửa plan dựa trên phản hồi.
3. Báo lại Factory Jack.

## Verification

Sau khi tạo xong `plan.md`, tự kiểm tra đầu cuối:
- [ ] Conventions được trích dẫn đúng project — không lấy BE convention áp cho FE và ngược lại?
- [ ] Plan có đường dẫn tuyệt đối, không có chỗ nào viết chung chung?
- [ ] Mỗi slice là demo được, không có slice nào quá to?
- [ ] Đã liệt kê đủ verify steps (linter, typecheck, test) cho từng project?
- [ ] Nếu task ảnh hưởng docs, đã có slice "Docs Update"?
- [ ] ADR Candidates đã được cân nhắc kỹ?
- [ ] Đã tính đến rollback / self-healing?
- [ ] Input normalization strategy cho mọi string comparison/dedup?
- [ ] Async state consistency đã review? Snapshot trước await? Lock cho batch operation?

