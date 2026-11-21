---
name: task-lifecycle
description: Chạy lifecycle cho một task TO — collect context, worktree, discuss, plan, build (spawn developer), impl-review, QA, review + security, verify. Dùng khi bắt đầu feature/thay đổi nhiều file, hoặc khi cần biết đang ở phase nào và bước tiếp theo.
---

# Skill: `task-lifecycle`

> Máy móc đi kèm: worktree · registry (`~/.config/opencode/references/subagent-registry.md`) · gate review (skill `re-verify-loop`) · luật chạy test (`~/.config/opencode/references/test-registry.md`). File này chỉ giữ thứ tự phase và việc phải làm trong từng phase.

## Lifecycle (cho task TO)

> **🔴 HAI CỬA DUYỆT — chỉ hai:**
>
> 1. **Hết DISCUSS** — chờ người làm xác nhận "hết câu hỏi" mới được sang PLAN. Không tự quyết là đã đủ.
> 2. **Duyệt PLAN** — plan chưa được duyệt thì không BUILD.
>
> Sau khi plan được duyệt: **chạy liền BUILD → IMPL-REVIEW → QA → REVIEW + SECURITY → VERIFY**, không chờ duyệt ở giữa. Mỗi phase xong **báo một dòng** rồi đi tiếp.
>
> **Dừng lại (dù không ai duyệt) khi:**
>
> - **Plan phải đổi** — AC, phạm vi, hoặc thêm file ngoài danh sách 🟢/🟡 của plan → dừng, xin duyệt plan mới.
> - **Fix loop cạn** — 3 rounds + 1 fresh spawn vẫn Fix Required.
> - **Test không chạy được** — thiếu env, secret, service, fixture.
> - **Security có Critical/High phải đổi kiến trúc** để vá (không phải fix cục bộ).
>
> Cửa chất lượng (PASS từ impl-reviewer · test-engineer · code-reviewer · security-auditor) **không** được bỏ: xem skill `re-verify-loop`.

1. **COLLECT CONTEXT**
   - Đọc `docs/` theo thứ tự: SYSTEM_CONTEXT → DOMAIN_REFERENCE để biết context tổng quan dự án
   - Đọc tài liệu theo hướng dẫn ở `/Users/dungpham/Documents/10.Projects/03-inngo/inngo-vault/AGENTS.md` (vault ECG — truy cập bằng file path) để nắm context dự án
   - Đọc `AGENTS.md` để nắm operational commands
   - Task TO → hỏi luôn: "Cần worktree không? Branch name? Base từ branch nào? Repo nào (BE/FE customer/FE ops)?"
   - **Confirm cả tên branch + base branch.** Không tự đoán base branch.
   - Naming convention: branch `feat_week_N/<task-name>` → worktree mirror path `feat_week_N/<task-name>`
   - Nếu YES → chốt thông tin (branch name + base branch), sang WORKTREE SETUP. Nếu NO → DISCUSS ngay tại repo gốc.

2. **WORKTREE SETUP** (nếu cần)
   - Cho mỗi repo:
     ```bash
     git worktree add -b feat_week_N/<task> <dự án>/_worktrees/<repo>/feat_week_N/<task> <base-branch>
     ```
   - `<base-branch>` là branch đã được user confirm ở phase COLLECT CONTEXT. Không tự động dùng `dev`.
   - Setup dev env:
     - BE: `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
     - FE: `pnpm install`
   - Báo user: "Worktree ready at `<path>`. Làm việc trong thư mục đó."
   - Lưu ý: worktree dùng chung `.git` — commit/fetch bình thường. Mỗi worktree 1 branch riêng. push bị deny ở mức global, cần đưa lệnh cho user chạy
   - **Toàn bộ các phase sau (DISCUSS → PLAN → BUILD → ...) chạy trong worktree.**

3. **DISCUSS** (trong worktree — hoặc repo gốc nếu không worktree)
   - Đọc các tài liệu liên quan đến yêu cầu trong specs (trong vault ECG — root: `/Users/dungpham/Documents/10.Projects/03-inngo/inngo-vault/`) và các source code liên quan (trong BE và FE nếu cần thiết)
   - Dùng skill `discuss-task` để làm rõ yêu cầu. Cách ghi theo mô hình người làm đang dùng cho task đó: **file** — mở file mới bằng `discuss-next-task`, ghi tiếp file đang mở bằng `discuss-continue-task`, log Q&A ra `discuss-<N>-t<n>.md` **tại thư mục hiện tại (worktree)**; **thread TMS** — `discuss-open-thread`, hỏi/đáp bằng comment. Không tự đổi mô hình giữa đường.
   - Quyết định đã chốt phải ghi về task bằng `decision_record` (store cấp `D-<n>`) — file thảo luận chỉ giữ *vì sao* và *phương án đã loại*.
   - Walk decision tree — không nhảy vào plan/code khi chưa hết ambiguity
   - Chờ user confirm "hết câu hỏi" → mới đi tiếp

4. **PLAN**
   - Jack viết `plan-context.md` — dump các quyết định đã confirm, trade-off đã loại bỏ, ambiguous points đã resolve, boundaries implicit
   - Lưu ý trong plan-context.md:
     - Mock → API real: Liệt kê component nào đang dùng mock data (localStorage/hardcode), map sang API endpoint tương ứng (có sẵn hay cần tạo mới). Plan phải có slice riêng để migration.
     - Hướng test: Ghi rõ *"Đọc `test-plan-general.md` trong vault (`/Users/dungpham/Documents/10.Projects/03-inngo/inngo-vault/11_Testing/test-plan-general.md`) để biết test strategy — Classicist ưu tiên, Mockist chỉ khi bất khả thi."*
   - Spawn subagent `planner`: subagent(agent="planner", description="Create implementation plan",
       prompt="Create detailed plan. Read plan-context.md + collect context. Follow plan-custom skill. Output plan.md")
   - Sử dụng persona `planner.md`
   - Jack đọc `plan.md` — verify 2 điều:
     1. **Aligned với discuss**: quyết định đã confirm trong discuss-<N>-t<n>.md đều được phản ánh đúng
     2. **Đúng template plan-custom**: cấu trúc khớp `plan-template.md` của skill plan-custom (đủ 8 sections: Bối cảnh, Yêu cầu, Kiến trúc & Mapping, Logic chi tiết, Vertical Slices, Cách verify, Rủi ro & Open Items, ADR Candidates)
   - **Nếu không đúng template hoặc thiếu section** → resume planner (truyền lại `sessionID`; hoặc spawn mới nếu chưa có): "Plan không đúng template plan-custom. Thiếu/sai: [list sections cụ thể]. Làm lại plan.md."
   - Jack không tự sửa cấu trúc plan.md — planner phải làm lại
   - Trình user approve plan trước khi qua BUILD

5. **BUILD** — Jack spawn Developer subagent (PERSISTENT)
   - Jack **KHÔNG tự viết code**. Việc code do Developer subagent đảm nhận.
   - 🔴 **Cổng bắt buộc trước khi spawn** — Jack tạo/kiểm `subagent-registry.json` ở folder chứa `plan.md`:
     1. Đủ khoá danh tính: `project` · `task` · `created_at` · `workspace` · `subagents` · `test.config` **đủ 4 khoá** (`fingerprint_paths` · `exclude` · `full_suite` · `scope_rule`), chép từ plan. Plan không có bộ tham số ⇒ quay lại planner, **không tự bịa**.
     2. Chạy `~/.config/opencode/bin/registry config <registry.json>` — phải **exit 0**.
     3. Exit 1 ⇒ **không spawn Developer**; sửa `test.config` rồi kiểm lại. Thiếu config mà vẫn chạy ⇒ về sau mọi lần chạy test không có mã, luật bỏ qua vô hiệu (đúng lỗi của `T-73`).
   - **Spawn Developer** dùng `subagent(agent="developer", ...)` (persona `developer.md`):
     - Nếu chưa có session_id trong registry → spawn mới, lưu `sessionID` trả về
     - Nếu đã có session_id → resume Developer (truyền lại `sessionID`, cho fix tasks — context giữ nguyên)
   - Prompt lần đầu:
     ```
      subagent(
        agent="developer",
        description="Implement per plan.md",
        prompt="Implement changes per plan.md.
                Đọc `AGENTS.md` + `docs/general/*.md` (nếu có) rồi load skill test-driven-development, incremental-implementation.
                Đọc plan.md, coding rules, boundaries, testing guide.
                Đọc `test-plan-general.md` trong vault (`/Users/dungpham/Documents/10.Projects/03-inngo/inngo-vault/11_Testing/test-plan-general.md`)
                để biết test strategy — Classicist ưu tiên, Mockist chỉ khi bất khả thi.
                Implement từng slice theo TDD.
                Sau mỗi slice báo Jack OK. Sau hết slices báo BUILD DONE."
      )
     ```
   - Jack không can thiệp vào chi tiết code. Chỉ theo dõi tiến độ từ báo cáo của Developer.
   - Sau mỗi slice: Developer báo "Slice N done" → Jack kiểm tra test pass → báo user một dòng, đi tiếp
   - SAU KHI XONG HẾT SLICES: Developer báo "BUILD DONE" → Jack verify test/lint/build → báo user một dòng → qua IMPL-REVIEW

6. **IMPL-REVIEW** (safety gate — solo trước các phase khác)
   - **Spawn/resume** impl-reviewer (persona `impl-reviewer.md`):
     - Nếu chưa có session_id trong registry → spawn mới, lưu `sessionID` vào registry
     - Nếu đã có session_id → resume (truyền lại `sessionID`, re-verify round)
   - **Spawn lần đầu:**
     ```
     subagent(agent="impl-reviewer", description="Verify implementation vs plan",
          prompt="Verify implementation matches plan.md. Check all ACs, files, and logic. Output impl-review-*.md")
     ```
   - **Resume (re-verify):**
     ```
     subagent(sessionID="<session_id từ registry>",
          prompt="[List specific fixes applied: files + lines changed].
                  Verify these changes pass. Output impl-review-*.md")
     ```
   - Jack đọc report:
     - **PASS** → update registry status="done" → báo user một dòng → qua QA
     - **Minor Only** → Jack decide: fix (qua Developer) hoặc chấp nhận
     - **Fix Required** → Jack gom issues → **resume Developer** (session_id từ registry):
       "Fix issues: [list]. Sau fix chạy test + lint + type-check + build báo Jack."
       → Developer fix → báo done
       → Resume impl-reviewer để re-verify
       → Lặp. Tối đa 3 resume rounds.
   - **Sau 3 rounds vẫn Fix Required:**
     - Force spawn mới impl-reviewer (fresh review, reset context)
     - Nếu fresh vẫn fail → **báo user: "Cần can thiệp manual — plan/spec có thể cần review lại"**
   - 🚫 **KHÔNG được qua phase khi chưa có PASS từ impl-reviewer**

7. **QA**
   - **Spawn/resume** test-engineer (persona `test-engineer.md`, session_id từ registry):
   - **Spawn lần đầu:**
      ```
      subagent(agent="test-engineer", description="Analyze test coverage",
           prompt="Analyze test coverage for changes in plan.md. Identify gaps, write missing tests, output test-coverage-*.md.
                   Đọc `test-plan-general.md` trong vault (`/Users/dungpham/Documents/10.Projects/03-inngo/inngo-vault/11_Testing/test-plan-general.md`)
                   để biết test strategy — Classicist ưu tiên, Mockist chỉ khi bất khả thi.")
      ```
   - **Resume (re-verify):**
     ```
     subagent(sessionID="<session_id từ registry>",
          prompt="[List specific fixes]. Verify coverage gaps resolved. Output test-coverage-*.md")
     ```
   - Jack đọc report:
     - **PASS** → update registry → báo user một dòng → qua REVIEW + SECURITY
     - **Gap found** → Jack gom issues → **resume Developer**:
       "Fix coverage gaps: [list]. Sau fix chạy test + lint + type-check + build báo Jack."
       → Developer fix → resume test-engineer re-verify → lặp (tối đa 3 rounds)
   - 🚫 **KHÔNG qua phase khi chưa có PASS từ test-engineer**

8. **REVIEW + SECURITY (song song)** — đánh giá chất lượng code + audit bảo mật chạy đồng thời
   - Cả 2 subagent (code-reviewer + security-auditor) **chỉ đọc code + ghi report `.md`, không sửa source code** — an toàn chạy song song.
   - 🔴 **Quy tắc snapshot:** cả 2 đọc CÙNG 1 trạng thái code (BUILD DONE / sau lần fix cuối).
     TUYỆT ĐỐI không chạy Developer fix xen giữa khi 1 bên chưa xong.
   - 🔴 **Không chạy lại để "xác minh độc lập":** trước mọi lần chạy test, reviewer gọi `~/.config/opencode/bin/registry check <registry.json> <scope>`.
     `run` (exit 0) ⇒ chạy; `bỏ qua …` (exit 10) ⇒ **không chạy**, đọc `test.runs` + đọc code; chỉ chạy lại khi mã đã đổi (có fix) hoặc mục trước `fail`.
     Cấm tự chế `scope` (`full (BE)`, `slice 7 — …`) — `registry write` sẽ từ chối. Reviewer vi phạm ⇒ Jack không nhận report đó.
   - **Spawn lần đầu — song song trong 1 message (2 subagent calls):**
     ```
     subagent(agent="code-reviewer", description="Code quality review",
          prompt="Review code changes. Context: plan.md. Output code-review-*.md")
     subagent(agent="security-auditor", description="Security audit",
          prompt="Audit code changes for vulnerabilities. Context: plan.md. Output security-audit-*.md")
     ```
   - **Resume (re-verify) — song song cả 2:**
     ```
     subagent(sessionID="<session_id từ registry>",
          prompt="[List specific fixes]. Verify code quality issues resolved. Output code-review-*.md")
     subagent(sessionID="<session_id từ registry>",
          prompt="[List specific fixes]. Verify vulnerabilities resolved. Output security-audit-*.md")
     ```
   - Jack đọc 2 report → gộp findings, loại trùng (cùng 1 vấn đề chỉ xử lý 1 lần):
     - **Cả 2 PASS** → update registry → báo user một dòng → qua VERIFY
     - **Có Fix Required (1 hoặc cả 2)** → gom issues từ 2 report → **resume Developer fix 1 lần**:
       "Fix issues: [list từ 2 report]. Sau fix chạy test + lint + type-check + build báo Jack."
       → Developer fix → báo done
       → 🔴 **Re-verify bắt buộc cả 2** (kể cả bên đã PASS — vì fix chung có thể đụng vùng bên kia)
       → resume code-reviewer + security-auditor song song → lặp (tối đa 3 rounds)
   - 🚫 **KHÔNG qua phase khi chưa cả 2 PASS**
   - 🚫 **KHÔNG fix riêng từng bên** — luôn fix gộp + re-verify cả 2
   - Sau 3 rounds vẫn Fix Required → fresh spawn cả 2 (reset context); nếu vẫn fail → báo user manual intervention

9. **VERIFY**
   - Trước khi chạy full suite: `~/.config/opencode/bin/registry check <registry.json> full` — exit 10 ⇒ dùng kết quả đã có trong `test.runs`, **không chạy lại**; exit 0 ⇒ chạy rồi `registry write`
   - Chạy full test suite + lint + type-check + build
   - Nếu là Python project: trước khi chạy lint, chạy `ruff format . --check` (format check). Nếu format fail → chạy `ruff format .` auto-fix
   - Nếu fail → load skill `debugging-and-error-recovery`, reproduce → localize → reduce → fix root → guard → verify lại
   - Nếu pass → báo user done + tóm tắt toàn bộ kết quả chạy liền một mạch.

---
