import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import dagster as dg

DBT_PROJECT_DIR = Path(__file__).resolve().parents[5] / "kumparan_dbt"


@dg.asset_check(
    asset=dg.AssetKey(["articles"]),
    name="source_freshness",
    description="Runs `dbt source freshness` for the articles source.",
)
def source_freshness() -> dg.AssetCheckResult:
    dbt = shutil.which("dbt")
    if dbt is None:
        return dg.AssetCheckResult(
            passed=False,
            severity=dg.AssetCheckSeverity.ERROR,
            metadata={"error": "dbt executable not found on PATH"},
        )

    # ponytail: temp target/log paths keep this from racing the dbt build on target/.
    with tempfile.TemporaryDirectory() as target_path:
        proc = subprocess.run(
            [
                dbt,
                "source",
                "freshness",
                "--project-dir",
                str(DBT_PROJECT_DIR),
                "--profiles-dir",
                str(DBT_PROJECT_DIR),
                "--target-path",
                target_path,
                "--log-path",
                str(Path(target_path) / "logs"),
                "--select",
                "source:kumparan",
            ],
            capture_output=True,
            text=True,
        )
        sources_file = Path(target_path) / "sources.json"
        if not sources_file.exists():
            return dg.AssetCheckResult(
                passed=False,
                severity=dg.AssetCheckSeverity.ERROR,
                metadata={
                    "error": "dbt did not write sources.json",
                    "returncode": proc.returncode,
                    "stderr": proc.stderr[-2000:],
                },
            )
        results = json.loads(sources_file.read_text()).get("results", [])

    statuses = {result["unique_id"]: result["status"] for result in results}
    metadata = {
        "statuses": statuses,
        "max_loaded_at": {
            result["unique_id"]: str(result.get("max_loaded_at")) for result in results
        },
    }

    if not statuses:
        return dg.AssetCheckResult(
            passed=False,
            severity=dg.AssetCheckSeverity.ERROR,
            metadata={**metadata, "error": "dbt returned no freshness results"},
        )
    if any(status == "error" for status in statuses.values()):
        return dg.AssetCheckResult(
            passed=False, severity=dg.AssetCheckSeverity.ERROR, metadata=metadata
        )
    if any(status == "warn" for status in statuses.values()):
        return dg.AssetCheckResult(
            passed=False, severity=dg.AssetCheckSeverity.WARN, metadata=metadata
        )
    return dg.AssetCheckResult(passed=True, metadata=metadata)
