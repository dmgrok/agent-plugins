import json
import re
from pathlib import Path

import pytest

from scripts.aggregate import generate_marketplace

ROOT = Path(__file__).resolve().parents[1]
MARKETPLACE = Path(".claude-plugin/marketplace.json")


def test_committed_marketplace_matches_catalog_and_schema(tmp_path):
    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    generate_marketplace(catalog, tmp_path)
    assert (tmp_path / MARKETPLACE).read_bytes() == (ROOT / MARKETPLACE).read_bytes()
    marketplace = json.loads((tmp_path / MARKETPLACE).read_text(encoding="utf-8"))
    assert marketplace["name"] == "agent-plugins"
    assert marketplace["owner"] == {"name": "dmgrok", "url": "https://github.com/dmgrok/agent-plugins"}
    assert marketplace["metadata"]["version"] == catalog["version"]
    assert marketplace["metadata"]["description"]
    names = set()
    sources = set()
    for plugin in marketplace["plugins"]:
        assert re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", plugin["name"])
        assert plugin["name"] not in names
        names.add(plugin["name"])
        assert isinstance(plugin["description"], str) and plugin["description"]
        assert isinstance(plugin["category"], str) and plugin["category"]
        assert all(isinstance(tag, str) for tag in plugin["tags"])
        assert plugin["skills"] == ["./"]
        source = plugin["source"]
        if source["source"] == "git-subdir":
            repo = re.fullmatch(r"https://github\.com/([\w.-]+/[\w.-]+)\.git", source["url"])
            assert repo
            assert all(part not in ("", ".", "..") for part in source["path"].split("/"))
            sources.add((repo[1].lower(), source["path"]))
        else:
            assert source["source"] == "github"
            assert re.fullmatch(r"[\w.-]+/[\w.-]+", source["repo"])
            sources.add((source["repo"].lower(), ""))
    assert sources == {
        (skill["source"]["repo"].removeprefix("https://github.com/").lower(), skill["source"]["path"])
        for skill in catalog["skills"]
    }


def test_marketplace_generation_handles_name_collisions_and_ref(tmp_path):
    def skill(path):
        return {
            "id": "anthropics/example",
            "name": "example",
            "category": "testing",
            "source": {
                "repo": "https://github.com/my-org/my-repo",
                "path": path,
                "skill_md_url": f"https://raw.githubusercontent.com/my-org/my-repo/other/{path}/SKILL.md",
            },
        }

    generate_marketplace({"version": "1", "skills": [skill("z"), skill("a"), skill("a")]}, tmp_path)
    plugins = json.loads((tmp_path / MARKETPLACE).read_text(encoding="utf-8"))["plugins"]
    assert [plugin["name"] for plugin in plugins] == ["agent-example", "agent-example-2"]
    assert [(p["source"]["path"], p["source"]["ref"]) for p in plugins] == [("a", "other"), ("z", "other")]


def test_marketplace_accepts_empty_catalog(tmp_path):
    generate_marketplace({"version": "1", "skills": []}, tmp_path)
    assert json.loads((tmp_path / MARKETPLACE).read_text(encoding="utf-8"))["plugins"] == []


@pytest.mark.parametrize(("repo", "path"), [("https://example.org/u/r", "skills/a"), ("https://github.com/u/r", "../a")])
def test_marketplace_rejects_invalid_sources(tmp_path, repo, path):
    skill = {"id": "demo/a", "source": {"repo": repo, "path": path, "skill_md_url": "unused"}}
    with pytest.raises(ValueError, match="Invalid marketplace source for demo/a"):
        generate_marketplace({"version": "1", "skills": [skill]}, tmp_path)
    assert not (tmp_path / MARKETPLACE).exists()
