"""End-to-end CLI tests for init-sample and simulate."""

import json
from pathlib import Path

from ticket_triage_sim.cli import main


def test_end_to_end_init_sample_and_simulate_deterministic(tmp_path: Path) -> None:
    sample_dir = tmp_path / "sample"
    now_iso = "2026-12-01T12:00:00Z"

    rc_init = main(["init-sample", "--out-dir", str(sample_dir), "--now", now_iso])
    assert rc_init == 0
    assert (sample_dir / "tickets.json").is_file()
    assert (sample_dir / "slas.json").is_file()
    assert (sample_dir / "rules.json").is_file()

    md1 = tmp_path / "triage1.md"
    json1 = tmp_path / "triage1.json"
    rc_sim1 = main(
        [
            "simulate",
            "--tickets",
            str(sample_dir / "tickets.json"),
            "--slas",
            str(sample_dir / "slas.json"),
            "--rules",
            str(sample_dir / "rules.json"),
            "--now",
            now_iso,
            "--md",
            str(md1),
            "--json",
            str(json1),
        ]
    )
    assert rc_sim1 == 0
    assert md1.is_file()
    assert json1.is_file()

    md2 = tmp_path / "triage2.md"
    json2 = tmp_path / "triage2.json"
    rc_sim2 = main(
        [
            "simulate",
            "--tickets",
            str(sample_dir / "tickets.json"),
            "--slas",
            str(sample_dir / "slas.json"),
            "--rules",
            str(sample_dir / "rules.json"),
            "--now",
            now_iso,
            "--md",
            str(md2),
            "--json",
            str(json2),
        ]
    )
    assert rc_sim2 == 0
    assert json1.read_text(encoding="utf-8") == json2.read_text(encoding="utf-8")
    assert md1.read_text(encoding="utf-8") == md2.read_text(encoding="utf-8")

    payload = json.loads(json1.read_text(encoding="utf-8"))
    assert payload["total_tickets"] == 12
    assert payload["summary_counts"]["BREACHED"] >= 1
    assert payload["summary_counts"]["AT_RISK"] >= 1
    assert payload["summary_counts"]["ON_TRACK"] >= 1
    queues = {t["routed_queue"] for t in payload["tickets"]}
    assert queues == {"Security-IR", "Tier 3", "Tier 2", "Tier 1"}
