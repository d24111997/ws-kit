# 09 — Máy mới

> Checklist dựng một máy mới để chạy Factory trên project mới.
> Mỗi bước có lệnh và bước kiểm ngay sau. Một lệnh sai thì dừng, đọc lỗi, không đoán.

---

## 1. Cần trước khi bắt đầu

- Một máy có shell zsh.
- Tài khoản provider cho OpenCode.
- Host TMS và key, nếu dùng TMS.
- Repo của project đích.

## 2. Các bước

| # | Bước | Kiểm |
|---|---|---|
| 1 | Clone kit: `git clone <kit-url> <clone-kit>` | `ls <clone-kit>/factory/factory-readme.md` |
| 2 | Cài OpenCode | `opencode --version` |
| 3 | Config chung: copy `docs/examples/opencode.jsonc` vào `~/.config/opencode/opencode.jsonc`, remap provider và model. File này không dùng cho Factory. | `opencode debug paths` |
| 4 | Factory, cài một lần cho cả máy: cài 10 file agent vào `~/.config/opencode/agents/` theo §3 dưới đây | `ls ~/.config/opencode/agents/factory-ori.md` |
| 5 | Secrets: `~/.secrets/opencode.env`, `chmod 600`, source từ `~/.zshenv` | `printenv` có biến key |
| 6 | TMS: một key máy dùng chung cho MCP `tms` và script `registry`; khai MCP `tms` trong config | `opencode mcp list` · `test -r ~/.secrets/tms-api-key` |
| 7 | Repo dự án: clone repo, có `AGENTS.md` | `ls <repo>/AGENTS.md` |
| 8 | Kiểm kit: `python3 <clone-kit>/scripts/kit-check.py` | exit 0 |

## 3. Cài Factory một lần cho cả máy

Cài các file agent vào thư mục agent toàn cục của OpenCode. Việc này làm một lần; mọi project trên máy dùng chung.

```bash
python3 <clone-kit>/factory/factory-scripts/factory-install-agents.py \
  --package-root <clone-kit>/factory \
  --agents-dir ~/.config/opencode/agents \
  --mode symlink
```

Cài script luật chạy test vào `~/.config/opencode/bin/`, vì persona gọi nó theo đường dẫn đó:

```bash
mkdir -p ~/.config/opencode/bin
ln -sf <clone-kit>/factory-implementation/registry ~/.config/opencode/bin/registry
~/.config/opencode/bin/registry            # in usage, exit 2
```

- `--mode symlink`: file agent trong config trỏ về kit. Sửa kit là phiên sau đọc bản mới; không phải cài lại.
- `--mode copy`: giữ bản cố định trong `~/.config/opencode/agents/`. Dùng khi không muốn kit thay đổi ảnh hưởng máy.

Gán model cho từng agent theo [`references/factory-profile.md`](../references/factory-profile.md); model là của máy, không nằm trong file agent.

Project cần bản riêng thì đặt file cùng tên trong `<project>/.opencode/agents/` — file của project đè file toàn cục cho project đó.

## Changelog

| Date | Change |
|---|---|
| 2026-12-13 | Script `registry` dùng artifact TMS; bước 6 thêm lệnh kiểm key |
| 2026-12-12 | Cài Factory là việc một lần cho cả máy, vào `~/.config/opencode/agents/`; thêm §3 với lệnh và hai chế độ |
| 2026-12-12 | Bỏ bước pilot/`artifact_root` của mô hình cũ; bước Factory trỏ về `factory-implementation/` |
| 2026-12-08 | Tạo file |
