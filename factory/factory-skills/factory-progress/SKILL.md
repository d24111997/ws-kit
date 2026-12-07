---
name: factory-progress
description: >-
  Dùng skill này khi cần xét tiến độ đơn: báo stage xong, lời nhắc tiếp, xử lý chặn hoặc đóng đơn.
  Skill trả quyết định Gate và trạng thái; ORI ghi State. Không mở phiên, không đổi route.
---

# Skill: `factory-progress`

## Khi dùng

Dùng khi người làm báo một stage xong, hỏi tiến độ, nhắc "tiếp", hoặc yêu cầu đóng hay hủy.

Skill xét điều kiện chuyển stage, xử lý chặn và đóng đơn. Skill trả quyết định; ORI ghi `factory-state.md`. Skill không mở hoặc xác minh phiên. Không đổi route hay phạm vi. Không sửa `direction.md` hoặc `order-*.md`.

## Tài liệu

- [Workflow](../../factory-references/factory-workflow.md) — trạng thái, Gate evidence, bị chặn, kết thúc.
- [Mẫu đơn](../../factory-templates/factory-order-template.md) — stage theo route và evidence.

Thiếu file thì dừng và báo người làm.

## Đầu vào

- `factory-state.md`: đơn, stage, phụ thuộc và `waiting_on`.
- Kết quả stage: artifact và dòng trạng thái của stage agent.
- Bằng chứng: artifact, `session`, nguồn duyệt, chủ cửa.
- Lời nhắc của người làm khi cần mở stage.
- Yêu cầu đổi hướng, route hoặc phạm vi.

## Đầu ra

Skill trả quyết định; ORI ghi state.

- Đi tiếp: stage `approved`; ORI ghi `Gates`, cập nhật `next` và `waiting_on`.
- Đơn `done`: ORI ghi `Orders.status: done` khi mọi stage bắt buộc `approved` và có evidence.
- Chờ: nêu `waiting_on`. Không ghi.
- Bị chặn: nêu lý do và hàng `Blocked`.
- Đổi phạm vi: bản delta cho CỬA 1.
- Đóng: quyết định `cancelled` hoặc `closed`.
- Chuyển stage: trả "tiếp: handoff" khi còn stage hợp lệ và người làm đã nhắc.

Khi phải dừng: thiếu hoặc lệch evidence, sai nguồn duyệt, sai chủ cửa, session không khớp, digest lệch, hoặc revision lệch. Skill không ghi Gate hay state. Không đóng đơn.

## Các bước

1. Đọc state. Ghi nhớ `revision`. Xác định đơn, stage, phụ thuộc và `waiting_on`. Trước mỗi lần ghi, ORI đọc lại `revision`; lệch thì dừng.
2. Phân loại đầu vào thành đúng một nhánh:
   - **A. Hỏi tiến độ:** chỉ đọc. Trả đơn, stage, người chờ, bước tiếp. Dừng.
   - **B. Nhắc đi tiếp:** sang bước 3.
   - **C. Báo stage xong:** sang bước 4.
   - **D. Đổi hướng hoặc phạm vi:** trình delta ở CỬA 1. Không tự đổi. Dừng.
   - **E. Đóng hoặc hủy:** sang bước 9.
3. Nhắc đi tiếp:
   - Đã có `Gates` `approved`: kiểm read-only evidence, digest và phụ thuộc. Khớp thì dùng Gate đã ghi. Còn stage hợp lệ thì trả "tiếp: handoff". Không append `Gates` trùng. Lệch thì `blocked: stale-evidence`.
   - Chưa có `Gates` và có evidence mới: sang bước 4.
   - Chưa có `Gates` và không có evidence mới: chờ hoặc `blocked`.
4. Kiểm evidence, nguồn duyệt, chủ cửa và session theo §2.3, §2.4 và §5.1 của workflow.
5. Neo hoặc so `payload_digest`. Chưa có thì neo. Đã có thì tính lại và so state. Lệch thì `blocked: stale-evidence`.
6. Rẽ nhánh:
   - `rejected`: trả quyết định `rejected` kèm hàng `Gates` để ORI ghi. Dừng.
   - Chưa có quyết định: trả chờ; stage `gate-waiting`.
   - Thiếu hoặc lệch evidence, nguồn, session: trả `blocked` kèm hàng `Blocked`.
   - `approved` và đủ evidence: sang bước 7.
7. Trả quyết định `approved`. ORI ghi `Gates`, tăng `revision`, đặt stage `approved`, cập nhật `next` và `waiting_on`.
8. Trả quyết định cho đơn. Mọi stage bắt buộc `approved` và có evidence thì `done`.
9. Đóng hoặc hủy theo §9 của workflow. Mọi đơn `done` hoặc `cancelled` thì ORI đặt direction `closed`.
10. Chọn bước tiếp. Còn stage hợp lệ và có lời nhắc thì trả "tiếp: handoff". Không còn thì trả hoàn tất.
11. Ghi đầu ra hoặc lý do dừng, rồi dừng.
