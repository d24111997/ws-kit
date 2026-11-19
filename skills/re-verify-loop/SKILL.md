---
name: re-verify-loop
description: Vòng fix → re-verify giữa phase review và Developer — gom issue, resume đúng session, chạy song song REVIEW + SECURITY, giới hạn 3 rounds rồi fresh spawn. Dùng khi một report trả về Fix Required hoặc khi cần quyết định có được qua phase tiếp theo không.
---

# Skill: `re-verify-loop`

## Re-verify Gate Rule

> **🔴 LUẬT BẮT BUỘC cho mọi phase review (IMPL-REVIEW, QA, REVIEW + SECURITY)**

### Quy trình chuẩn

```
Nhận report → có issue → Jack gom issues
  → RESUME Developer (session_id cũ): "Fix issues A, B, C"
  → Developer fix → test pass → báo Jack
  → RESUME subagent review (session_id cũ): "Verify these changes"
  → Subagent trả về: PASS / Fix Required / Minor Only
    • PASS → qua phase tiếp theo
    • Fix Required → quay lại (tối đa 3 rounds)
    • Minor Only → Jack quyết định: fix hoặc chấp nhận
```

### Song song mode (REVIEW + SECURITY)

```
Nhận 2 report (code-review + security-audit, cùng 1 snapshot code)
  → Jack gom + loại trùng findings (cùng vấn đề chỉ xử lý 1 lần)
  → RESUME Developer (session_id cũ): "Fix issues: [list từ 2 report]"
  → Developer fix → test pass → báo Jack
  → RESUME cả 2 subagent (code-reviewer + security-auditor) song song: "Verify these changes"
  → Cả 2 PASS → qua VERIFY; còn Fix Required → quay lại (tối đa 3 rounds)
```

🔴 Luật snapshot: cả 2 subagent phải đọc CÙNG 1 trạng thái code — không chạy Developer fix xen giữa khi 1 bên chưa xong.
🔴 Luật một lần chạy: cả 2 gọi `registry check` trước mỗi lần chạy test; cùng một mã thì **người thứ hai bỏ qua** (đọc `test.runs` + code), không chạy lại full suite. Chỉ chạy lại khi có fix làm mã đổi, hoặc mục trước `fail`.

### Nghiêm cấm

- 🚫 **KHÔNG được tự động qua phase sau khi fix mà chưa có re-verify PASS**
- 🚫 **KHÔNG được bỏ qua re-verify với lý do "fix nhỏ quá không cần review lại"**
- 🚫 **KHÔNG được Jack tự sửa lỗi thay vì giao cho Developer** (trừ typo/rename/format cực nhỏ — nhưng vẫn phải chạy test verify)

### Round limit & Manual Intervention

- Tối đa **3 resume rounds** cho mỗi subagent review
- Nếu hết 3 rounds vẫn Fix Required → **force spawn mới** subagent đó (fresh context)
- Nếu fresh spawn vẫn Fix Required → **báo user:**
  ```
  "Đã qua 3 vòng fix + 1 vòng fresh review mà vẫn Fix Required.
   Có thể plan/spec cần xem lại. Bạn kiểm tra giúp."
  ```
  → Jack không tự quyết định bỏ qua gate.

---
