# ws-kit

> **Nguồn chuẩn của skill + cách dựng một workspace chuẩn** (opencode, repo docs, task store).
> Kit **không cài gì lên máy bạn**: nó chứa skill, hướng dẫn và ví dụ. Máy mới đọc rồi tự dựng — hoặc để agent đọc và dựng.

---

## Kit chứa gì

| Thành phần | Kit cho gì |
|---|---|
| **Skills** | bộ skill (`discuss-*`, `plan-custom`, `test-driven-development`, `to-test-scenario`…) — bản generic, không gắn dự án |
| **Hướng dẫn** | `docs/00` → `docs/07`: workspace convention, cài base tools, headroom, config, secrets, docs repo, troubleshooting, task store |
| **Agent · command · reference** | `agents/` (13) · `commands/` (3) · `references/` (21) — nội dung **sống**: máy đọc thẳng từ kit (xem §Dùng agent của kit). Agent không mang `model` |
| **Ví dụ tham chiếu** | `docs/examples/opencode.jsonc` (config) + `docs/examples/opencode/` (plugins · `cli.json` · `package.json` · `AGENTS.md`) + `docs/examples/tms/` (file luật cứng + đoạn `instructions`) — **để đọc, không để cài** |
| **Docs repo skeleton** | `docs-template/`: taxonomy + templates + `plans/` (artifact theo task) — repo markdown, không cần app |
| **Snippets** | `snippets/zsh-ws.zsh` — helper git đa repo (lazygit + tmux: `lgall`/`wsst`) |

## Workspace chuẩn cần gì

Kit **nêu** danh sách; cách đưa từng thứ lên máy là việc của bạn (hoặc agent). Không có lệnh cài chung, không quy định đường dẫn trên máy.

| Cần | Để làm gì |
|---|---|
| opencode | runtime |
| Config (`opencode.jsonc`) | providers · MCP servers · permissions · skills path |
| `agents/` · `commands/` | agent + slash command |
| `plugins/` (+ deps) | `rtk.ts` (tiết kiệm token) · `serena-reminder.ts` |
| `references/` | checklist mà agent đọc khi cần |
| `AGENTS.md` | hướng dẫn global cho LLM |
| Skills | bộ skill dùng chung |
| Docs repo | nơi làm việc, tài liệu dự án |
| Tool ngoài | `brew` · `uv` · `pnpm` · `gh` (và tuỳ chọn: `tmux`, `lazygit`, `jq`, `gitleaks`) |

Chi tiết từng mục + cách tự kiểm: [docs/01-base-install.md](docs/01-base-install.md).

## Bắt đầu

1. Đọc [docs/00-workspace-conventions.md](docs/00-workspace-conventions.md) — quy ước workspace.
2. Cài base tools + opencode: [docs/01](docs/01-base-install.md) · headroom + rtk: [docs/02](docs/02-headroom.md).
3. Viết config của bạn — mở [docs/examples/opencode.jsonc](docs/examples/opencode.jsonc) để xem hình dạng, đọc [docs/03](docs/03-opencode-config.md) để biết cần khối nào và vì sao. **Không copy nguyên file** — nó gắn với provider/model của người viết.
4. Secrets: [docs/04](docs/04-secrets.md). Docs repo: [docs/05](docs/05-docs-repo-setup.md) (copy `docs-template/` nếu muốn).
5. Task store qua MCP (tuỳ chọn): [docs/07](docs/07-task-store.md).
6. Chạy `opencode` trong một repo → kiểm agent/skill nạp đúng.

## Dùng skill của kit

Skill trong `skills/` là **nguồn chuẩn**. Không cần chép ra chỗ khác: khai thẳng đường dẫn thư mục skill trong clone vào mảng `skills` của config, ví dụ:

```jsonc
"skills": ["<đường-dẫn-clone>/skills"]
```

Kit sửa thì máy thấy ngay — không có bản sao để lệch. Skill riêng của máy/dự án để ở thư mục khác, thêm một phần tử nữa vào mảng. Kit không quản thư mục skill riêng của bạn.

## Dùng agent của kit

`agents/` · `commands/` · `references/` cũng là **nguồn chuẩn**, nhưng opencode **không** có trường khai đường dẫn cho chúng — nó chỉ đọc `~/.config/opencode/{agents,commands,references}/` và `.opencode/{agents,commands}/` của project. Cách nối, giữ được cả bản nháp riêng của máy:

- Thư mục ở máy vẫn là thư mục **thật**; file đã lấy từ kit là **symlink** trỏ vào kit.
- File riêng của máy (chưa đủ điều kiện vào kit) để nguyên là file thật — nhìn `ls -l` là phân biệt được.
- Kit thêm file mới thì chạy một vòng `ln -s` (idempotent, không ghi đè file thật):

```bash
for f in <clone>/agents/*.md; do
  ln -s "$f" ~/.config/opencode/agents/"$(basename "$f")" 2>/dev/null
done
for f in <clone>/references/*.md; do
  ln -s "$f" ~/.config/opencode/references/"$(basename "$f")" 2>/dev/null
done
```

- Reference cũng là nội dung **sống**: agent đọc `~/.config/opencode/references/<file>.md`; thiếu symlink thì `Workflow Context` trỏ vào file không tồn tại. Với Factory Z tối thiểu nối `factory-workflow.md`, `direction-template.md`, `order-template.md`.

- Template của kit (`docs-template/`) trỏ bằng symlink để agent đọc được bằng đường dẫn ổn định:

```bash
ln -sfn <clone>/docs-template ~/.config/opencode/docs-template
```

- Sửa file trong kit → opencode nạp lại sau `/reload` (hoặc lần mở phiên sau). Sửa xong không thấy đổi thì `/reload`.
- `o`/`pm` chạy dưới profile có `ask` cho bash/edit và `external_directory` (kit không khai `permissions`); nếu không, các cửa fail-closed chỉ còn tính cố vấn.

**Agent không khai `model`.** Provider/model/variant là của máy, khai một chỗ trong config:

```jsonc
"agents": {
  "jack":    { "model": "opencode-go/deepseek-v4.1-flash#warm" },
  "planner": { "model": "opencode-go/deepseek-v4.1-flash#high" }
}
```

Đo 2026-11-21 (opencode v2): entry `agents.<id>` trong config **merge** vào agent định nghĩa bằng file — file thiếu `model` thì config điền; file **có** `model` thì frontmatter thắng, nên kit phải để trống.

## Factory Z — GĐ0–GĐ3

Pilot dùng hai primary agent:

- **`o` (Ô)** — GĐ0: nhận ý định thô, viết `direction.md`, đề xuất route + chủ cửa, xin người làm duyệt; chỉ tạo đơn sau duyệt. Sau đó **chỉ Ô** mở phiên trạm khi người làm nhắc, và là **một người ghi** của `factory-state.md`.
- **`pm`** — **chỉ đọc**: theo dõi tiến độ, trả lời “đang ở đâu, chờ ai”, review evidence GĐ3 theo cửa/lifecycle hiện hữu. PM không dispatch, không ghi state. PM không phải một GĐ.

Đường bình thường để mở trạm là **CLI + handoff ≤2 KB** (`opencode run --agent … --title … --format json`, foreground NDJSON), có `dispatch_ref` nonce. Parse `sessionID` distinct/nonempty, đúng một, `^ses_[A-Za-z0-9]+$`; rồi đúng một lần `cd "$WORKSPACE" && opencode api get /api/session/<validated-session-id>` (default server, không extra flags/headers/body/params, không `messages`/tools) verify `data.id`/`data.agent`/`data.location.directory`/`data.title`. Không rõ/thiếu/lệch → **dừng, báo người làm**, không retry/lookup lần hai/fallback mù; manual chỉ khi chắc chắn chưa mở. Không tự wake/poll, không newest/head/fixed sleep, không resume relay.

Artifact nằm trong `artifact_root` (tuyệt đối, state khai): `direction.md` · `order-*.md` · `factory-state.md` · `handoff-<stage>-<dispatch_ref>.txt`. Chủ cửa (`ui`/`scenario`/`tech`/`direct`) là **dữ liệu** trong state. Bản duy nhất của lớp này là [`references/factory-workflow.md`](references/factory-workflow.md); schema handoff nằm trong [`skills/factory-handoff`](skills/factory-handoff/SKILL.md); tên/ranh giới GĐ vẫn ở [`references/workflow-stages.md`](references/workflow-stages.md).

Đây là **hướng dẫn vận hành**, chưa tích hợp tự động: PM/agent không tự mở session, `parentID` cấm cho primary, quyền `ask` chưa kiểm thử, `factory-state.md` là Markdown không có CAS. `scripts/kit-check.py` chỉ kiểm **cấu trúc** (file/frontmatter/link/count; cờ lệnh nguy hiểm khi có mặt; gồm skill `factory-handoff`) — **không** cưỡng chế kiểm soát bảo mật, vốn là prose; `pass` không chứng minh kiểm soát đang có hiệu lực. Hành vi agent kiểm bằng walkthrough thủ công.

Pilot dùng **self-attested** cho CỬA 1/2/3: agent chỉ ghi nhận lời duyệt trực tiếp; `Gates` mang `assurance: self-attested`, **không** phải independent verification, không phải đảm bảo bảo mật/automation. GĐ3/`direct` giữ assurance riêng; người làm đã chấp nhận rủi ro cho pilot.

## Cấu trúc repo

```text
ws-kit/
├─ README.md / LICENSE
├─ docs/
│  ├─ 00…07                # hướng dẫn setup + quy ước
│  └─ examples/            # VÍ DỤ THAM CHIẾU — để đọc, không để cài
│     ├─ opencode.jsonc
│     └─ opencode/         # plugins/ cli.json package.json AGENTS.md
├─ agents/                 # các agent — description/mode/permissions/prompt; KHÔNG khai model
├─ commands/               # các slash command
├─ references/             # checklist + template agent đọc khi cần
├─ scripts/                # kit-check.py — kiểm cấu trúc kit (stdlib, --self-test)
├─ skills/                 # các skill — bản generic, không gắn dự án
├─ docs-template/          # skeleton docs repo tham khảo — copy nếu muốn
└─ snippets/               # zsh-ws.zsh — helper git đa repo (lgall/wsst)
```

## Nguyên tắc thiết kế

- **Kit là chuẩn, không phải bản sao của một máy.** Sửa skill/agent/template là sửa trong repo này; máy đọc lại từ đây.
- **Không ship config cho một phiên bản opencode.** Kit cam kết mọi phiên bản: nó nói *cần khối nào* và *kiểm ra sao*, hình dạng cụ thể nằm ở `docs/examples/`. Không pin version, không kiểm version.
- **Không script cài đặt.** Máy mới đi theo docs; mỗi lệnh kèm bước kiểm ngay sau (`--version`, `--help`), lệnh fail thì đọc docs upstream của tool chứ không đoán. Script cứng chết lặng lẽ khi tool đổi cách cài; docs thì sửa một dòng.
- **Skill dùng chung phải generic.** Đường dẫn repo, ví dụ riêng của dự án thuộc tài liệu của dự án đó (`AGENTS.md`), không nằm trong skill của kit.
- **Không secret trong repo** — dùng `{env:VAR}` / `{file:path}`, giá trị để ở `~/.secrets/`.
- **`docs/examples/` chỉ để đọc.** Không copy vào máy rồi quên: config của bạn là của bạn.
- **Agent không mang model.** `agents/` chỉ giữ phần generic; provider · model · variant thuộc config của từng máy — kit chia sẻ được mà không lôi cấu hình của ai vào.

## Docs

| File | Nội dung |
|---|---|
| [docs/00-workspace-conventions.md](docs/00-workspace-conventions.md) | Quy ước workspace: repo layout, worktree, tài liệu, docs repo |
| [docs/01-base-install.md](docs/01-base-install.md) | Workspace cần gì · base tools · opencode |
| [docs/02-headroom.md](docs/02-headroom.md) | Headroom daemon + rtk + snippet rtk-instructions |
| [docs/03-opencode-config.md](docs/03-opencode-config.md) | Config cần khối nào, vì sao, kiểm ra sao |
| [docs/04-secrets.md](docs/04-secrets.md) | Secrets + account connect |
| [docs/05-docs-repo-setup.md](docs/05-docs-repo-setup.md) | Docs repo: skeleton · editor · agent đọc bằng filesystem |
| [docs/06-troubleshooting.md](docs/06-troubleshooting.md) | Log paths, rollback, lỗi thường gặp |
| [docs/07-task-store.md](docs/07-task-store.md) | Task store qua MCP `tms` (tuỳ chọn): 6 tool · đọc/ghi theo mục · key · đường ghi/đọc · lỗi |

## License

[MIT](LICENSE)
