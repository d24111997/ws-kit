---
name: factory-subagent-load-context
description: >-
  Đọc lớp nền của repo trước khi làm việc: kiến trúc, coding rules, system context, domain.
  Dùng ở bước đầu của sáu subagent trong phiên Jack và của Jack ở phase COLLECT CONTEXT của lifecycle.
  Không đọc tài liệu theo task hay theo role; phần đó do thân agent lo.
---

# Skill: `factory-subagent-load-context`

## When to use

Dùng ở bước đầu khi bắt đầu việc, để nắm các vấn đề chung của repo:

- Sáu subagent của Jack (`factory-planner`, `factory-developer`, `factory-impl-reviewer`, `factory-test-engineer`, `factory-code-reviewer`, `factory-security-auditor`) trước việc của phase mình.
- Jack ở phase 1 COLLECT CONTEXT của skill `factory-task-lifecycle`.

Skill này chỉ đọc lớp nền của repo. Đọc Task, plan và tài liệu theo việc là việc của thân agent và prompt của Jack.

## Input

- Task triển khai do Jack đưa. Từ Task biết `repo` cần đọc lớp nền.
- Mục lục tài liệu của repo.

## Output

Nắm được các vấn đề chung của repo để bắt đầu việc:

1. Cấu trúc và kiến trúc của repo.
2. Tech stack và ranh giới hệ thống.
3. Coding rules và convention cần theo.
4. Thuật ngữ của repo, nếu repo có tài liệu về chúng.
5. Mục lục tài liệu của repo, để tìm tài liệu cho các bước sau.

## How it works

1. **Biết repo cần đọc.** Lấy `repo` từ Task triển khai Jack đưa.
2. **Đọc mục lục tài liệu của repo.**
   2.1. Đọc mục lục tài liệu của repo.
   2.2. Tìm trong mục lục các tài liệu mô tả thông tin chung của repo. Tìm theo mục lục; không đoán tên file theo tên quen của repo khác.
   2.3. Xếp thứ tự các tài liệu đã chọn theo thứ tự xuất hiện trong mục lục.
3. **Tài liệu nền.** Đọc các tài liệu nền mà mục lục chỉ tới, theo thứ tự trong mục lục:
   - Kiến trúc: cấu trúc module, mô hình kiến trúc của repo.
   - Coding rules: quy tắc đặt tên, typing, convention, contract.
   - System context: tech stack, ranh giới hệ thống, mục tiêu.
   - Domain: thuật ngữ của repo nếu có.

   Bỏ qua nhóm không có tài liệu.

## Constraints

- Chỉ đọc tài liệu nền của repo.
- Dừng khi đủ. Không nạp cả repo.
- Không đủ tài liệu nền thì nêu rõ thiếu nhóm nào. 
- Không tự suy thay tài liệu thiếu.
- Đường dẫn trong repo là đường dẫn tương đối.
- Repo không có file cần đọc thì bỏ qua. Không tạo file giả.
- Không dùng file hướng dẫn toàn cục của máy làm nguồn cho gói.

## Common errors and stop conditions

- Đoán tên file thay vì đọc mục lục tài liệu của repo: quay lại bước 2 của How it works.
- Repo không có mục lục tài liệu: nêu rõ việc đó. Không đoán đường dẫn tài liệu.

## Verification

- [ ] Nắm được cấu trúc, kiến trúc, stack và ranh giới của repo, hoặc đã nêu rõ nhóm tài liệu nền còn thiếu.
