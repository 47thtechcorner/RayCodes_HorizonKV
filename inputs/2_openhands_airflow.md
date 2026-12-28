# Test 5 — OpenHands v1.60.0 Apache Airflow Repository Investigation

## Context Metadata
- **Agent Tool:** OpenHands v1.60.0 (released December 24, 2026)
- **Target Repository:** `apache/airflow` (public GitHub repository)
- **Investigation Mode:** Read-only trace and minimal fix proposal with tests
- **Separation Rule:** OpenHands runs as a real coding-agent workflow. HorizonKV replays an equivalent context workload separately to measure cache memory and NVMe paging.

## Target Issue Summary
DAG runs scheduled with dynamic mapped tasks occasionally leave upstream `trigger_rule="all_done"` teardown tasks stuck in `scheduled` state when a mapped sibling fails during worker heartbeat timeout.

## Key Modules to Inspect
- `airflow/models/dagrun.py` — `DagRun.update_state()`
- `airflow/models/taskinstance.py` — `TaskInstance._check_and_change_state_before_execution()`
- `airflow/ti_deps/deps/trigger_rule_dep.py` — `TriggerRuleDep._evaluate_trigger_rule()`
- `airflow/jobs/scheduler_job_runner.py` — `_process_executor_events()`
- `tests/models/test_dagrun.py` — regression coverage for mapped teardown tasks

## Investigation Prompt
Trace this issue through the repository. Identify the responsible modules, explain the execution path, and propose a minimal fix with tests.
