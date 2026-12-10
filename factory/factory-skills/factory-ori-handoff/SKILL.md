---
name: factory-ori-handoff
description: >-
  Dùng skill này khi người làm nhắc mở phiên riêng cho một Stage.
  Ví dụ: "mở GĐ1", "mở GĐ2" hoặc "tiếp giai đoạn này".
  Cũng dùng khi cần bàn giao một Stage sang phiên khác với đúng agent và workspace.
---

# Skill: `factory-ori-handoff`

## Khi dùng

Dùng khi người làm nhắc Factory ORI mở **phiên riêng cho một Stage**.

## Quy trình

> Chạy các lệnh dưới đây từ gốc gói `factory/`. Script nằm trong `factory-skills/factory-ori-handoff/factory-scripts/`.

1. **Đọc đầu vào.** Chỉ đọc nguồn đã duyệt cho một Stage mỗi lượt.

   - **ARTIFACT_ROOT:** lấy `artifact_root` từ `factory-state.json`. Giá trị phải tuyệt đối.
   - **Order:** xác định `order` và file `order-<id>.json`. `orders[].file` phải khớp file đó.
   - **Stage:** xác định stage của lượt này. Stage phải thuộc route và có đúng một hàng trong `stages`.
   - **Route:** đọc `route` trong order JSON. State không có `route`; script kiểm `state.orders[].file` trùng đường dẫn order đã truyền.
   - **Agent:** lấy từ `agent_map[stage]`. Nếu `stages[].owner` khác agent đó, dừng.
   - **Workspace:** dùng `stages[].workspace`. Nếu trống, dùng `repo_map[stage].expected_workspace` của order. Nếu cả hai có giá trị, chúng phải khớp.
   - **Duyệt:** suy từ stage. `stages[].approval` phải khớp.
   - **Người duyệt:** dùng `stages[].approver`. Nếu trống, dùng `approvers[approval]`. Nếu cả hai có giá trị, chúng phải khớp.
   - **Kênh:** đọc `channels.exchange` và `channels.approval` trong state. Stage Brief chép thành `exchange_channel` và `approval_channel`. Thiếu, sai kiểu, rỗng hoặc placeholder thì dừng.
   - **Phụ thuộc:** đọc `depends_on` trong order JSON và trạng thái order trong state để kiểm C3.
   - Các trường còn lại lấy từ order JSON, state JSON và `direction.json`.

   Ở bước này, không ghi state, không sinh `dispatch_ref`, không ghi Stage Brief và không mở phiên.

2. **Kiểm tra đầu vào.** Kiểm C1, C2, C3, C4, C5, C7, C8 theo thứ tự. Một mục không đạt thì báo mã lý do và dừng. Không sinh `dispatch_ref`, không ghi Stage Brief hoặc state, không mở phiên. Chỉ sang bước 3 khi bảy mục đạt.

   - [ ] **C1 · Không phải phiên con lifecycle.** Đạt khi stage cần một phiên primary riêng. Với phiên con có resume theo `sessionID`, dùng `subagent` thay cho skill này.
   - [ ] **C2 · Có lời nhắc của người làm.** Đạt khi người làm nhắc mở phiên trong lượt này, tại phiên ORI. Không suy từ lịch sử. Chưa có thì báo `waiting_on: human` và không mở phiên.
   - [ ] **C3 · Order và phụ thuộc hợp lệ.** `order` khớp toàn bộ `^order-([0-9]{2})-[a-z0-9-]+$`. Mọi phụ thuộc `done`. Không đạt: `blocked: dependency` hoặc `missing-info`.
   - [ ] **C4 · Bước duyệt đã đến và agent được phép.** Stage đã đến lúc duyệt. Agent có trong `agent_map`. Không đạt: `blocked: approval-not-ready` hoặc `agent-not-allowed`.
   - [ ] **C5 · Workspace đúng repo của stage.** `realpath` workspace nằm trong repo của stage. Không đạt: `blocked: directory-not-allowed`.
   - [ ] **C7 · Không mở trùng. Không chuyển lời.** Kiểm hàng `Stages` của cùng order và stage trước khi sinh `dispatch_ref`.
     - Stage `in-progress` hoặc `waiting-approval`: báo `duplicate-trigger`. Nếu state đã có phiên, trả Session ID.
     - Lần mở trước chưa đối soát: dừng và chờ người làm. State không có Session ID không chứng minh chưa mở phiên.
     - Chỉ cần chuyển lời: dừng. Người làm trao đổi qua kênh trao đổi do tầng gọi cấp.
   - [ ] **C8 · Không đổi route hoặc phạm vi.** Nếu cần đổi, báo `scope-change-rejected` và hỏi người làm.

3. **Sinh `dispatch_ref`.** Chạy:

   ```bash
   python3 factory-skills/factory-ori-handoff/factory-scripts/factory-ori-handoff.py ref "<order-id>" "<stage>" \
     --state "$ARTIFACT_ROOT/factory-state.json"
   ```

   Lệnh trả về một `dispatch_ref` dạng chuỗi thuần. Đây là mã lượt bàn giao, không phải Session ID. Lệnh lỗi thì dừng.

4. **Chuẩn bị dữ liệu Stage Brief.** Chạy:

   ```bash
   python3 factory-skills/factory-ori-handoff/factory-scripts/factory-prepare-stage-brief-data.py \
     --order-file "<absolute order-<id>.json>" \
     --state-file "$ARTIFACT_ROOT/factory-state.json" \
     --order "<order-id>" \
     --stage "<stage>" \
     --dispatch-ref "<dispatch_ref>" \
     --output-dir "$ARTIFACT_ROOT"
   ```

   Kết quả là JSON `{"brief_data_json": "<absolute path>"}`. Gán vào `BRIEF_DATA_JSON`. Lệnh lỗi thì dừng.

5. **Tạo bản nháp Stage Brief.** Chạy:

   ```bash
   python3 factory-skills/factory-ori-handoff/factory-scripts/factory-render-stage-brief.py \
     --template "factory-skills/factory-ori-handoff/factory-assets/factory-stage-brief-template.txt" \
     --draft-dir "$ARTIFACT_ROOT" \
     < "$BRIEF_DATA_JSON"
   ```

   Kết quả là JSON `{"draft_path": "<absolute path>"}`. Gán vào `DRAFT_PATH`. Lệnh lỗi thì dừng.

6. **Ghi Stage Brief chính thức.** Chạy:

   ```bash
   python3 factory-skills/factory-ori-handoff/factory-scripts/factory-ori-handoff.py write \
     "$ARTIFACT_ROOT" "<stage>" "<dispatch_ref>" "$DRAFT_PATH"
   ```

   Lệnh trả về `STAGE_BRIEF_PATH` dạng đường dẫn tuyệt đối. Brief chính thức tồn tại trước mọi bước kiểm Adapter và trước khi người làm mở phiên.

   Stage Brief có `exchange_channel` và `approval_channel`. Agent stage đọc hai trường này; thiếu thì dừng.

   Brief không có trần kích thước. Không cắt, không rút gọn nội dung để vừa. Lỗi ghi hoặc thiếu chỗ thì dừng và báo chặn.

7. **Kiểm Adapter (C6).** Kiểm Adapter có đủ `open`, `identify` và `inspect` theo [Factory harness](../../factory-references/factory-harness.md).

   - Thiếu năng lực: `manual-required`. Không gọi Adapter. Sang bước 9. Stage Brief đã có ở bước 6.
   - Đủ năng lực: sang bước 8.

8. **Mở và xác minh phiên.** Gọi Adapter với `STAGE_BRIEF_PATH`, `agent` và `workspace`. Xem [Adapter OpenCode](factory-references/factory-opencode-adapter.md).

   - Chỉ sang **bước 8a** khi Adapter trả `session-verified` kèm đúng một Session ID do Harness sinh.
   - Dùng `dispatch_ref` để đối chiếu phiên với lượt bàn giao. `dispatch_ref` không phải Session ID.
   - Nhiều Session ID: `dispatch-ambiguous`, sang **bước 9**.
   - Thiếu ID, metadata lệch hoặc lỗi: sang **bước 9**.

   8a. **Ghi trạng thái khi nhận `session-verified`.** Chạy `factory-store.py state handover`:

   - Script thêm hàng `handover`, lưu Session ID, workspace, `dispatch_ref`, `dispatch_mode`.
   - Script đặt stage `in-progress`, `session_verified = true`, tăng `revision` 1.
   - Truyền `--expect-revision` bằng `revision` đã đọc trước khi dispatch. Lệch thì dừng.

   Sau khi cập nhật, dừng.

9. **Báo lỗi và dừng khi không xác minh được phiên.**

   - Báo mã và lý do một lần. Nếu trích kết quả, giới hạn phần trích.
   - Không ghi `in-progress`. Không thử lại hoặc mở phiên khác.
   - Chưa rõ phiên đã mở hay chưa: chờ người làm đối soát.
   - Không tự chuyển sang mở thủ công.

## Mở thủ công

- **Chắc chắn chưa có phiên:** ORI báo `manual-required` và gửi **đường dẫn tuyệt đối của Stage Brief đã tạo ở bước 6**. Người làm mở phiên.
- **Chưa rõ đã có phiên hay chưa:** dừng để đối soát. Không đề nghị mở thêm.
- **Sau khi người làm mở phiên:** dùng [`factory-ori-check-manual-evidence`](../factory-ori-check-manual-evidence/SKILL.md) để kiểm. Ghi Session ID thật, workspace, `prompt_file` và `dispatch_mode=manual`. Thiếu bằng chứng thì không ghi `approvals`. Không sinh ref mới.
- Stage Brief luôn tồn tại trước khi người làm mở phiên. Không nới điều kiện duyệt.
