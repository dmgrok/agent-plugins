import json
import sys
from pathlib import Path


# Ensure project root is on path so we can import scripts.aggregate
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from scripts import aggregate  # noqa: E402


def test_parse_skill_md_extracts_frontmatter_and_body():
    content = """---
name: Sample Skill
description: Does something
---
Body text here.
"""
    parsed = aggregate.parse_skill_md(content)
    assert parsed is not None
    assert parsed["frontmatter"]["name"] == "Sample Skill"
    assert "Body text" in parsed["body"]


def test_extract_tags_includes_keywords_and_name_words():
    tags = aggregate.extract_tags("PDF Converter", "Convert PDF to text")
    assert "pdf" in tags
    assert "convert" in tags
    assert "converter" in tags


def test_old_anthropic_skills_are_stale_not_abandoned():
    timestamp = "2020-01-01T00:00:00Z"
    days, status = aggregate.calculate_maintenance_status(timestamp, "anthropics")
    assert days >= 365
    assert status == "stale"
    assert aggregate.maintenance_status_for_age(days, "community") == "abandoned"
    assert aggregate.maintenance_status_for_age(20, "anthropics") == "active"
    assert aggregate.calculate_maintenance_status(None, "anthropics") == (None, None)
    assert aggregate.calculate_maintenance_status("not a date", "anthropics") == (None, None)


def test_refresh_catalog_maintenance_summarizes_all_skills_and_updates_scores():
    old_skill = {
        "provider": "anthropics", "days_since_update": 365, "maintenance_status": "abandoned",
        "quality_score": 25, "has_scripts": False, "has_references": False, "has_assets": False,
    }
    catalog = {"skills": [old_skill, {"maintenance_status": "active"}, {}]}
    aggregate.refresh_catalog_maintenance(catalog)
    assert old_skill["maintenance_status"] == "stale"
    assert old_skill["quality_score"] == 40
    assert catalog["maintenance_summary"] == {
        "active": 1, "maintained": 0, "stale": 1, "abandoned": 0, "unknown": 1,
        "active_percentage": 50.0, "maintained_percentage": 50.0,
    }


def test_readme_features_only_top_30_unique_skills(tmp_path):
    start = "<!-- AUTO-GENERATED SKILLS TABLE START -->"
    end = "<!-- AUTO-GENERATED SKILLS TABLE END -->"
    readme = tmp_path / "README.md"
    readme.write_text(f"before\n{start}\nold\n{end}\nafter\n", encoding="utf-8")
    skills = [
        {"id": f"demo/demo-{i:02}", "name": f"demo-{i:02}", "provider": "demo", "quality_score": i,
         "maintenance_status": "active", "source": {"skill_md_url": f"https://example.org/{i}/SKILL.md"}}
        for i in range(32)
    ]
    skills[-1]["duplicate_status"] = "mirror"
    catalog = {"version": "1", "providers": {"demo": {}}, "skills": skills}
    aggregate.update_readme(catalog, tmp_path)
    result = readme.read_text(encoding="utf-8")
    assert result.startswith(f"before\n{start}\n") and result.endswith(f"{end}\nafter\n")
    assert "32 skills across 1 providers" in result
    assert "32 active" in result
    assert "https://dmgrok.github.io/agent-plugins/" in result
    assert result.count("| [demo-") == 30
    assert "[demo-00]" not in result and "[demo-31]" not in result
    assert "| [demo-30](https://example.org/30/SKILL.md) | demo | 30/100 | active |" in result
    assert result.index("[demo-30]") < result.index("[demo-01]")


def test_readme_with_empty_catalog_or_missing_markers(tmp_path):
    catalog = {"version": "1", "providers": {}, "skills": []}
    readme = tmp_path / "README.md"
    readme.write_text("do not replace\n", encoding="utf-8")
    aggregate.update_readme(catalog, tmp_path)
    assert readme.read_text(encoding="utf-8") == "do not replace\n"
    readme.write_text(
        "<!-- AUTO-GENERATED SKILLS TABLE START -->\n<!-- AUTO-GENERATED SKILLS TABLE END -->\n", encoding="utf-8"
    )
    aggregate.update_readme(catalog, tmp_path)
    result = readme.read_text(encoding="utf-8")
    assert "0 skills across 0 providers" in result
    assert "No skills to feature yet." in result


def test_leadsets_template_is_excluded_from_fetched_skills(monkeypatch):
    config = aggregate.PROVIDERS["leadsets"]
    paths = [
        "skills/_template/SKILL.md",
        "skills/_template-guide/SKILL.md",
        "skills/icp-builder/SKILL.md",
    ]
    fetched = []

    def fake_fetch_url(url):
        if url == config["api_tree_url"]:
            return json.dumps({"tree": [{"path": path} for path in paths]})
        fetched.append(url)
        name = url.split("/")[-2]
        return f"---\nname: {name}\ndescription: Example\n---\nBody\n"

    monkeypatch.setattr(aggregate, "fetch_url", fake_fetch_url)
    monkeypatch.setattr(aggregate, "fetch_last_updated_at", lambda *args: None)

    skills = aggregate.fetch_provider_skills("leadsets", config)

    assert [skill.name for skill in skills] == ["_template-guide", "icp-builder"]
    assert f"{config['raw_base']}/skills/_template/SKILL.md" not in fetched
