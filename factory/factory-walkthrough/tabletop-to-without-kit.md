# Tabletop — GĐ3 TO không có kit

> Kịch bản tài liệu. Không mở phiên. Không phải pilot.

## Đầu vào

Order GĐ3 TO. Profile có đủ 6 agent subagent Factory. Gói không dùng registry hay skill của kit.

## Bước

1. `factory-jack` xác nhận order, stage, gate, workspace, repo, branch và base branch.
2. Triage là TO vì chạm `auth`.
3. `factory-planner` tạo `plan.md`. Người làm duyệt plan.
4. `factory-jack` ghi `plan-approved` vào `factory-evidence.json` mục `history`.
5. `factory-developer` làm theo TDD. Test run ghi qua `factory-test-runs.py`.
6. `factory-impl-reviewer` trả PASS, ghi `impl-review-1.md`.
7. `factory-test-engineer` trả PASS, ghi `test-coverage-1.md`.
8. `factory-code-reviewer` và `factory-security-auditor` chạy song song, trả PASS.
9. `factory-jack` chạy verify: test, lint, type-check, build. Ghi test run.
10. `factory-ori` đọc evidence, ghi `Gates` với `assurance: lifecycle-gates`.

## Cửa

PLAN, IMPL-REVIEW, QA, REVIEW, SECURITY, VERIFY, GATE.

## Kết quả mong đợi

- Không có registry của kit.
- Session resume nằm trong `factory-sessions.json`.
- Test run nằm trong `factory-test-runs.json`.
- `Gates` do `factory-ori` ghi, `approved_by` là `factory-ori`.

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
| `Gates` dùng `lifecycle-gates` |  |  |
| Không gọi registry kit |  |  |
