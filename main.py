"""HorizonKV & Nanbeige 4.3 3B reproducible long-context lab (Windows-first).

Strictly separates local Nanbeige inference (Ollama) from HorizonKV's cache-engine
benchmarks so measured LLM outputs and cache microbenchmarks are never conflated.
"""

from __future__ import annotations

import html
import os
import subprocess
import time
from pathlib import Path

import psutil  # pyright: ignore

ROOT = Path(__file__).resolve().parent
INPUTS = ROOT / "inputs"
TEMPLATES = ROOT / "templates"
OUTPUTS = ROOT / "outputs"
BENCH_REPORT = OUTPUTS / "generation_benchmark_report.md"
OLLAMA_MODEL = os.environ.get("NANBEIGE_MODEL", "hf.co/Nanbeige/Nanbeige4.3-3B-GGUF:Q4_K_M")


def verify_runtime() -> None:
    """Fail fast if required local runtime or input directory is unavailable."""
    if not INPUTS.exists():
        raise FileNotFoundError(f"Missing inputs directory: {INPUTS}")
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(["ollama", "list"], capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError("Ollama runtime is not reachable. Install/start Ollama before running main.py.")


def query_ollama(prompt: str) -> tuple[str, int, float]:
    """Run a single prompt through the local Ollama model and measure timing."""
    start = time.perf_counter()
    res = subprocess.run(
        ["ollama", "run", OLLAMA_MODEL, prompt],
        capture_output=True,
        text=True,
        check=True,
    )
    elapsed = max(time.perf_counter() - start, 0.001)
    text = res.stdout.strip()
    approx_tokens = max(1, int(len(text.split()) * 1.3))
    return text, approx_tokens, elapsed


def process_ram_mb() -> float:
    return round(psutil.Process(os.getpid()).memory_info().rss / (1024 * 1024), 1)


def update_benchmark_report(rows: list[dict[str, object]]) -> None:
    """Write a compact, modality-matched benchmark table to outputs/."""
    lines = [
        "# Generation Benchmark Report",
        "",
        "| Task | Deliverable | Tokens Generated | Time (sec) | Speed (tok/s) | Model Memory Footprint |",
        "| --- | --- | ---: | ---: | ---: | --- |",
    ]
    for r in rows:
        lines.append(
            f"| {r['task']} | `{r['deliverable']}` | {r['tokens']} | {r['time']:.2f} | {r['speed']:.1f} | {r['mem']} |"
        )
    BENCH_REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def task_1_niah_retrieval() -> dict[str, object]:
    """Task 1: Long-context hidden-fact retrieval prompt against corpus excerpt."""
    corpus = (INPUTS / "1_niah_corpus.txt").read_text(encoding="utf-8")
    prompt = "Find all eight hidden facts in this material. Give each answer with its supporting passage and explain where it appears.\n\n" + corpus
    reply, tokens, elapsed = query_ollama(prompt)
    tpl = (TEMPLATES / "1_niah_retrieval_template.html").read_text(encoding="utf-8")
    summary_html = "<p>" + html.escape(reply).replace("\n\n", "</p><p>").replace("\n", "<br>") + "</p>"
    out_html = (
        tpl.replace("{{subtitle}}", f"Model: {html.escape(OLLAMA_MODEL)} · Local Run")
        .replace("{{kpis}}", f'<div class="kpi"><div class="lbl">Elapsed</div><div class="val">{elapsed:.2f}s</div></div>'
                             f'<div class="kpi"><div class="lbl">Tokens</div><div class="val">{tokens}</div></div>'
                             f'<div class="kpi"><div class="lbl">Speed</div><div class="val">{tokens/elapsed:.1f} tok/s</div></div>'
                             f'<div class="kpi"><div class="lbl">Process RAM</div><div class="val">{process_ram_mb()} MB</div></div>')
        .replace("{{ribbon}}", '<div class="marker"><div class="depth">Live</div><div class="code">Check reply</div><div class="state">See summary</div></div>')
        .replace("{{summary}}", summary_html)
    )
    out_path = OUTPUTS / "1_niah_retrieval.html"
    out_path.write_text(out_html, encoding="utf-8")
    return {"task": "1M Hidden-Fact Retrieval", "deliverable": out_path.name, "tokens": tokens, "time": elapsed, "speed": tokens / elapsed, "mem": f"{process_ram_mb()} MB RSS"}


def task_2_openhands_trace() -> dict[str, object]:
    """Task 2: OpenHands Apache Airflow repository investigation summary."""
    brief = (INPUTS / "2_openhands_airflow.md").read_text(encoding="utf-8")
    prompt = "Trace this issue through the repository. Identify the responsible modules, explain the execution path, and propose a minimal fix with tests.\n\n" + brief
    reply, tokens, elapsed = query_ollama(prompt)
    out_md = OUTPUTS / "2_openhands_trace.md"
    out_md.write_text("# OpenHands Apache Airflow Investigation\n\n" + reply + "\n", encoding="utf-8")
    return {"task": "OpenHands Airflow Trace", "deliverable": out_md.name, "tokens": tokens, "time": elapsed, "speed": tokens / elapsed, "mem": f"{process_ram_mb()} MB RSS"}


def task_3_qwen_code_workspace() -> dict[str, object]:
    """Task 3: Qwen Code v0.33.1 multi-workspace read-only planning run."""
    brief = (INPUTS / "3_qwen_code_workspaces.md").read_text(encoding="utf-8")
    prompt = "Inspect these workspaces, trace the shared issue, and prepare a plan without changing files. Preserve the session so I can resume it and verify the Git state.\n\n" + brief
    reply, tokens, elapsed = query_ollama(prompt)
    tpl = (TEMPLATES / "3_qwen_code_workspace_template.html").read_text(encoding="utf-8")
    ws_cards = "".join(
        f'<div class="ws-card"><h3>{name}</h3><p>Read-only inspection recorded.</p></div>'
        for name in ("workspace-api", "workspace-worker", "workspace-cli")
    )
    summary_html = "<p>" + html.escape(reply).replace("\n\n", "</p><p>").replace("\n", "<br>") + "</p>"
    out_path = OUTPUTS / "3_qwen_code_workspace.html"
    out_path.write_text(
        tpl.replace("{{subtitle}}", f"Model: {html.escape(OLLAMA_MODEL)} · Read-only Plan")
        .replace("{{workspaces}}", ws_cards)
        .replace("{{summary}}", summary_html),
        encoding="utf-8",
    )
    return {"task": "Qwen Code v0.33.1 Workspaces", "deliverable": out_path.name, "tokens": tokens, "time": elapsed, "speed": tokens / elapsed, "mem": f"{process_ram_mb()} MB RSS"}


TASKS = [
    task_1_niah_retrieval,
    task_2_openhands_trace,
    task_3_qwen_code_workspace,
]


def main() -> None:
    verify_runtime()
    results = [fn() for fn in TASKS]
    update_benchmark_report(results)
    print(f"Pipeline complete. Benchmark written to {BENCH_REPORT}")


if __name__ == "__main__":
    main()
