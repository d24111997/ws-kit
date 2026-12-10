# Tabletop — GĐ3 TO không có kit

> **Phạm vi: kịch bản tabletop của bản đang chạy — không sửa ở T-271. Xử lý ở T-270 cùng agent, skill và harness.**

> Kịch bản tài liệu. Không mở phiên. Không phải pilot.

## Đầu vào

Order GĐ3 TO. Profile có đủ 6 agent subagent Factory. Gói không dùng registry hay skill của kit.

## Bước

1. `factory-jack` xác nhận order, stage, approval, workspace, repo, branch và base branch.
2. Triage là TO vì chạm `auth`.
3. `factory-planner` tạo `plan.md`. Người làm duyệt plan.
4. `factory-jack` ghi quote duyệt plan và thời điểm vào `plan-context.md`.
5. `factory-developer` làm theo TDD. Test run ghi qua `factory-test-runs.py`.
6. `factory-impl-reviewer` trả PASS, ghi `impl-review-1.md`.
7. `factory-test-engineer` trả PASS, ghi `test-coverage-1.md`.
8. `factory-code-reviewer` và `factory-security-auditor` chạy song song, trả PASS.
9. `factory-jack` chạy verify: test, lint, type-check, build. Ghi test run.
10. `factory-ori` đọc report và test-run log, ghi `approvals` với `--evidence` là các artifact.

## Người duyệt

PLAN, IMPL-REVIEW, QA, REVIEW, SECURITY, VERIFY, DUYỆT.

## Kết quả mong đợi

- Không có registry của kit.
- Session resume nằm trong `factory-sessions.json`.
- Test run nằm trong `factory-test-runs.json`.
- `approvals` do `factory-ori` ghi, `approved_by` là `factory-ori`.

## Điểm dừng

- Thiếu role trong profile.
- Ba vòng vẫn Fix Required.
- Security Critical hoặc High phải đổi kiến trúc.

## Checklist

| Mục | Đạt | Không đạt |
|---|---|---|
| Đủ sáu role |  |  |
| Plan được người làm duyệt |  |  |
| REVIEW và SECURITY cùng snapshot |  |  |
| Ba kho runtime tách biệt |  |  |
| `approvals` dùng `lifecycle-approvals` |  |  |
| Không gọi registry kit |  |  |
