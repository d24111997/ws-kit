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
| 4 | Factory: cài 10 file agent vào project hoặc máy và dùng profile mẫu theo [`factory-implementation/factory-agents-install.md`](../factory-implementation/factory-agents-install.md) | `ls .opencode/agents/factory-ori.md` (hoặc `~/.config/opencode/agents/factory-ori.md`) và cấu hình `skills` trỏ `factory/factory-skills` |
| 5 | Secrets: `~/.secrets/opencode.env`, `chmod 600`, source từ `~/.zshenv` | `printenv` có biến key |
| 6 | TMS: key + MCP `tms` trong config | `opencode mcp list` |
| 7 | Repo dự án: clone repo, có `AGENTS.md` | `ls <repo>/AGENTS.md` |
| 8 | Kiểm kit: `python3 <clone-kit>/scripts/kit-check.py` | exit 0 |

## Changelog

| Date | Change |
|---|---|
| 2026-12-12 | Bỏ bước pilot/`artifact_root` của mô hình cũ; bước Factory trỏ về `factory-implementation/` |
| 2026-12-08 | Tạo file |
