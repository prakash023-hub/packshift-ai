# PackShift AI — Industry Evidence

## Business Problem

Changes in supplier packaging quantities can affect procurement quantities, production material availability and customer commitments.

## Industry References

1. GS1 New Zealand — How to do a Pack Size Change  
https://support.gs1nz.org/hc/en-us/articles/216411897-How-to-do-a-Pack-Size-Change

2. GS1 Global — GTIN Management Standard  
https://ref.gs1.org/standards/gtin-management/

## Engineering Validation

- 46 passing backend tests.
- 5 passing Playwright browser tests.
- 30 successful simulation benchmark executions.
- 100% consistency across the benchmark scenario.
- Median simulation latency: 16.79 ms.
- P95 simulation latency: 27.16 ms.

## Limitations

PackShift AI currently uses synthetic supply-chain data. The benchmark evaluates deterministic graph analysis and recovery calculations, not LLM extraction performance.

Commercial deployment, large-scale graph performance, supplier capacity and actual customer outcomes have not yet been validated.

PackShift provides decision support and requires human approval before operational changes.