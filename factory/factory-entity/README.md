# Factory Domain

Folder này mô tả các khái niệm của Factory.

Mỗi khái niệm một file. Mỗi file nêu khái niệm gồm những trường/phần gì và mỗi trường/phần nghĩa là gì.
Harness nêu thêm các năng lực lõi của harness.

Ở đây chỉ nêu khái niệm thuộc domain.
Binding cụ thể (chỗ lưu, cách map trường sang kho/harness thật) do workspace cung cấp qua entry khai trong AGENTS.md/profile; Factory không chứa binding cụ thể.
Hành vi cụ thể nằm trong workflow và prompt của từng agent.

| File | Khái niệm |
|---|---|
| [task.md](task.md) | Task, trạng thái, quan hệ, chỗ làm việc, artifact |
| [stage.md](stage.md) | Stage |
| [session.md](session.md) | Phiên |
| [handover.md](handover.md) | Handover |
| [approval.md](approval.md) | Approval |
| [scenario.md](scenario.md) | Scenario |
| [harness.md](../factory-domain/harness.md) | Harness, Adapter, năng lực của harness |
