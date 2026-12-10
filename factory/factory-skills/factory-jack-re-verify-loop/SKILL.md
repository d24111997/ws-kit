---
name: factory-jack-re-verify-loop
description: >-
  Vòng fix rồi re-verify giữa review và Developer: gom issue, resume đúng session, chạy song song REVIEW và SECURITY, giới hạn ba vòng rồi spawn mới.
  Dùng khi một report trả Fix Required hoặc khi cần quyết định qua phase tiếp theo.
---

# Skill: `factory-jack-re-verify-loop`

## Khi dùng

Dùng khi `factory-code-reviewer` hoặc `factory-security-auditor` trả Fix Required, hoặc khi cần quyết định có được qua phase tiếp theo.

## Vòng lặp

```text
report Fix Required
  → gom issue
  → resume factory-developer (đúng sessionID)
  → factory-developer fix và báo FIX DONE
  → resume cả hai reviewer trên cùng snapshot
  → PASS cả hai: qua phase
  → còn Fix Required: vòng tiếp
```

## Luật

1. Gom issue từ cả hai report trước khi fix. Không fix riêng từng bên.
2. Resume factory-developer bằng `sessionID` trong `factory-sessions.json`. Không spawn mới khi còn hạn.
3. REVIEW và SECURITY chạy song song. Cùng một snapshot code.
4. Không cho factory-developer sửa giữa khi một bên chưa xong.
5. Sau mỗi vòng, cập nhật `round` và `status` trong `factory-sessions.json`.
6. Ba vòng vẫn Fix Required thì spawn mới. Ghi lý do vào `notes`.
7. Spawn mới vẫn fail thì dừng, báo người làm.
8. Không qua phase khi chưa có PASS từ cả hai.
9. Không bỏ qua re-verify vì "fix nhỏ".
10. Security Critical hoặc High phải đổi kiến trúc thì dừng, báo người làm.

## Bằng chứng

- Mỗi vòng có report mới, tăng số.
- Test run ghi qua `factory-test-runs.py`.
- Mỗi vòng có số thứ tự riêng trong tên report.
