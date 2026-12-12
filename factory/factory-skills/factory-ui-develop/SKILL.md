---
name: factory-ui-develop
description: >-
  Dùng khi làm giao diện mới hoặc sửa giao diện.
  Dùng cho Rei ở stage giao diện, Planner khi lập plan có UI và Developer khi code UI.
---

# Skill: `factory-ui-develop`

## When to use

- Tạo giao diện mới hoặc sửa giao diện hiện có.
- Tạo hoặc sửa component, layout, state hiển thị, responsive.

Không dùng khi việc không có giao diện. Không dùng cho code backend hoặc API không có phần hiển thị.

## Input

- Design system của repo: token màu, khoảng cách, bo góc, bóng, typography, component có sẵn.
- `package.json`, index của repo và source code hiện tại, để biết stack, cấu trúc file và component pattern của repo.
- Cần luật component: đọc [Component](factory-references/factory-ui-develop-component.md) khi dựng hoặc sửa component.
- Cần luật layout: đọc [Layout](factory-references/factory-ui-develop-layout.md) khi làm layout, token, màu, khoảng cách hoặc responsive.
- Cần luật UI state: đọc [UI state](factory-references/factory-ui-develop-ui-state.md) khi giữ state hiển thị hoặc làm loading, empty, error.
- Cần kiểm accessibility: đọc [Accessibility checklist](factory-references/factory-ui-develop-accessibility-checklist.md) khi giao diện có điều khiển tương tác, biểu mẫu hoặc nội dung động.

## Output

- Component, layout, state hiển thị và responsive đã dựng mới hoặc đã sửa, nằm trong repo của project và đặt theo convention của repo.

## Verification

- Giao diện hiển thị không lỗi trong console.
- Chạy hết mục Checks của những reference đã đọc.
