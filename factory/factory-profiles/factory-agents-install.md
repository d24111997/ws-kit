# Cài agent Factory vào một stage root

> **Phạm vi: cài đặt của bản đang chạy — không sửa ở T-271. Xử lý ở T-270.**

> Bám tài liệu OpenCode chính thức: <https://opencode.ai/docs/agents>.
> Không ghi `~/.config/opencode`. Không mở phiên. Không chạy OpenCode.

## Vì sao cần bước này

OpenCode lấy system prompt của agent từ file Markdown trong thư mục agent, ví dụ `.opencode/agents/<id>.md` của project. Mục `agents` trong file cấu hình chỉ merge field như `model` và `permissions` theo ID. Một profile chỉ khai `model` **không** tạo prompt và **không** nạp 10 agent Factory. Phải cài file Markdown.

## Các bước

1. Tạo stage root tạm: `<stage>/project`.
2. Tạo thư mục agent:

   ```bash
   mkdir -p <stage>/project/.opencode/agents
   ```

3. Copy hoặc symlink 10 file `factory/factory-agents/factory-*.md` vào `.opencode/agents/`.
4. Dùng `factory/factory-profiles/factory-opencode.jsonc` làm ví dụ `model` và `permissions`. Mảng `skills` chỉ trỏ `factory/factory-skills`.
5. Kiểm cấu trúc staged bằng script tĩnh:

   ```bash
   python3 factory/factory-scripts/factory-install-check.py \
     --package-root <absolute path to factory> \
     --stage-dir <stage> \
     --mode copy
   ```

6. Không ghi `~/.config/opencode`. Không mở phiên.

## Luật

- Agent ID lấy từ tên file: `factory-ori.md` cho `factory-ori`.
- Thân Markdown trở thành system prompt. Thân rỗng là lỗi.
- Frontmatter chỉ cần `description` và `mode`. Không khai `model`, `tools`, `prompt`, `maxSteps` trong file agent.
- `mode: primary` cho `factory-ori`, `factory-rei`, `factory-bard`, `factory-jack`.
- `mode: subagent` cho sáu vai còn lại.
- Không nạp đồng thời `skills/` của kit và `factory/factory-skills/`.
- `factory-install-check.py` chỉ kiểm cấu trúc staged; script không chạy phiên và không cấp quyền mới.
