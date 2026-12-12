# Cài agent Factory vào thư mục project

> Bám tài liệu OpenCode chính thức: <https://opencode.ai/docs/agents>.
> Không ghi `~/.config/opencode`. Không mở phiên. Không chạy OpenCode.

## Vì sao cần bước này

OpenCode lấy system prompt của agent từ file Markdown trong thư mục agent, ví dụ `.opencode/agents/<id>.md` của project. Mục `agents` trong file cấu hình chỉ merge field như `model` và `permissions` theo ID. Một profile chỉ khai `model` **không** tạo prompt và **không** nạp 10 agent Factory. Phải cài file Markdown.

## Các bước

1. Chọn thư mục đích: thư mục project của Task, thường là worktree suy từ `repo` + `branch` của Task.
2. Tạo thư mục agent:

   ```bash
   mkdir -p <project>/.opencode/agents
   ```

3. Copy hoặc symlink 10 file `factory/factory-agents/factory-*.md` vào `.opencode/agents/`.
4. Dùng `factory-implementation/factory-opencode.jsonc` làm ví dụ `model` và `permissions`. Mảng `skills` chỉ trỏ `factory/factory-skills`.
5. Cài agent vào project và kiểm lại cấu trúc bằng script:

   ```bash
   python3 factory/factory-scripts/factory-install-agents.py \
     --package-root <absolute path to factory> \
     --target-dir <project> \
     --mode copy
   ```

6. Không ghi `~/.config/opencode`. Không mở phiên.

## Luật

- Agent ID lấy từ tên file: `factory-ori.md` cho `factory-ori`.
- Thân Markdown trở thành system prompt. Thân rỗng là lỗi.
- Frontmatter chỉ cần `description` và `mode`. Không khai `model`, `tools`, `prompt`, `maxSteps` trong file agent.
- `mode: primary` cho `factory-ori`, `factory-rei`, `factory-bard`, `factory-jack`.
- `mode: subagent` cho sáu agent chuyên gia còn lại.
- Không nạp đồng thời `skills/` của kit và `factory/factory-skills/`.
- `factory-install-agents.py` chép (hoặc symlink) 10 file agent vào `<project>/.opencode/agents/` — file trùng tên bị thay — rồi kiểm lại cấu trúc đã chép. Chạy script này là bước cài agent Factory vào project để OpenCode của project nhận diện; script không ghi vào cấu hình máy, không chạy phiên và không cấp quyền mới.
