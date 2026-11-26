# Testing Strategy Reference

Strategy = **test cái gì, ở layer nào, thứ tự nào, bằng tooling gì, môi trường ra sao**. Cách viết test cụ thể (assert, mock, naming, anti-pattern) ở `references/testing-patterns.md`.

## Layer và thứ tự

Test từ layer thấp nhất có thể; mỗi layer pass hết rồi mới lên layer cao hơn. Feature mới bắt đầu ở Layer 1; nếu Layer 1 đã cover hết logic thì không cần Layer 2–3.

## Design techniques

Equivalence Partitioning (EP) mặc định; thêm Boundary Value, State Transition, Decision Table, Error Guessing khi feature có phần tương ứng.

## BE

| Layer | Approach | Tooling |
|---|---|---|
| Unit | Classicist — class thật + in-memory fake cho DB/Redis/external; Mockist chỉ khi assert interaction (finally, call ordering, exception) | pytest + fake + `unittest.mock` cho deps không có fake |
| Integration | Qua HTTP, không gọi function trực tiếp; real DB + Redis, mock chỉ ở boundary (auth provider, third-party) | `fastapi.testclient.TestClient` + container |
| Real infra | Gọi external API thật, opt-in, tách `tests_integration/`, marker `@pytest.mark.integration`; không chạy trong CI unit | pytest + SDK + credentials |

Mỗi endpoint: 1 happy path + 1 error path (assert cả status và error code). Ownership/multi-tenant kiểm qua token khác nhau.

## FE

Một runner (Vitest), một DOM (jsdom), một infra (MSW); phân loại theo **mức độ mock**, không tách Unit/Component/Integration:

1. Pure logic — zero mock, input → output.
2. Service — mock `apiClient` ở module level; chỉ test normalize đáng test.
3. Component — props/state → DOM; mock i18n + router hook khi cần; chỉ component có logic điều kiện.
4. Hook — state transition + side effect; mock service; bỏ qua wrapper react-query.
5. Page — MSW handler + QueryClientProvider; hạn chế mock hook.
6. Flow — MSW bắt buộc, RouterProvider thật + memory history; tên file có `.integration.`.

## E2E

Full stack thật (BE + worker + DB + Redis + FE) khi hạ tầng cho phép; mock external qua DI override, hạn chế `page.route()`. Mỗi critical path ≥1 test; chỉ test edge case mà layer thấp không cover. Cleanup data trong `beforeEach`.

## Môi trường

Ghi rõ trong test plan của feature: cổng, DB/Redis test, cách chạy worker, auth harness, seed data, lệnh chạy một phát. Thiếu môi trường thì test không tái lập được — đó là phần của plan, không phải việc của người chạy test.
