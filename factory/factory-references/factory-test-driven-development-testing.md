# Testing — chiến lược và pattern

> **Phạm vi: dùng trong skill `factory-test-driven-development`, developer và test-engineer. Tên gọi và phạm vi chốt ở T-271; nội dung rà soát ở T-270 cùng chủ sở hữu.**

> Gộp chiến lược test và pattern viết test cho Factory. Không phụ thuộc tooling của kit.
> Ví dụ code theo stack: [Factory testing patterns](factory-testing-patterns.md).

## Layer và thứ tự

Test từ layer thấp nhất có thể. Mỗi layer pass hết rồi mới lên layer cao hơn. Feature mới bắt đầu ở layer 1. Nếu layer 1 cover hết logic thì không cần layer 2 và 3.

Kỹ thuật thiết kế: Equivalence Partitioning mặc định; thêm Boundary Value, State Transition, Decision Table, Error Guessing khi feature có phần tương ứng.

## BE

| Layer | Cách làm | Tooling |
|---|---|---|
| Unit | Classicist: class thật và fake in-memory cho DB, cache, external. Mockist chỉ khi assert interaction. | pytest và fake |
| Integration | Qua HTTP, không gọi hàm trực tiếp. Real DB, mock chỉ ở boundary. | TestClient và container |
| Real infra | Gọi API thật, opt-in, tách suite riêng. Không chạy trong CI unit. | SDK và credential |

Mỗi endpoint: một happy path và một error path. Kiểm status và error code. Kiểm ownership và multi-tenant qua token khác nhau.

## FE

Một runner, một DOM, một infra. Phân loại theo mức mock:

1. Pure logic: zero mock.
2. Service: mock API client ở module level.
3. Component: props và state ra DOM. Chỉ component có logic điều kiện.
4. Hook: state transition và side effect.
5. Page: MSW handler và provider.
6. Flow: MSW bắt buộc, router thật.

## E2E

Full stack thật khi hạ tầng cho phép. Mỗi critical path ít nhất một test. Chỉ test edge case mà layer thấp không cover. Cleanup dữ liệu trước mỗi test.

## Môi trường

Ghi rõ trong test plan của feature: port, DB test, cách chạy worker, auth, seed data, lệnh chạy một phát. Thiếu môi trường thì test không tái lập được.

## Pattern

- Arrange, Act, Assert.
- Tên test đọc như một câu đặc tả.
- Test behavior, không test implementation detail.
- Mỗi test một khái niệm.
- Test độc lập, không chia sẻ mutable state.
- Mock ở boundary. Không mock giữa hàm nội bộ.
- Tránh snapshot lớn.
- Không lấy bản sao chương trình làm oracle.
- Behavior mà tầng test không quan sát được thì ghi "Not Testable".
