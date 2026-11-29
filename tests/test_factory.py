"""Regression tests for factory merge policy and hosted CI evidence."""

import runpy
import subprocess
from pathlib import Path

import pytest


FACTORY = Path(__file__).resolve().parents[1] / "factory"


@pytest.fixture
def job_context(tmp_path):
    namespace = runpy.run_path(str(FACTORY / "bin" / "job"))
    policy = namespace["require_merge_policy"]
    policy.__globals__["JOBS"] = tmp_path
    policy.__globals__["git"] = lambda *args: subprocess.CompletedProcess(args, 0, "abc\n")
    job = {
        "id": "001-example", "round": 1, "agents": {"reviewers": {"code": "model"}},
        "intake": {"risk": "low", "surfaces": []}, "reviews": {"code": "PASS"},
    }
    directory = tmp_path / job["id"]
    reports = directory / "round-1"
    reports.mkdir(parents=True)
    evidence = {"GATE": "PASS", "COMMIT": "abc", "BASE": "def", "HUMAN-REVIEW": "no"}
    (reports / "checks.md").write_text("GATE: PASS\nCOMMIT: abc\nBASE: def\n")
    (reports / "review-code.md").write_text("VERDICT: PASS\nCOMMIT: abc\nBASE: def\n")
    return namespace, job, directory, evidence


@pytest.mark.parametrize("score", ["90", "100", "89", "", "NaN", "101"])
def test_confidence_threshold(job_context, score):
    namespace, job, directory, evidence = job_context
    (directory / "decision.md").write_text(
        f"APPROVE\nCONFIDENCE: {score}\nCOMMIT: abc\nBASE: def\nROUND: 1\n"
    )
    policy = namespace["require_merge_policy"]
    if score in {"90", "100"}:
        policy(job, evidence)
    else:
        with pytest.raises(namespace["Refused"], match="confidence"):
            policy(job, evidence)


@pytest.mark.parametrize("case", ["stale-review", "stale-decision", "protected-path", "medium-risk"])
def test_score_cannot_override_merge_policy(job_context, case):
    namespace, job, directory, evidence = job_context
    approval_commit = "other" if case == "stale-decision" else "abc"
    (directory / "decision.md").write_text(
        f"APPROVE\nCONFIDENCE: 100\nCOMMIT: {approval_commit}\nBASE: def\nROUND: 1\n"
    )
    if case == "stale-review":
        (directory / "round-1" / "review-code.md").write_text("VERDICT: PASS\nCOMMIT: old\nBASE: def\n")
    if case == "protected-path":
        evidence["HUMAN-REVIEW"] = "yes"
    if case == "medium-risk":
        job["intake"]["risk"] = "medium"
    with pytest.raises(namespace["Refused"]):
        namespace["require_merge_policy"](job, evidence)


def test_rules_must_require_strict_ci_from_github_actions(job_context, monkeypatch):
    namespace, _, _, _ = job_context
    require_strict_ci = namespace["require_strict_ci"]
    check = {"context": "factory-ci", "integration_id": 15368}
    parameters = {"strict_required_status_checks_policy": True, "required_status_checks": [check]}
    rules = [{"type": "pull_request"}, {"type": "required_status_checks", "parameters": parameters}]
    monkeypatch.setitem(require_strict_ci.__globals__, "gh_json", lambda *args: rules)
    require_strict_ci("owner/repo")
    parameters["strict_required_status_checks_policy"] = False
    with pytest.raises(namespace["Refused"], match="strict"):
        require_strict_ci("owner/repo")
    parameters["strict_required_status_checks_policy"] = True
    check["integration_id"] = 0
    with pytest.raises(namespace["Refused"], match="strict"):
        require_strict_ci("owner/repo")


def test_gate_discards_result_when_pr_head_changes(tmp_path, monkeypatch):
    namespace = runpy.run_path(str(FACTORY / "bin" / "gate"))
    verify_job = namespace["verify_job"]
    environment = verify_job.__globals__
    directory = tmp_path / "001-example"
    reports = directory / "round-1"
    reports.mkdir(parents=True)
    (directory / "job.json").write_text(
        '{"stage":"gate","pr":1,"branch":"factory/001-example","round":1,"worktree":"unused"}'
    )
    report = reports / "checks.md"
    report.write_text("old report")

    def checked(worktree, *args):
        return {
            ("git", "rev-parse", "HEAD"): "abc",
            ("git", "diff", "--no-renames", "--name-only", "-z", "def...abc"): "factory/bin/job\0",
        }.get(args, "")

    refs = {"headRefOid": "abc", "headRefName": "factory/001-example",
            "baseRefName": "main", "baseRefOid": "def", "isCrossRepository": False}
    monkeypatch.setitem(environment, "checked", checked)
    monkeypatch.setitem(environment, "hosted_check", lambda *_: ("PASS", "https://example.com/run"))
    results = iter([refs, {**refs, "headRefOid": "new"}])
    monkeypatch.setitem(environment, "pr_refs", lambda *_: next(results))
    with pytest.raises(ValueError, match="PR refs changed"):
        verify_job(directory)
    assert not report.exists()

    monkeypatch.setitem(environment, "pr_refs", lambda *_: refs)
    assert verify_job(directory) == "PASS"
    assert "HUMAN-REVIEW: yes" in report.read_text()


@pytest.mark.parametrize("score", [89, 90])
def test_merge_pins_head_or_hands_off(job_context, monkeypatch, score):
    namespace, job, directory, _ = job_context
    cmd_merge = namespace["cmd_merge"]
    environment = cmd_merge.__globals__
    job.update(pr=42, branch="factory/001-example", stage="approve")
    (directory / "round-1" / "checks.md").write_text(
        "GATE: PASS\nCOMMIT: abc\nBASE: def\nHUMAN-REVIEW: no\n"
    )
    (directory / "decision.md").write_text(
        f"APPROVE\nCONFIDENCE: {score}\nCOMMIT: abc\nBASE: def\nROUND: 1\n"
    )

    calls = []

    def git(job, *args, **kwargs):
        output = {
            ("rev-parse", "HEAD"): "abc",
            ("rev-parse", "origin/main"): "def",
        }
        return subprocess.CompletedProcess(args, 0, output.get(args, ""))

    def github_read(*args):
        if args[0] == "repo":
            return {"nameWithOwner": "owner/repo"}
        return {"state": "OPEN", "headRefOid": "abc", "baseRefName": "main",
                "headRefName": job["branch"], "isCrossRepository": False, "isDraft": False}

    def advance(job, stage):
        job["stage"] = stage
        return job

    monkeypatch.setitem(environment, "git", git)
    monkeypatch.setitem(environment, "gh_json", github_read)
    monkeypatch.setitem(environment, "gh", lambda *args: calls.append(args))
    monkeypatch.setitem(environment, "pr_state", lambda _: "MERGED" if calls else "OPEN")
    monkeypatch.setitem(environment, "require_strict_ci", lambda _: None)
    monkeypatch.setitem(environment, "sync", lambda job: job)
    monkeypatch.setitem(environment, "advance", advance)
    monkeypatch.setitem(environment, "save", lambda _: None)

    cmd_merge(job)

    if score == 90:
        assert calls == [("pr", "merge", "42", "--merge", "--match-head-commit", "abc")]
        assert job["stage"] == "merged"
    else:
        assert calls == []
        assert job["stage"] == "needs-human"
        assert "confidence" in (directory / "decision.md").read_text()
