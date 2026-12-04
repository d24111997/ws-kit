# Chuỗi giai đoạn của dự án (GĐ0 → GĐ5)

> Bản duy nhất của bảng giai đoạn. Mỗi agent primary khai vai của mình 3 dòng rồi trỏ về đây — không chép lại bảng.

| GĐ | Tên | Ai làm | Mục tiêu |
|----|-----|--------|----------|
| 0 | Định hướng | Ô | Nhận ý định thô, viết bản định hướng, đề xuất tuyến, xin người làm duyệt trước khi tạo đơn |
| 1 | UI Mock | Rei | Vẽ giao diện với mock data, thảo luận tính năng với user |
| 2 | Requirement Analysis | Bard | Tạo scenario từ UI đã duyệt, làm rõ functional/non-functional |
| 3 | Implementation | Jack + Developer | Code thật (TDD), chuyển mock → API, backend + frontend |
| 4 | Test Docs | LiuLiu | Test plan, validation matrix, traceability matrix |
| 5 | E2E Test | Anna | E2E test cases + Playwright spec |

## Ranh giới giữa các giai đoạn

- **GĐ0** dừng ở định hướng + tuyến đã được người làm duyệt; nếu duyệt làm thì tạo `order-*.md` + `factory-state.md` rồi bàn giao PM; không làm chuyên môn.
- **GĐ1** dừng ở UI + mock data: không gọi API thật, không code backend, không viết test.
- **GĐ2** chỉ tạo scenario: không code, không plan, không test plan.
- **GĐ3** là lifecycle của Jack (skill `task-lifecycle`).
- **GĐ4** chạy song song được với GĐ3 vì chỉ đọc code để lấy validation; không sửa source.
- **GĐ5** có 2 phase tách biệt (viết TC markdown · code Playwright spec), user yêu cầu phase nào làm phase đó.

**PM không phải một GĐ.** PM điều phối xuyên GĐ1–GĐ3 (tiến độ, phụ thuộc, bàn giao, bị chặn, kết thúc); lớp Factory Z — GĐ0, Ô/PM và các hợp đồng điều phối — ở `references/factory-workflow.md`.

Trong lượt mở Factory Z, **GĐ4 và GĐ5 chưa mở**: giữ nguyên ranh giới và agent hiện có, không thêm bước vào hai GĐ này.

## Artifact bàn giao

| Từ → Đến | Artifact |
|---|---|
| GĐ0 → PM | `direction.md` · `order-*.md` · `factory-state.md` trong `plans/<task>/` |
| GĐ1 → GĐ2 | `ui-handover-{feature}.md` trong `plans/<task>/` (khung: `references/ui-handover-template.md`) |
| GĐ2 → GĐ3/GĐ4/GĐ5 | `<testing>/{feature}/scenario/SCN-*.md` trong docs repo |
| GĐ3 → GĐ4/GĐ5 | `plan.md` trong `plans/<task>/` (ACs, file mapping) |
| GĐ4 → GĐ5 | `test-plan.md` · `validation-matrix.md` · `TRACEABILITY-MATRIX.md` trong docs repo (`<testing>/{feature}/…`) |

`<testing>` = khu vực test docs khai trong `AGENTS.md` của docs repo (mục Cấu trúc / Documentation Map); repo chưa khai → hỏi người làm.

Hai chỗ, hai loại:
- **Artifact của task** (`ui-handover-{feature}.md` · `plan.md` · report · registry) → `plans/<task>/` (GĐ1 chưa có plan: luật một lần ở `docs/00` §5). Không để trong code repo.
- **Test docs** (scenario · testplan · traceability · e2e) → **khu vực testing của docs repo** — tên do `AGENTS.md` của repo khai (mục Cấu trúc / Documentation Map); repo chưa khai thì hỏi người làm, không tự đặt tên. Template gốc nằm trong kit: `references/*-template.md`.
