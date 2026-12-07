---
name: factory-progress
description: >-
  Dùng skill này khi cần xét tiến độ đơn: báo công đoạn xong, lời nhắc tiếp, xử lý chặn hoặc đóng đơn.
  Skill trả quyết định Gate và trạng thái; ORI ghi State. Không mở phiên, không đổi route.
---

# Skill: `factory-progress`

## Khi dùng

Dùng skill này khi người làm báo một công đoạn xong, hỏi tiến độ, nhắc “tiếp”, hoặc yêu cầu đóng hoặc hủy.

Skill này xét điều kiện chuyển công đoạn, xử lý chặn và đóng đơn. Skill trả quyết định; ORI là người ghi `factory-state.md`.

Skill không mở hoặc xác minh phiên. Không đổi route hoặc phạm vi. Không sửa `direction.md` hoặc `order-*.md`.

## Tài liệu

- [Factory workflow](../../references/factory-workflow.md) — trạng thái, Gate evidence, bị chặn và kết thúc.
- [Mẫu đơn](../../references/order-template.md) — stage theo route và evidence bắt buộc.

Đọc đúng các file trên. Nếu loader trả vị trí skill, ghép `../../references/<file>.md` với thư mục skill. Nếu không, đọc reference đã cài. Thiếu file thì dừng và báo người làm.

## Đầu vào

- `factory-state.md`: đơn, Stage, phụ thuộc và `waiting_on`.
- Kết quả công đoạn: artifact và dòng trạng thái của Rei/Bard/Jack.
- Bằng chứng: artifact, `session`, nguồn duyệt và chủ cửa.
- Lời nhắc của người làm khi cần mở công đoạn.
- Yêu cầu đổi hướng, route hoặc phạm vi sau khi đã có đơn.

## Đầu ra

Khi hoàn thành (skill trả quyết định; ORI ghi `factory-state.md`):

- Đi tiếp: quyết định Stage `approved`; ORI ghi hàng `Gates`, cập nhật `next` và `waiting_on`.
- Đơn `done`: quyết định `done`; ORI ghi `Orders.status: done` khi mọi Stage bắt buộc `approved` và có evidence.
- Chờ: nêu `waiting_on`. Không ghi.
- Bị chặn: nêu lý do và hàng `Blocked` cần ghi theo mục **Bị chặn**.
- Trình lại thay đổi: bản delta cho CỬA 1.
- Đóng: quyết định `cancelled` hoặc `closed`; ORI ghi theo mục **Kết thúc**.
- Chuyển công đoạn: trả “tiếp: handoff” cho ORI khi còn công đoạn hợp lệ và người làm đã nhắc.
- Hoàn tất hoặc chờ: khi không còn công đoạn hợp lệ.

Khi phải dừng:

- Lý do: thiếu hoặc lệch evidence, sai nguồn duyệt, sai chủ cửa, `session` không khớp, digest lệch, hoặc revision lệch.
- Skill không ghi Gate hoặc State. Không đóng đơn.

## Các bước

Các bước dưới đây là hướng dẫn. Skill trả quyết định và dữ liệu cần ghi; ORI là người ghi `factory-state.md`.

1. Đọc `factory-state.md`. Ghi nhớ `revision` theo §5. Xác định đơn, Stage, phụ thuộc và `waiting_on`. Trước mỗi lần ghi, ORI đọc lại `revision`; lệch thì dừng, đọc lại State và báo người làm.
2. Phân loại đầu vào thành đúng một nhánh:
   - **A. Hỏi tiến độ:** chỉ đọc. Trả đơn, công đoạn, người chờ và bước tiếp. Không ghi Gate, không neo digest, không tăng `revision`. Dừng.
   - **B. Nhắc đi tiếp:** sang bước 3.
   - **C. Báo công đoạn xong:** sang bước 4.
   - **D. Đổi hướng hoặc phạm vi:** trình delta cho CỬA 1 theo mục **Đường đi và cửa duyệt**. Không tự đổi. Dừng.
   - **E. Đóng hoặc hủy:** sang bước 9.
3. Nhắc đi tiếp:
   - **Đã có hàng `Gates` `approved`:** kiểm chỉ đọc evidence, `payload_digest`, đúng đơn/công đoạn và phụ thuộc.
     - Còn khớp: dùng Gate đã ghi. Còn công đoạn hợp lệ thì trả “tiếp: handoff”, giữ lời nhắc trong lượt này để handoff kiểm C2. Không còn công đoạn hợp lệ thì trả hoàn tất hoặc chờ. Không đòi kết quả mới, không append `Gates` trùng, không tăng `revision`. Dừng.
     - Evidence hoặc digest đã có mà lệch: trả `blocked: stale-evidence`. Không xử lý như báo cáo mới, không thay digest. Dừng.
   - **Chưa có hàng `Gates` `approved` và có evidence mới:** sang bước 4.
   - **Chưa có hàng `Gates` `approved` và không có evidence mới:** chờ hoặc `blocked` theo hợp đồng. Không mở. Dừng.
4. Kiểm evidence, nguồn duyệt, chủ cửa và `session` theo mục **Kết thúc** và **Gate evidence và `payload_digest`**.
5. Neo hoặc so `payload_digest` theo mục **Gate evidence và `payload_digest`**. Chưa có thì neo. Đã có thì tính lại và so với State. Lệch thì `blocked: stale-evidence`.
6. Rẽ nhánh kết quả:
   - **`rejected`:** khi đủ evidence và nguồn, trả quyết định `rejected` kèm hàng `Gates` (`result: rejected`) để ORI ghi theo §5 và §9 nếu luật Gate yêu cầu; Stage `rejected`, trả công đoạn về chủ cửa. Dừng.
   - **Chưa có quyết định:** trả quyết định chờ; Stage `gate-waiting`, nêu `waiting_on`. Dừng.
   - **Thiếu hoặc lệch evidence, nguồn, `session`:** trả quyết định `blocked` kèm hàng `Blocked` để ORI ghi. Dừng. Không ghi Gate.
   - **`approved` và đủ evidence:** sang bước 7.
7. Trả quyết định `approved` để ORI ghi hàng `Gates` với `result: approved`, tăng `revision` theo §5, đặt Stage `approved`, cập nhật `next` và `waiting_on`.
8. Trả quyết định cho đơn. Nếu mọi Stage bắt buộc `approved` và có evidence thì `Orders.status: done`; ORI ghi. Còn Stage thì cập nhật `next` và `waiting_on`.
9. Đóng hoặc hủy theo mục **Kết thúc**. Nếu mọi đơn `done` hoặc `cancelled`, ORI đặt trạng thái định hướng thành `closed` theo schema §5 và ghi summary. Còn đơn treo thì không đóng.
10. Chọn bước tiếp. Còn công đoạn hợp lệ và người làm đã nhắc thì trả “tiếp: handoff”. Không còn công đoạn hợp lệ thì trả hoàn tất hoặc chờ, không handoff. Không mở đơn khác khi chưa có lời nhắc phù hợp.
11. Ghi đầu ra hoặc lý do dừng, rồi dừng.
