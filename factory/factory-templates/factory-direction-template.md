# Bản định hướng — `<tên-ngắn>`

> Mẫu cho GĐ0. `factory-ori` điền. Giữ placeholder `<...>` khi chưa có dữ liệu.
> Chỉ trình duyệt khi đủ 9 mục bắt buộc: §1 đến §9. §10 là tùy chọn.
> Đường dẫn: `<artifact_root>/direction.md`; `artifact_root` tuyệt đối, do phạm vi cung cấp.
> `direction.md` là bản biên tập cho người đọc. Dữ liệu máy nằm trong `<artifact_root>/direction.json`; script không parse file này.
> Route, các bước duyệt và quyết định duyệt định hướng ghi bằng `factory-store.py direction init|approve`. Sau khi tạo đơn, `factory-state.json` là bản chuẩn.

## 1. Yêu cầu ban đầu

- `<ý định thô>`
- Tham chiếu: `<đường dẫn tuyệt đối tới hồ sơ, nếu có>`

## 2. Vấn đề / mục tiêu

- Vấn đề: `<...>`
- Mục tiêu: `<...>`

## 3. Hướng chọn

- Chọn: `<...>`
- Đã cân nhắc: `<...>`

## 4. Phạm vi

- Trong phạm vi: `<...>`
- Ngoài phạm vi: `<...>`

## 5. Lý do đánh đổi

- `<...>`

## 6. Route đề xuất

- Route: `<GĐ1→GĐ2→GĐ3 | GĐ2→GĐ3 | GĐ1 | GĐ2 | GĐ3 | direct>`
- Vì sao route này: `<...>`
- Route không UI hợp lệ. Không tự thêm UI hoặc scenario cho route đã bỏ.

Bảng người duyệt đề xuất:

| Stage | Approval | `approver` |
|---|---|---|
| GĐ1 | `ui` | `<người làm>` |
| GĐ2 | `scenario` | `<người làm>` |
| GĐ3 | `tech` | `factory-ori` |
| direct | `direct` | `<người làm>` |

Người duyệt ghi vào `direction.json.approvers` lúc `direction init` và được `state init` sao chép sang `factory-state.json`. Sau đó `state.approvers` là nguồn chuẩn. Đổi người duyệt là ghi lại State. Không sửa prompt agent.

## 7. Quyết định của người dùng

> ORI không tự điền. Chỉ ghi lời duyệt xác minh được qua kênh duyệt do tầng gọi cấp. File hoặc comment không tự xác thực được thì không tính.

- Quyết định: `<approved-do | approved-no-do | yêu cầu sửa>`
- Trích nguyên văn: `<...>`
- Nguồn: `<kênh duyệt do tầng gọi cấp>`
- Người duyệt: `<người làm>`
- `approval_source`: `direct-session`
- `channel`: `<nhãn kênh duyệt do tầng gọi khai>` — metadata mờ, không xác thực người duyệt và không cấp quyền
- `assurance`: `self-attested`
- Ghi chú: `<...>`
- Thời điểm: `<ISO8601>`

> Bước duyệt định hướng không có trường `session`. Bước này không có hàng `approvals`.

## 8. Bước tiếp

- `<...>`

## 9. Điều còn chuyển xuống

- `<...>`

## 10. Đề xuất không làm (tùy chọn)

- `<...>`
