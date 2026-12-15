---
name: factory-jack-implement-task
description: >-
  Chạy lifecycle triển khai đầy đủ cho một Task triển khai: collect context, plan, build, impl-review, QA, review và security song song, verify, rồi bàn giao về approver.
  Dùng khi Factory Jack nhận Task triển khai nhiều file hoặc chạm vùng nhạy cảm.
---

# Skill: `factory-jack-implement-task`

## When to use

- Dùng khi `factory-jack` nhận một Task triển khai chạm vùng nhạy cảm, còn cần làm rõ hoặc cần plan trước khi code.
- Không dùng khi việc đã rõ và không chạm vùng nhạy cảm. Jack làm thẳng theo TDD và incremental khi đó.

## Input

- Mã Task triển khai và các trường `description`, `input`, `output` dự kiến, `acceptance_criteria`, `repo`, `branch`, `base`.
- `repo`, `branch`, `base` đã chốt với Master.
- [Cách làm việc chung](../../references/workflow.md) — các bước chạy stage, bàn giao, đóng Task.
- [factory-jack-open-sub-session](../factory-jack-open-sub-session/SKILL.md) — spawn subagent lần đầu và ghi `session_id` vào bản ghi phiên của Task.
- [factory-jack-resume-sub-session](../factory-jack-resume-sub-session/SKILL.md) — khôi phục đúng phiên subagent đã lưu khi làm tiếp.

## Output

- Artifact `plan-context.md` của Task theo [mẫu plan-context](assets/plan-context-template.md).
- Artifact `plan.md` của Task đã duyệt.
- Report từng phase: các artifact `impl-review-N.md`, `test-coverage-N.md`, `code-review-N.md`, `security-audit-N.md` của Task.
- Mã đã chạy test và gửi lên kèm commit ID.
- Handover trong `output` của Task.

## How it works

Bảng subagent của lifecycle:

| Phase | Agent | Kiểu | Report |
|---|---|---|---|
| PLAN | `factory-planner` | transient | `plan.md` |
| BUILD / fix | `factory-developer` | persistent | không report; báo BUILD DONE hoặc FIX DONE |
| IMPL-REVIEW | `factory-impl-reviewer` | resumable | `impl-review-N.md` |
| QA | `factory-test-engineer` | resumable | `test-coverage-N.md` |
| REVIEW | `factory-code-reviewer` | resumable | `code-review-N.md` |
| SECURITY | `factory-security-auditor` | resumable | `security-audit-N.md` |

1. **COLLECT CONTEXT.** Dùng skill `factory-subagent-load-context` để lấy context task, dự án. Sang bước sau khi lấy xong context của Task và dự án.
2. **DISCUSS.** Dùng các skill thảo luận để trao đổi với Master qua các kênh trao đổi. Làm rõ các điểm mơ hồ, trade-off và quyết định. Sang bước sau khi Master đã chốt các điểm mơ hồ, trade-off và quyết định.
3. **PLAN.** Sau khi thảo luận xong, chưng cất toàn bộ quyết định đã chốt thành `plan-context.md` rồi lập plan. Sang bước sau khi `approver` duyệt `plan.md`.
   - **Viết artifact `plan-context.md` của Task qua Task Store theo [mẫu plan-context](assets/plan-context-template.md).** Ghi artifact `plan-context.md` của Task qua Task Store.
   - **Mở bản ghi phiên của Task và phần lượt chạy test của Task trong Task Store** trước khi spawn `factory-developer`.
   - **Spawn `factory-planner`.** Prompt nêu rõ: mã Task, đọc artifact `plan-context.md` của Task và ghi artifact `plan.md` của Task qua Task Store, làm theo `factory-planner-plan`.
   - **Kiểm artifact `plan.md` của Task trong Task Store** theo đúng mẫu của `factory-planner-plan`. Sai mẫu thì resume `factory-planner` để làm lại.
   - **Chờ `approver` duyệt `plan.md`.**
4. **BUILD.** `factory-developer` viết mã theo `plan.md` đã duyệt. Developer chỉ báo BUILD DONE hoặc FIX DONE, không trả report file. Sang bước sau khi nhận BUILD DONE.
   - **Spawn `factory-developer`.** Prompt nêu rõ: mã Task, đọc artifact `plan.md` của Task qua Task Store, triển khai mã theo `plan.md`, báo BUILD DONE khi xong.
   - **Cập nhật bản ghi phiên với `session_id` của developer.**
   - **Khi cần fix, resume đúng phiên của `factory-developer`.** Không spawn mới khi phiên còn dùng được.
5. **IMPL-REVIEW.** `factory-impl-reviewer` soát mã so với `plan.md`. Sang bước sau khi nhận PASS.
   - **Spawn `factory-impl-reviewer`.** Prompt nêu rõ: mã Task và artifact `plan.md` của Task qua Task Store.
   - **Nhận report.** Cập nhật bản ghi phiên với trạng thái và kết luận.
   - PASS thì sang Bước tiếp theo.
   - Fix Required thì chuyển issue cho `factory-developer` fix, rồi resume `factory-impl-reviewer` để re-verify.
6. **QA.** `factory-test-engineer` soát theo `plan.md` và trả report độ phủ test. Sang bước sau khi nhận PASS.
   - **Spawn `factory-test-engineer`.** Prompt nêu rõ: mã Task và artifact `plan.md` của Task qua Task Store.
   - **Nhận report.** Cập nhật bản ghi phiên với trạng thái và kết luận.
   - PASS thì sang Bước tiếp theo.
   - Fix Required thì chuyển issue cho `factory-developer` fix, rồi resume `factory-test-engineer` để re-verify.
7. **REVIEW + SECURITY.** `factory-code-reviewer` và `factory-security-auditor` soát trên cùng một snapshot mã. Sang bước sau khi cả hai report đều PASS.
   - **Spawn `factory-code-reviewer` và `factory-security-auditor` để review trên cùng một snapshot.** Prompt nêu rõ: mã Task, artifact `plan.md` của Task qua Task Store và snapshot chung. Không cho `factory-developer` sửa khi một bên chưa trả report.
   - **Nhận report.** Cập nhật bản ghi phiên với trạng thái và kết luận.
   - PASS thì sang Bước tiếp theo.
   - Khi nhận đủ 2 report, nếu Fix Required thì gom issue của cả 2 report cho `factory-developer` fix, rồi resume `factory-code-reviewer` và `factory-security-auditor` để re-verify.
   - Hai report lệch snapshot thì chụp lại snapshot rồi chạy lại vòng.
8. **VERIFY.** Chạy kiểm chứng cuối và kết thúc stage.
   - **Chạy test, lint, type-check và build.** Ghi test run của Task vào Task Store ngay sau mỗi lần chạy.
   - **Kết thúc stage theo [Cách làm việc chung](../../references/workflow.md).** Gửi mã lên theo `repo` và `branch` của Task, ghi handover vào `output` của Task, đổi `assignee` cho người tiếp theo.

## Don'ts

- Không qua phase khi chưa có PASS từ subagent của phase đó. PASS là điều kiện chuyển phase, không phải duyệt Task.
- Không bỏ phase khi đã chọn chạy lifecycle đầy đủ.
- Không tự thay đổi cấu hình máy.
- Tại bước 7, không cho `factory-developer` sửa khi một bên chưa trả report.

## Rules

- Vùng nhạy cảm luôn chạy lifecycle đầy đủ.
- Gửi mã lên chỉ theo `repo` và `branch` của Task đã chốt.

## Stop and escalate

- Thiếu file thì dừng và báo Master.
- Plan sai mẫu: resume `factory-planner` để làm lại. Không tự sửa plan.
- Report trả Fix Required: chuyển issue cho `factory-developer` fix, rồi resume reviewer tương ứng để re-verify. Không bỏ qua.
- Ba vòng fix và re-verify vẫn Fix Required: spawn `factory-developer` mới và ghi lý do vào bản ghi phiên.
- Spawn mới vẫn Fix Required: dừng và báo Master.
- Security Critical hoặc High phải đổi kiến trúc: dừng và báo Master.
- Test không chạy được: dừng và báo Master.
- Thiếu subagent để spawn: dừng và báo Master.

## Verification

- [ ] Mỗi phase có PASS hoặc report tương ứng.
- [ ] Mỗi vòng đều có test run của Task trong Task Store.
- [ ] Handover có commit ID và kết quả test.
