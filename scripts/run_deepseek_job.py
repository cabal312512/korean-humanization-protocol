#!/usr/bin/env python3
r"""
Pure-Python Wrapper for F:\DeepSeekHarness via PowerShell 7 (pwsh).
Stages job inputs under F:\DeepSeekHarness\Jobs\<job_name>, runs Invoke-DeepSeek.ps1,
parses JSONL stdout logs (type == "final"), and extracts structured JSON outputs.
"""
import argparse
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HARNESS_ROOT = Path(r"F:\DeepSeekHarness")
INVOKE_PS1 = HARNESS_ROOT / "Invoke-DeepSeek.ps1"
JOBS_ROOT = HARNESS_ROOT / "Jobs"

PWSH_FALLBACK_CANDIDATES = [
    Path(r"C:\Program Files\PowerShell\7\pwsh.exe"),
    Path(r"C:\Program Files\PowerShell\7-preview\pwsh.exe"),
    Path(r"C:\Users\Lenovo\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\powershell\pwsh.exe"),
]


def resolve_pwsh(explicit: str | None = None) -> str:
    if explicit:
        p = Path(explicit)
        if not p.is_file():
            raise FileNotFoundError(f"Explicit pwsh binary not found: {p}")
        return str(p)
    found = shutil.which("pwsh")
    if found:
        return found
    for cand in PWSH_FALLBACK_CANDIDATES:
        if cand.is_file():
            return str(cand)
    raise FileNotFoundError(
        "PowerShell 7 (pwsh.exe) not found on PATH or standard locations. "
        "Pass --pwsh <path-to-pwsh.exe>."
    )


def parse_harness_meta(stdout_text: str) -> dict:
    # Invoke-DeepSeek.ps1 emits a JSON object summarizing mode, exit_code, stdout, stderr
    text = stdout_text.strip()
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError(f"Could not locate JSON metadata in harness output:\n{stdout_text}")
    return json.loads(text[start : end + 1])


def extract_final_text(log_path: Path) -> str:
    final_text = None
    for line in log_path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            evt = json.loads(line)
        except json.JSONDecodeError:
            continue
        if evt.get("type") == "final" and isinstance(evt.get("text"), str):
            final_text = evt["text"]
    if not final_text:
        raise ValueError(f"No 'final' event text found in {log_path}")
    return final_text


def extract_json_object_from_text(text: str) -> dict:
    # 1. Prefer fenced ```json ... ``` blocks
    fenced = re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL | re.IGNORECASE)
    for block in reversed(fenced):
        try:
            obj = json.loads(block)
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            continue

    # 2. Fallback: find outermost JSON object via raw_decode scanning
    decoder = json.JSONDecoder()
    for i, ch in enumerate(text):
        if ch == "{":
            try:
                obj, _ = decoder.raw_decode(text[i:])
                if isinstance(obj, dict):
                    return obj
            except json.JSONDecodeError:
                continue

    raise ValueError("Could not extract a valid JSON object from DeepSeek final response text.")


def run_doctor(pwsh_exe: str) -> int:
    cmd = [pwsh_exe, "-NoLogo", "-NoProfile", "-File", str(INVOKE_PS1), "-Mode", "Doctor"]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(proc.stdout.strip())
    if proc.stderr.strip():
        print(proc.stderr.strip(), file=sys.stderr)
    return proc.returncode


def run_job(
    pwsh_exe: str,
    job_name: str,
    task_file: Path | None,
    stage_files: list[Path],
    output_json: Path | None,
    expected_keys: list[str],
    reasoning_effort: str,
    timeout_seconds: int,
) -> dict:
    job_dir = (JOBS_ROOT / job_name).resolve()
    if not str(job_dir).lower().startswith(str(JOBS_ROOT.resolve()).lower() + os.sep):
        raise ValueError(f"Job directory must live under {JOBS_ROOT}: {job_dir}")
    job_dir.mkdir(parents=True, exist_ok=True)

    # Stage optional input files into <job_dir>\inputs\
    if stage_files:
        inputs_dir = job_dir / "inputs"
        inputs_dir.mkdir(parents=True, exist_ok=True)
        for src in stage_files:
            src_resolved = src.resolve()
            if not src_resolved.is_file():
                raise FileNotFoundError(f"Staged input file not found: {src_resolved}")
            shutil.copy2(src_resolved, inputs_dir / src_resolved.name)

    # Resolve or copy task.md inside job_dir
    if task_file is None:
        staged_task = job_dir / "task.md"
        if not staged_task.is_file():
            raise FileNotFoundError(f"Expected task.md inside {job_dir}, or pass --task-file")
    else:
        src_task = task_file.resolve()
        if not src_task.is_file():
            raise FileNotFoundError(f"Task file not found: {src_task}")
        if str(src_task).lower().startswith(str(job_dir).lower() + os.sep):
            staged_task = src_task
        else:
            staged_task = job_dir / "task.md"
            shutil.copy2(src_task, staged_task)

    cmd = [
        pwsh_exe,
        "-NoLogo",
        "-NoProfile",
        "-File",
        str(INVOKE_PS1),
        "-Mode",
        "Run",
        "-TaskFile",
        str(staged_task),
        "-JobDirectory",
        str(job_dir),
        "-TimeoutSeconds",
        str(timeout_seconds),
        "-ReasoningEffort",
        reasoning_effort,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(
            f"DeepSeekHarness failed (exit={proc.returncode}).\n"
            f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )

    meta = parse_harness_meta(proc.stdout)
    stdout_log = Path(meta["stdout"])
    final_text = extract_final_text(stdout_log)

    summary = {
        "job_dir": str(job_dir),
        "stdout_log": str(stdout_log),
        "stderr_log": str(meta.get("stderr", "")),
        "final_text_chars": len(final_text),
    }

    if output_json is not None:
        parsed = extract_json_object_from_text(final_text)
        missing = [k for k in expected_keys if k not in parsed or not str(parsed[k]).strip()]
        if missing:
            raise ValueError(
                f"Extracted JSON is missing required non-empty keys: {missing}. "
                f"Found keys: {list(parsed.keys())}"
            )
        output_json.parent.mkdir(parents=True, exist_ok=True)
        output_json.write_text(json.dumps(parsed, ensure_ascii=False, indent=2), encoding="utf-8")
        summary["output_json"] = str(output_json)
        summary["extracted_keys"] = list(parsed.keys())
        summary["char_counts"] = {k: len(str(v)) for k, v in parsed.items()}

    return summary


def run_batch(
    pwsh_exe: str,
    job_name: str,
    batch_config_path: Path,
    stage_files: list[Path],
    output_json: Path,
    reasoning_effort: str,
    timeout_seconds: int,
) -> dict:
    """Run one isolated DeepSeekHarness job per prompt in parallel and combine raw outputs verbatim."""
    cfg = json.loads(batch_config_path.read_text(encoding="utf-8"))
    prompts: dict[str, str] = cfg["prompts"]
    template: str = cfg["task_template"]

    def _run_one(key: str, prompt_text: str) -> tuple[str, str, dict]:
        sub_job_name = f"{job_name}/{key}"
        sub_job_dir = (JOBS_ROOT / sub_job_name).resolve()
        sub_job_dir.mkdir(parents=True, exist_ok=True)
        task_path = sub_job_dir / "task.md"
        task_path.write_text(
            template.replace("{{KEY}}", key).replace("{{PROMPT}}", prompt_text),
            encoding="utf-8",
        )
        meta = run_job(
            pwsh_exe=pwsh_exe,
            job_name=sub_job_name,
            task_file=task_path,
            stage_files=stage_files,
            output_json=None,
            expected_keys=[],
            reasoning_effort=reasoning_effort,
            timeout_seconds=timeout_seconds,
        )
        final_text = extract_final_text(Path(meta["stdout_log"]))
        parsed = extract_json_object_from_text(final_text)
        if key not in parsed or not str(parsed[key]).strip():
            raise ValueError(f"Key '{key}' missing/empty in DeepSeek output: {list(parsed.keys())}")
        return key, str(parsed[key]), meta

    combined: dict[str, str] = {}
    per_key_meta: dict[str, dict] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(prompts)) as ex:
        futs = {ex.submit(_run_one, k, p): k for k, p in prompts.items()}
        for fut in concurrent.futures.as_completed(futs):
            k, text_val, meta = fut.result()
            combined[k] = text_val
            per_key_meta[k] = meta

    # Preserve canonical key order from config
    ordered = {k: combined[k] for k in prompts.keys()}
    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(ordered, ensure_ascii=False, indent=2), encoding="utf-8")
    return {
        "job_root": str((JOBS_ROOT / job_name).resolve()),
        "output_json": str(output_json),
        "char_counts": {k: len(v) for k, v in ordered.items()},
        "stdout_logs": {k: per_key_meta[k]["stdout_log"] for k in prompts.keys()},
    }


def main():
    parser = argparse.ArgumentParser(description="Stage and invoke F:\\DeepSeekHarness via pwsh.")
    parser.add_argument("--mode", choices=["doctor", "run", "batch"], default="run")
    parser.add_argument("--pwsh", default=None, help="Explicit path to pwsh.exe")
    parser.add_argument("--job-name", help="Subdirectory name under F:\\DeepSeekHarness\\Jobs")
    parser.add_argument("--task-file", type=Path, default=None, help="Path to task.md")
    parser.add_argument("--batch-config", type=Path, default=None, help="JSON config for --mode batch")
    parser.add_argument(
        "--stage-file",
        dest="stage_files",
        action="append",
        type=Path,
        default=[],
        help="File(s) to copy into <job_dir>\\inputs\\",
    )
    parser.add_argument("--output-json", type=Path, default=None, help="Where to save extracted JSON")
    parser.add_argument(
        "--expected-keys",
        default="",
        help="Comma-separated list of required keys in extracted JSON",
    )
    parser.add_argument(
        "--reasoning-effort",
        choices=["off", "low", "high", "max"],
        default="low",
        help="DeepSeek reasoningEffort (default: low)",
    )
    parser.add_argument("--timeout", type=int, default=600, help="Timeout seconds (default: 600)")
    args = parser.parse_args()

    pwsh_exe = resolve_pwsh(args.pwsh)
    if args.mode == "doctor":
        sys.exit(run_doctor(pwsh_exe))

    if not args.job_name:
        parser.error("--job-name is required when --mode run/batch")

    if args.mode == "batch":
        if not args.batch_config or not args.output_json:
            parser.error("--batch-config and --output-json are required for --mode batch")
        summary = run_batch(
            pwsh_exe=pwsh_exe,
            job_name=args.job_name,
            batch_config_path=args.batch_config,
            stage_files=args.stage_files,
            output_json=args.output_json,
            reasoning_effort=args.reasoning_effort,
            timeout_seconds=args.timeout,
        )
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return

    expected = [k.strip() for k in args.expected_keys.split(",") if k.strip()]
    summary = run_job(
        pwsh_exe=pwsh_exe,
        job_name=args.job_name,
        task_file=args.task_file,
        stage_files=args.stage_files,
        output_json=args.output_json,
        expected_keys=expected,
        reasoning_effort=args.reasoning_effort,
        timeout_seconds=args.timeout,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
