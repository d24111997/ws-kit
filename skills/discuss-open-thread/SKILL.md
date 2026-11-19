---
name: discuss-open-thread
description: Mở một cuộc thảo luận mới trên thread TMS — dựng khung comment (mở cuộc · phân tích · mỗi cụm một comment) và đặt câu hỏi thành comment con có phương án A/B/C/D. Use when starting a discussion about a task or a topic, when opening a new TMS thread, or when asked how to divide comments and questions.
---

# Skill: `discuss-open-thread`

> **Đường vào "mở cuộc"** của bộ máy thảo luận trên thread.
> Luật nội dung (cụm · phương án · đề xuất · cách chốt) lấy từ `DISCUSS_TEMPLATE.md` §1 và `TASK_SYSTEM.md` — hai file ở `08-task-system/` của vault dự án, chờ chuyển vào guide của TMS (`T-96`); guide đã có nội dung thì đọc ở đó, không đọc bản cũ.
> Skill này quy định **hình dạng thread**: bao nhiêu comment, comment nào chứa gì, câu hỏi đặt ở đâu.
> Bản file `discuss-<N>-t<n>.md` là dạng cũ; hai đường vào của nó là `discuss-continue-task` · `discuss-next-task`. Skill này chỉ dùng khi mở thread trên TMS.

## Nguyên tắc

1. **Một cuộc = một thread.** Thread chỉ giữ metadata (`title` · `tasks`); mọi phát ngôn là `comment`. Không có "thân thread".
2. **Cấu trúc là hệ quả của nội dung, không phải con số của mẫu.** Số comment cấp 1 = 2 comment không hỏi (mở cuộc · phân tích) + số nhánh quyết định cần hỏi. Không đặt đích "phải giống thread trước".
3. **Cụm = nhánh chủ đề** (`DISCUSS_TEMPLATE.md` §1 luật 7), không phải "một quyết định". Câu trong cùng cụm độc lập nhau: trả lời câu này không làm đổi phương án câu kia.
4. **Một câu hỏi = một việc phải trả lời.** Không gộp hai việc vào một câu.
5. **Không hỏi điều tự trả lời được.** Đọc mã · số liệu · task · quyết định cũ trước; phần trả lời được đưa vào comment Phân tích.
6. Agent **không** tự chốt, không tự đóng câu hỏi, không tự đóng thread, không tự đổi `status` task.

## Bước 0 — Nạp

Theo thứ tự, dừng khi đủ:

1. Task **từ store**: `task_get` cho mục tiêu · phạm vi · chủ đề còn mở · đầu ra — đọc theo mục, không kéo cả thân task; `decision_list` để biết đã chốt gì và **task này có quyết định nào của người làm đứng sau không**.
2. `DISCUSS_TEMPLATE.md` — luật cụm, dạng câu hỏi, checklist đóng cuộc.
3. Thread mẫu gần nhất: `thread_list` → `thread_get` **một** thread cùng loại. Đọc để biết **nhịp** (comment nào chứa gì), **không** lấy số comment làm đích.
4. Chỉ tư liệu task liệt kê, và chỉ phần chạm chủ đề đang hỏi. Kiểm bằng mã/số liệu những khẳng định sẽ dùng để đặt câu hỏi — câu hỏi dựng trên tiền đề sai sẽ phải bỏ ngay lượt sau.

Task chưa có trong store → dừng và báo người làm; không tự tạo task.

## Bước 1 — Chốt khung trước khi ghi

| Thành phần | Quy ước |
|---|---|
| `title` | `<T-n> — <chủ đề ngắn>: <vế 1>, <vế 2>, <vế 3>` — các vế là **việc**, không phải câu hỏi |
| `tasks` | đúng task đang bàn (`["T-91"]`); thread bàn chủ đề không thuộc task nào → bỏ trống, đừng gán bừa |
| `topic` | một cụm danh từ ngắn cho cả cuộc (`chặn phình tải`), khai trên câu hỏi — thread không có trường topic |
| comment cấp 1 | `## Mở cuộc` · `## Phân tích` · `## Cụm 1 — <nhánh>` · `## Cụm 2 — <nhánh>` … |
| câu hỏi | comment con `kind=question` của comment cụm; thân bắt đầu bằng chính câu hỏi, **không** viết nhãn số (panel tự đánh `Câu <cụm>.<số>`) |

Ra nháp danh sách cụm trước khi ghi, ba dòng: cụm nào · câu nào · đề xuất gì. Chưa nháp được thì chưa mở thread.

## Bước 2 — Tạo thread

`thread_create(title, tasks)` → nhận `ref: "TH-<n>"`.

## Bước 3 — Comment 1: `## Mở cuộc`

Năm dòng, **không** câu hỏi:

- **Bàn:** một hai câu — thread này bàn cái gì, chạm module/hành vi nào.
- **Phạm vi:** các nhánh sẽ bàn, đếm được ("bốn nhánh — …"); nói rõ cái gì không có nhánh riêng.
- **Đã biết:** dữ kiện đã kiểm — số liệu production · hành vi hiện tại · đường code.
- **Chưa biết:** đúng những gì cần người làm quyết.
- **Ngoài phạm vi:** việc biết là có nhưng không bàn ở thread này.

Hai điều phải nói nếu đúng: task **không có quyết định nào đứng sau** (agent tự mở từ audit/nợ), và **mô tả trong task lệch với mã** nếu đọc ra như vậy.

## Bước 4 — Comment 2: `## Phân tích`

Những gì tự trả lời được, mỗi ý một gạch đầu dòng: quy mô thật · rủi ro đang cháy hay tiềm ẩn · giá phải trả từng hướng · chỗ mô tả task lệch với mã.

Comment này **không** có câu hỏi. Phân tích dài hơn ~10 dòng mà thuộc một câu cụ thể thì chuyển vào câu đó.

## Bước 5 — Mỗi cụm một comment

```
## Cụm <N> — <nhánh quyết định>
<1–3 dòng dữ kiện riêng của nhánh, không lặp lại Mở cuộc>
  └ question: <câu hỏi — dòng đầu của thân>
      thân: hệ quả từng phương án + "**Đề xuất:** <A|B|C> — <lý do ngắn>"
      options: ["A — …", "B — …", "C — …", "D — ý khác"]
      topic: <chủ đề cuộc>    task: <T-n>
```

- Comment cụm là `kind=comment`; câu hỏi là `comment_create(kind="question", parent=<id cụm>, …)`.
- **Câu hỏi chỉ có một nhãn: `Câu <cụm>.<số>`, do panel suy từ cây.** Cụm = comment cấp 1 có ít nhất một câu hỏi con, đánh số 1..N theo `id`; câu hỏi là con trực tiếp của cụm, đánh số 1..k trong cụm.
- **Không có số thứ tự câu hỏi nào khác.** Không đánh số tuần tự toàn thread, không viết nhãn vào thân câu hỏi. Mọi chỗ nhắc tới một câu hỏi — chat · `decision_record.source` · `Đầu ra` của task — viết theo cụm: `Câu 4.2`.
- `options` là mảng ngắn, mỗi phần tử một dòng ở panel; phương án cuối luôn có "ý khác".
- **Đề xuất phải có**, kèm lý do một câu. Câu không kèm đề xuất là câu chưa viết xong.
- Câu hỏi phạm vi ("task này có đáng tồn tại", "cắt gì") là **Cụm 1** — không có "cụm 0", không nhét vào Mở cuộc.

## Bước 6 — Kiểm và báo

`thread_get` lại: đếm comment cấp 1 · số câu hỏi · `questions_open`. Báo chat 3–5 dòng: thread nào · mấy comment · mấy câu · chủ đề · task. Không chép nội dung thread vào chat.

## Bước 7 — Sau khi người làm trả lời

Luật đầy đủ ở skill `discuss-task` Bước 4. Tóm tắt cho thread:

| Người làm | Agent |
|---|---|
| Chọn phương án / nêu giá trị | `decision_record` kèm `thread` + `thread_offset` → `comment_set_status(<id>, "answered")` → một comment con ngắn "Đã chốt `T-n/D-k`" |
| Hỏi ngược | Trả lời bằng comment con của chính câu đó; **không** chốt, câu vẫn `open` |
| Nhận xét / ghi chú | Ghi nhận; không suy ra phương án |
| Làm lộ tiền đề sai của câu hỏi | `comment_set_status(<id>, "dropped")` + comment con nói rõ vì sao bỏ; cần thì mở câu hẹp hơn |
| Comment cấp 1 ngoài câu hỏi | Trả lời, phân loại: chủ đề mới hay chỉ là ghi chú |

## Ánh xạ khung file → thread

| File (`DISCUSS_TEMPLATE.md` §3) | Thread |
|---|---|
| header (Ngày · Task · Chủ đề · Mục tiêu · File trước) | `title` · `tasks` · `topic` |
| §1 Bối cảnh đã nạp | comment `## Mở cuộc` |
| §2 Phản hồi của người làm | — (đã nằm trong comment trả lời; không chép lại) |
| §3 Phân tích kỹ thuật | comment `## Phân tích` |
| §4..n Cụm | mỗi cụm một comment cấp 1 |
| `### Ghi nhận Qx.y` | `decision_record` + `comment_set_status` — **không** phải comment |
| §6 Bảng trỏ quyết định | — (store giữ liên kết) |
| §7 Ghi chú kỹ thuật | — (không có) |
| §8 Câu hỏi mở | câu `status=open` |
| §9 Kết luận | comment cuối, khi đóng cuộc |

## Không được

- Bịa quy ước rồi gọi đó là luật. Không có luật nào về **số comment**; không có "cụm 0"; không có "một comment = một quyết định".
- Noi số comment của thread mẫu ("cho khớp TH-4") — con số đó là kết quả của một nội dung khác.
- Viết nhãn `N.k` vào thân câu hỏi — panel đánh số từ cây; nhãn trong thân là nguồn số thứ hai.
- Đánh số câu hỏi bằng số tuần tự toàn thread — nhãn duy nhất là `Câu <cụm>.<số>`.
- Đặt câu hỏi trong comment `## Mở cuộc` hoặc `## Phân tích`.
- Thêm mục "ghi chú kỹ thuật", comment tổng hợp mỗi lượt, hay comment "Ghi nhận".
- Gộp hai việc vào một câu; tách một nhánh thành hai câu phụ thuộc nhau.
- Chép nội dung quyết định vào thread; quyết định chỉ nằm ở task.
- Tự đổi `status` task, tự đóng thread, tự trả lời thay người làm.
- Đoán chữ ký tool. `comment_create` là đường ghi duy nhất của thread; nếu tool list của phiên không có nó (phiên còn `thread_append` = danh sách cũ) thì gọi thẳng endpoint `/write/mcp` bằng key trong `~/.secrets/tms-api-key`, hoặc mở phiên mới — đừng đoán tham số.

## Ví dụ — hình dạng một thread đã dựng

```
TH-5  "T-91 — chặn phình tải trên thread: trần đường đọc, mốc thời gian, đường ghi MCP"
├─ ## Mở cuộc      (5 dòng: Bàn · Phạm vi · Đã biết · Chưa biết · Ngoài phạm vi)
├─ ## Phân tích    (6 gạch đầu dòng, không câu hỏi)
├─ ## Cụm 1 — phạm vi                     └ Q 1.1   A/B/C/D
├─ ## Cụm 2 — đặt trần                    ├ Q 2.1   A/B/C
│                                         └ Q 2.2   A/B
├─ ## Cụm 3 — mốc thời gian (G1)          └ Q 3.1   A/B/C
└─ ## Cụm 4 — đường ghi MCP (G2 · R1)     └ Q 4.1   A/B/C
```

6 comment cấp 1 · 5 câu hỏi · 4 cụm. Các con số rơi ra từ nội dung: hai comment không hỏi + bốn nhánh cần quyết. Panel hiện nhãn `Câu 1.1` … `Câu 4.1` suy từ cây này — thân câu không mang nhãn.
