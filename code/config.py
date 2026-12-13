"""Central configuration loader for the HackerRank Orchestrate December 2026 agent."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parent
REPO_ROOT = CODE_DIR.parent
ENV_PATH = CODE_DIR / ".env"


def _load_dotenv_file(path: Path) -> None:
    """Load key=value pairs from .env without overriding existing environment variables."""
    try:
        from dotenv import load_dotenv  # type: ignore

        load_dotenv(path, override=False)
        return
    except ImportError:
        pass

    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


_load_dotenv_file(ENV_PATH)


@dataclass(frozen=True)
class Config:
    repo_root: Path
    code_dir: Path
    dataset_dir: Path
    output_csv: Path
    cache_dir: Path
    llm_cache_dir: Path
    media_index_path: Path
    traces_dir: Path
    prompts_dir: Path
    evaluation_dir: Path
    usage_ledger_path: Path

    gemini_api_key_vlm: str
    gemini_api_key_llm: str
    gemini_api_key_judge: str

    gemini_model_vlm: str
    gemini_model: str
    gemini_model_hard: str

    vlm_rpm_limit: int
    llm_rpm_limit: int
    max_retries: int
    max_spend_usd: float
    max_concurrency: int

    @property
    def has_vlm_key(self) -> bool:
        return bool(self.gemini_api_key_vlm)

    @property
    def has_llm_key(self) -> bool:
        return bool(self.gemini_api_key_llm)


def _get_int(name: str, default: int) -> int:
    val = os.getenv(name, "").strip()
    return int(val) if val else default


def _get_float(name: str, default: float) -> float:
    val = os.getenv(name, "").strip()
    return float(val) if val else default


def load_config() -> Config:
    dataset_rel = os.getenv("DATASET_DIR", "dataset").strip() or "dataset"
    output_rel = os.getenv("OUTPUT_CSV", "output.csv").strip() or "output.csv"

    dataset_dir = Path(dataset_rel)
    if not dataset_dir.is_absolute():
        dataset_dir = REPO_ROOT / dataset_dir

    output_csv = Path(output_rel)
    if not output_csv.is_absolute():
        output_csv = REPO_ROOT / output_csv

    cache_dir = CODE_DIR / "cache"
    llm_key = os.getenv("GEMINI_API_KEY_LLM", "").strip()
    vlm_key = os.getenv("GEMINI_API_KEY_VLM", "").strip()
    judge_key = os.getenv("GEMINI_API_KEY_JUDGE", "").strip() or llm_key

    return Config(
        repo_root=REPO_ROOT,
        code_dir=CODE_DIR,
        dataset_dir=dataset_dir,
        output_csv=output_csv,
        cache_dir=cache_dir,
        llm_cache_dir=cache_dir / "llm_cache",
        media_index_path=cache_dir / "media_index.json",
        traces_dir=CODE_DIR / "traces",
        prompts_dir=CODE_DIR / "prompts",
        evaluation_dir=CODE_DIR / "evaluation",
        usage_ledger_path=cache_dir / "usage_ledger.jsonl",
        gemini_api_key_vlm=vlm_key,
        gemini_api_key_llm=llm_key,
        gemini_api_key_judge=judge_key,
        gemini_model_vlm=os.getenv("GEMINI_MODEL_VLM", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite",
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite",
        gemini_model_hard=os.getenv("GEMINI_MODEL_HARD", "gemini-3.5-flash").strip() or "gemini-3.5-flash",
        vlm_rpm_limit=max(1, _get_int("VLM_RPM_LIMIT", 10)),
        llm_rpm_limit=max(1, _get_int("LLM_RPM_LIMIT", 10)),
        max_retries=max(1, _get_int("MAX_RETRIES", 5)),
        max_spend_usd=max(0.0, _get_float("MAX_SPEND_USD", 0.0)),
        max_concurrency=max(1, _get_int("MAX_CONCURRENCY", 2)),
    )


REQUIRED_DATASET_FILES = (
    "marketing_requests.csv",
    "sample_marketing_requests.csv",
    "sample_output.csv",
    "ads.sqlite",
    "ad_limits.sqlite",
    "ab_tests.sqlite",
    "case_scopes.sqlite",
    "delivery_report.sqlite",
    "outcome_reports.sqlite",
    "secondary_reports.sqlite",
    "video_segment_metrics.sqlite",
)

OUTPUT_COLUMNS = [
    "case_id",
    "allocations_json",
    "unallocated_budget_usd",
    "decision_metrics_json",
    "creative_recommendations_json",
    "comparisons_json",
    "evidence_refs_json",
    "rationale",
]
