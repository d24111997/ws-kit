# Factory — gói độc lập

Gói này mô tả về Factory. Khái niệm nằm trong `factory-entity/`. Cách làm việc chung nằm trong `factory-use-case/references/workflow.md`. Gói không phụ thuộc kênh giao tiếp nào. Gói không cần skill hay reference bên ngoài `factory/`.

## Cây file

| Thư mục | Nội dung |
|---|---|
| `factory-entity/` | Khái niệm Factory: Task, stage, phiên, handover, approval, scenario. |
| `factory-adapter/` | Tầng adapter của Factory gồm hai file cài đặt các cổng ở Use Case: Task Store Adapter (`task-store-adapter.md`), Session Gateway Adapter (`session-gateway-adapter.md`). |
| `factory-use-case/` | Tầng use case: agent, skill, luồng ví dụ và cách làm việc chung. Chứa `ports/` là định nghĩa cổng do use case sở hữu (hai file: `session-gateway.md`, `task-store.md`); thao tác với artifact và lượt chạy test gắn Task đi qua Task Store. |
| `factory-use-case/agents/` | Các agent trong Factory: ORI, Rei, Bard, Jack, Developer, Planner, Impl Reviewer, Test Engineer, Code Reviewer, Security Auditor. |
| `factory-use-case/example-workflows/` | Các luồng ví dụ theo trường hợp. |
| `factory-use-case/references/` | Cách làm việc chung và phương pháp theo chủ sở hữu. |
| `factory-use-case/skills/` | Các skill của Factory, gồm cả `factory-ori-open-primary-session`, `factory-jack-open-sub-session` và `factory-jack-resume-sub-session`. |

## Lệnh kiểm tĩnh

Chạy từ gốc repo chứa `factory/`:

```bash
python3 -m unittest discover -s factory-infra/tests -p 'test_*.py'
python3 -m py_compile factory-infra/factory-opencode-open.py factory-infra/factory-install-agents.py
```
