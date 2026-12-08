# Giai đoạn của Factory

> Bảng stage cho gói độc lập. GĐ4 và GĐ5 nằm ngoài gói. Gói không chép agent hay công cụ của hai giai đoạn đó.

| GĐ | Tên | Ai làm | Bước duyệt và người duyệt | Mục tiêu |
|---|---|---|---|---|
| 0 | Định hướng | `factory-ori` | Duyệt định hướng — người làm | Nhận ý định, viết bản định hướng, đề xuất route, xin duyệt trước khi tạo đơn |
| 1 | UI Mock | `factory-rei` | Duyệt UI (`ui`) — người duyệt `ui` | Vẽ giao diện với mock data, thảo luận tính năng với người duyệt |
| 2 | Requirement Analysis | `factory-bard` | Duyệt scenario (`scenario`) — người duyệt `scenario` | Tạo scenario từ UI đã duyệt hoặc từ định hướng khi route không UI |
| 3 | Implementation | `factory-jack` | Duyệt GĐ3 (TO/NHỎ) | Code thật theo TDD, chuyển mock sang API |
| direct | Đi thẳng | `factory-jack` | Người làm xác nhận AC | Làm gọn khi đơn đủ rõ và không cần lifecycle đầy đủ |

GĐ4 (Test Docs) và GĐ5 (E2E) nằm ngoài gói. Gói không mô tả hai giai đoạn này. Một đơn của gói dừng ở GĐ3 hoặc `direct`.

## Ranh giới

- GĐ0 dừng ở direction đã duyệt và đơn đã tạo. GĐ0 không làm chuyên môn stage.
- GĐ1 dừng ở UI và mock data. Không gọi API thật, không code backend, không viết test.
- GĐ2 chỉ tạo scenario. Không code, không plan kỹ thuật, không test plan.
- GĐ3 là lifecycle của `factory-jack`. Giữ triage TO/NHỎ. Không thêm bước duyệt của người làm.
- `direct` không thành lifecycle. Dùng AC của đơn và xác nhận trực tiếp của người làm.
- Route không UI (`GĐ2→GĐ3`, `GĐ2`, `GĐ3`, `direct`) hợp lệ. Không tự thêm UI hoặc scenario cho route đã bỏ.

`factory-ori` không phải một stage. ORI giữ GĐ0, dispatch từng stage khi người làm nhắc, soát bằng chứng GĐ3 ở chế độ chỉ đọc và là người ghi duy nhất của `direction.json`, `order-<id>.json` và `factory-state.json`.

## Artifact bàn giao

| Từ → Đến | Artifact |
|---|---|
| GĐ0 → stage đầu | `direction.json`, `order-<id>.json`, `factory-state.json`, `handoff-<stage>-<dispatch_ref>.txt` trong `artifact_root` |
| GĐ1 → GĐ2 | `ui-handover-{feature}.md` trong `artifact_root` |
| GĐ2 → GĐ3 | `SCN-*.md` trong khu vực test của docs repo stage |
| GĐ3 → đóng | `plan.md`, report, `factory-evidence.json`, `factory-sessions.json`, `factory-test-runs.json` |

`artifact_root` là đường dẫn tuyệt đối do state khai. Không đặt artifact của task trong code repo.

Stage Brief có `exchange_channel` và `approval_channel` lấy từ `state.channels`. Agent stage đọc hai trường này để biết kênh trao đổi và kênh duyệt; thiếu thì dừng.

## GĐ1 — UI

**Vào:** order có GĐ1, direction đã duyệt, repo và design system của stage.
**Ra:** UI đã duyệt và `ui-handover-{feature}.md`.

1. Đọc `factory-context-loading.md`, đọc design system và component có sẵn.
2. Trao đổi với người duyệt qua kênh trao đổi do tầng gọi cấp. Ghi quyết định vào artifact hoặc `factory-evidence.json` mục `history`.
3. Mô tả layout bằng text có cấu trúc. Chờ người duyệt phản hồi trước khi code.
4. Code mock bằng đúng stack của repo. Dùng mock data, không gọi API thật.
5. Mời người duyệt xem trực tiếp. Sửa theo phản hồi.
6. Khi người duyệt UI duyệt UI, ghi `ui-handover-{feature}.md` theo `factory-ui-handover-template.md`.
7. Ghi block `## Trạng thái duyệt` với `approved_by`, `approval_source: direct-session`, `session`, `assurance: self-attested`, `at`. Digest bỏ block duyệt.

Không dùng API thật. Không code backend. Không commit khi chưa được yêu cầu.

## GĐ2 — Scenario

**Vào:** route có GĐ2. Có UI thì đọc handover GĐ1. Không UI thì đọc direction và order.
**Ra:** bộ `SCN-*.md` được người duyệt scenario duyệt.

1. Đọc handover hoặc direction, source UI, API contract nếu có.
2. Rà feature bị ảnh hưởng trong khu vực test của docs repo.
3. Trao đổi với người duyệt qua kênh trao đổi do tầng gọi cấp.
4. Viết scenario theo `factory-scenario-method.md` và `factory-scenario-template.md`. Mỗi file một scenario. Câu chữ timeless.
5. Trình người duyệt scenario toàn bộ bộ scenario qua kênh duyệt do tầng gọi cấp. Chỉ xong khi người duyệt duyệt tất cả.
6. Ghi block `## Trạng thái duyệt` cho bộ SCN. Digest theo thuật toán bộ SCN trong `factory-workflow.md` §5.1.

Không code. Không đề xuất implementation detail. Không tạo test plan hay validation matrix.

## GĐ3 — Implementation

**Vào:** order có GĐ3, plan đã duyệt, repo, branch, base branch và worktree do người làm chốt.
**Ra:** code, test, report, Factory test-run log và evidence tham chiếu.

1. Xác nhận đầu vào: order, stage, route, approval, workspace.
2. Xác nhận repo, branch, base branch và worktree với người làm. Không tự đoán.
3. Triage:
   - NHỎ: intent-driven; test, lint, type-check, build theo việc.
   - TO: đủ PLAN, BUILD, IMPL-REVIEW, QA, REVIEW + SECURITY, VERIFY.
   - Vùng nhạy cảm luôn TO.
4. Chạy subagent theo bảng ở `factory-agents/factory-jack.md`.
5. Lưu session con trong `factory-sessions.json`. Chỉ `factory-jack` ghi file này.
6. Ghi test run qua `factory-test-runs.py`. Ghi evidence tham chiếu qua `factory-evidence.py`.
7. Báo Stage Report. Bản ghi duyệt do `factory-ori` soát read-only và ghi `approvals`.

Không nới điều kiện duyệt. Không thêm bước duyệt ngoài triage. Không chạy song song hai đơn GĐ3.

## direct

**Vào:** order có `direct`, AC rõ, người làm đã xác nhận.
**Ra:** thay đổi đạt AC, test run và evidence.

1. Xác nhận AC và phạm vi.
2. Làm gọn trong một phiên. Không mở lifecycle đầy đủ.
3. Chạy test, lint, type-check, build theo việc. Ghi `factory-test-runs.json`.
4. Người làm xác nhận trực tiếp. ORI ghi `approvals` qua `factory-evidence.py record-approval` và `factory-store.py state approve`, với `assurance: human-direct`, `approved_by` là người làm.
