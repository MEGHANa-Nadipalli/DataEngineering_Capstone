import logging
import subprocess
from datetime import datetime
from prefect import flow, task
from ingest import validate_and_load
from rag_pipeline import build_and_evaluate_rag

logging.basicConfig(
    filename="alerts.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

def alert_on_failure(task, task_run, state):
    msg = f"ALERT: Task '{task.name}' failed at {datetime.now().isoformat()} with state: {state.message}"
    logging.error(msg)
    print(msg)

@task(retries=2, retry_delay_seconds=3, on_failure=[alert_on_failure])
def task_ingest():
    validate_and_load()

@task(retries=2, retry_delay_seconds=3, on_failure=[alert_on_failure])
def task_dbt_build():
    cmds = [
        ["dbt", "snapshot", "--profiles-dir", "."],
        ["dbt", "run", "--profiles-dir", "."],
        ["dbt", "test", "--profiles-dir", "."],
    ]
    for cmd in cmds:
        subprocess.run(cmd, cwd="dbt_project", check=True)

@task(retries=1, on_failure=[alert_on_failure])
def task_rag_index():
    score = build_and_evaluate_rag()
    assert score >= 80.0, f"RAG Hit Rate @3 below threshold: {score}%"

@flow(name="retail-ai-elt-rag-pipeline", log_prints=True)
def main_pipeline():
    logging.info("Pipeline run started.")
    task_ingest()
    task_dbt_build()
    task_rag_index()
    logging.info("Pipeline run completed successfully.")

if __name__ == "__main__":
    main_pipeline()