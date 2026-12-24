# mmatokovic skills

Personal Agent Skills for backend engineering, integration, operations and writing.
Install individual skills with the [Skills CLI](https://github.com/vercel-labs/skills),
or use the Claude Code marketplace to install related skills as a plugin.
The skills follow the [Agent Skills specification](https://agentskills.io/specification).

## Installation

### Install individual skills

From the project in which you want to use the skills:

```bash
npx skills add mmatokovic/skills --list
npx skills add mmatokovic/skills --skill spring-boot
npx skills add mmatokovic/skills --skill grilling
```

If you install `webmethods-service` on its own, also install `spring-boot` for the
backend conventions it builds on.

### Install in Claude Code

This repository ships as a Claude Code plugin marketplace (`.claude-plugin/marketplace.json`).

Register the marketplace, then install the plugins you need:

```bash
# Register this repo as a marketplace
/plugin marketplace add mmatokovic/skills

# Install one or more plugins
/plugin install code-guidelines@mmatokovic-skills
/plugin install magic-bean@mmatokovic-skills
/plugin install integration@mmatokovic-skills
/plugin install devops@mmatokovic-skills
/plugin install web-craft@mmatokovic-skills
/plugin install llm-wiki@mmatokovic-skills
/plugin install code-hooks@mmatokovic-skills
```

Already cloned the repo locally? Point the marketplace at the local path instead:

```bash
/plugin marketplace add ./
```

Browse and toggle installed plugins anytime with `/plugin`.

## Plugins

| Plugin | Contents |
|--------|----------|
| `code-guidelines` | [grilling](skills/grilling/SKILL.md), [karpathy-guidelines](skills/karpathy-guidelines/SKILL.md), [reflection](skills/reflection/SKILL.md) |
| `magic-bean` | [spring-boot](skills/spring-boot/SKILL.md) |
| `integration` | [webmethods-platform](skills/webmethods-platform/SKILL.md), [webmethods-service](skills/webmethods-service/SKILL.md), [wireshark-analysis](skills/wireshark-analysis/SKILL.md) — install with `magic-bean`, which `webmethods-service` builds on |
| `devops` | [observability](skills/observability/SKILL.md), [openshift-troubleshooter](skills/openshift-troubleshooter/SKILL.md) |
| `web-craft` | [hugo-tailwind](skills/hugo-tailwind/SKILL.md) |
| `llm-wiki` | [llm-wiki](skills/llm-wiki/SKILL.md) — Karpathy-style Obsidian wiki maintained by the LLM (ingest, ask, lint, file) |
| `code-hooks` | Windows toast notifications for `Stop` and `Notification` hooks (see [plugins/code-hooks](plugins/code-hooks/README.md)) |

## Contributing

Each skill has a `SKILL.md` and may include `references/`, `assets/`, or `scripts/`.
See the [authoring guide](SKILL_AUTHORING_GUIDE.md) for local validation and
the checklist for adding or changing a skill.

## Author Information

[Mislav Matoković](https://github.com/mmatokovic)
