"""One-time Gemini VLM media pre-indexer and cached lookup helpers."""

from __future__ import annotations

import json
import mimetypes
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config import Config

INLINE_MAX_BYTES = 18 * 1024 * 1024  # keep safely below 20 MB inline limit
_JSON_FENCE_RE = re.compile(r"^```(?:json)?\s*|\s*```$", re.MULTILINE)


def _strip_json_fences(text: str) -> str:
    return _JSON_FENCE_RE.sub("", text.strip()).strip()


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_media_index(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def save_media_index(path: Path, index: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(index, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


def append_usage_record(ledger_path: Path, record: dict[str, Any]) -> None:
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    with ledger_path.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(record, separators=(",", ":"), ensure_ascii=False) + "\n")


def _extract_tokens(response: Any) -> tuple[int, int]:
    usage = getattr(response, "usage_metadata", None)
    if usage is None:
        return 0, 0
    in_tok = int(getattr(usage, "prompt_token_count", 0) or 0)
    out_tok = int(getattr(usage, "candidates_token_count", 0) or 0)
    return in_tok, out_tok


def _wait_rate_limit(last_call_ts: float, rpm_limit: int) -> float:
    min_gap = 60.0 / max(1, rpm_limit)
    elapsed = time.monotonic() - last_call_ts
    if last_call_ts > 0 and elapsed < min_gap:
        time.sleep(min_gap - elapsed)
    return time.monotonic()


def _is_retryable_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    return any(tok in msg for tok in ("429", "resource_exhausted", "quota", "503", "unavailable", "timeout", "deadline"))


def _index_one_file(
    client: Any,
    cfg: Config,
    rel_media_path: str,
    abs_path: Path,
    prompt_text: str,
) -> tuple[dict[str, Any], int, int, float]:
    from google.genai import types  # type: ignore

    mime_type, _ = mimetypes.guess_type(str(abs_path))
    if not mime_type:
        mime_type = "video/mp4" if abs_path.suffix.lower() == ".mp4" else "image/jpeg"

    file_size = abs_path.stat().st_size
    uploaded_file = None
    t0 = time.monotonic()

    try:
        if file_size <= INLINE_MAX_BYTES:
            part = types.Part.from_bytes(data=abs_path.read_bytes(), mime_type=mime_type)
            contents: list[Any] = [part, prompt_text]
        else:
            uploaded_file = client.files.upload(file=str(abs_path))
            # Wait for video processing
            for _ in range(60):
                state = getattr(uploaded_file, "state", None)
                state_name = getattr(state, "name", str(state or "")).upper()
                if state_name in ("ACTIVE", ""):
                    break
                if state_name == "FAILED":
                    raise RuntimeError(f"Gemini File API failed processing {rel_media_path}")
                time.sleep(2.0)
                uploaded_file = client.files.get(name=uploaded_file.name)
            contents = [uploaded_file, prompt_text]

        gen_cfg = types.GenerateContentConfig(
            temperature=0.1,
            response_mime_type="application/json",
        )
        response = client.models.generate_content(
            model=cfg.gemini_model_vlm,
            contents=contents,
            config=gen_cfg,
        )
        elapsed = round(time.monotonic() - t0, 2)
        in_tok, out_tok = _extract_tokens(response)
        raw = getattr(response, "text", "") or ""
        parsed = json.loads(_strip_json_fences(raw))
        if not isinstance(parsed, dict):
            raise ValueError("VLM response JSON is not an object")
        parsed["media_path"] = rel_media_path
        parsed["indexed_model"] = cfg.gemini_model_vlm
        parsed["file_size_bytes"] = file_size
        return parsed, in_tok, out_tok, elapsed
    finally:
        if uploaded_file is not None:
            try:
                client.files.delete(name=uploaded_file.name)
            except Exception:
                pass


def list_all_media_files(dataset_dir: Path) -> list[tuple[str, Path]]:
    media_root = dataset_dir / "media"
    items: list[tuple[str, Path]] = []
    for p in sorted(media_root.rglob("*")):
        if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png", ".mp4", ".mov", ".webm"}:
            rel = p.relative_to(dataset_dir).as_posix()
            items.append((rel, p))
    return items


def run_media_indexing(
    cfg: Config,
    limit: int | None = None,
    force: bool = False,
) -> int:
    if not cfg.has_vlm_key:
        print("[FAIL] GEMINI_API_KEY_VLM is empty in code/.env")
        return 1

    from google import genai  # type: ignore

    prompt_path = cfg.prompts_dir / "media_index.md"
    prompt_text = prompt_path.read_text(encoding="utf-8")
    all_files = list_all_media_files(cfg.dataset_dir)
    index = {} if force else load_media_index(cfg.media_index_path)

    todo = [(rel, p) for rel, p in all_files if force or rel not in index]
    if limit is not None:
        todo = todo[:limit]

    print(f"Media inventory: {len(all_files)} total | {len(index)} cached | {len(todo)} to index now")
    if not todo:
        print(f"[OK] Media index already complete at {cfg.media_index_path}")
        return 0

    client = genai.Client(api_key=cfg.gemini_api_key_vlm)
    last_ts = 0.0
    failures: list[tuple[str, str]] = []

    for i, (rel, abs_path) in enumerate(todo, start=1):
        print(f"[{i}/{len(todo)}] Indexing {rel} ({abs_path.stat().st_size // 1024} KB)...", flush=True)
        success = False
        for attempt in range(1, cfg.max_retries + 1):
            last_ts = _wait_rate_limit(last_ts, cfg.vlm_rpm_limit)
            try:
                entry, in_tok, out_tok, elapsed = _index_one_file(client, cfg, rel, abs_path, prompt_text)
                index[rel] = entry
                save_media_index(cfg.media_index_path, index)
                append_usage_record(cfg.usage_ledger_path, {
                    "ts": _utc_now(),
                    "stage": "media_index",
                    "key_role": "vlm",
                    "model": cfg.gemini_model_vlm,
                    "ref": rel,
                    "input_tokens": in_tok,
                    "output_tokens": out_tok,
                    "latency_s": elapsed,
                })
                print(f"  [OK] {entry.get('media_type', '?')} | in={in_tok} out={out_tok} tok | {elapsed}s")
                success = True
                break
            except Exception as exc:
                if attempt < cfg.max_retries and _is_retryable_error(exc):
                    wait_s = min(60.0, 2.0 ** attempt * 2.0)
                    print(f"  [RETRY {attempt}/{cfg.max_retries}] {type(exc).__name__}: {exc} (sleeping {wait_s:.0f}s)")
                    time.sleep(wait_s)
                else:
                    msg = f"{type(exc).__name__}: {exc}"
                    print(f"  [FAIL] {msg}")
                    failures.append((rel, msg))
                    break
        if not success:
            # Keep going so other files still get checkpointed
            continue

    print(f"\nIndexed {len(index)}/{len(all_files)} total assets -> {cfg.media_index_path}")
    if failures:
        print(f"[WARN] {len(failures)} file(s) failed:")
        for rel, msg in failures[:10]:
            print(f"  - {rel}: {msg}")
        return 1
    return 0


def lookup_media_for_ads(ads: list[dict[str, Any]], media_index: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Return concise cached media observations keyed by ad_id for ads that have media."""
    out: dict[str, dict[str, Any]] = {}
    for ad in ads:
        mpath = (ad.get("media_path") or "").strip()
        if not mpath:
            continue
        norm = mpath.replace("\\", "/")
        if norm in media_index:
            out[ad["ad_id"]] = media_index[norm]
    return out
