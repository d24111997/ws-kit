# Global AGENTS.md — opencode

> Hướng dẫn chung áp dụng cho mọi project trên máy này. Thêm quy ước của bạn tại đây.

## Docs repo & repos — nguồn sự thật duy nhất

> Agent · command · skill **KHÔNG hardcode đường dẫn**. Cần path thì trỏ về bảng này; chưa chắc thì đọc lại, không đoán.

| Tên | Path | Dùng cho |
|---|---|---|
| `docs repo` | `<ĐIỀN: đường dẫn docs repo>` | docs dự án, specs, test plan, scenario |
| `BE` | `<ĐIỀN: path repo backend>` | source backend |
| `FE` | `<ĐIỀN: path repo frontend>` | source frontend |

Quy ước:

- "docs repo" trong agent/skill = docs repo của dự án đang làm; tên folder do dự án đặt (`inngo-vault`, `hris-docs`…).
- Truy cập docs repo bằng **filesystem path**.
- Đường dẫn con trong docs repo giữ **tương đối** với root (`plans/<task>/...`, `<khu-vực-testing>/{feature}/...`), không ghép thành path tuyệt đối trong prompt.
- Khu vực test docs lấy theo `AGENTS.md` của docs repo (mục Cấu trúc / Documentation Map); repo chưa khai → hỏi người làm.
- Repo source: dùng tên trong bảng (`BE`, `FE`), không viết path tuyệt đối.

<!--
TÙY CHỌN — rtk instructions:
opencode v2 KHÔNG tự thêm block hướng dẫn rtk vào file này.
Muốn LLM chủ động dùng rtk → copy block "rtk instructions" từ docs/02-headroom.md
(rất khuyến khích: giúp tiết kiệm token 60–90% cho mọi lệnh shell).
-->
