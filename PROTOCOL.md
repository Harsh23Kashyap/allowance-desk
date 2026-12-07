# Shared-allowance budget admission protocol

Stage: prospective computational protocol, written before runner/checker implementation or scoring. Published paper outcomes, parameters and AWS pricing examples have already been read; they are not held-out data.

## Question and scope

Can a request-admission limit computed with upper bounds on other workloads’ consumption keep the modeled incremental request-and-duration charge within a fixed budget? How often does a limit computed at the lower bounds exceed that budget at the upper bounds?

This is an exact finite model audit inspired by CensorLess’s cost analysis. It is not a cloud experiment, a financial quote, a replication of censorship resistance or a claim about a flaw in the authors’ billing. The paper already discusses duration-sensitive costs. Its artifact does not supply cost-calculation outputs or billing logs. No AWS resource, proxy, network probe, Docker image or upstream code will run.

## Baseline reconstruction

Use the paper’s approximately 2,338,885.14 monthly requests, rounded up to 2,338,886 integer requests, 128 MiB memory and 1,000 ms representative duration. Allowances are one million requests and 400,000 GB-seconds. Reconstruct the rounded $0.27 request-and-duration amount and $3.41 with the paper’s separate $3.14 monthly VPS addition. These are rounding checks, not bill verification. The source traffic-per-request conversion uses rounded units; do not claim the displayed 6.76 GB/0.00296 MB ratio exactly determines the displayed request count.

The paper’s artifact recommends ARM64. The extension instead fixes the official AWS example rate $0.0000166667/GB-second and $0.20/million requests as an explicit illustrative rate model. Do not attribute this x86-example duration rate to the authors’ ARM deployment. Under the baseline free compute allowance the duration-rate choice does not affect its rounded value.

## Charge model and extension

Let R and G be total requests and GB-seconds. C(R,G)=max(R−1,000,000,0)×0.20/1,000,000 + max(G−400,000,0)×0.0000166667.

For n new requests, fixed g GB-seconds/request and background B=(Br,Bg), charge D(n;B)=C(Br+n,Bg+n×g)−C(Br,Bg). This is the incremental model charge after other workloads, not the entire account bill. Shared allowances are an explicit model assumption. Only ordinary request and duration terms are modeled. Exclude transfers, streaming fees, storage beyond default, logs, ECR, operators, controller, VPS, tax, discounts, rounding of actual invoice lines and extra retries.

The optimistic plan maximizes integer n in [0,10,000,000] using the lower background corner. The robust plan maximizes n using the upper corner. The strong simple control maximizes n with no allowances on the new requests: n×(request rate+g×duration rate). These are respectively optimistic, interval-safe and gross-price plans within this model. Robust is not a real deployment guarantee.

Each plan saves its count, four background-corner charges, upper-corner charge, safety decision, next-integer charge and whether the 10-million cap binds. A finite monotonic search is allowed; independent verification must use a separately derived piecewise-linear inverse.

## Frozen cohort

Memory is fixed at 128 MiB; no cross-memory performance extrapolation.

Five duration scenarios: 1,000 ms baseline and Table2’s reported means 4557.69,1002.35,1863.76,720.85 ms, each rounded upward once to whole ms for a deterministic constant-duration scenario. A rounded mean is not a tail bound or reconstruction of individual billed invocations. The robust label covers background uncertainty only, not runtime uncertainty. Table2 labels identify reported groups, not measurements of new executions.

Request-background intervals: [0,0], [0,1,000,000], [1,000,000,2,000,000]. Compute-background intervals in GB-s: [0,0], [0,400,000], [400,000,800,000]. Each is an authored allowance-consumption scenario, not observed account data.

Budgets in USD: 0.27,3.41,9.28, chosen from the paper’s displayed baseline/private/best SpotProxy amounts. They are budget anchors, not matched service/security comparisons.

Cartesian product:5×3×3×3=135 cells,3 plans each,4 corners per plan. Stable IDs in duration/request interval/compute interval/budget order. Include all cells; stop after135. No random seeds, statistical sampling, confidence intervals, tuning or held-out claims.

## Primary endpoint and controls

Count optimistic plans whose upper-corner modeled charge exceeds budget; report the count and denominator135. Robust and gross controls must have zero such breaches. Report maximum optimistic overspend and how many requests each robust certificate admits versus gross control. Preserve all cells, including zero gaps and cap-limited cases; select no favorable subset.

Null controls: singleton [0,0] backgrounds make robust and optimistic identical. Fully exhausted allowances make robust and gross identical. Every uncapped plan’s next integer must violate its planning-corner budget, and every capped plan must be labeled as a cap rather than a proven global maximum. All corners must lie between lower and upper cost bounds.

## Validation, failure preservation and stopping

Use exact rational arithmetic. Independent checker reads frozen inputs and saved output without importing runner functions, derives charge segments and inverts them analytically, checks all135 cells,405 plans,1,620 corners and next-integer certificates. Reject planted changes to input scenario, admitted count, cost fraction and missing cell. Keep first failures and explanations. A clean same-environment replay must reproduce raw bytes; fresh-environment execution is a separate unrun claim.

No further primary cohort amendments after scoring. UI may replay saved certificates, plot per-plan modeled costs and export the selected case with source URLs and raw evidence hash. Unsupported custom inputs, loading/invalid/empty/error/recovery states must be explicit. No live cloud usage is implied.
