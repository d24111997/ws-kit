# Chuỗi giai đoạn của dự án (GĐ0 → GĐ5)

> Bản duy nhất của bảng giai đoạn. Mỗi agent primary khai vai của mình 3 dòng rồi trỏ về đây — không chép lại bảng.

| GĐ | Tên | Ai làm | Bước duyệt + người duyệt | Mục tiêu |
|----|-----|--------|---------------|----------|
| 0 | Định hướng | ORI | Duyệt định hướng — người làm | Nhận ý định thô, viết bản định hướng, đề xuất route, xin người làm duyệt trước khi tạo đơn |
| 1 | UI Mock | Rei | Duyệt UI — người duyệt `ui` | Vẽ giao diện với mock data, thảo luận tính năng với người duyệt |
| 2 | Requirement Analysis | Bard | Duyệt scenario — người duyệt `scenario` | Tạo scenario từ UI đã duyệt, làm rõ functional/non-functional |
| 3 | Implementation | Jack + Developer | Duyệt GĐ3 (TO/NHỎ) — lifecycle hiện hữu | Code thật (TDD), chuyển mock → API, backend + frontend |
| 4 | Test Docs | LiuLiu | — | Test plan, validation matrix, traceability matrix |
| 5 | E2E Test | Anna | — | E2E test cases + Playwright spec |

## Ranh giới giữa các giai đoạn

- **GĐ0** dừng ở định hướng + route đã được người làm duyệt; nếu duyệt làm thì tạo `order-*.md` + `factory-state.md`, rồi **mở phiên giai đoạn đầu khi người làm nhắc**; không làm chuyên môn, không đi theo stage.
- **GĐ1** dừng ở UI + mock data: không gọi API thật, không code backend, không viết test.
- **GĐ2** chỉ tạo scenario: không code, không plan, không test plan.
- **GĐ3** là lifecycle của Jack (skill `factory-task-lifecycle`); giữ nguyên bước duyệt TO/NHỎ, không thêm bước duyệt của người làm mặc định.
- **GĐ4** chạy song song được với GĐ3 vì chỉ đọc code để lấy validation; không sửa source.
- **GĐ5** có 2 phase tách biệt (viết TC markdown · code Playwright spec), user yêu cầu phase nào làm phase đó.
- **`đi thẳng`** = stage `direct`: AC của đơn + người làm xác nhận trực tiếp; không thành lifecycle.
- **Route không UI** (`GĐ2→GĐ3`, `GĐ2`, `GĐ3`, `direct`) hợp lệ; không tự thêm UI/scenario cho route đã bỏ.

**ORI không phải một GĐ.** ORI giữ GĐ0, dispatch từng giai đoạn khi người làm nhắc, soát bằng chứng GĐ3 ở chế độ chỉ đọc trước khi ghi hàng `approvals`, và là người ghi duy nhất của `factory-state.md`. Lớp Factory Z ở `factory/factory-references/factory-workflow.md`.

Trong lượt mở Factory Z, **GĐ4 và GĐ5 chưa mở**: giữ nguyên ranh giới và agent hiện có, không thêm bước vào hai GĐ này.

## Artifact bàn giao

| Từ → Đến | Artifact |
|---|---|
| GĐ0 → giai đoạn đầu | `direction.md` · `order-*.md` · `factory-state.md` · `handoff-<stage>-<dispatch_ref>.txt` trong `artifact_root` |
| GĐ1 → GĐ2 | `ui-handover-{feature}.md` trong `artifact_root` (khung: `factory/factory-templates/factory-ui-handover-template.md`) |
| GĐ2 → GĐ3/GĐ4/GĐ5 | `<testing>/{feature}/scenario/SCN-*.md` trong docs repo |
| GĐ3 → GĐ4/GĐ5 | `plan.md` trong `artifact_root` (ACs, file mapping) |
| GĐ4 → GĐ5 | `test-plan.md` · `validation-matrix.md` · `TRACEABILITY-MATRIX.md` trong docs repo (`<testing>/{feature}/…`) |

`<testing>` = khu vực test docs khai trong `AGENTS.md` của docs repo (mục Cấu trúc / Documentation Map); repo chưa khai → hỏi người làm.

Hai chỗ, hai loại:
- **Artifact của task** (`ui-handover-{feature}.md` · `plan.md` · report · registry) → `artifact_root` (tuyệt đối, state khai; GĐ1 chưa có plan: luật một lần ở `docs/00` §5). Không để trong code repo.
- **Test docs** (scenario · testplan · traceability · e2e) → **khu vực testing của docs repo** — tên do `AGENTS.md` của repo khai (mục Cấu trúc / Documentation Map); repo chưa khai thì hỏi người làm, không tự đặt tên. Template gốc nằm trong kit: `references/*-template.md`.
