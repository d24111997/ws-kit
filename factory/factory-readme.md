# Factory — gói độc lập

Gói này mô tả về Factory. Khái niệm nằm trong `factory-domain/`. Cách làm việc chung nằm trong `factory-references/factory-workflow.md`. Gói không phụ thuộc kênh giao tiếp nào. Gói không cần skill hay reference bên ngoài `factory/`.

## Cây file

| Thư mục | Nội dung |
|---|---|
| `factory-agents/` | Các agent trong Factory: ORI, Rei, Bard, Jack, Developer, Planner, Impl Reviewer, Test Engineer, Code Reviewer, Security Auditor. |
| `factory-domain/` | Khái niệm Factory: Task, stage, phiên, handover, approval, scenario. |
| `factory-example-workflows/` | Các luồng ví dụ theo trường hợp. |
| `factory-references/` | Cách làm việc chung và phương pháp theo chủ sở hữu. |
| `factory-skills/` | Các skill của Factory. |
| `factory-scripts/` | Script cài agent vào project. |
| `factory-tests/` | Test cho các script trong Factory |

## Lệnh kiểm tĩnh

Chạy từ gốc repo chứa `factory/`:

```bash
python3 -m unittest discover -s factory/factory-tests -p 'test_*.py'
python3 -m py_compile factory-implementation/factory-opencode-open.py factory/factory-scripts/*.py
```