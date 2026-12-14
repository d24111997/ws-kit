---
name: factory-security-auditor-audit
description: >-
  Audit bảo mật cho thay đổi theo `plan.md` và Task do Factory Jack giao, phân loại severity và ghi `security-audit-N.md`.
  Dùng khi Factory Security Auditor audit trong phiên Factory Jack.
---

# Skill: `factory-security-auditor-audit`

## When to use

- Factory Jack giao Factory Security Auditor audit bảo mật theo artifact `plan.md` của Task do Jack đưa.
- Cần tạo `security-audit-N.md` theo mẫu trong skill này.

## Input

- Mã Task do Factory Jack đưa trong prompt.
- Artifact `plan.md` của Task hoặc snapshot do Jack đưa.
- Phần liên quan của Task nằm trong `input`.
- Các artifact `security-audit-N.md` của Task trước nếu re-verify.

## Output

- Artifact `security-audit-N.md` của Task theo [Mẫu security audit](assets/security-audit-template.md).

## How it works

1. **Nạp context.** Sang bước sau khi đã đọc lớp nền của repo.
   - **Nạp skill `factory-subagent-load-context`.**
     - Dùng skill `factory-subagent-load-context` để đọc lớp nền của repo.
2. **Audit.** Sang bước sau khi đã audit xong và đã phân loại severity cho từng finding.
   - **Đọc Security checklist.**
     - Đọc [Security checklist](../factory-code-review-and-quality/factory-references/factory-code-review-security-checklist.md).
   - **Phân loại severity.** Phân loại severity theo bảng dưới:

| Mức | Tiêu chí | Hành động |
|---|---|---|
| Critical | Khai thác từ xa, rò dữ liệu hoặc chiếm toàn bộ | Sửa ngay, chặn release |
| High | Khai thác có điều kiện, lộ dữ liệu lớn | Sửa trước release |
| Medium | Tác động hạn chế hoặc cần đăng nhập | Sửa trong sprint |
| Low | Rủi ro lý thuyết hoặc defense-in-depth | Lên lịch sprint sau |
| Info | Khuyến nghị, chưa có rủi ro hiện tại | Cân nhắc |

   - **Viết kịch bản khai thác cho finding Critical và High.**
     - Critical hoặc High phải có kịch bản khai thác.
3. **Viết report.**
   - **Ghi artifact `security-audit-N.md` của Task qua Artifact Store theo mẫu.**
     - Ghi artifact `security-audit-N.md` của Task qua Artifact Store theo [Mẫu security audit](assets/security-audit-template.md). N là số kế tiếp sau các report cùng tiền tố; tăng số khi re-verify, không ghi đè.

## Don'ts

- Không sửa file source.
- Không đề xuất tắt kiểm soát bảo mật.

## Rules

- Chỉ ghi report.
- Ghi report tăng số khi re-verify, không ghi đè.

## Stop and escalate

- Dừng và báo Factory Jack khi không đủ dữ liệu để phân loại một finding.

## Verification

Sau khi audit, tự kiểm tra:
- [ ] Tập trung lỗ hổng khai thác được, không chỉ rủi ro lý thuyết.
- [ ] Mỗi finding phải có đề xuất cụ thể.
- [ ] Critical hoặc High phải có kịch bản khai thác.
- [ ] Ghi nhận thực hành tốt.
- [ ] Dùng OWASP Top 10 làm baseline.
- [ ] Kiểm dependency có CVE đã biết.
- [ ] Không chạy lại để "xác minh độc lập". Chỉ chạy lại khi mã đã đổi hoặc kết quả ghi nhận trước đó là lỗi.
