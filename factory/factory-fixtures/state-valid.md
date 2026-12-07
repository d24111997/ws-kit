---
artifact_root: /tmp/artifacts
direction: /tmp/artifacts/direction.md
status: ordered
agent_map: {GĐ1: factory-rei, GĐ2: factory-bard, GĐ3: factory-jack, direct: factory-jack}
gates: {ui: người làm, scenario: người làm, tech: factory-ori, direct: người làm}
revision: 1
updated_at: 2026-12-07T15:00:00+07:00
---

## Orders

| order | file | route | status |
|---|---|---|---|
| order-01-khoi-tao | /tmp/artifacts/order-01-khoi-tao.md | GĐ3 | queued |

## Stages

| order | stage | status | owner | dispatch_ref | gate | gate_owner |
|---|---|---|---|---|---|---|
| order-01-khoi-tao | GĐ3 | pending | factory-jack |  | tech | factory-ori |

## Gates

| gate | result | evidence | assurance | approved_by | verified_by |
|---|---|---|---|---|---|
| ui | approved | /tmp/fixtures/ui-handover.md | self-attested | người làm | - |
| scenario | approved | /tmp/fixtures/SCN-FIX-001-MAIN.md | self-attested | người làm | - |
| tech | approved | /tmp/fixtures/impl-review-1.md | lifecycle-gates | factory-ori | lifecycle-gates |
| direct | approved | /tmp/fixtures/order-01-khoi-tao.md | human-direct | người làm | - |
