---
name: factory-task-lifecycle
description: >-
  Chạy lifecycle GĐ3 TO cho một order Factory: collect context, plan, build, impl-review, QA, review và security song song, verify.
  Dùng khi Factory Jack nhận order TO hoặc cần biết đang ở phase nào.
---

# Skill: `factory-task-lifecycle`

## Khi dùng

Dùng khi `factory-jack` nhận một order GĐ3 TO. Skill giữ thứ tự phase và việc phải làm trong từng phase.

Máy móc đi kèm:

- Session resume: [Factory sessions](../../factory-references/factory-sessions.md).
- Bước review: skill `factory-re-verify-loop`.
- Test run: [Factory test-run](../../factory-references/factory-test-runs.md).
- Context: [Factory context loading](../../factory-references/factory-context-loading.md).

## Điều kiện vào

- Stage Brief hợp lệ: order, stage, route, approval, workspace.
- `plan.md` đã được người làm duyệt, hoặc phase PLAN sắp chạy.
- `factory-evidence.json`, `factory-sessions.json`, `factory-test-runs.json` đã init trong `artifact_root`.
- Agent cần dùng có trong profile. Thiếu role thì `blocked: agent-not-allowed`.

## Các phase

### 1. COLLECT CONTEXT

- Đọc order, direction, `plan-context.md` nếu có.
- Đọc index của repo và source code liên quan.
- Chốt repo, branch, base branch và worktree với người làm. Không tự tạo worktree.
- Ghi quyết định vào `history` của evidence.

### 2. DISCUSS

- Chỉ chạy khi còn câu hỏi chưa chốt.
- Hỏi qua kênh trao đổi do tầng gọi cấp. Ghi quyết định vào `history`.
- Chờ người làm trả lời. Không tự chốt.

### 3. PLAN

- Jack viết `plan-context.md`.
- Spawn `factory-planner`. Prompt ghi rõ: đọc plan-context, theo `factory-plan-custom`, ghi `plan.md` trong `artifact_root`.
- Kiểm plan đúng mẫu: đủ 8 mục (bối cảnh, yêu cầu, kiến trúc và mapping, logic chi tiết, slice, cách verify, rủi ro, ADR candidate).
- Plan sai mẫu thì resume factory-planner để làm lại.
- Người làm duyệt plan qua kênh duyệt do tầng gọi cấp. Ghi `plan-approved` vào `history` kèm quote và `at`.

### 4. BUILD

- Spawn `factory-developer` lần đầu. Lưu `session_id` vào `factory-sessions.json`.
- Prompt ghi rõ: đọc plan, theo TDD và incremental, chạy test qua `factory-test-runs.py`, báo BUILD DONE.
- Fix: resume factory-developer bằng `sessionID`. Không spawn mới khi còn hạn.
- Developer không report file; chỉ báo BUILD DONE hoặc FIX DONE.

### 5. IMPL-REVIEW

- Spawn hoặc resume `factory-impl-reviewer`.
- Report `impl-review-N.md`.
- PASS thì sang QA. Fix Required thì chuyển issue cho factory-developer, rồi resume reviewer để re-verify.
- Lưu status vào `factory-sessions.json`.

### 6. QA

- Spawn hoặc resume `factory-test-engineer`.
- Report `test-coverage-N.md`.
- PASS thì sang review. Fix Required thì lặp như trên.

### 7. REVIEW + SECURITY

- Chạy **song song** `factory-code-reviewer` và `factory-security-auditor` trên cùng snapshot code.
- Không cho factory-developer sửa khi một bên chưa xong.
- Chỉ fix sau khi cả hai trả report.
- Fix gộp, rồi resume cả hai để re-verify. Dùng `factory-re-verify-loop`.
- Sau ba vòng vẫn Fix Required thì spawn mới. Vẫn fail thì dừng, báo người làm.

### 8. VERIFY

- Ghi `factory-test-runs.py check` trước mỗi lệnh test.
- Chạy test, lint, type-check, build.
- `check` trả `skip` thì không chạy. Đọc `runs` và code.
- Ghi kết quả bằng `write`.
- Ghi `record-reference` vào evidence trỏ tới `factory-test-runs.json` và log.
- Báo người làm một dòng kết quả.

## Luật

- Không qua phase khi chưa có PASS từ subagent của phase đó.
- Không bỏ phase vì "thay đổi nhỏ". Nếu triage NHỎ thì không dùng skill này.
- Vùng nhạy cảm luôn TO: `auth`, credential/secret, payment, migration hoặc phá huỷ dữ liệu, hạ tầng.
- Không tự ghi `approvals`. `factory-ori` soát evidence và ghi `approvals` qua `factory-store.py state approve`.
- Không chuyển lời giữa các phiên.
- Không commit, không push, không thay đổi cấu hình máy.
