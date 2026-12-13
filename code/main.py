"""CLI entrypoint for the HackerRank Orchestrate December 2026 campaign agent."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any, Iterable

CODE_DIR = Path(__file__).resolve().parent
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

from agent import DailyQuotaExhaustedError, GeminiLLMRunner, decide_case  # noqa: E402
from config import OUTPUT_COLUMNS, REQUIRED_DATASET_FILES, Config, load_config  # noqa: E402
from data import open_store  # noqa: E402
from media import load_media_index, run_media_indexing  # noqa: E402
from metrics import build_baseline_row  # noqa: E402
from verifier import JSON_COLUMNS, verify_plan  # noqa: E402


def write_plans_csv(plans: list[dict[str, Any]], output_path: Path) -> None:
    """Write plans to CSV with exact header, UTF-8, LF endings, and compact single-line JSON."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=OUTPUT_COLUMNS, lineterminator="\n")
        writer.writeheader()
        for plan in plans:
            row: dict[str, Any] = {}
            for col in OUTPUT_COLUMNS:
                val = plan.get(col)
                if col in JSON_COLUMNS:
                    if isinstance(val, str):
                        val = json.loads(val)
                    row[col] = json.dumps(val if val is not None else [], separators=(",", ":"), ensure_ascii=False)
                elif col == "rationale":
                    row[col] = " ".join(str(val or "").splitlines()).strip()
                else:
                    row[col] = "" if val is None else val
            writer.writerow(row)


def _list_generate_models(api_key: str) -> list[str]:
    from google import genai  # type: ignore

    client = genai.Client(api_key=api_key)
    names: list[str] = []
    for model in client.models.list():
        raw_name = getattr(model, "name", "") or ""
        short_name = raw_name.replace("models/", "")
        actions = getattr(model, "supported_actions", None) or []
        if not actions or "generateContent" in actions:
            names.append(short_name)
    return sorted(set(names))


def _check_key(label: str, api_key: str, target_models: Iterable[str]) -> bool:
    if not api_key:
        print(f"  [FAIL] {label}: missing (empty in code/.env)")
        return False

    print(f"  [INFO] {label}: present (len={len(api_key)}) — querying models.list()...")
    try:
        models = _list_generate_models(api_key)
    except Exception as exc:
        print(f"  [FAIL] {label}: models.list() error: {type(exc).__name__}: {exc}")
        return False

    flash_models = [m for m in models if "gemini" in m and ("flash" in m or "pro" in m)]
    print(f"  [OK]   {label}: {len(models)} callable model(s) found.")
    preview = ", ".join(flash_models[:12])
    if preview:
        print(f"         Gemini flash/pro preview: {preview}")

    all_ok = True
    for target in dict.fromkeys(target_models):
        if target in models:
            print(f"  [OK]   {label}: configured model '{target}' is available.")
        else:
            print(f"  [WARN] {label}: configured model '{target}' NOT found in models.list()!")
            all_ok = False
    return all_ok


def cmd_check(cfg: Config) -> int:
    print("=== Environment & Dataset Check ===")
    print(f"  Python      : {sys.version.split()[0]}")
    print(f"  Repo root   : {cfg.repo_root}")
    print(f"  Dataset dir : {cfg.dataset_dir}")
    print(f"  Output CSV  : {cfg.output_csv}")
    print(f"  Models      : VLM={cfg.gemini_model_vlm} | LLM={cfg.gemini_model} | HARD={cfg.gemini_model_hard}")
    print(f"  Limits      : VLM_RPM={cfg.vlm_rpm_limit} | LLM_RPM={cfg.llm_rpm_limit} | MAX_SPEND_USD={cfg.max_spend_usd}")

    missing = [f for f in REQUIRED_DATASET_FILES if not (cfg.dataset_dir / f).exists()]
    briefs_dir = cfg.dataset_dir / "campaign_briefs"
    media_dir = cfg.dataset_dir / "media"
    if not briefs_dir.is_dir():
        missing.append("campaign_briefs/")
    if not media_dir.is_dir():
        missing.append("media/")

    if missing:
        print(f"  [FAIL] Missing dataset items: {', '.join(missing)}")
        return 1
    brief_count = len(list(briefs_dir.glob("*.md")))
    media_count = sum(1 for p in media_dir.rglob("*") if p.is_file())
    print(f"  [OK]   All required dataset files present ({brief_count} briefs, {media_count} media files).")

    print("\n=== Package Check ===")
    try:
        import google.genai  # type: ignore  # noqa: F401

        print("  [OK]   google-genai imported.")
    except ImportError:
        print("  [FAIL] google-genai is NOT installed. Run: pip install -r code/requirements.txt")
        return 1

    print("\n=== Gemini API Key & Model Check ===")
    vlm_ok = _check_key("GEMINI_API_KEY_VLM", cfg.gemini_api_key_vlm, [cfg.gemini_model_vlm])
    llm_ok = _check_key("GEMINI_API_KEY_LLM", cfg.gemini_api_key_llm, [cfg.gemini_model, cfg.gemini_model_hard])

    if cfg.gemini_api_key_vlm and cfg.gemini_api_key_llm and cfg.gemini_api_key_vlm == cfg.gemini_api_key_llm:
        print("  [WARN] VLM and LLM keys are identical; they share one rate-limit pool.")

    if vlm_ok and llm_ok:
        print("\n[SUCCESS] Hour 0-1 setup check passed! Ready for Hour 1-3.")
        return 0
    print("\n[WARN] Check completed with warnings/failures. Fix code/.env and re-run: python code/main.py check")
    return 1


def cmd_baseline(cfg: Config, input_path: Path, output_path: Path, limit: int | None) -> int:
    store = open_store(cfg)
    try:
        requests = store.load_requests(input_path)
        if limit is not None:
            requests = requests[:limit]

        plans: list[dict[str, Any]] = []
        failed_cases: list[tuple[str, list[str]]] = []
        for req in requests:
            bundle, _ = store.get_case_evidence(req)
            plan = build_baseline_row(bundle)
            errs = verify_plan(plan, bundle)
            if errs:
                failed_cases.append((req["case_id"], errs))
            plans.append(plan)

        write_plans_csv(plans, output_path)
        print(f"Wrote {len(plans)} baseline rows -> {output_path}")
        if failed_cases:
            print(f"[FAIL] {len(failed_cases)} case(s) failed verifier:")
            for cid, errs in failed_cases[:10]:
                print(f"  - {cid}: {'; '.join(errs)}")
            return 1
        print(f"[SUCCESS] All {len(plans)} baseline plans passed deterministic verifier!")
        return 0
    finally:
        store.close()


def _load_checkpoint(path: Path) -> dict[str, tuple[dict[str, Any], str]]:
    out: dict[str, tuple[dict[str, Any], str]] = {}
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
            st = rec.get("status", "pass")
            # Do not freeze fallback_draft rows so resumes automatically retry them
            if st == "fallback_draft":
                continue
            out[rec["case_id"]] = (rec["plan"], st)
        except Exception:
            continue
    return out


def _append_checkpoint(path: Path, case_id: str, plan: dict[str, Any], status: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps({"case_id": case_id, "status": status, "plan": plan}, separators=(",", ":"), ensure_ascii=False) + "\n")


def cmd_run(
    cfg: Config,
    input_path: Path,
    output_path: Path,
    limit: int | None,
    checkpoint_path: Path | None,
    use_cache: bool,
    resume: bool,
) -> int:
    if not cfg.has_llm_key:
        print("[FAIL] GEMINI_API_KEY_LLM is empty in code/.env")
        return 1

    system_prompt = (cfg.prompts_dir / "agent_system.md").read_text(encoding="utf-8")
    media_index = load_media_index(cfg.media_index_path)
    ckpt_file = checkpoint_path or (cfg.cache_dir / f"ckpt_{output_path.stem}.jsonl")
    ckpt = _load_checkpoint(ckpt_file) if resume else {}
    if not resume and ckpt_file.exists():
        ckpt_file.unlink()

    store = open_store(cfg)
    runner = GeminiLLMRunner(cfg)
    status_counts: dict[str, int] = {"pass": 0, "repaired": 0, "escalated": 0, "fallback_draft": 0}
    try:
        requests = store.load_requests(input_path)
        if limit is not None:
            requests = requests[:limit]

        print(
            f"Running agent on {len(requests)} case(s) | model={cfg.gemini_model} "
            f"| hard={cfg.gemini_model_hard} | media_index={len(media_index)} | resumed={len(ckpt)}"
        )

        plans: list[dict[str, Any]] = []
        for idx, req in enumerate(requests, start=1):
            cid = req["case_id"]
            if cid in ckpt:
                plan, status = ckpt[cid]
                plans.append(plan)
                status_counts[status] = status_counts.get(status, 0) + 1
                continue

            bundle, tool_log = store.get_case_evidence(req)
            try:
                plan, status = decide_case(
                    cfg=cfg,
                    runner=runner,
                    system_prompt=system_prompt,
                    bundle=bundle,
                    tool_log=tool_log,
                    media_index=media_index,
                    use_cache=use_cache,
                )
            except DailyQuotaExhaustedError as exc:
                print(
                    f"\n[STOP] Daily free-tier quota exhausted at [{idx}/{len(requests)}] {cid}.\n"
                    f"  Saved {len(plans)} completed case(s) to checkpoint ({ckpt_file}).\n"
                    f"  Switch GEMINI_MODEL in code/.env (e.g. gemini-3.1-flash-lite) or wait for reset, then re-run:\n"
                    f"  python code/main.py run\n"
                    f"  Details: {str(exc)[:300]}"
                )
                return 2
            _append_checkpoint(ckpt_file, cid, plan, status)
            plans.append(plan)
            status_counts[status] = status_counts.get(status, 0) + 1
            if idx % 10 == 0 or idx == len(requests) or idx <= 5:
                print(
                    f"  [{idx}/{len(requests)}] {cid} -> {status} "
                    f"(api_calls={runner.api_calls}, cache_hits={runner.cache_hits})",
                    flush=True,
                )

        write_plans_csv(plans, output_path)
        print(f"\nWrote {len(plans)} agent rows -> {output_path}")
        print(f"Statuses: {status_counts} | API calls: {runner.api_calls} | Cache hits: {runner.cache_hits}")
        return 0
    finally:
        store.close()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Marketing budget allocation agent CLI")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="Verify dataset files, packages, API keys, and model IDs")

    p_base = sub.add_parser("baseline", help="Generate solver-only feasible baseline CSV and verify it")
    p_base.add_argument("--input", default="", help="Input requests CSV (default: dataset/marketing_requests.csv)")
    p_base.add_argument("--output", default="", help="Output CSV path (default: OUTPUT_CSV from config)")
    p_base.add_argument("--limit", type=int, default=None, help="Optional max rows to process")

    p_media = sub.add_parser("index-media", help="Pre-index local media files with Gemini VLM into cache/media_index.json")
    p_media.add_argument("--limit", type=int, default=None, help="Optional max files to index in this run")
    p_media.add_argument("--force", action="store_true", help="Re-index files even if already cached")

    p_run = sub.add_parser("run", help="Run the hybrid Gemini agent and write verified output CSV")
    p_run.add_argument("--input", default="", help="Input requests CSV (default: dataset/marketing_requests.csv)")
    p_run.add_argument("--output", default="", help="Output CSV path (default: OUTPUT_CSV from config)")
    p_run.add_argument("--limit", type=int, default=None, help="Optional max rows to process")
    p_run.add_argument("--no-cache", action="store_true", help="Bypass prompt-hash response cache")
    p_run.add_argument("--fresh", action="store_true", help="Ignore existing checkpoint and start fresh")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    cfg = load_config()

    if args.command == "check":
        return cmd_check(cfg)

    if args.command == "baseline":
        inp = Path(args.input) if args.input else cfg.dataset_dir / "marketing_requests.csv"
        if not inp.is_absolute():
            inp = cfg.repo_root / inp
        out = Path(args.output) if args.output else cfg.output_csv
        if not out.is_absolute():
            out = cfg.repo_root / out
        return cmd_baseline(cfg, inp, out, args.limit)

    if args.command == "index-media":
        return run_media_indexing(cfg, limit=args.limit, force=args.force)

    if args.command == "run":
        inp = Path(args.input) if args.input else cfg.dataset_dir / "marketing_requests.csv"
        if not inp.is_absolute():
            inp = cfg.repo_root / inp
        out = Path(args.output) if args.output else cfg.output_csv
        if not out.is_absolute():
            out = cfg.repo_root / out
        return cmd_run(
            cfg=cfg,
            input_path=inp,
            output_path=out,
            limit=args.limit,
            checkpoint_path=None,
            use_cache=not args.no_cache,
            resume=not args.fresh,
        )

    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
