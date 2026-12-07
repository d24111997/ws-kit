---
name: factory-create-orders
description: >-
  Dùng skill này khi người làm đã duyệt làm trên bản định hướng.
  Skill tạo đơn và State ban đầu. Không mở phiên, không đổi bản định hướng.
---

# Skill: `factory-create-orders`

## Khi dùng

Dùng khi CỬA 1 trả `approved-do` và ORI cần tạo đơn.

Skill tạo `order-*.md` và `factory-state.md` ban đầu. Skill không mở stage, không sinh `dispatch_ref`, không mở phiên và không sửa `direction.md`.

## Tài liệu

- [Workflow](../../factory-references/factory-workflow.md) — state, luật ghi.
- [Mẫu đơn](../../factory-templates/factory-order-template.md) — allowlist agent và stage theo route.

Thiếu file thì dừng và báo người làm.

## Đầu vào

- `direction.status = approved-do` cùng nguồn duyệt trực tiếp.
- Route đã duyệt.
- `agent_map` và `artifact_root` đã chốt.
- Gates đề xuất đã duyệt.

## Đầu ra

- Một hoặc nhiều `order-*.md` theo mẫu.
- `factory-state.md` ban đầu: `artifact_root` tuyệt đối, `direction`, `agent_map`, `gates`, `status: ordered`, `revision: 1`, `updated_at` ISO8601.
- Mỗi `Orders.status` là `queued`; mỗi `Stages.status` là `pending`.
- Thông báo danh sách đơn và bước tiếp "chờ nhắc mở stage".

Khi phải dừng: chưa `approved-do`, nguồn duyệt không xác minh được, route ngoài bản đã duyệt, state hoặc đơn đích đã có, agent ngoài allowlist, gates thiếu khóa, hoặc `depends_on` sai. Không ghi đè file đã có. Không để lại file dở.

## Các bước

Bước 1 đến 7 kiểm tra trước lần ghi đầu tiên.

1. Kiểm `direction.status` là `approved-do`. Sai thì dừng.
2. Kiểm nguồn duyệt trực tiếp. Không xác minh được thì dừng.
3. Kiểm route từng đơn là đoạn con của route đã duyệt, giữ thứ tự.
4. Kiểm `factory-state.md` và đơn đích chưa tồn tại.
5. Lấy `agent_map` và đối chiếu allowlist trong mẫu đơn. Sai thì `blocked: agent-not-allowed`.
6. Lấy gates từ bản định hướng. Kiểm đủ khóa theo route.
7. Kiểm `depends_on`: trim, exact, target tồn tại, không self, không chu trình.
8. Ghi từng `order-*.md` theo mẫu.
9. Tạo `factory-state.md` theo §5 của workflow. Ghi `revision: 1`.
10. Ghi đầu ra và dừng. Không mở stage, không sinh `dispatch_ref`, không mở phiên.
