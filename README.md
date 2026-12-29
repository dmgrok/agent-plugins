# Agent Plugins

**Web-based discovery for AI agent plugins.** Browse curated plugins from official and community providers, build your stack, and install it with one script. The badges below show the live counts from the daily catalog build.

[![Plugins](https://img.shields.io/endpoint?url=https://cdn.jsdelivr.net/gh/dmgrok/agent-plugins@main/exports/badge-skills.json)](https://dmgrok.github.io/agent-plugins/)
[![Providers](https://img.shields.io/endpoint?url=https://cdn.jsdelivr.net/gh/dmgrok/agent-plugins@main/exports/badge-providers.json)](https://dmgrok.github.io/agent-plugins/)
[![Quality Tracked](https://img.shields.io/endpoint?url=https://cdn.jsdelivr.net/gh/dmgrok/agent-plugins@main/exports/badge-quality.json)](https://dmgrok.github.io/agent-plugins/)
[![Tests](https://github.com/dmgrok/agent-plugins/actions/workflows/tests.yml/badge.svg)](https://github.com/dmgrok/agent-plugins/actions/workflows/tests.yml)

**[Browse all plugins →](https://dmgrok.github.io/agent-plugins/)**

---

## How It Works

This catalog organizes skills and plugins around your role and real activities so you can see what coverage you'd get.

1. **Pick your persona** — Web Dev, DevOps, Data Scientist, Security Engineer, and more
2. **Build a stack** — see which of your activities have plugin coverage (Capability Map), add plugins to your stack
3. **Install** — copy the install script and paste it into your terminal

### Install a single plugin

Add the [Claude Code marketplace](.claude-plugin/marketplace.json) once:

```bash
claude plugin marketplace add dmgrok/agent-plugins
```

For an available skill, copy the install command from its card in the catalog. For example:

```bash
claude plugin install agent-algorithmic-art@agent-plugins
```

### Install your whole stack

Click **Copy Install Script** in the Stack Builder to get the marketplace command followed by an install command for each available selection:

```bash
claude plugin marketplace add dmgrok/agent-plugins
claude plugin install agent-algorithmic-art@agent-plugins
claude plugin install agent-frontend-design@agent-plugins
```

Use a current version of Claude Code with support for `git-subdir` plugin sources. Review the upstream source before installing; for skills without a marketplace command, follow the source's installation instructions.

For the separate `skillsdir` CLI, install from a clone with `pip install .` or download a standalone binary from [GitHub Releases](https://github.com/dmgrok/agent-plugins/releases).

---

## Providers

Plugins are aggregated from every provider configured in [`scripts/aggregate.py`](scripts/aggregate.py); the Providers badge above shows the current count.

**[View all providers →](https://dmgrok.github.io/agent-plugins/)**

### Featured

| Provider | Repository | Stars |
|----------|-----------|-------|
| [Anthropic](https://github.com/anthropics/skills) | anthropics/skills | ⭐ 54K+ |
| [Obra Superpowers](https://github.com/obra/superpowers) | obra/superpowers | ⭐ 37K+ |
| [GitHub Copilot](https://github.com/github/awesome-copilot) | github/awesome-copilot | ⭐ 19K+ |
| [Vercel](https://github.com/vercel-labs/agent-skills) | vercel-labs/agent-skills | ⭐ 16K+ |
| [VoltAgent](https://github.com/VoltAgent/awesome-agent-skills) | voltagent/awesome-agent-skills | ⭐ 5K+ |
| [NotebookLM](https://github.com/PleasePrompto/notebooklm-skill) | notebooklm-skill | ⭐ 2K+ |
| [OpenAI Codex](https://github.com/openai/skills) | openai/skills | ⭐ 2K+ |
| [heilcheng](https://github.com/heilcheng/awesome-agent-skills) | heilcheng/awesome-agent-skills | ⭐ 1K+ |
| [HuggingFace](https://github.com/huggingface/skills) | huggingface/skills | ⭐ 1K+ |
| [Playwright](https://github.com/lackeyjb/playwright-skill) | playwright-skill | ⭐ 1K+ |

### Enterprise & Official

Stripe · Cloudflare · Supabase · Trail of Bits · Expo · Sentry · Google Labs Stitch · Better Auth · Tinybird · Neon Database · fal.ai · Remotion · nginity

### Community

SkillCreator.ai · iOS Simulator · Claude Marketplace · CSV Summarizer · Tapestry Skills · AWS Skills · FFUF Web Fuzzing · D3.js Visualization · EPUB Converter · Sanjay AI Skills · PICT Test Cases · Family History · Move Code Quality

---

## Quality System

Every skill gets a quality score (0–100) based on three factors:

| Factor | Max Points | Details |
|--------|-----------|---------|
| **Maintenance** | 50 | 🟢 Active (&lt;30d) = 50 · 🟡 Maintained (30–179d) = 40 · 🟠 Stale (180–364d, or older Anthropic skills) = 20 · 🔴 Abandoned (365d+ for other providers) = 5 · Unknown = 25 |
| **Documentation** | 30 | Scripts (+10) · References (+10) · Assets (+10) |
| **Provider Trust** | 20 | Official = 20 · Community = 10 |

Maintenance labels measure the time since the last change to `SKILL.md`. Older Anthropic skills stay in the stale category: an unchanged official skill isn't necessarily abandoned.

---

## CI

A pull request that adds or changes a skill runs [skills-ci](https://github.com/dmgrok/skills-ci) at `56aafbb7fc938b0bec4d6375438842da55e97ceb`. Lint, trigger routing, injection, licences, and malicious-file checks fail that workflow when they find a problem. Branch protection is what would make the check required before merge. This repository does not set that.

External skill repositories call [validate-external-skill.yml](.github/workflows/validate-external-skill.yml) with `workflow_call` and `skill-path`.
That input is passed to skills-ci at the same pin, with contents read and no secrets.
On success the job summary includes the directory badge and `skillsdir publish --submit`.

Provider intake is unchanged. It still uses the prompt-injection advisory in [`scripts/prompt_injection.py`](scripts/prompt_injection.py), which does not block.

---

## API & Exports

The catalog is updated daily at 06:00 UTC and available via CDN:

```
https://cdn.jsdelivr.net/gh/dmgrok/agent-plugins@main/catalog.json
```

Pre-filtered exports for specific ecosystems:

| Export | Filter | URL |
|--------|--------|-----|
| Claude Skills | Quality ≥ 50 | [`exports/claude-skills.json`](https://cdn.jsdelivr.net/gh/dmgrok/agent-plugins@main/exports/claude-skills.json) |
| Copilot Skills | Quality ≥ 50 | [`exports/copilot-skills.json`](https://cdn.jsdelivr.net/gh/dmgrok/agent-plugins@main/exports/copilot-skills.json) |
| Premium Skills | Quality ≥ 70 | [`exports/premium-skills.json`](https://cdn.jsdelivr.net/gh/dmgrok/agent-plugins@main/exports/premium-skills.json) |
| Active Skills | Updated &lt; 6mo | [`exports/active-skills.json`](https://cdn.jsdelivr.net/gh/dmgrok/agent-plugins@main/exports/active-skills.json) |
| MCP-Compatible | Tagged `mcp` | [`exports/mcp-compatible.json`](https://cdn.jsdelivr.net/gh/dmgrok/agent-plugins@main/exports/mcp-compatible.json) |

```python
import requests
catalog = requests.get(
    "https://cdn.jsdelivr.net/gh/dmgrok/agent-plugins@main/catalog.json"
).json()

quality_skills = [s for s in catalog["skills"] if s["quality_score"] >= 80]
```

---

## Plugins Listing

<!-- AUTO-GENERATED SKILLS TABLE START -->
**1551 skills across 56 providers · v2026.12.29**

[Browse the full catalog →](https://dmgrok.github.io/agent-plugins/)

**Maintenance:** 416 active · 725 maintained · 392 stale · 17 abandoned · 1 unknown

### Featured skills (top 30 by quality score)

| Skill | Provider | Quality | Maintenance |
|-------|----------|---------|-------------|
| [3d-printing](https://raw.githubusercontent.com/github/awesome-copilot/main/skills/3d-printing/SKILL.md) | github | 100/100 | active |
| [acquire-codebase-knowledge](https://raw.githubusercontent.com/github/awesome-copilot/main/skills/acquire-codebase-knowledge/SKILL.md) | github | 100/100 | active |
| [openai-docs](https://raw.githubusercontent.com/openai/skills/main/skills/.curated/openai-docs/SKILL.md) | openai | 100/100 | active |
| [agent-harness](https://raw.githubusercontent.com/alirezarezvani/claude-skills/main/engineering/agent-harness/skills/agent-harness/SKILL.md) | nginity | 90/100 | active |
| [andreessen](https://raw.githubusercontent.com/alirezarezvani/claude-skills/main/productivity/andreessen/skills/andreessen/SKILL.md) | nginity | 90/100 | active |
| [app-store-optimization](https://raw.githubusercontent.com/alirezarezvani/claude-skills/main/marketing-skill/skills/app-store-optimization/SKILL.md) | nginity | 90/100 | active |
| [azure-architecture-autopilot](https://raw.githubusercontent.com/github/awesome-copilot/main/skills/azure-architecture-autopilot/SKILL.md) | github | 90/100 | maintained |
| [bug-receipt](https://raw.githubusercontent.com/github/awesome-copilot/main/skills/bug-receipt/SKILL.md) | github | 90/100 | maintained |
| [campaign-analytics](https://raw.githubusercontent.com/alirezarezvani/claude-skills/main/marketing-skill/skills/campaign-analytics/SKILL.md) | nginity | 90/100 | active |
| [capacity-planner](https://raw.githubusercontent.com/alirezarezvani/claude-skills/main/business-operations/skills/capacity-planner/SKILL.md) | nginity | 90/100 | active |
| [changelog-generator](https://raw.githubusercontent.com/alirezarezvani/claude-skills/main/engineering/skills/changelog-generator/SKILL.md) | nginity | 90/100 | active |
| [cloud-finops](https://raw.githubusercontent.com/alirezarezvani/claude-skills/main/engineering/cloud-finops/skills/cloud-finops/SKILL.md) | nginity | 90/100 | active |
| [coding-agent-rollout](https://raw.githubusercontent.com/alirezarezvani/claude-skills/main/engineering/coding-agent-rollout/skills/coding-agent-rollout/SKILL.md) | nginity | 90/100 | active |
| [commit-craft](https://raw.githubusercontent.com/alirezarezvani/claude-skills/main/engineering/commit-craft/skills/commit-craft/SKILL.md) | nginity | 90/100 | active |
| [content-production](https://raw.githubusercontent.com/alirezarezvani/claude-skills/main/marketing-skill/skills/content-production/SKILL.md) | nginity | 90/100 | active |
| [copilot-studio-agent-review](https://raw.githubusercontent.com/github/awesome-copilot/main/skills/copilot-studio-agent-review/SKILL.md) | github | 90/100 | active |
| [cra-readiness](https://raw.githubusercontent.com/alirezarezvani/claude-skills/main/ra-qm-team/cra-readiness/skills/cra-readiness/SKILL.md) | nginity | 90/100 | active |
| [daily-focus-board](https://raw.githubusercontent.com/github/awesome-copilot/main/skills/daily-focus-board/SKILL.md) | github | 90/100 | maintained |
| [dependency-auditor](https://raw.githubusercontent.com/alirezarezvani/claude-skills/main/engineering/skills/dependency-auditor/SKILL.md) | nginity | 90/100 | active |
| [dora-readiness](https://raw.githubusercontent.com/alirezarezvani/claude-skills/main/ra-qm-team/dora-readiness/skills/dora-readiness/SKILL.md) | nginity | 90/100 | active |
| [eas-app-stores](https://raw.githubusercontent.com/expo/skills/main/plugins/expo/skills/eas-app-stores/SKILL.md) | expo | 90/100 | active |
| [ecosystem-inclusion-operator](https://raw.githubusercontent.com/theGeekist/skills/main/skills/ecosystem-inclusion-operator/SKILL.md) | geekist | 90/100 | active |
| [excalidraw-diagram-generator](https://raw.githubusercontent.com/github/awesome-copilot/main/skills/excalidraw-diagram-generator/SKILL.md) | github | 90/100 | maintained |
| [expo-ui](https://raw.githubusercontent.com/expo/skills/main/plugins/expo/skills/expo-ui/SKILL.md) | expo | 90/100 | active |
| [famulor-skill](https://raw.githubusercontent.com/bekservice/Famulor-Skill/main/skills/famulor-skill/SKILL.md) | famulor | 90/100 | active |
| [figma-code-connect-components](https://raw.githubusercontent.com/openai/skills/main/skills/.curated/figma-code-connect-components/SKILL.md) | openai | 90/100 | maintained |
| [figma-create-design-system-rules](https://raw.githubusercontent.com/openai/skills/main/skills/.curated/figma-create-design-system-rules/SKILL.md) | openai | 90/100 | maintained |
| [figma-generate-library](https://raw.githubusercontent.com/openai/skills/main/skills/.curated/figma-generate-library/SKILL.md) | openai | 90/100 | maintained |
| [figure-view](https://raw.githubusercontent.com/alirezarezvani/claude-skills/main/engineering/figure-view/SKILL.md) | nginity | 90/100 | active |
| [financial-analyst](https://raw.githubusercontent.com/alirezarezvani/claude-skills/main/finance/skills/financial-analyst/SKILL.md) | nginity | 90/100 | active |

<!-- AUTO-GENERATED SKILLS TABLE END -->

---

## Contributing

### Add your skills to the directory

1. **[Create a New Provider Issue](https://github.com/dmgrok/agent-plugins/issues/new?template=new-provider.yml)** with your repo details
2. A maintainer reviews the submission and starts automated validation:
   - ✅ SKILL.md format with YAML frontmatter
   - 🔒 Secrets scan (gitleaks). File-integrity hashes and checksum or lock manifests are ignored; token rules stay active. If a finding is a false positive, comment on the issue with the rule, the file and why it is not a secret.
   - 🛡️ Prompt-injection advisory for reviewers (does not block; see docs/prompt-injection.md)
   - 📊 SKILL.md spec and security checks with no errors ([LGTM validation](https://github.com/dmgrok/LGTM_agent_skills))
3. Auto-PR created on pass → once merged, skills appear in the next daily aggregation

Source submissions with no activity for 30 days are marked stale and close after another 14 days without activity. Comment with an update to keep the issue open or ask a maintainer to reopen it; you can also resubmit with a link to the closed issue.

**See [issue #11](https://github.com/dmgrok/agent-plugins/issues/11) for an example submission.**

#### Maintainer review gate

Validation checks out the submitted repository, uses repository secrets and opens a pull request, so it never starts from an issue alone. Labels set by the issue form (such as `new-source`) are applied for every author and are **not** an approval.

1. Read the issue: the repository is public, the skills path is correct and the content looks legitimate.
2. Apply the `run-provider-validation` label, or run **Actions → Validate and Add New Provider → Run workflow** with the issue number. The workflow first checks that the person who applied the label or started the run has write, maintain or admin access.
3. The workflow removes the label when it finishes. To re-run after the contributor edits the issue, apply the label again.
4. Review the generated `add-provider-<id>` pull request before merging.

All issue fields are validated by [`scripts/provider_intake.py`](scripts/provider_intake.py) and every GitHub URL is rebuilt from the validated owner, repository and branch. Create the `run-provider-validation` label once under **Issues → Labels** and keep it out of issue templates.

### Contribute to an existing provider

Add skills to repositories accepting contributions:
[skillcreatorai/Ai-Agent-Skills](https://github.com/skillcreatorai/Ai-Agent-Skills) · [sanjay3290/ai-skills](https://github.com/sanjay3290/ai-skills) · [mhattingpete/claude-skills-marketplace](https://github.com/mhattingpete/claude-skills-marketplace)

### Local development

```bash
git clone https://github.com/dmgrok/agent-plugins.git
cd agent-plugins
pip install pyyaml pytest        # Test dependencies (same as CI)
python -m pytest -q              # Run the test suite
pip install -e ".[validation]"   # Optional: enhanced secret, semver and similarity checks
python scripts/aggregate.py      # Rebuild the catalog locally (network access, slow)
python scripts/aggregate.py --marketplace-only  # Regenerate marketplace from local catalog.json
```

---

## Related Projects

- 🌐 [Browse Plugins](https://dmgrok.github.io/agent-plugins/) — Interactive web catalog
- 🔌 [MCP Mother Skills](https://github.com/dmgrok/mcp_mother_skills) — MCP server integration
- 🛡️ [LGTM Agent Skills](https://github.com/dmgrok/LGTM_agent_skills) — Quality validation tool
- 📖 [Agent Skills Spec](https://agentskills.io/specification) — Standard specification
- 💻 [skills.sh](https://skills.sh) — Package manager for agent skills

---

MIT License — Individual skills retain their original licenses.

**[🐛 Issues](https://github.com/dmgrok/agent-plugins/issues) · [💬 Discussions](https://github.com/dmgrok/agent-plugins/discussions) · [📊 Changelog](CHANGELOG.md)**
