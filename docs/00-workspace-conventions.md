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
- Mẫu viết primary agent có trong kit (`references/agent-template.md`). Dùng mẫu này khi viết hoặc sửa primary agent ở `agents/` và trong Factory.
- Mẫu viết skill có trong kit (`references/skill-template.md`). Dùng mẫu này khi viết hoặc sửa skill ở `skills/` và trong Factory.
- **Khu vực test docs** do `AGENTS.md` của docs repo khai.

## 5. Ranh giới

- **Repo code**: code + tài liệu về chính repo đó.
- **Docs repo**: tài liệu của dự án + quyết định kiến trúc + ký ức dài hạn.
- **Artifact** (plan · review report · registry · handover giữa các stage): ghi tại thời điểm, không sửa lại — để truy vết quyết định. Gom **một folder `plans/<task>/`**: ưu tiên trong **docs repo** của dự án; dự án chưa có docs repo thì đặt trong **prj folder** (`<NN>-<dự án>/plans/<task>/`).
- **Artifact Factory** nằm cùng folder đó: handover giữa các stage là file trong `output` của Task. Task, thread và quyết định nằm ở TMS.
- **Thảo luận** tại thread của TMS.

## 6. Vòng đời task

Nhận task → làm rõ → các phase → chốt quyết định. **Luồng làm việc do bộ agent + skill của kit thực thi** (`agents/` · `factory/factory-skills` · `skills/discuss-*`) — kit là nguồn của cách làm, không phải của dữ liệu.

- Trạng thái task, quyết định, thảo luận nằm trong **TMS** (task store, MCP `tms`). Cách dùng TMS — tool, đường vào, key, mã lỗi — đọc ở guide của nó: `GET https://<tms-host>/guide`, hoặc `docs/07-task-store.md` cho phần nối client.
- Ranh giới: kit nói **cách làm**; TMS nói **cách dùng TMS** và giữ dữ liệu. Không chép nội dung bên này sang bên kia.

**Factory — cách làm việc theo Task.** Người làm đưa ý định thô; ORI chốt hướng với người làm (chốt hướng là ORI đóng Task thảo luận khi người làm nói kết thúc thảo luận) và tạo danh sách Task cùng lúc — mỗi stage một Task con. ORI mở phiên cho assignee khi bắt đầu stage; người làm cũng tự mở được. Bàn giao là đổi `assignee` về `approver`; khi đó assignee là người duyệt và đóng Task. Khái niệm nằm ở `factory/factory-domain/`; cách làm việc chung ở `factory/factory-references/factory-workflow.md`; sáu trường hợp ví dụ ở `factory/factory-example-workflows/`. Chuỗi việc của Jack nằm ở `references/jack-workflow-stages.md`.

---

## 7. Git đa repo — lazygit + tmux

Quản lý git nhiều repo cùng lúc bằng **một tmux session duy nhất** — mỗi repo một window chạy `lazygit`:

- `opencode` chạy riêng (terminal/tab khác) — tmux session này **chỉ để quản lý git**.
- Helper: [`snippets/zsh-ws.zsh`](../snippets/zsh-ws.zsh) → copy vào `~/.zshrc`, sửa `WS_REPOS` theo máy:
  - `lgall` — tạo/attach session `repos` (mỗi repo 1 window, lazygit)
  - `wsst` — status nhanh tất cả repo
- Cài: `brew install tmux lazygit` (P1 — xem `docs/01-base-install.md`).
