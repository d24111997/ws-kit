# 00 — Workspace Conventions

> Quy ước chung cho workspace: layout repo, worktree, tài liệu, docs repo.

---

## 1. Repo layout

- Repo nằm trong một workspace chung, chia theo dự án: `~/Documents/<workspace>/<NN>-<dự án>/<repo>` (NN = số thứ tự 2 chữ số của dự án).
- Tên repo đặt theo vai trò (`hris-docs`, `inngo-be`, `inngo-fe-ops`…); bên trong dự án không đánh số, để thêm/bớt repo không phải sửa path.
- Mỗi repo là một git repo độc lập, có `AGENTS.md` riêng ở root; folder dự án chỉ là chỗ nhóm.
- Mỗi dự án có thể có docs repo — repo/folder tài liệu của dự án; không bắt buộc, không có script setup, git tuỳ chọn. Tên folder do dự án đặt (`inngo-vault`, `hris-docs`, `tms-docs`…).
- **Git repo local-only** (không remote — sinh tự động khi setup):
  - `~/.config/opencode` — config (`git init` + commit đầu)
  - `<skills-path>` — skills (`git init`, nếu bạn giữ bản riêng)
  - Muốn backup → tự thêm remote private (không bắt buộc).

## 2. Worktree

Khi làm task lớn, tạo worktree **trong thư mục dự án**, mỗi repo một nhánh con để hai repo không đụng tên nhánh:

```bash
git worktree add -b <branch> <dự án>/_worktrees/<repo>/<branch> <base-branch>
# ví dụ:
git worktree add -b feat_week_1/my-task 10.Projects/01-hris/_worktrees/hris-docs/feat_week_1/my-task origin/dev
```

- Naming convention branch: `feat_week_N/<task-name>` — đổi cho khớp team bạn.
- Luôn confirm **branch name + base branch** trước khi tạo — không tự đoán base.
- Worktree dùng chung `.git` — commit/push/fetch bình thường; mỗi worktree 1 branch riêng.
- Cleanup: `git worktree remove <path>` + `rm -rf <path>`.

## 3. Tài liệu per-repo

Mỗi repo có bộ tài liệu riêng:

| File | Vai trò |
|---|---|
| `AGENTS.md` | Entry point cho AI — conventions, commands, workflow của repo |
| `DOCS_INDEX.md` | Index tài liệu — biết file nào tồn tại, đọc khi nào |
| `docs/` | Tài liệu chi tiết: general/, backend/, frontend/, testing/... |
| `docs/research/` | Nghiên cứu đã làm cho repo — record tại thời điểm, không rewrite |

## 4. Docs repo (trước gọi là vault)

- **Docs repo** = repo/folder tài liệu của **một dự án**: kiến trúc, ADRs, quyết định, tài liệu kỹ thuật, test docs… Tên folder do dự án tự đặt.
- Docs repo giữ "khuôn" tổ chức (taxonomy + templates); `docs-template/` trong kit là skeleton tham khảo.
- Template test docs (`scenario`, `validation-matrix`, `test-plan`, `traceability`, `e2e`) có trong kit (`references/{scenario,validation-matrix,test-plan,traceability-matrix,e2e-test-case,e2e-index}-template.md`).
- **Khu vực test docs** do `AGENTS.md` của docs repo khai.

## 5. Ranh giới

- **Repo code**: code + tài liệu về chính repo đó.
- **Docs repo**: tài liệu của dự án + quyết định kiến trúc + ký ức dài hạn.
- **Artifact** (plan · review report · registry · handover giữa giai đoạn): ghi tại thời điểm, không sửa lại — để truy vết quyết định. Gom **một folder `plans/<task>/`**: ưu tiên trong **docs repo** của dự án; dự án chưa có docs repo thì đặt trong **prj folder** (`<NN>-<dự án>/plans/<task>/`).
- **Artifact Factory Z** nằm cùng folder đó: `direction.md` (bản định hướng GĐ0) · `order-*.md` (đơn) · `factory-state.md` (**chỉ ORI** ghi trạng thái/stage/bàn giao) · handover giữa giai đoạn. TMS **chỉ** giữ task/project/thread — không thêm loại artifact lên TMS.
- **Ngoại lệ có kiểm soát:** `factory-state.md` là **file sống** — **chỉ ORI** ghi, ghi đè tại chỗ mỗi transition (`revision++`), các bảng `Handover`/`Approvals`/`Changes` append-only. `direction.md`/`order-*.md` bất biến sau khi tạo; report/plan/walkthrough append-only. Không có CAS/atomic; ORI dừng khi `revision` lệch. Agent khác **chỉ đọc**.
- **Thảo luận** tại thread của TMS.

## 6. Vòng đời task

Nhận task → làm rõ → các phase → chốt quyết định. **Luồng làm việc do bộ agent + skill của kit thực thi** (`agents/` · `factory/factory-skills` · `skills/discuss-*`) — kit là nguồn của cách làm, không phải của dữ liệu.

- Trạng thái task, quyết định, thảo luận nằm trong **TMS** (task store, MCP `tms`). Cách dùng TMS — tool, đường vào, key, mã lỗi — đọc ở guide của nó: `GET https://<tms-host>/guide`, hoặc `docs/07-task-store.md` cho phần nối client.
- Ranh giới: kit nói **cách làm**; TMS nói **cách dùng TMS** và giữ dữ liệu. Không chép nội dung bên này sang bên kia.

**Factory Z — GĐ0 đến GĐ3 (pilot).** Luồng mở rộng chạy trước và xuyên chuỗi GĐ1–GĐ5: **ORI** tư vấn GĐ0 (ý định thô → `direction.md` → người làm duyệt hướng/route), rồi **chỉ ORI** mở phiên giai đoạn khi người làm nhắc và giữ `factory-state.md`. **ORI** soát bằng chứng GĐ3 ở chế độ chỉ đọc trước khi ghi hàng `Approvals`. Người duyệt là dữ liệu trong state. Chi tiết + hợp đồng: `factory/factory-references/factory-workflow.md`; tên/ranh giới GĐ vẫn ở `references/workflow-stages.md`; schema handoff ở `factory/factory-skills/factory-handoff`. GĐ4/GĐ5 và gardener chưa mở trong lớp này.

Pilot duyệt định hướng, duyệt UI, duyệt scenario dùng `assurance: self-attested`: agent chỉ ghi nhận lời duyệt trực tiếp, **không** phải independent verification; người làm đã chấp nhận rủi ro cho pilot. GĐ3/`direct` giữ assurance riêng, không trộn.

---

## 7. Git đa repo — lazygit + tmux

Quản lý git nhiều repo cùng lúc bằng **một tmux session duy nhất** — mỗi repo một window chạy `lazygit`:

- `opencode` chạy riêng (terminal/tab khác) — tmux session này **chỉ để quản lý git**.
- Helper: [`snippets/zsh-ws.zsh`](../snippets/zsh-ws.zsh) → copy vào `~/.zshrc`, sửa `WS_REPOS` theo máy:
  - `lgall` — tạo/attach session `repos` (mỗi repo 1 window, lazygit)
  - `wsst` — status nhanh tất cả repo
- Cài: `brew install tmux lazygit` (P1 — xem `docs/01-base-install.md`).
