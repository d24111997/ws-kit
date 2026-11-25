# Chuỗi giai đoạn của dự án (GĐ1 → GĐ5)

> Bản duy nhất của bảng giai đoạn. Mỗi agent primary khai vai của mình 3 dòng rồi trỏ về đây — không chép lại bảng.

| GĐ | Tên | Ai làm | Mục tiêu |
|----|-----|--------|----------|
| 1 | UI Mock | Rei | Vẽ giao diện với mock data, thảo luận tính năng với user |
| 2 | Requirement Analysis | Bard | Tạo scenario từ UI đã duyệt, làm rõ functional/non-functional |
| 3 | Implementation | Jack + Developer | Code thật (TDD), chuyển mock → API, backend + frontend |
| 4 | Test Docs | LiuLiu | Test plan, validation matrix, traceability matrix |
| 5 | E2E Test | Anna | E2E test cases + Playwright spec |

## Ranh giới giữa các giai đoạn

- **GĐ1** dừng ở UI + mock data: không gọi API thật, không code backend, không viết test.
- **GĐ2** chỉ tạo scenario: không code, không plan, không test plan.
- **GĐ3** là lifecycle của Jack (skill `task-lifecycle`).
- **GĐ4** chạy song song được với GĐ3 vì chỉ đọc code để lấy validation; không sửa source.
- **GĐ5** có 2 phase tách biệt (viết TC markdown · code Playwright spec), user yêu cầu phase nào làm phase đó.

## Artifact bàn giao

| Từ → Đến | Artifact |
|---|---|
| GĐ1 → GĐ2 | `ui-handover-{feature}.md` (khung: `references/ui-handover-template.md`) |
| GĐ2 → GĐ3/GĐ4/GĐ5 | `11_Testing/{feature}/scenario/SCN-*.md` |
| GĐ3 → GĐ4/GĐ5 | `plan.md` (ACs, file mapping) |
| GĐ4 → GĐ5 | `test-plan.md` · `validation-matrix.md` · `TRACEABILITY-MATRIX.md` |

Mọi artifact trên — kể cả `ui-handover-{feature}.md` — nằm cùng folder artifact của task (cạnh `plan.md`; GĐ1 chưa có plan: luật một lần ở `docs/00` §5). Không để trong code repo.
