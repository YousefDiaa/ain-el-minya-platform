"""Worker package entry point and CLI runner."""
from app.worker.jobs import (
    aggregate_daily_snapshots_job,
    analyze_report_job,
    run_sla_check_job,
)
from app.worker.worker_settings import WorkerSettings

__all__ = [
    "WorkerSettings",
    "analyze_report_job",
    "run_sla_check_job",
    "aggregate_daily_snapshots_job",
]

if __name__ == "__main__":
    from arq import run_worker
    run_worker(WorkerSettings)
