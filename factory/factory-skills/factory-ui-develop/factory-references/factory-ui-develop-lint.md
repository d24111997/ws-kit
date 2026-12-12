# Lint

> **Tầng lint — tạm lưu, chờ chuyển chỗ.**
>
> File này không phải reference của skill. Skill `factory-ui-develop` chỉ giữ rule cho người đọc; luật nào máy kiểm được nằm ở tầng lint, và tầng đó dùng chung cho mọi skill chứ không riêng Factory.
>
> Nội dung đang nằm trong `factory-references/` của skill chỉ để không mất. Lượt review skill giao diện phải chuyển nó sang folder reference riêng của tầng lint; sau đó skill giữ đúng một dòng trỏ tới, không chép lại nội dung.

Dùng khi dựng hoặc chạy kiểm tự động cho giao diện.

## Nguyên tắc

Luật nào máy kiểm được thì giao cho máy và chạy mỗi lần sửa. Luật nào cần người thì ở các mục Checks của [Accessibility checklist](factory-ui-develop-accessibility-checklist.md), [Layout](factory-ui-develop-layout.md) và [UI state](factory-ui-develop-ui-state.md). Không kiểm tay thứ lint đã bắt, và không tin lint đã đủ.

## Máy bắt được gì

| Luật | Công cụ |
|---|---|
| `alt` của ảnh | axe `image-alt`, jsx-a11y `alt-text` |
| Nhãn gắn với ô nhập | axe `label`, jsx-a11y `label-has-associated-control` |
| Tên của nút và liên kết | axe `button-name`, `link-name` |
| Phần tử focus được nằm trong `aria-hidden` | axe `aria-hidden-focus` |
| Giá trị aria sai hoặc aria không được phép trên element đó | axe `aria-valid-attr-value`, `aria-allowed-attr` |
| Control lồng trong control | axe `nested-interactive` |
| Thứ bậc heading — best-practice của axe, không phải tiêu chí WCAG | axe `heading-order` |
| `lang` và `title` của trang | axe `html-has-lang`, `document-title` |
| Tương phản chữ | axe `color-contrast` |
| Ô tiêu đề của bảng | axe `td-headers-attr`, `th-has-data-cells` |
| `div` gắn xử lý bấm thay cho nút | jsx-a11y `no-static-element-interactions`, `click-events-have-key-events` |
| `tabindex` dương | jsx-a11y `tabindex-no-positive` |
| Xoá outline của focus | stylelint `declaration-property-value-disallowed-list` với `outline: none` |
| Mã màu thô | stylelint `color-no-hex`, `color-named` |
| Giá trị ngoài thang của token | stylelint `declaration-property-value-allowed-list`; plugin tailwind của eslint (tên luật đổi theo phiên bản, kiểm lại theo bản repo dùng) |
| Inline style và giá trị pixel | eslint `no-restricted-syntax`, cần cấu hình selector trong config — bật luật mà không có selector thì không bắt gì |
| Chuỗi hiển thị hardcode khi repo đã có i18n | `eslint-plugin-i18next` (`no-literal-string`) |
| File component quá dài | eslint `max-lines` |

## Cách chạy

- Lint: script lint của repo, thêm vào bước kiểm trước khi commit và CI.
- Audit trang đã dựng: `npx @axe-core/cli <url> --exit`, hoặc `npx pa11y <url>`. Cờ `--exit` làm lệnh trả mã lỗi khi có vi phạm.
- Xem trực tiếp: DevTools → Lighthouse → Accessibility; DevTools → Elements → Accessibility tree.

## Giới hạn của máy

Máy không trả lời được: thứ tự focus có hợp lý với mắt nhìn không; thông báo động có cắt lời đang đọc không; `alt` của ảnh có mô tả đúng nội dung không; component tự dựng có dùng được bằng bàn phím không; hộp thoại có trả focus về đúng chỗ đã mở nó không; nội dung đọc lên có hiểu được không; bố cục có theo mức quan trọng của thông tin không.

## Điều kiện của repo

Repo đã có công cụ thì chạy công cụ của repo, không cài thêm bộ thứ hai. Repo chưa có và Task chạm nhiều giao diện thì ghi đề xuất vào plan, không tự thêm dependency. Repo chưa bật công cụ nào thì các luật ở bảng trên chưa được kiểm ở đâu cả.
