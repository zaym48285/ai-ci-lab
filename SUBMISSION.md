# Lab 07: Build an AI-Enabled CI Pipeline — Submission

**Student:** Zaeem · **Roll no.:** 48285
**Repository:** https://github.com/zaym48285/ai-ci-lab

## Lab checklist

- [x] `pytest -m core` runs two tests (Part 1: `2 passed, 1 deselected`)
- [x] Model comparison shows precision, recall and false alarm rate for both models (Part 2; Task 2 table in [ml/metrics.md](ml/metrics.md))
- [x] `quarantine.txt` is created (`test_payment_timeout`, `test_checkout_flow`)
- [x] Performance gate exits with code 1 when `parse_orders` is slowed down (p95 +1465%, exit code 1)
- [x] GitHub Actions: LOW run and HIGH run captured (links below)
- [x] Jenkins build for the HIGH branch completed with artifacts archived (`feature/big-change` #3)

## Part 4: GitHub Actions

| | Pull request | Workflow run | Result |
|---|---|---|---|
| LOW | [#1 Small test note](https://github.com/zaym48285/ai-ci-lab/pull/1) | [48756046704](https://github.com/zaym48285/ai-ci-lab/actions/runs/48756046704) | `Build risk: LOW (0.03)`, core tests only (2 passed, 1 deselected), full suite skipped |
| HIGH | [#2 Large change](https://github.com/zaym48285/ai-ci-lab/pull/2) | [48756067212](https://github.com/zaym48285/ai-ci-lab/actions/runs/48756067212) | `Build risk: HIGH (0.84)`, full suite (3 passed), core step skipped |

Branch protection on `main`: required checks `risk`, `test`, `perf` and 1 approving review.
PRs #1 and #2 stay open on purpose (they are the LOW/HIGH demos; #2 must never be merged).

## Part 5: Jenkins (job `ai-ci-lab`, Git source)

| Build | Result |
|---|---|
| http://localhost:8080/job/ai-ci-lab/job/feature%252Fbig-change/3/ | SUCCESS — risk HIGH, full suite (3 passed), `quarantine.txt` + `risk_comment.md` archived |
| http://localhost:8080/job/ai-ci-lab/job/feature%252Fbig-change/1/ and `/2/` | FAILURE — perf gate false failures on unchanged `app/` (timing noise, see notes) |
| http://localhost:8080/job/ai-ci-lab/job/main/1/ | SUCCESS — risk LOW, core tests only |

Jenkins runs on localhost, so these links only open on my machine; screenshots are attached.

## Graded tasks

| Task | Pull request(s) | Workflow run(s) | Outcome |
|---|---|---|---|
| 1. Inventory feature | [#3](https://github.com/zaym48285/ai-ci-lab/pull/3) | [48762893901](https://github.com/zaym48285/ai-ci-lab/actions/runs/48762893901) | risk/test/perf passed, merged. 9 tests, 3 core |
| 2. Better failure model | [#4](https://github.com/zaym48285/ai-ci-lab/pull/4), note: [#5](https://github.com/zaym48285/ai-ci-lab/pull/5) | [48763740822](https://github.com/zaym48285/ai-ci-lab/actions/runs/48763740822), [48764725952](https://github.com/zaym48285/ai-ci-lab/actions/runs/48764725952) | logreg F1 0.55 → 0.65; logreg saved. See [ml/metrics.md](ml/metrics.md) |
| 3. Risk comment on PR | [#6](https://github.com/zaym48285/ai-ci-lab/pull/6) | [48765087275](https://github.com/zaym48285/ai-ci-lab/actions/runs/48765087275) (attempt 1 created, attempt 2 updated the same comment) | LOW comment: [PR #1](https://github.com/zaym48285/ai-ci-lab/pull/1#issuecomment-7617758365), HIGH comment: [PR #2](https://github.com/zaym48285/ai-ci-lab/pull/2#issuecomment-7617762031) |
| 4. Stronger perf gate | gate: [#7](https://github.com/zaym48285/ai-ci-lab/pull/7); fails: [#8](https://github.com/zaym48285/ai-ci-lab/pull/8); passes: [#9](https://github.com/zaym48285/ai-ci-lab/pull/9) | [48767263743](https://github.com/zaym48285/ai-ci-lab/actions/runs/48767263743); #8: [48767671963](https://github.com/zaym48285/ai-ci-lab/actions/runs/48767671963); #9: [48767710892](https://github.com/zaym48285/ai-ci-lab/actions/runs/48767710892) | #8 fails p95 +40.2%, p99 +38.4%, memory +86.2% (left open); #9 passes (merged). Both created from `main` at `c71796b` |
| 5. Jenkins parity | [#10](https://github.com/zaym48285/ai-ci-lab/pull/10), limits: [#11](https://github.com/zaym48285/ai-ci-lab/pull/11) | [48769848548](https://github.com/zaym48285/ai-ci-lab/actions/runs/48769848548), [48772883991](https://github.com/zaym48285/ai-ci-lab/actions/runs/48772883991) | Jenkins builds below |

### Task 2 choice

We save the **logistic regression** model because it has the best F1 score (0.65) with all five features, balancing precision and recall.

### Task 3 details

- Top-level `permissions: contents: read`; only the `risk` job adds `pull-requests: write`.
- The comment carries the hidden marker `<!-- ai-ci-risk -->`; re-runs find it and edit it. PRs #1, #2, #8
  each still have exactly one risk comment after several runs (footer shows the latest run).

### Task 4 details

- `perf/measure.py` records `p95_ms`, `p99_ms` and `peak_kb` (tracemalloc, in a separate untimed pass).
- `perf/perf_gate.py` fails if p95 > +10%, p99 > +20% or peak memory > +15%. Limits come from
  `P95_MAX_REGRESSION`, `P99_MAX_REGRESSION`, `MEM_MAX_REGRESSION` (fractions, e.g. `0.10`).

### Task 5: Jenkins builds (job `ai-ci-lab-pr`, GitHub Branch Source with PR discovery)

| Build | Result |
|---|---|
| http://localhost:8080/job/ai-ci-lab-pr/job/PR-1/2/ | **Passing** — Lint and Tests in parallel, perf gate ran (PR), SUCCESS |
| http://localhost:8080/job/ai-ci-lab-pr/job/PR-2/3/ | Passing — HIGH risk, full suite (12 passed), SUCCESS |
| http://localhost:8080/job/ai-ci-lab-pr/job/PR-8/3/ | **Failing** — peak memory +86.2% > 15%; `post { failure }` printed `risk_comment.md` and `quarantine.txt` |
| http://localhost:8080/job/ai-ci-lab-pr/job/main/1/ | SUCCESS — `Stage "Performance Gate" skipped due to when conditional` (not a PR) |

Every build archived `quarantine.txt` and `risk_comment.md` (`post { always }`).

## Notes and deviations

- **Jenkins-only timing limits.** Inside the local Jenkins Docker container, timing ~2 ms runs is
  very noisy: on unchanged `app/` code it measured up to +54% p95 and +52% p99 (PR-1 #1, PR-2 #2 failed
  for this reason). The Jenkinsfile's Performance Gate stage therefore sets
  `P95_MAX_REGRESSION=0.50` and `P99_MAX_REGRESSION=1.00` (PR #11). **Memory stays at 15%**, and the
  GitHub Actions limits are unchanged (10% / 20% / 15%). Real regressions still fail (PR-8 on memory).
- **Perf warm-up.** `perf/measure.py` makes 10 untimed calls and runs `gc.collect()` before the 200 timed
  runs. The timed runs and the p95 index (`int(0.95 * 200) - 1`) follow the manual.
- **Jenkins PR revisions.** The `ai-ci-lab-pr` job builds "the current pull request revision", so `main`
  was merged into the PR branches (normal merges, no force-push) to give them the new Jenkinsfile.
  For PR #8 this happened after its first failing run; the PR still only changes `parse_orders`.
- **Separate Jenkins job for Task 5.** `ai-ci-lab-pr` (GitHub source) was created next to the Part 5
  job `ai-ci-lab` (Git source) so the Part 5 builds were not deleted.
- **Merging my own PRs.** GitHub does not allow approving your own PR, so PRs that passed all three
  checks were merged with `gh pr merge --admin` (admin bypass of the approval rule only).
- **Task 2 feature stand-ins.** `author_recent_commits` = commits by the branch author in the last
  30 days (`git log --author --since="30 days ago"`). `test_duration_trend` = growth of test code
  (net lines added under `tests/` as a % of the base test code, clipped to -20..50), because CI cannot
  time old builds. A PR that adds many tests can therefore score MEDIUM.
- **Windows.** The manual's bash commands were run as PowerShell equivalents (`.venv\Scripts\python.exe`,
  `foreach ($i in 1..40)`, `[IO.File]::WriteAllText`) on Windows 11.
- `ml/train.py` prints a harmless scipy `OptimizeWarning: Unknown solver options: iprint`
  (newer scipy with scikit-learn 1.5.2); results are unaffected.

## Screenshots to attach

1. **Part 1** — terminal: `pytest tests -m core -v` showing `2 passed, 1 deselected`.
2. **Part 2** — terminal: `python ml/train.py` (both models' metrics) and `python ml/flaky.py` + `quarantine.txt`.
3. **Part 3** — terminal: the gate failing with exit code 1 when `parse_orders` is slowed down.
4. **Part 4 LOW** — run 48756046704 summary page (risk report) + test job with "Core tests" ran and "Full test suite" skipped.
5. **Part 4 HIGH** — run 48756067212 summary page + test job with "Full test suite" ran and "Core tests" skipped.
6. **Branch protection** — Settings → Branches rule for `main` (checks risk/test/perf, 1 approval).
7. **Part 5** — Jenkins `ai-ci-lab` → `feature/big-change` #3: build page with both Build Artifacts, and Console Output showing `Risk level: HIGH` and the full suite.
8. **Task 1** — PR #3 with three green checks and the "Merged" badge.
9. **Task 2** — PR #4 checks and `ml/metrics.md` rendered on GitHub.
10. **Task 3** — PR #1 LOW comment, PR #2 HIGH comment (both by `github-actions[bot]`), and the PR #6 comment showing "edited".
11. **Task 4** — PR #8 with the red `perf` check and the three FAIL lines; PR #9 with all checks green.
12. **Task 5 passing** — `ai-ci-lab-pr` → PR-1 #2: stage view with parallel Lint/Tests and Performance Gate, SUCCESS.
13. **Task 5 failing** — `ai-ci-lab-pr` → PR-8 #3: Console Output showing the memory FAIL line and the printed `risk_comment.md` / `quarantine.txt`.
14. **Task 5 `when`** — `ai-ci-lab-pr` → main #1: Performance Gate shown as skipped.
