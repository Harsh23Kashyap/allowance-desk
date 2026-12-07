# Allowance Desk

Inspect how shared request and compute allowances change an integer request-admission limit. This bounded companion to CensorLess reconstructs one rounded cost example and compares optimistic, worst-case and gross-price plans across135 authored scenarios.75optimistic plans breach their modeled budget at the upper background corner; the other controls have zero breaches.

Website:https://harsh23kashyap.github.io/allowance-desk/ . Repository:https://github.com/Harsh23Kashyap/allowance-desk . Deployment and hosted verification are recorded separately from this release.

This is a fixed illustrative request-and-duration model, not an AWS quote or a real deployment guarantee. Table 2 means are constant scenarios, not runtime bounds. Other charges, cloud operations and the original network experiments are excluded. Read FINDINGS.md, PROTOCOL.md, SOURCES.md and QUALITY.md for scope.

## Reproduce

Python standard library; no cloud account, model or package installation is needed.

```sh
python3 run.py
python3 check.py
python3 build.py
python3 -m http.server 8000 --directory website
```

Open localhost:8000. The protocol/input seal predates runner/checker execution. Source outcomes were already read. The independent checker uses a piecewise-linear inverse and imports no runner functions. Four corruptions are rejected; same-environment replay is byte-identical. A fresh environment has not been tested.

Use the certificate view to inspect all three plans and exact four-corner charges, then export JSON/CSV with the source URL and raw evidence hash. The register searches/filters 135 saved cases. The interface replays saved data; it performs no live cloud estimation or requests.
