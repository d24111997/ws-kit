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
- Jack ở phase 1 COLLECT CONTEXT của skill `factory-jack-implement-task`.

Đọc Task, plan và tài liệu theo việc là việc của thân agent và prompt của Jack.

## Input

- Task triển khai do Jack đưa.
- Mục lục tài liệu của repo.

## Output

Nắm được các vấn đề chung của repo để bắt đầu việc:

- Cấu trúc và kiến trúc của repo.
- Tech stack và ranh giới hệ thống.
- Coding rules và convention cần theo.
- Thuật ngữ của repo, nếu repo có tài liệu về chúng.
- Mục lục tài liệu của repo, để tìm tài liệu cho các bước sau.

## How it works

1. **Biết repo cần đọc.** Lấy `repo` từ Task triển khai Jack đưa. Sang bước 2 khi đã biết `repo` cần đọc.
2. **Đọc mục lục tài liệu của repo.** Sang bước 3 khi đã chọn tài liệu nền từ mục lục và đã xếp thứ tự theo mục lục.
   - Đọc mục lục tài liệu của repo.
   - Tìm trong mục lục các tài liệu mô tả thông tin chung của repo. Tìm theo mục lục; không đoán tên file theo tên quen của repo khác.
   - Xếp thứ tự các tài liệu đã chọn theo thứ tự xuất hiện trong mục lục.
3. **Tài liệu nền.** Đọc các tài liệu nền mà mục lục chỉ tới, theo thứ tự trong mục lục:
   - Kiến trúc: cấu trúc module, mô hình kiến trúc của repo.
   - Coding rules: quy tắc đặt tên, typing, convention, contract.
   - System context: tech stack, ranh giới hệ thống, mục tiêu.
   - Domain: thuật ngữ của repo nếu có.

   Bỏ qua nhóm không có tài liệu.

## Don'ts

- Chỉ đọc tài liệu nền của repo.
- Dừng khi đủ. Không nạp cả repo.
- Không tự suy thay tài liệu thiếu.
- Không tạo file giả.
- Không dùng file hướng dẫn toàn cục của máy làm nguồn cho gói.

## Rules

- Không đủ tài liệu nền thì nêu rõ thiếu nhóm nào.
- Đường dẫn trong repo là đường dẫn tương đối.
- Repo không có file cần đọc thì bỏ qua.

## Stop and escalate

- Đoán tên file thay vì đọc mục lục tài liệu của repo: quay lại bước 2 của How it works.
- Repo không có mục lục tài liệu: nêu rõ việc đó. Không đoán đường dẫn tài liệu.

## Verification

- [ ] Đã nắm được cấu trúc, kiến trúc, stack và ranh giới của repo, hoặc đã nêu rõ nhóm tài liệu nền còn thiếu. Chưa nắm được và chưa nêu rõ nhóm còn thiếu thì chưa báo xong.
- [ ] Đã đọc tài liệu nền theo thứ tự trong mục lục tài liệu của repo. Chưa đọc theo thứ tự trong mục lục thì chưa báo xong.
