# 07 — TMS (task store) — nối client

> Hướng dẫn dùng TMS — danh sách tool, đường vào, key, mã lỗi — đọc ở `GET https://<tms-host>/guide` (công khai, markdown).
> File này chỉ giữ phần thuộc về **máy khách**: khai MCP trong config, chỗ lưu key, một lệnh kiểm.

---

## 1. Vai trò

TMS giữ dữ kiện làm việc ngoài file: task (số `T-<n>`) · quyết định (`D-<n>`) · thread và cây comment. Số hiệu do store cấp; không đánh tay.

Hệ quả với agent: đọc tiến độ và quyết định bằng tool, ghi bằng tool — **không** sửa file để mô phỏng trạng thái task.

**Backlog · known issue · bug**: kit không đóng gói sẵn mô hình cho ba loại này (tag · khối nội dung); `references/task-templates.md` là bản nháp khung nội dung để dự án tự áp dụng nếu muốn.

## 2. Bắt buộc với project dùng TMS

Project nào dùng TMS thì phải có **một file luật cứng** nạp sẵn, và **một dòng trỏ guide** trong `AGENTS.md` của project. Ba việc:

1. Copy `docs/examples/tms/TMS_RULES.md` vào repo, đặt tên `TMS_RULES.md`. Đường dẫn tuỳ project (ví dụ `docs/general/TMS_RULES.md`, `.opencode/TMS_RULES.md`).
2. Khai trong `opencode.jsonc` của project — đoạn mẫu: `docs/examples/tms/opencode.jsonc`.

   ```jsonc
   "instructions": ["docs/general/TMS_RULES.md"]
   ```

3. Trong `AGENTS.md` của project, thêm **một mục** trỏ guide:

   ```
   ## Quy trình làm việc
   Dùng TMS — hướng dẫn ở GET https://<tms-host>/guide
   ```

Vì sao phải nạp sẵn thay vì để agent tự đọc guide: luật như "không tự đóng task" phải có hiệu lực **trước** lời gọi tool đầu tiên; guide nằm sau một lời gọi tool.

**Kit là nguồn chuẩn của file này.** Project copy nguyên bản từ `docs/examples/tms/TMS_RULES.md`; kit sửa khuôn thì project copy lại — file trong project là bản chạy, không phải bản gốc, không sửa cục bộ.

Vì sao file giữ ngắn: nó được chèn vào mọi phiên, kể cả phiên không liên quan TMS. Toàn văn quy trình ở guide, không ở file này.

**Không** đặt file này ở config global: global nạp vô điều kiện cho mọi phiên của mọi project, kể cả project không dùng TMS.

## 3. Khai trong config

Hình dạng block (ví dụ tham chiếu trong `docs/examples/opencode.jsonc`, §`mcp.servers`):

```jsonc
"tms": {
  "type": "remote",
  "url": "https://<tms-host>/write/mcp",
  "oauth": false,
  "headers": { "Authorization": "Bearer {file:~/.secrets/tms-api-key}" },
  "codemode": false
}
```

- `url` trỏ `/write/mcp` — đường ghi. Đường đọc SQL thô (nếu instance có) là một server riêng, xem guide.
- Key đọc bằng `{file:}` chứ không `{env:}`: opencode service có thể được macOS spawn không kèm env của shell, làm MCP nhận key rỗng rồi fail `Connection closed` (xem `docs/04-secrets.md` §2).
- `codemode: false` để tool hiện native đúng như skill mô tả.

## 4. Lưu key

```bash
mkdir -p ~/.secrets
printf '%s' '<key>' > ~/.secrets/tms-api-key
chmod 600 ~/.secrets/tms-api-key
```

Đường dẫn trong `{file:}` phải khớp chỗ lưu. Không đưa key qua chat, không commit vào repo.

Nhãn key nên đặt **đúng tên máy** (`macbook-pro`, `mac-mini`, …): nhãn là thứ duy nhất để chọn đúng key khi cần thu hồi.

## 5. Kiểm và lỗi thường gặp

```bash
KEY=$(cat ~/.secrets/tms-api-key)
curl -s -o /dev/null -w '%{http_code}\n' -X POST https://<tms-host>/write/mcp \
  -H "Authorization: Bearer $KEY" -H 'Content-Type: application/json' -d '{}'
```

| Mã | Nghĩa | Xử |
|---|---|---|
| `200` / `4xx` có JSON-RPC | Qua được cổng xác thực | Lỗi còn lại là của tool, đọc message |
| `401` | Thiếu header · key sai · key đã thu hồi | Kiểm `Authorization: Bearer <key>`; xem danh sách key còn hiệu lực, tạo key mới nếu mất |
| `404` | Sai đường | Đọc đường ghi ở guide; gọi đường đọc có tiền tố là 404 |
| `429` | Vượt rate limit | Giãn nhịp; hạn mức tính theo IP nên nhiều agent cùng máy dùng chung |

## 6. Không có instance

TMS là hạ tầng làm việc của workspace, không phải thành phần tuỳ chọn. Chưa có instance thì dựng theo mục "dựng máy mới" trong guide; đừng khai `url` giả để "cho đủ bộ" — agent sẽ thử, fail, rồi coi như task không đọc được.

Nếu chỉ dùng kit để dựng thử mà chưa muốn dựng TMS: bỏ các skill `discuss-*` khỏi thư mục skill, phần còn lại (agent · docs repo · plan · test) không phụ thuộc TMS.
