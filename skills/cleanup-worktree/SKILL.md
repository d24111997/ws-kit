---
name: cleanup-worktree
description: Dọn worktree của một branch đã xong việc — xoá git metadata và thư mục, giữ nguyên branch và artifact. Dùng khi người làm nói "dọn worktree <branch>" hoặc "cleanup worktree".
---

# Skill: `cleanup-worktree`

Người làm nói: **"Jack, dọn worktree `<branch>`"** hoặc **"Jack, cleanup worktree `<branch>`"**.

1. Xác định branch name từ câu nói.
2. Tìm worktree path: `git worktree list`.
3. `git worktree remove <path>` — dọn git metadata.
4. `rm -rf <path>` — xoá thư mục.
5. Báo: "Đã dọn worktree `<branch>`."

**Lưu ý:**

- Branch vẫn còn trên git sau cleanup. Muốn xoá branch thì phải nói riêng.
- Worktree còn file chưa commit → `git worktree remove` từ chối. Báo rõ file nào, **không** dùng `--force` khi chưa hỏi người làm.
- Chỉ dọn worktree, **không** đụng artifact của task (`plan.md`, `impl-review-*`, `subagent-registry.json`).
- Không suy ra branch từ "task gần nhất" — không rõ branch thì hỏi.
