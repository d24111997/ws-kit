---
name: factory-ori-create-orders
description: >-
  Dùng skill này khi người làm đã duyệt làm trên bản định hướng.
  Skill tạo đơn và State ban đầu. Không mở phiên, không đổi bản định hướng.
---

# Skill: `factory-ori-create-orders`

## Khi dùng

Dùng khi bước duyệt định hướng trả `approved-do` và ORI cần tạo đơn.

Skill tạo `order-<id>.json` và `factory-state.json` ban đầu. Skill không mở stage, không sinh `dispatch_ref`, không mở phiên và không sửa `direction.json`.

## Tài liệu

- [Workflow](../../factory-references/factory-workflow.md) — state, luật ghi.
- [Dữ liệu JSON](../../factory-references/factory-data.md) — schema order và state, lệnh `factory-store.py`.
- [Mẫu đơn](../../factory-templates/factory-order-template.md) — schema order, allowlist agent và stage theo route.

Thiếu file thì dừng và báo người làm.

## Đầu vào

- `direction.json` có `status = approved-do` cùng nguồn duyệt trực tiếp.
- Route đã duyệt.
- `agent_map` và `artifact_root` đã chốt.
- Các bước duyệt đề xuất đã duyệt.

## Đầu ra

- Một hoặc nhiều `order-<id>.json` theo schema `factory-order/v1`; `order-<id>.md` là view tùy chọn.
- `factory-state.json` ban đầu: `artifact_root` tuyệt đối, `direction`, `direction_metadata`, `agent_map`, `approvers`, `direction_status: ordered`, `revision: 1`, `updated_at` ISO8601.
- Mỗi order `queued`; mỗi stage `pending`.
- Thông báo danh sách đơn và bước tiếp "chờ nhắc mở stage".

Khi phải dừng: chưa `approved-do`, nguồn duyệt không xác minh được, route ngoài bản đã duyệt, state hoặc đơn đích đã có, agent ngoài allowlist, bước duyệt thiếu khóa, hoặc `depends_on` sai. Không ghi đè file đã có. Không để lại file dở.

## Các bước

Bước 1 đến 7 kiểm tra trước lần ghi đầu tiên.

1. Kiểm `direction.json` là `approved-do`. Sai thì dừng.
2. Kiểm approval có `source = direct-session` và `quote` không rỗng. Không xác minh được thì dừng.
3. Kiểm route từng đơn là đoạn con liên tiếp của route đã duyệt, giữ thứ tự.
4. Kiểm `factory-state.json` và đơn đích chưa tồn tại.
5. Lấy `agent_map` và đối chiếu allowlist trong mẫu đơn. Sai thì `blocked: agent-not-allowed`.
6. Lấy `approvers` từ `direction.json`. Kiểm đủ khóa theo route.
7. Kiểm `depends_on`: trim, exact, target tồn tại, không self, không chu trình.
8. Với từng order, ghi dữ liệu máy: `factory-store.py order write --artifact-root <abs> --input <abs order JSON>`. Script từ chối ghi đè và kiểm schema.
9. Tạo state: `factory-store.py state init --artifact-root <abs> --direction-file <abs direction.json> --order-file <abs order-<id>.json> [--order-file ...] [--render]`. Script ghi `revision: 1`.
10. Ghi đầu ra và dừng. Không mở stage, không sinh `dispatch_ref`, không mở phiên.
