# 09 — Máy mới

> Checklist dựng một máy mới để chạy Factory trên project mới.
> Mỗi bước có lệnh và bước kiểm ngay sau. Một lệnh sai thì dừng, đọc lỗi, không đoán.

---

## 1. Cần trước khi bắt đầu

- Một máy có shell zsh.
- Tài khoản provider cho OpenCode.
- Host TMS và key, nếu dùng TMS.
- Repo của project đích.

## 2. Tám bước

| # | Bước | Kiểm |
|---|---|---|
| 1 | Clone kit: `git clone <kit-url> <clone-kit>` | `ls <clone-kit>/factory/factory-readme.md` |
| 2 | Cài OpenCode | `opencode --version` |
| 3 | Config chung: copy `docs/examples/opencode.jsonc` vào `~/.config/opencode/opencode.jsonc`, remap provider và model. File này không dùng cho Factory. | `opencode debug paths` |
| 3b | Factory: copy 10 file `factory/factory-agents/factory-*.md` vào `.opencode/agents/` (project) hoặc `~/.config/opencode/agents/` (máy); dùng `docs/examples/opencode-factory.jsonc`; `skills` trỏ `<clone-kit>/factory/factory-skills` | `ls .opencode/agents/factory-ori.md` (hoặc `~/.config/opencode/agents/factory-ori.md`) và cấu hình `skills` trỏ `factory/factory-skills` |
| 4 | Secrets: `~/.secrets/opencode.env`, `chmod 600`, source từ `~/.zshenv` | `printenv` có biến key |
| 5 | TMS: key + MCP `tms` trong config | `opencode mcp list` |
| 6 | Repo dự án: clone repo, có `AGENTS.md` | `ls <repo>/AGENTS.md` |
| 7 | Kiểm kit: `python3 <clone-kit>/scripts/kit-check.py` và `python3 <clone-kit>/factory/factory-scripts/factory-check.py --root <clone-kit>/factory` | cả hai exit 0 |
| 8 | Pilot `direct` trên repo mới | có phiên, có `artifact_root` |

## Changelog

| Date | Change |
|---|---|
| 2026-12-08 | Tạo file |
