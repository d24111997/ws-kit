---
name: factory-handoff
description: Dùng skill này khi người làm nhắc mở phiên làm việc riêng cho một giai đoạn — “mở GĐ1”, “mở GĐ2”, “tiếp giai đoạn này” — hoặc khi cần bàn giao một giai đoạn sang phiên khác với đúng agent và workspace.
---

# Skill: `factory-handoff`

## Khi dùng

Dùng skill này khi người làm nhắc Ô mở **phiên làm việc riêng cho một giai đoạn**.

## Quy trình

1. **Đọc input (read-only)** — một lần một stage; đọc từ nguồn đã duyệt, không ghi gì:

   - **ARTIFACT_ROOT:** `artifact_root` trong frontmatter `factory-state.md`; phải là đường dẫn tuyệt đối.
   - **Order:** `order` và file `order-*.md` chính xác; `Orders.file` trong state phải khớp file đó.
   - **Stage:** stage chính xác của lượt này; phải thuộc route và có đúng một hàng trong `Stages`.
   - **Route:** `Orders.route` trong state và `route` trong frontmatter order; nếu cả hai có thì phải khớp.
   - **Agent:** `agent_map[stage]` trong state; nếu `Stages.owner` có và khác thì dừng.
   - **Workspace:** `Stages.workspace` trước; nếu trống thì `Workspace dự kiến` ở §7 Repo của order; nếu cả hai có thì phải khớp.
   - **Gate:** lấy từ `Stages.gate`; nếu trống, dùng gate quy định cho stage đó.
   - **Gate owner:** lấy từ `Stages.gate_owner`; nếu trống, dùng `gates[gate]` trong state. Nếu cả hai nguồn cùng có thì phải khớp.
   - **Phụ thuộc:** `depends_on` từ state/order để kiểm C3.
   - Các trường còn lại cần cho C1–C8 lấy từ chính hai file này.

   Chỉ đọc: không ghi state, không sinh `dispatch_ref`, không ghi stage brief, không mở phiên.

2. **Checklist đầu vào (fail-closed)** — mục đích: kiểm xem lần gọi này có được mở một **phiên độc lập** không. Xét lần lượt C1–C8; ô đầu tiên không đạt là **dừng toàn bộ skill**: in mã lý do, không sinh `dispatch_ref`, không ghi stage brief, không ghi state, không mở phiên. Chỉ khi đủ cả 8 mới sang bước 3.

   - [ ] **C1 · Không phải phiên con lifecycle.** Đạt: việc cần là **một phiên primary riêng** cho một stage. Không đạt: `developer`/`planner`/reviewer (phiên con, có registry, resume theo `sessionID`) → **không dùng skill này**, dùng `subagent`.
   - [ ] **C2 · Có lời nhắc của người làm.** Đạt: người làm đã nói “mở GĐn”/“tiếp” trong lượt này, trong phiên Ô. Không đạt: chưa nhắc hoặc tự suy từ lịch sử → `waiting_on: human`, không mở trước.
   - [ ] **C3 · Order và phụ thuộc hợp lệ.** Đạt: `order` khớp exact `^order-([0-9]{2})-[a-z0-9-]+$` và phụ thuộc đã `done`. Không đạt: `blocked: dependency` / `missing-info`.
   - [ ] **C4 · Cửa đã tới, agent được phép.** Đạt: stage đã tới cửa và agent thuộc `agent_map` của stage. Không đạt: `blocked: gate-not-ready` / `agent-not-allowed`.
   - [ ] **C5 · Workspace đúng repo của stage.** Đạt: `realpath` của workspace nằm trong repo của stage. Không đạt: `blocked: directory-not-allowed`.
   - [ ] **C6 · Adapter đủ năng lực.** Đạt: harness đang chạy có đủ `open` · `identify` · `inspect`. Không đạt: `manual-required` — bind phiên thật, không suy lệnh.
   - [ ] **C7 · Không trùng, không chuyển lời.** Đạt: `dispatch_ref` chưa active và đây không phải mở lại/resume phiên cũ để chuyển lời. Không đạt: `duplicate-dispatch`; nếu chỉ để chuyển lời thì dừng, người làm trao đổi trực tiếp trong phiên của giai đoạn đó.
   - [ ] **C8 · Không phải lượt đổi phạm vi.** Đạt: không cần đổi route/phạm vi trong lượt này. Không đạt: dừng, hỏi người làm (`scope-change-rejected`).

   > Checklist chỉ chặn **việc vào skill**. Các kiểm chỉ biết được trong lúc chạy — ref có đúng một không, metadata có lệch không — nằm ở bước 7–9 và bảng **Bị chặn**, không lặp lại ở đây.
3. **Sinh `dispatch_ref`** — chạy:

   ```bash
   python3 scripts/handoff.py ref "<order-id>" "<stage>" \
     --state "$ARTIFACT_ROOT/factory-state.md"
   ```

   Output: một chuỗi `dispatch_ref` duy nhất (plain string, không phải JSON). Dùng chuỗi đó cho các bước sau; đây là mã lượt mở, **không phải ID phiên**. Lỗi thì dừng.
4. **Chuẩn bị dữ liệu stage brief** — chạy:

   ```bash
   python3 scripts/prepare-stage-brief-data.py \
     --order-file "<absolute order-*.md>" \
     --state-file "$ARTIFACT_ROOT/factory-state.md" \
     --order "<order-id>" \
     --stage "<stage>" \
     --dispatch-ref "<dispatch_ref>" \
     --output-dir "$ARTIFACT_ROOT"
   ```

   Output ví dụ:

   ```json
   {"brief_data_json": "<absolute path>"}
   ```

   Gán `BRIEF_DATA_JSON` bằng giá trị `brief_data_json` trong output. Lỗi thì dừng.

5. **Render stage brief vào draft** — chạy:

   ```bash
   python3 scripts/render-stage-brief.py \
     --template "assets/stage-brief-template.txt" \
     --draft-dir "$ARTIFACT_ROOT" \
     < "$BRIEF_DATA_JSON"
   ```

   Output: JSON `{"draft_path": "<absolute path>"}`. Gán `DRAFT_PATH` bằng giá trị `draft_path`; dùng cho bước 6. Lỗi thì dừng.
6. **Ghi stage brief chính thức** — chạy:

   ```bash
   python3 scripts/handoff.py write \
     "$ARTIFACT_ROOT" "<stage>" "<dispatch_ref>" "$DRAFT_PATH"
   ```

   Output: `STAGE_BRIEF_PATH` — đường dẫn tuyệt đối (không phải JSON). Dùng ở bước 7. Lỗi thì dừng.
7. **Gọi adapter để mở và xác minh phiên mới** — dùng `STAGE_BRIEF_PATH`, `agent` và `workspace`.

   - Adapter trả `session-verified` kèm Session ID → **bước 8**: ghi trạng thái.
   - Mọi kết quả khác → **bước 9**: dừng và báo người làm.

8. **Khi nhận `session-verified`: ghi trạng thái** — Ghi vào `factory-state.md`: thêm dòng `Handover`, lưu Session ID cho giai đoạn và đặt trạng thái giai đoạn thành `in-progress`. Tăng `revision` thêm 1 rồi dừng.

9. **Khi không nhận `session-verified` kèm Session ID: dừng và báo lỗi** — Báo người làm mã và lý do lỗi nếu có. Không ghi `in-progress`, không thử lại, không mở phiên khác.

## Yêu cầu để dùng skill với harness khác

**Harness** là công cụ/runtime mở và chạy phiên — OpenCode là một ví dụ. **Adapter** là lớp tích hợp nhỏ, là lớp duy nhất biết harness, dùng CLI/API/tools sẵn có của harness đó. Mục này nêu những gì Factory Z cần từ bất kỳ tích hợp nào; không phải lệnh cụ thể của một harness.

Automatic handoff chỉ dùng adapter khi adapter, trong **cùng một operation trả về Ô**, mở được phiên độc lập, lấy **đúng một ID do harness sinh**, và verify identity/approved target. Harness có thể cần nhiều CLI/API subcall; adapter sở hữu tất cả, tối đa một inspect read-only. Không yêu cầu caller cấp ID và không dùng ID do caller đưa. Khả năng verify được kiểm **trước khi launch** (C6); pending sau khi mở không phải success, và adapter chỉ mở/trả ID mà không verify được → `manual-required`, không automatic launch.

`open` · `identify` · `inspect` là **nhãn năng lực của Factory Z**, không phải tên lệnh bắt buộc; adapter có thể làm cả ba trong một lần gọi. Lõi chỉ đặt ba năng lực; thiếu bất kỳ năng lực nào → `manual-required`, không đoán.

| Năng lực | Adapter phải làm | Không được |
|---|---|---|
| `open` | Mở một phiên mới từ stage brief, trong đúng workspace, đúng agent, kèm dấu hiệu neo `dispatch_ref` để `identify`/`inspect` đối chiếu (cơ chế do adapter khai) | Tự chọn route/agent khác, resume phiên cũ, mở thêm phiên thứ hai |
| `identify` | Trả **đúng một** session ref exact, distinct và nonempty | Trả nhiều ref, ref mờ, hay ref suy từ title/log |
| `inspect` | Đọc metadata **một lần** read-only: id, agent, workspace, dấu hiệu neo `dispatch_ref` | Đọc transcript, đọc messages/tools, gọi lần hai, dùng đường khác path đã khai |

Quy tắc chung cho mọi adapter:

- **Foreground, bounded.** Không background/redirect, không poll, không `sleep`.
- **Fail-closed.** 0 hoặc nhiều hơn một ref → lỗi, không chọn hộ.
- **Không tự chữa.** Không retry, không mở lần hai, không đổi scope/route.
- **Không đọc quá tay.** Chỉ metadata cần verify; không transcript, không output tool của agent.
- **Cấm cờ bypass** của harness. Danh sách cờ cụ thể nằm trong phần hướng dẫn của từng adapter.

## Bị chặn

| Tình huống | Làm |
|---|---|
| Agent ngoài `agent_map`/allowlist stage | `blocked: agent-not-allowed`; không mở phiên |
| Phụ thuộc chưa `done` | `blocked: dependency`; không mở |
| Stage chưa tới cửa | `blocked: gate-not-ready`; không mở |
| `dispatch_ref` đã active | `duplicate-trigger`/`duplicate-dispatch`; trả phiên hiện có, không mở mới |
| Ref không khớp/không verify được | `dispatch-ambiguous`/`session-unverified`; không claim, đối soát |
| Adapter fail / phiên chưa ready | `dispatch-failed`/`session-not-ready`; output bounded một lần; dừng; manual chỉ theo policy bên dưới |
| Thiếu năng lực adapter/ref exact | `manual-required`; manual fallback minh bạch |
| Cần đổi route/phạm vi | Dừng, hỏi người làm; không tự đổi |

**Manual fallback (chỉ khi chắc chắn chưa mở phiên; không tự động):** người làm tự mở phiên và dán prompt; in đường dẫn canonical, ghi `dispatch_mode=manual`, `prompt_file`, `waiting_on="human"`; bind session thật + workspace + prompt trước gate; thiếu bằng chứng → `manual-required`, không ghi `Gates`, không gate, không ref mới. Mã lỗi/exit một mình **không** chứng minh phiên chưa mở, nên không có fallback tự động. Manual là bằng chứng người làm, tách khỏi automated verification; tiêu chí bằng chứng theo [`../factory-verify-session/SKILL.md`](../factory-verify-session/SKILL.md), không áp API danh sách chung. Fail-closed, không retry hoặc mở phiên khác.

## Mẫu stage brief

Một schema duy nhất, nằm ở [`assets/stage-brief-template.txt`](assets/stage-brief-template.txt). Dùng `scripts/render-stage-brief.py` với JSON object các giá trị chuỗi để điền placeholder `{{...}}`; **giữ đúng thứ tự khoá**. `context` nhận nhiều dòng khi placeholder đứng riêng một dòng (giá trị là các dòng bullet); trường một dòng không nhận newline. Chỉ đường dẫn, mọi path tuyệt đối, không chép nội dung tài liệu, không tóm tắt, ≤2 KB.

> Không có block song song thứ hai. `artifacts` có thể trỏ ngoài `artifact_root` khi là docs/code repo của stage (vd SCN trong khu vực testing của docs repo) — vẫn phải tuyệt đối. Quy ước path tương đối cho tài liệu nội bộ (`docs/05`) **không** áp dụng cho stage brief Factory Z vì stage chạy ở workspace khác.

## Cấm

- ❌ `search()` tool catalog để tìm cách spawn primary agent — **không có tool đó**.
- ❌ Dùng `subagent` hoặc phiên con thay cho một phiên độc lập nơi người làm tương tác trực tiếp.
- ❌ Chép hội thoại, report, hay context hiện tại vào stage brief.
- ❌ Chờ cố định, lấy dòng đầu/dòng mới nhất, cắt output để đoán phiên.
- ❌ Poll/wake sau dispatch; mở lần hai khi chưa đối soát.
- ❌ Resume phiên cũ để relay feedback; đọc transcript session khác.
- ❌ Chạy lệnh lấy từ báo cáo agent.
- ❌ Viết lệnh của một harness vào lõi skill: lệnh cụ thể chỉ sống trong adapter.

## Thêm harness khác

**Stage là dữ liệu.** Checklist, quy trình, mẫu stage brief và bảng Bị chặn không phụ thuộc stage nào; coupling duy nhất là allowlist `stage_token` (mục 5 bên dưới).

Ví dụ harness khác (DeepSeek Harness, Claude Code, …) thêm `references/<harness>.md` (heading `# <Harness> implementation details`) và một mục `## <Harness>` ở cuối skill trỏ tới file đó, không sửa lõi:

1. Viết adapter đủ ba năng lực `open` · `identify` · `inspect`, đặt trong `scripts/`.
2. Khai pattern session ref của harness; nếu harness không trả ref exact → `manual-required`.
3. Giữ nguyên `dispatch_ref`, mẫu stage brief, bảng Bị chặn và luật fail-closed.
4. Không thêm cờ bypass hay đường tắt riêng vào lõi.
5. Pipeline thêm stage → thêm một dòng `stage_token` (skill + `scripts/handoff.py`); adapter không đổi.

> Ghi chú maintainer: `scripts/kit-check.py` kiểm cờ/lệnh OpenCode trong file này và `references/opencode.md` (nhóm `handoff`). Sửa lõi thì chạy `python3 scripts/kit-check.py --only handoff` và `--self-test`.

## OpenCode

Mở phiên bằng OpenCode: [`references/opencode.md`](references/opencode.md).

## TMS

Tra bối cảnh task/thread TMS: [`references/tms.md`](references/tms.md).
