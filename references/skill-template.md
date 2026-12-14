# Mẫu viết skill — Workspace Kit

> Tài liệu khung để viết skill mới.
> Tài liệu ghi chuẩn chung Agent Skills, không phải luật của một platform.
> Platform đích khác nhau ở chỗ đặt thư mục skill. Cấu trúc bên trong thư mục skill dùng chung một hình.

Căn cứ đối chiếu ngày 2026-12-11:

- Specification của Agent Skills (agentskills.io).
- Tài liệu Agent skills của Google Antigravity.
- Bộ `skills/` và `scripts/kit-check.py` của ws-kit.

Skill khác agent. Mẫu agent nằm ở `references/agent-template.md` cùng thư mục. File agent định nghĩa một vai chạy việc, có mode, model và permissions. Skill là một gói chỉ dẫn tái dùng, được nạp khi việc khớp. Skill không khai mode hay model trong frontmatter.

## 1. Nguyên tắc chung

- Một skill là một thư mục. Thư mục chứa một file `SKILL.md`.
- `SKILL.md` là file bắt buộc duy nhất. Thư mục còn lại là tùy chọn.
- Thư mục rỗng không có giá trị. Chỉ tạo thư mục tùy chọn khi trong đó có nội dung thật.
- Runtime nạp skill theo ba tầng (progressive disclosure).
- Tầng một là metadata: `name` và `description`. Tầng này luôn nằm trong ngữ cảnh.
- Tầng hai là thân bài `SKILL.md`. Tầng này được nạp khi agent quyết định dùng skill.
- Tầng ba là file trong thư mục phụ. Tầng này được nạp khi agent cần tới.
- Mỗi skill làm một việc. Skill ôm nhiều việc sẽ kích hoạt sai và khó kiểm.
- `SKILL.md` giữ phần lõi agent cần ngay khi bắt đầu việc.
- Chi tiết dài chuyển ra `references/`. Logic lặp lại chuyển vào `scripts/`. Khuôn có sẵn chuyển vào `assets/`.
- Agent cần biết luôn có skill nào. Agent đọc thân bài và file phụ chỉ khi việc khớp.

## 2. Cấu trúc thư mục chuẩn

```text
<tên-skill>/
├── SKILL.md       # bắt buộc: metadata + chỉ dẫn lõi
├── references/    # tùy chọn: tài liệu để đọc khi cần
├── scripts/       # tùy chọn: mã chạy được
├── assets/        # tùy chọn: khuôn và vật liệu để tạo sản phẩm
└── examples/      # tùy chọn: cặp đầu vào và đầu ra đúng mẫu
```

Thư mục `resources/` xuất hiện trong tài liệu Antigravity. Thư mục đó cùng vai trò với `assets/` (§3.5). Một skill chỉ chọn một trong hai tên theo platform đích chính. Không duy trì hai thư mục cùng vai trò trong một skill.

## 3. Vai trò của từng thư mục

### 3.1 `SKILL.md` — phần lõi của skill

- File này chứa frontmatter (§4) và thân bài (§5).
- Agent đọc toàn bộ file khi skill được kích hoạt.
- Giữ file dưới 500 dòng. Spec khuyến nghị giới hạn này cho mọi client.
- Nội dung thừa chuyển ra thư mục phụ. Liên kết tới file phụ ngay tại bước cần đọc file đó.
- Mỗi liên kết ghi rõ điều kiện đọc. Ví dụ: "Cần bảng mã lỗi thì đọc `references/api-tables.md`".

### 3.2 `references/` — để đọc

Mục đích của `references/` là cung cấp kiến thức nền cho agent. Agent đọc file trong thư mục này để hiểu trước khi làm. Nội dung trong thư mục này đi vào ngữ cảnh khi agent mở file. Nội dung đó tốn token.

Để trong `references/`:

- Bảng tra cứu: field của API, mã lỗi, hằng số, quy tắc đặt tên.
- Quy tắc nghiệp vụ dài và lý do của quy tắc.
- Bản mô tả schema bằng lời.
- Thuật ngữ của miền và cách dùng thuật ngữ.
- Trường hợp biên (edge case) chi tiết.
- Quy trình phụ ít khi dùng.

Định dạng thường dùng là Markdown. Mỗi file giữ một chủ đề. File ngắn và tập trung giúp agent chỉ nạp phần cần. Đặt tên file theo nội dung. Ví dụ: `references/api-tables.md`, `references/domain-rules.md`.

Không để trong `references/`:

- Script. Script thuộc `scripts/`.
- Khuôn để điền và copy. Khuôn thuộc `assets/`.
- Secret và thông tin đăng nhập. Secret không thuộc bất kỳ thư mục nào của skill (§3.7).

### 3.3 `scripts/` — để chạy

Mục đích của `scripts/` là thực thi một thao tác xác định. Agent chạy script thay vì đọc mã nguồn của script. Script làm phần việc cơ học và lặp lại. Nội dung mô tả việc của script nằm trong `SKILL.md`.

Để trong `scripts/`:

- Bộ trích xuất, chuyển đổi và kiểm tra dữ liệu.
- Lệnh truy vấn chỉ-đọc (read-only).
- Generator sinh file theo khuôn cố định.

Một script đạt chuẩn khi thỏa các điều kiện sau:

- Script tự chứa, hoặc ghi rõ phụ thuộc ngay trong tài liệu của script.
- Script có `--help` dùng được. Agent chạy `--help` trước lần chạy đầu.
- Script báo lỗi rõ ràng và thoát với mã khác không khi lỗi.
- Script xử lý đầu vào biên một cách chủ động.

Không để trong `scripts/`:

- Secret dạng chữ cứng (hardcode).
- Logic chỉ tồn tại trong mã nguồn. `SKILL.md` phải mô tả việc script làm và kết quả script trả.
- Lệnh ghi phá hủy không có xác nhận. Việc nguy hiểm cần bước xác nhận riêng trong quy trình.

Ngôn ngữ của script tùy platform đích. Python, Bash và JavaScript là lựa chọn thường gặp.

### 3.4 `assets/` — để lấy làm khuôn

Mục đích của `assets/` là cung cấp vật liệu để tạo sản phẩm. Agent lấy file trong thư mục này làm khuôn, điền vào khuôn, hoặc biến đổi khuôn thành đầu ra. Agent không cần đọc file trong thư mục này như một chỉ dẫn. Phần giải thích cách điền khuôn thuộc `SKILL.md` hoặc `references/`.

Để trong `assets/`:

- File template để điền: báo cáo, email, văn bản, trang.
- Bộ khung code hoặc config để sao chép rồi sửa tiếp.
- Schema máy đọc được: JSON Schema, schema YAML.
- Dữ liệu tra cứu dạng bảng: CSV, JSON tĩnh.
- Hình ảnh, biểu mẫu và tài nguyên tĩnh khác.

Ví dụ tên file: `assets/report-template.md`, `assets/payload.schema.json`, `assets/email-template.html`.

Một file đạt chuẩn khi thỏa các điều kiện sau:

- Điền xong thì dùng trực tiếp được. File không bắt người đọc đoán phần phải đổi.
- Phần phải điền được đánh dấu rõ. Ví dụ: `<tên-trường>`.
- File tĩnh không chứa secret và không chứa dữ liệu riêng của một máy.

Không để trong `assets/`:

- Bài giải thích dài. Bài giải thích thuộc `references/`.
- Script. Script thuộc `scripts/`.

### 3.5 `examples/` và `resources/` — tên theo Antigravity

Tài liệu Antigravity liệt kê năm mục trong thư mục skill: `SKILL.md`, `references/`, `scripts/`, `examples/` và `resources/`. Specification của Agent Skills liệt kê ba thư mục tùy chọn: `scripts/`, `references/` và `assets/`. Hai cách liệt kê khác nhau ở tên của một thư mục.

- `resources/` của Antigravity cùng vai trò với `assets/` của specification. Cả hai đều chứa template, schema và dữ liệu để tạo sản phẩm.
- `examples/` của Antigravity chứa cách làm mẫu. Ví dụ chạy tốt gồm cặp đầu vào và đầu ra.

Cách chọn tên:

| Platform đích chính | Tên thư mục khuôn và vật liệu |
|---|---|
| Nhiều client theo specification | `assets/` |
| Antigravity | `resources/` |
| Chưa rõ platform đích | `assets/`, vì spec là chuẩn chung |

Skill chọn một tên trong hai tên trên. Không tạo cả `assets/` lẫn `resources/` cho cùng nội dung. Nội dung trùng lặp làm người viết không biết sửa bản nào.

`examples/` chứa hai loại nội dung. Loại thứ nhất là cặp chỉ dẫn và kết quả mẫu. Agent đọc loại này để bắt chước định dạng. Loại thứ hai là file mẫu để sao chép làm điểm bắt đầu. File loại thứ hai thuộc `assets/` (hay `resources/`).

Ví dụ đặt `examples/`:

- `examples/input-1.md`: đầu vào mẫu.
- `examples/output-1.md`: đầu ra đúng mẫu của đầu vào trên.

Ví dụ nên có đầu vào và đầu ra đi cùng nhau. Ví dụ chỉ có đầu ra không đủ để bắt chước bước xử lý.

### 3.6 Phân biệt `references/` và `assets/`

`references/` và `assets/` là hai vai trò khác nhau. Người viết phân loại file bằng ba câu hỏi:

1. Agent có cần đọc và hiểu nội dung này trước khi làm không? Câu trả lời có thì file thuộc `references/`.
2. Agent có lấy nội dung này làm khuôn để điền, sao chép hoặc đưa vào sản phẩm không? Câu trả lời có thì file thuộc `assets/`.
3. Agent có chạy nội dung này để tính, trích xuất hoặc chuyển đổi không? Câu trả lời có thì file thuộc `scripts/`.

| Tiêu chí | `references/` | `assets/` (Antigravity: `resources/`) |
|---|---|---|
| Vai trò | Đọc để hiểu | Lấy để làm ra sản phẩm |
| Đi vào ngữ cảnh | Có, khi agent mở đọc | Thường không, agent điền hoặc sao chép file |
| Định dạng điển hình | Markdown: bảng tra, quy tắc, bản mô tả | File mẫu, schema máy đọc, CSV, hình ảnh |
| Ví dụ | `references/api-tables.md` | `assets/report-template.md` |
| Câu hỏi kiểm | Agent đọc xong có hiểu việc hơn không? | Điền xong thì file dùng trực tiếp được không? |

Ví dụ phân loại:

| Nội dung | Đặt ở | Lý do |
|---|---|---|
| Bảng mã lỗi và ý nghĩa của API | `references/` | Agent đọc để chọn cách xử lý |
| File mẫu báo cáo tuần | `assets/` | Agent điền vào khuôn để tạo báo cáo |
| JSON Schema của payload | `assets/` | Máy dùng schema để kiểm payload |
| Bài giải thích từng field của payload | `references/` | Agent đọc bài để hiểu field |
| Script trích xuất chữ từ PDF | `scripts/` | Agent chạy script để lấy chữ |

Một đối tượng có thể tách thành hai file. Schema đặt ở `assets/`. Bài giải thích schema đặt ở `references/`. `SKILL.md` liên kết cả hai file tại đúng bước dùng.

Quy tắc chốt: phần giải thích đi với `references/`. Vật liệu đi với `assets/`. Thao tác đi với `scripts/`.

### 3.7 Tên `assets/` và quyền truy cập (access)

`assets/` đọc là "tài nguyên đi kèm". `assets/` không phải "quyền truy cập". Hai khái niệm này không liên quan.

Skill không tự cấp quyền truy cập. Thư mục skill không chứa quyền truy cập.

- Secret như API key, token và mật khẩu nằm ngoài thư mục skill. Secret nằm ở biến môi trường hoặc kho secret của máy. Platform nạp giá trị bằng cơ chế `{env:VAR}` hay `{file:path}` tùy cấu hình.
- Quyền dùng tool nằm ở cấu hình agent và cấu hình platform. Ví dụ: permissions của agent trong OpenCode.
- Trường `allowed-tools` của specification là thử nghiệm. Hỗ trợ trường này khác nhau theo client. Không dùng `allowed-tools` làm khóa an ninh duy nhất.
- Skill cần quyền tới API hay cơ sở dữ liệu thì skill ghi điều kiện tiền đề trong `SKILL.md`. Script của skill dùng kết nối và thông tin đăng nhập đã được máy cấp. Script không tự chứa thông tin đăng nhập.

Đặt thư mục tên `access/` trong skill là sai vai trò. Thư mục đó không có nội dung hợp lệ theo chuẩn này.

## 4. Frontmatter chuẩn

`SKILL.md` mở đầu bằng khối YAML frontmatter. Khối này nằm trước dấu `---` thứ hai. Runtime chỉ đọc khối này ở tầng khám phá. `description` quyết định skill có được kích hoạt hay không.

| Field | Bắt buộc theo spec | Quy tắc |
|---|---|---|
| `name` | Có | 1–64 ký tự. Chỉ chữ thường, số và dấu gạch ngang. Không bắt đầu hay kết thúc bằng dấu gạch ngang. Không chứa hai dấu gạch ngang liên tiếp. Phải trùng tên thư mục cha |
| `description` | Có | 1–1024 ký tự. Nói skill làm gì và khi nào dùng skill. Kèm từ khóa của việc |
| `license` | Không | Tên license, hoặc tên file license đi kèm |
| `compatibility` | Không | Tối đa 500 ký tự. Chỉ ghi khi skill có yêu cầu môi trường riêng |
| `metadata` | Không | Bảng khóa và giá trị dạng chuỗi. Dùng cho thông tin phụ tùy client |
| `allowed-tools` | Không | Danh sách tool được phép dùng trước. Trường thử nghiệm, hỗ trợ khác nhau theo client |

Ví dụ tên đúng: `code-review`, `pdf-processing`, `data-analysis`.

Ví dụ tên sai:

- `PDF-Processing` — có chữ hoa.
- `-pdf` — bắt đầu bằng dấu gạch ngang.
- `pdf--processing` — có hai dấu gạch ngang liên tiếp.
- Tên khác tên thư mục — hai tên không khớp nhau.

Tài liệu Antigravity coi `name` là tùy chọn. Thiếu `name` thì runtime lấy tên thư mục. Skill viết để dùng nhiều platform nên khai `name` tường minh. Khai `name` trùng tên thư mục là cách viết chạy được ở mọi client.

Cách viết `description` đạt chuẩn:

- Viết ở ngôi thứ ba. Ví dụ: "Generates unit tests for Python code using pytest conventions."
- Nêu việc skill làm. Nêu tình huống dùng skill. Hai phần này đi cùng nhau.
- Đưa từ khóa của việc vào câu. Từ khóa giúp agent nhận diện việc.
- Thêm ranh giới không dùng khi có việc gần giống. Ví dụ: "Don't use for ad-hoc read queries (use the database-query skill instead)."
- Ranh giới không dùng cần ngắn. Một câu ở cuối `description` là đủ trong hầu hết trường hợp.
- Không viết mô tả chung chung. Câu "Helps with PDFs" không đạt chuẩn.

## 5. Khung thân bài `SKILL.md`

Thân bài nằm sau frontmatter. Spec không bắt buộc định dạng thân bài. Khung dưới đây là khung viết thống nhất được chọn cho workspace. Mỗi phần trả lời một câu hỏi riêng.

1. **When to use.** Nêu tình huống nên dùng skill và tình huống không dùng. Tình huống không dùng cần trỏ tới skill thay thế khi có.
2. **Input.** Ghi danh từ thuần. Mỗi gạch là một thứ skill nhận hoặc đọc được. Tài liệu đọc trước kèm link và gloss điều kiện đọc. Điều kiện tiền đề ghi dạng danh từ thuần khi có. Mục này không chứa chỉ thị đọc. Thứ tự đọc và mức đọc vừa đủ thuộc Bước 1 của How it works. Không có mục References riêng trong thân bài. Tài liệu tra cứu link ngay tại bước cần đọc trong How it works.
3. **Output.** Ghi danh từ thuần. Mỗi gạch là một sản phẩm của skill. Có mẫu thì ghi `theo [mẫu](assets/<mẫu>)`. File mẫu ở `assets/` nêu verdict và trạng thái kết quả hợp lệ. Thân bài chỉ trỏ tới mẫu. Mục này không nêu tiêu chí kết quả đạt.
4. **How it works.** Dùng danh sách số phẳng toàn bộ. Mỗi bước viết theo hình "N. **Tên bước.** Việc phải làm. Sang bước sau khi <điều kiện>." Phase là dòng in đậm trong danh sách số. Substep là gạch đầu dòng thụt lề dưới bước cha. Không dùng heading `###` hay `####` trong thân bài. Không dùng checkbox cho bước.
5. **Don'ts.** Ghi mọi câu cấm làm của skill. Ràng buộc cứng đặt ở permissions và script. Thân bài giải thích nguyên tắc. Thân bài không thay khóa quyền bằng máy.
6. **Rules.** Ghi luật luôn đúng riêng của skill. Ghi định nghĩa hành động dùng chung trong skill.
7. **Stop and escalate.** Nêu lỗi hay gặp kèm cách xử lý. Nêu tình huống phải dừng. Nêu người cần hỏi khi phải dừng.
8. **Verification.** Ghi gạch checkbox dạng tự rà. Mỗi gạch viết theo mẫu "- [ ] Đã X. Chưa X thì chưa báo xong." Điểm kiểm lấy từ Rules, Output và bước cuối. Mục này chống báo xong khi làm ẩu hoặc làm sơ sài.

Không đưa ví dụ vào thân bài. Ví dụ thuộc `examples/` của skill. Mục chỉ xuất hiện khi có nội dung thật.

## 6. Mức tối thiểu và mức đầy đủ

| Mức | Nội dung bắt buộc |
|---|---|
| Tối thiểu, skill đơn giản | Thư mục skill và `SKILL.md` có frontmatter cùng quy trình |
| Tiêu chuẩn, skill làm thật | Thêm `references/` khi có bảng tra dài. Thêm `examples/` khi định dạng đầu ra khó mô tả bằng lời |
| Đầy đủ, skill có thao tác cơ học | Thêm `scripts/` khi việc lặp lại cần chạy máy. Thêm `assets/` khi skill tạo sản phẩm từ khuôn có sẵn |

Mức tối thiểu đã là một skill hợp lệ. Thư mục phụ là phần mở rộng. Chỉ thêm thư mục khi nội dung thật cần chỗ đặt.

## 7. Khung mẫu copy-paste

```markdown
---
name: <tên-skill-trùng-tên-thư-mục>
description: <skill làm gì>. Dùng khi <điều kiện kích hoạt>. Không dùng khi <ranh giới gần giống> (dùng <skill-thay-thế> thay vào đó).
---

# Skill: `<tên-skill>`

## When to use

- Dùng khi: <...>
- Không dùng khi: <...> (dùng `<skill-thay-thế>` thay vào đó)

## Input

- <thứ skill nhận được>
- [Tên tài liệu đọc trước](references/<tài-liệu>.md) — đọc khi <điều kiện đọc>

## Output

- <sản phẩm> theo [mẫu](assets/<mẫu>).

## How it works

1. **<Tên bước một.** <Việc phải làm. Sang bước sau khi <điều kiện>.>
2. **<Tên bước hai.** <Việc phải làm.> Cần <X> thì đọc [tài liệu <X>](references/<x>.md) — <gloss điều kiện đọc>. Sang bước sau khi <điều kiện>.
3. **<Tên bước ba.** Chạy `scripts/<x>.py --help`, rồi chạy lệnh chính. Sang bước sau khi <điều kiện>.
4. **<Tên bước bốn.** Điền khuôn [mẫu](assets/<mẫu>) thành sản phẩm. Sang bước sau khi <điều kiện>.

## Don'ts

- Không làm: <...>
- Không chứa secret trong thư mục skill.

## Rules

- <Quy tắc luôn đúng riêng của skill.>
- `<tên-hành-động>`: <định nghĩa hành động dùng chung trong skill>.

## Stop and escalate

- <tình huống lỗi>: <cách xử lý>
- Dừng và hỏi <người nhận leo thang> khi: <tình huống thiếu thông tin quyết định>

## Verification

- [ ] Đã <kiểm một tiêu chí đã có trong Rules, Output hoặc bước cuối>. Chưa <kiểm tiêu chí đó> thì chưa báo xong.
- [ ] Đã <kiểm tiêu chí thứ hai đã có trong Rules, Output hoặc bước cuối>. Chưa <kiểm tiêu chí đó> thì chưa báo xong.
```

## 8. Đặt tên và nơi đặt thư mục skill

Tên thư mục skill viết bằng kebab-case: chữ thường, số và dấu gạch ngang. Tên thư mục trùng với `name` trong frontmatter.

Vị trí thư mục skill khác nhau theo platform. Cấu trúc bên trong thư mục skill không đổi.

| Platform | Vị trí thư mục skill |
|---|---|
| Antigravity, phạm vi workspace | `.agents/skills/<tên-skill>/`. Đường cũ `.agent/skills/` vẫn được hỗ trợ |
| Antigravity, phạm vi toàn máy | `~/.gemini/config/skills/<tên-skill>/` |
| OpenCode qua ws-kit | Thư mục cha chứa các thư mục skill được khai trong mảng `skills` của config. Skill chung nằm trong `skills/` của kit. Skill riêng của máy nằm ở thư mục riêng, khai thêm một phần tử trong mảng |
| Client khác theo specification | Client tự khai vị trí. Người viết đọc tài liệu của client để biết đường dẫn |

## 9. Kiểm skill trước khi dùng

- Chạy bộ kiểm của specification cho một thư mục skill: `skills-ref validate ./<tên-skill>`.
- Kiểm tay bốn điểm: tên trùng thư mục, tên đúng charset và độ dài, `description` có việc và tình huống dùng, liên kết tới file phụ phân giải được.
- skill trong ws-kit còn được `scripts/kit-check.py` kiểm cấu trúc và frontmatter (mục 10).

## 10. Khi áp vào ws-kit

Quan sát tại ws-kit ngày 2026-12-11:

- Skill chung nằm ở `skills/<tên-skill>/SKILL.md`. Skill Factory nằm ở `factory/factory-use-case/skills/<tên-skill>/SKILL.md`.
- `scripts/kit-check.py` kiểm ba điểm: thư mục skill có `SKILL.md`, `name` trùng tên thư mục, `description` không rỗng.
- Kit chưa kiểm độ dài 64 và 1024 ký tự. Kit chưa kiểm charset của `name`. Kit chưa kiểm các field tùy chọn của specification.
- Thân bài của skill trong kit không có một khung duy nhất. Nhóm skill generic dùng mở đầu bằng Overview và When to Use. Nhóm `discuss-*` dùng Nguyên tắc và các Bước. Nhóm Factory ORI dùng Khi dùng, Tài liệu, Đầu vào, Đầu ra và Các bước.
- Phần lớn skill trong kit chỉ có một file `SKILL.md`. Một số skill có file anh em liên kết bằng đường dẫn tương đối. Ví dụ: `factory-planner-plan/assets/plan-template.md`. Ví dụ khác: `factory-handoff/factory-assets/` chứa khuôn bản bàn giao giai đoạn.
- Skill mới trong kit nên dùng tên thư mục chuẩn ở mục 2 và mục 3: `references/`, `scripts/`, `assets/` và `examples/`.

## 11. Nguồn tham khảo

- Agent Skills — Specification: <https://agentskills.io/specification>
- Google Antigravity — Agent skills: <https://antigravity.google/docs/skills>
- ws-kit — thư mục `skills/` và `scripts/kit-check.py`
- `references/agent-template.md` — mẫu viết file agent
