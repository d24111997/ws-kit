# Trao đổi trực tiếp — không TMS

> `factory-discuss` thay bốn skill thảo luận gắn TMS. Gói không cần task, thread hay comment bên ngoài. Quyết định ghi vào artifact của Factory.

## Nguyên tắc

1. Nạp context: `direction.json`, `order-<id>.json`, `factory-state.json`, `factory-evidence.json`, artifact và source code liên quan. Không quét cả repo.
2. Nêu dữ kiện đã biết. Không hỏi lại điều đọc được.
3. Mỗi cụm có: dữ kiện, phân tích, câu hỏi, phương án `A/B/C/D`, đề xuất.
4. Người làm trả lời trong chat.
5. Ghi quyết định vào `direction.json` (route, gates, approval) hoặc `factory-evidence.json` mục `history`.
6. Không tự chốt. Không tự đóng câu hỏi.
7. Không dùng comment ngoài làm bằng chứng duyệt.

## Bản ghi quyết định

Mỗi quyết định gồm:

| Trường | Nội dung |
|---|---|
| `decision` | Điều đã chốt |
| `quote` | Nguyên văn lời người làm |
| `source` | `direct-chat` |
| `actor` | Người làm |
| `at` | ISO8601 |
| `assurance` | Theo cửa: `self-attested`, `lifecycle-gates`, `evidence-audit` hoặc `human-direct` |

Quyết định CỬA 1 nằm trong `direction.json`. Quyết định trong GĐ3 nằm ở `history` của `factory-evidence.json`.

## Biên bản

Nếu người làm muốn lưu biên bản, ghi `factory-discuss-<n>.md` trong `artifact_root`. File append-only, tăng số. Không ghi đè.

## Điều cấm

- Không ghi TMS.
- Không coi comment hay issue là nguồn duyệt.
- Không tự đặt `approved-do` khi chưa xác định được lời duyệt trực tiếp.
- Không chuyển lời giữa các phiên.
