import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"
INTAKE = WORKFLOWS / "validate-new-provider.yml"
GATE_LABEL = "run-provider-validation"

# Attacker-controllable contexts that must never be expanded inline in shell or
# github-script code; pass them through `env:` instead.
UNTRUSTED_EXPR = re.compile(
    r"\$\{\{[^}]*\b(github\.event\.(issue|comment|pull_request|review)|"
    r"github\.head_ref|steps\.parse\.outputs)"
)


def load(path):
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    # PyYAML parses the bare `on` key as boolean True.
    if True in data:
        data["on"] = data.pop(True)
    return data


def code_blocks(workflow):
    for job_id, job in workflow.get("jobs", {}).items():
        for index, step in enumerate(job.get("steps", [])):
            label = f"{job_id}/{step.get('name', index)}"
            if "run" in step:
                yield label, step["run"]
            script = (step.get("with") or {}).get("script")
            if script:
                yield label, script


@pytest.mark.parametrize("path", sorted(WORKFLOWS.glob("*.yml")), ids=lambda p: p.name)
def test_workflows_do_not_inline_untrusted_input_in_code(path):
    offenders = [label for label, code in code_blocks(load(path)) if UNTRUSTED_EXPR.search(code)]
    assert offenders == []


def test_intake_code_steps_use_no_inline_expressions():
    offenders = [label for label, code in code_blocks(load(INTAKE)) if "${{" in code]
    assert offenders == []


def test_intake_validation_requires_dedicated_maintainer_label():
    workflow = load(INTAKE)
    assert "edited" not in workflow["on"]["issues"]["types"]

    job = workflow["jobs"]["validate-provider"]
    condition = job["if"]
    assert GATE_LABEL in condition
    assert "new-source" not in condition
    assert "issue.body" not in condition

    steps = job["steps"]
    assert "permission" in steps[0]["name"].lower()


def test_gate_label_is_never_auto_applied_by_issue_templates():
    for template in (ROOT / ".github" / "ISSUE_TEMPLATE").iterdir():
        assert GATE_LABEL not in template.read_text(encoding="utf-8"), template.name


def test_intake_permissions_are_scoped_per_job():
    workflow = load(INTAKE)
    assert workflow["permissions"] == {}
    for job_id, job in workflow["jobs"].items():
        assert "permissions" in job, job_id


def test_contributor_checkout_does_not_persist_credentials():
    steps = load(INTAKE)["jobs"]["validate-provider"]["steps"]
    checkouts = [
        s for s in steps
        if str(s.get("uses", "")).startswith("actions/checkout") and "repository" in s.get("with", {})
    ]
    assert checkouts
    assert all(s["with"].get("persist-credentials") is False for s in checkouts)


def test_tests_workflow_runs_pytest_with_read_only_token():
    workflow = load(WORKFLOWS / "tests.yml")
    assert workflow["permissions"] == {"contents": "read"}
    assert {"push", "pull_request"} <= set(workflow["on"])
    runs = " ".join(code for _, code in code_blocks(workflow))
    assert "pytest" in runs


def test_stale_workflow_only_closes_inactive_source_submissions():
    workflow = load(WORKFLOWS / "stale-issues.yml")
    assert set(workflow["on"]) == {"schedule", "workflow_dispatch"}
    assert workflow["permissions"] == {"issues": "write"}
    (step,) = workflow["jobs"]["stale-submissions"]["steps"]
    assert step["uses"] == "actions/stale@v9"
    settings = step["with"]
    assert settings["only-issue-labels"] == "new-source"
    assert settings["days-before-issue-stale"] == 30
    assert settings["days-before-issue-close"] == 14
    assert settings["days-before-pr-stale"] == settings["days-before-pr-close"] == -1
    assert "reopen" in settings["close-issue-message"]


def test_gitleaks_scan_fails_when_leaks_are_found():
    steps = load(INTAKE)["jobs"]["validate-provider"]["steps"]
    scan = next(s for s in steps if "gitleaks detect" in s.get("run", ""))
    # `--exit-code 0` makes gitleaks succeed even when it finds secrets, so the
    # `gitleaks_passed=false` branch could never run.
    assert not re.search(r"--exit-code[ =]0\b", scan["run"])
    assert "--config scripts/provider-intake.gitleaks.toml" in scan["run"]
    config = ROOT / "scripts" / "provider-intake.gitleaks.toml"
    assert config.is_file()
    text = config.read_text(encoding="utf-8")
    assert "useDefault = true" in text
    assert "[allowlist]" in text
    assert "[[allowlists]]" not in text


def test_failure_comment_lists_redacted_gitleaks_findings_and_false_positive_path():
    steps = load(INTAKE)["jobs"]["validate-provider"]["steps"]
    summarise = next(s for s in steps if s.get("name") == "Summarise gitleaks findings")
    assert "gitleaks-summary" in summarise["run"]
    assert "/tmp/gitleaks-report.json" in summarise["run"]
    assert "/tmp/gitleaks-summary.md" in summarise["run"]
    failed = next(s for s in steps if s.get("name") == "Comment on issue - Validation Failed")
    script = failed["with"]["script"]
    assert "gitleaks-summary.md" in script
    assert "false positive" in script
    upload = next(s for s in steps if s.get("name") == "Upload validation results")
    assert "/tmp/gitleaks-summary.md" in upload["with"]["path"]


def _validate_steps():
    return load(INTAKE)["jobs"]["validate-provider"]["steps"]


def test_lgtm_scans_staged_input_so_root_skills_match_their_directory():
    steps = _validate_steps()
    names = [s.get("name", "") for s in steps]
    stage = next(s for s in steps if "stage-lgtm" in s.get("run", ""))
    lgtm = next(s for s in steps if str(s.get("uses", "")).startswith("dmgrok/LGTM_agent_skills"))
    assert names.index(stage["name"]) < names.index(lgtm["name"])
    assert stage["env"]["SKILLS_PATH_PREFIX"] == "${{ steps.parse.outputs.skills_path_prefix }}"
    assert lgtm["with"]["path"] == "${{ steps.stage.outputs.lgtm_path }}"
    assert "min-score" not in lgtm["with"]


def test_failure_comment_reports_lgtm_findings_not_obsolete_scores():
    steps = _validate_steps()
    failed = next(s for s in steps if s.get("name") == "Comment on issue - Validation Failed")
    script = failed["with"]["script"]
    for obsolete in ("LGTM_CONTENT", "LGTM_TESTING", "LGTM_ORIGINALITY", "minimum: 70", "lgtmScore < 70"):
        assert obsolete not in script
    assert "validation_passed == 'false'" in failed["if"]
    for step in steps:
        text = yaml.safe_dump(step)
        for output in ("outputs.content", "outputs.testing", "outputs.originality"):
            assert output not in text, step.get("name")


def test_lgtm_results_are_uploaded_with_the_report():
    upload = next(s for s in _validate_steps() if s.get("name") == "Upload validation results")
    assert "lgtm-results.json" in upload["with"]["path"]


def test_prompt_injection_is_advisory_and_does_not_block_the_provider_gate():
    """The workflow YAML asks future runs to label review. This test applies no labels."""
    steps = _validate_steps()
    rendered = yaml.safe_dump(steps)
    lgtm = next(s for s in steps if str(s.get("uses", "")).startswith("dmgrok/LGTM_agent_skills"))
    assert "lakera" not in yaml.safe_dump(lgtm).lower()
    assert "LAKERA" not in rendered
    scan = next(s for s in steps if s.get("id") == "prompt_injection")
    assert scan.get("continue-on-error") is True
    assert "onnxruntime==1.31.1" in scan["run"]
    assert "tokenizers==0.23.3" in scan["run"]
    assert "secrets." not in yaml.safe_dump(scan)
    gate = next(s for s in steps if s.get("id") == "check")
    assert "validation-gate" in gate["run"]
    assert "PROMPT_INJECTION" not in gate["run"]
    assert "prompt_injection" not in yaml.safe_dump(gate)
    review = next(s for s in steps if s.get("id") == "prompt_review")
    assert review["if"] == "always()"
    assert "prompt-advisory" in review["run"]
    issue_label = next(s for s in steps if s.get("name") == "Label submission needs-review")
    pr_label = next(s for s in steps if s.get("name") == "Label provider pull request needs-review")
    assert "needs-review" in issue_label["with"]["script"]
    assert "needs-review" in pr_label["with"]["script"]
    assert str(issue_label["if"]).startswith("always()")
    failed = next(s for s in steps if s.get("name") == "Comment on issue - Validation Failed")
    assert "does not block" in failed["with"]["script"]
    assert "PROMPT_REVIEW" in failed["env"]


SKILLS_CI_SHA = "56aafbb7fc938b0bec4d6375438842da55e97ceb"
CHECKOUT_SHA = "11d5960a326750d5838078e36cf38b85af677262"


def test_validate_skill_calls_pinned_skills_ci_for_changed_dirs():
    workflow = load(WORKFLOWS / "validate-skill.yml")
    assert set(workflow["on"]) == {"pull_request"}
    assert "workflow_call" not in workflow["on"]
    job = workflow["jobs"]["skills"]
    assert job["uses"] == (
        f"dmgrok/skills-ci/.github/workflows/skills-ci.yml@{SKILLS_CI_SHA}"
    )
    assert job["with"]["skills-dir"] == "${{ matrix.dir }}"
    assert "allowlist" not in job["with"]
    assert job["if"] == "needs.changed-skills.outputs.count != '0'"
    text = (WORKFLOWS / "validate-skill.yml").read_text(encoding="utf-8")
    assert "pyyaml" not in text
    assert CHECKOUT_SHA in text


def test_external_skill_workflow_is_reusable_pinned_and_has_no_secrets():
    path = WORKFLOWS / "validate-external-skill.yml"
    workflow = load(path)
    assert "workflow_call" in workflow["on"]
    job = workflow["jobs"]["skills"]
    assert job["uses"] == (
        f"dmgrok/skills-ci/.github/workflows/skills-ci.yml@{SKILLS_CI_SHA}"
    )
    text = path.read_text(encoding="utf-8")
    assert "secrets" not in text
