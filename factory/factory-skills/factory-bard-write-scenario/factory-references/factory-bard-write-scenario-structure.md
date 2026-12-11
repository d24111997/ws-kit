# Tên file và cách xếp thư mục

> Reference của skill `factory-bard-write-scenario`. Đọc khi đặt tên file hoặc gom nhóm.

## Tên file

`SCN-{FEAT}-{NNN}-{GROUP}.md`

- `{FEAT}`: mã feature viết tắt, chữ hoa, không dấu. Ví dụ `CAND`, `ORDER`.
- `{NNN}`: ba chữ số, liên tục trong một feature. Ví dụ `001`, `002`.
- `{GROUP}`: tên nhóm action, UPPER_SNAKE_CASE. Ví dụ `CANDIDATE-DETAIL`, `PAYMENT`. Không đặt theo loại scenario.

## Xếp thư mục

- Chia thư mục con theo nhóm action.
- Nhóm có từ ba scenario trở lên  có thể tách thư mục riêng; ít hơn thì để chung thư mục gốc.
- Gom theo hành vi người dùng. Không tách main action và post-action sang thư mục khác.

## Frontmatter

| Field | Giá trị |
|---|---|
| `feature` | mã feature |
| `priority` | `critical` / `high` / `medium` / `low` |
| `type` | `happy-path` / `negative` / `edge-case` / `error-recovery` |
| `actor` | `guest` / `user` / `admin` / `system` |
| `status` | `draft` / `awaiting-approval` / `approved` |
| `tags` | feature + nhóm + `type` |

## Một file một scenario

- Mỗi file một scenario.
- Mặc định mỗi precondition khác nhau của cùng hành vi tạo một scenario riêng. Khi cùng hành vi có nhiều nhánh theo điều kiện trong một file, đặt heading `#### Nhánh` trước khối Given/When/Then của nhánh đó như mẫu.
- Không gộp nhiều action vào một file.
