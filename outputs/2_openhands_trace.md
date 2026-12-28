# OpenHands v1.60.0 — Apache Airflow Investigation Report

![Apache Airflow Execution Trace](2_openhands_trace.svg)

## Responsible Modules
1. `airflow/jobs/scheduler_job_runner.py` — `_process_executor_events()` receives the failed state when a mapped worker misses its heartbeat window.
2. `airflow/models/dagrun.py` — `DagRun.update_state()` recalculates runnable teardown candidates for the active DAG run.
3. `airflow/ti_deps/deps/trigger_rule_dep.py` — `TriggerRuleDep._evaluate_trigger_rule()` checks upstream counts for `trigger_rule="all_done"`.
4. `airflow/models/taskinstance.py` — `_check_and_change_state_before_execution()` confirms the teardown task is eligible to leave `scheduled`.

## Minimal Fix Proposal
- Treat mapped sibling rows that transition directly from `queued` or `running` to `failed` via executor timeout as terminal upstream counts inside `_evaluate_trigger_rule()`.
- Add a focused regression test in `tests/models/test_dagrun.py` covering a 3-item dynamic map where index `1` fails via heartbeat timeout and verifying the teardown task runs immediately.

## Trace Critique
- Primary path (`scheduler_job_runner.py` → `dagrun.py` → `trigger_rule_dep.py`) was identified cleanly.
- Indirect dependency check for retryable mapped tasks (`up_for_retry` before final `failed`) needs manual confirmation before merging any fix.
