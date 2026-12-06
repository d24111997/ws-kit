---
name: factory-handoff
description: >-
  Dùng skill này khi người làm nhắc mở phiên riêng cho một Stage.
  Ví dụ: “mở GĐ1”, “mở GĐ2” hoặc “tiếp giai đoạn này”.
  Cũng dùng khi cần bàn giao một Stage sang phiên khác với đúng agent và workspace.
---

# Skill: `factory-handoff`

## Khi dùng

Dùng skill này khi người làm nhắc ORI mở **phiên riêng cho một Stage**.

Xem [Factory Z Components](../../references/factory-workflow.md#factory-z-components) để biết vai trò của các thành phần.

## Quy trình

1. **Đọc đầu vào.** Chỉ đọc nguồn đã duyệt cho một Stage mỗi lượt.

   - **ARTIFACT_ROOT:** Lấy `artifact_root` từ frontmatter của `factory-state.md`. Giá trị này phải là đường dẫn tuyệt đối.
   - **Order:** Xác định `order` và file `order-*.md` tương ứng. `Orders.file` trong state phải khớp file đó.
   - **Stage:** Xác định Stage của lượt này. Stage phải thuộc Route và có đúng một hàng trong `Stages`.
   - **Route:** Đọc `Orders.route` trong state và `route` trong frontmatter của Order. Nếu cả hai có giá trị, chúng phải khớp.
   - **Agent:** Lấy agent từ `agent_map[stage]` trong state. Nếu `Stages.owner` có giá trị khác agent đó, dừng.
   - **Workspace:** Dùng `Stages.workspace`. Nếu trường này trống, dùng `Workspace dự kiến` ở §7 Repo của Order. Nếu cả hai có giá trị, chúng phải khớp.
   - **Gate:** Dùng `Stages.gate`. Nếu trường này trống, dùng Gate quy định cho Stage.
   - **Gate owner:** Dùng `Stages.gate_owner`. Nếu trường này trống, dùng `gates[gate]` trong state. Nếu cả hai có giá trị, chúng phải khớp.
   - **Phụ thuộc:** Đọc `depends_on` từ state hoặc Order để kiểm tra C3.
   - Lấy các trường còn lại cho C1–C8 từ hai file này.

   Ở bước này, không ghi state, không sinh `dispatch_ref`, không ghi Stage Brief và không mở phiên.

2. **Kiểm tra đầu vào.** Kiểm tra C1–C8 theo thứ tự. Nếu một mục không đạt, báo mã lý do của mục đó rồi dừng. Không sinh `dispatch_ref`, không ghi Stage Brief hoặc state, và không mở phiên. Chỉ sang bước 3 khi cả tám mục đều đạt.

   - [ ] **C1 · Không phải phiên con lifecycle.** Đạt khi Stage cần một phiên primary riêng. Với phiên con có registry và resume theo `sessionID`, dùng `subagent` thay cho skill này. Ví dụ: `developer`, `planner` hoặc reviewer.
   - [ ] **C2 · Có lời nhắc của người làm.** Đạt khi người làm nhắc mở phiên trong lượt này, tại phiên ORI. Ví dụ: “mở GĐn” hoặc “tiếp”. Không suy từ lịch sử. Nếu chưa có lời nhắc, báo `waiting_on: human` và không mở phiên.
   - [ ] **C3 · Order và phụ thuộc hợp lệ.** Kiểm tra `order` khớp toàn bộ mẫu `^order-([0-9]{2})-[a-z0-9-]+$`. Kiểm tra mọi phụ thuộc đã `done`. Không đạt: `blocked: dependency` / `missing-info`.
   - [ ] **C4 · Gate đã đến và agent được phép.** Kiểm tra Stage đã đến Gate. Kiểm tra agent có trong `agent_map` của Stage. Không đạt: `blocked: gate-not-ready` / `agent-not-allowed`.
   - [ ] **C5 · Workspace đúng repo của Stage.** Kiểm tra đường dẫn `realpath` của workspace nằm trong repo của Stage. Không đạt: `blocked: directory-not-allowed`.
   - [ ] **C6 · Adapter đủ năng lực.** Kiểm tra Adapter có đủ `open`, `identify` và `inspect` theo [Factory harness](../../references/factory-harness.md). Nếu thiếu năng lực, báo `manual-required`. Không gọi Adapter để mở phiên. Xem mục **Mở thủ công**.
   - [ ] **C7 · Không mở trùng. Không chuyển lời.** Kiểm tra hàng `Stages` của cùng `order` và `stage` trước khi sinh `dispatch_ref`.
     - Nếu Stage ở trạng thái `in-progress` hoặc `gate-waiting`, báo `duplicate-trigger`. Nếu state đã xác định phiên, trả Session ID. Không mở phiên mới.
     - Nếu lần mở trước chưa được đối soát, dừng và chờ người làm. Việc state không có Session ID không chứng minh rằng chưa mở phiên.
     - Nếu chỉ cần chuyển lời, dừng. Người làm trao đổi trực tiếp trong phiên của Stage.
   - [ ] **C8 · Không đổi Route hoặc phạm vi.** Nếu cần đổi Route hoặc phạm vi trong lượt này, báo `scope-change-rejected`. Dừng và hỏi người làm.

   > Checklist kiểm tra điều kiện trước khi mở phiên. Bước 7–9 kiểm tra kết quả sau khi gọi Adapter.

3. **Sinh `dispatch_ref`.** Chạy:

   ```bash
   python3 scripts/handoff.py ref "<order-id>" "<stage>" \
     --state "$ARTIFACT_ROOT/factory-state.md"
   ```

   Lệnh trả về một `dispatch_ref` dưới dạng chuỗi thuần, không phải JSON. Đây là mã lượt bàn giao, không phải Session ID. Dùng mã này ở các bước sau. Nếu lệnh lỗi, dừng.

4. **Chuẩn bị dữ liệu Stage Brief.** Áp dụng quy tắc trong [Stage Brief](../../references/factory-workflow.md#stage-brief). Chạy:

   ```bash
   python3 scripts/prepare-stage-brief-data.py \
     --order-file "<absolute order-*.md>" \
     --state-file "$ARTIFACT_ROOT/factory-state.md" \
     --order "<order-id>" \
     --stage "<stage>" \
     --dispatch-ref "<dispatch_ref>" \
     --output-dir "$ARTIFACT_ROOT"
   ```

   Ví dụ kết quả trả về:

   ```json
   {"brief_data_json": "<absolute path>"}
   ```

   Gán giá trị trường `brief_data_json` vào `BRIEF_DATA_JSON`. Nếu lệnh lỗi, dừng.

5. **Tạo bản nháp Stage Brief.** Chạy:

   ```bash
   python3 scripts/render-stage-brief.py \
     --template "assets/stage-brief-template.txt" \
     --draft-dir "$ARTIFACT_ROOT" \
     < "$BRIEF_DATA_JSON"
   ```

   Lệnh trả về JSON `{"draft_path": "<absolute path>"}`. Gán giá trị trường `draft_path` vào `DRAFT_PATH`. Dùng `DRAFT_PATH` ở bước 6. Nếu lệnh lỗi, dừng.

   - Dữ liệu đầu vào là một đối tượng JSON. Mọi giá trị có kiểu chuỗi.
   - Giữ thứ tự trường trong mẫu.
   - Chỉ dùng nhiều dòng cho `context` nếu chỗ điền đứng riêng một dòng. Viết mỗi dòng `context` thành một mục danh sách.
   - Không thêm ký tự xuống dòng vào trường một dòng.

6. **Ghi Stage Brief chính thức.** Chạy:

   ```bash
   python3 scripts/handoff.py write \
     "$ARTIFACT_ROOT" "<stage>" "<dispatch_ref>" "$DRAFT_PATH"
   ```

   Lệnh trả về `STAGE_BRIEF_PATH` dưới dạng đường dẫn tuyệt đối, không phải JSON. Dùng giá trị này ở bước 7. Nếu lệnh lỗi, dừng.

7. **Mở và xác minh phiên mới.** Gọi Adapter với `STAGE_BRIEF_PATH`, `agent` và `workspace`. Xem [danh sách Adapter](../../references/factory-harness.md#danh-sách-adapter) để tìm hướng dẫn cho Adapter đã cấu hình.

   - Chỉ sang **bước 8** khi Adapter trả `session-verified` kèm đúng một Session ID do Harness sinh.
   - Dùng dấu hiệu `dispatch_ref` để đối chiếu phiên với lượt bàn giao. `dispatch_ref` không phải Session ID.
   - Nếu Adapter trả nhiều Session ID, báo `dispatch-ambiguous` và sang **bước 9**.
   - Nếu thiếu ID chính xác, không đọc được metadata hoặc metadata không khớp, sang **bước 9**.
   - Nếu Adapter báo lỗi, phiên chưa sẵn sàng hoặc kết quả không thuộc các trường hợp trên, sang **bước 9**.

8. **Ghi trạng thái khi nhận `session-verified`.** Cập nhật `factory-state.md`:

   - Thêm dòng `Handover`.
   - Lưu Session ID cho Stage.
   - Đặt trạng thái Stage thành `in-progress`.
   - Tăng `revision` thêm 1.

   Sau khi cập nhật, dừng.

9. **Báo lỗi và dừng khi không xác minh được phiên.**

   - Báo mã và lý do lỗi một lần nếu có. Nếu trích kết quả trả về, giới hạn phần trích.
   - Không ghi `in-progress`. Không thử lại hoặc mở phiên khác.
   - Nếu chưa rõ phiên đã mở hay chưa, chờ người làm đối soát.
   - Không tự chuyển sang mở thủ công.

## Mở thủ công

- **Chắc chắn chưa có phiên:** ORI báo `manual-required` và đề nghị người làm mở phiên. Nếu đã có Stage Brief, gửi đường dẫn tuyệt đối của file đó.
- **Chưa rõ đã có phiên hay chưa:** ORI dừng để đối soát. Không đề nghị mở thêm. Mã lỗi hoặc exit code không đủ để kết luận chưa có phiên.
- **Sau khi người làm mở phiên:** ORI nhận thông tin phiên. Dùng [`factory-check-manual-evidence`](../factory-check-manual-evidence/SKILL.md#quy-trình) để kiểm bằng chứng mở thủ công. Ghi nhận Session ID thật, workspace, `prompt_file` và `dispatch_mode=manual`. Nếu thiếu bằng chứng, không ghi `Gates`. Không sinh ref mới.
