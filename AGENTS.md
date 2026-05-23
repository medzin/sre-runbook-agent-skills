# Guidance for Coding Agents

This repository publishes portable Agent Skills for SRE runbook authoring, review, and execution.

Keep skills portable and runtime-agnostic.

Do not add product-specific assumptions unless they are clearly documented and optional.

Keep `SKILL.md` concise. It should describe activation, core behavior, safety constraints, and output format.

Put long checklists, templates, scorecards, examples, and background material in `references/`.

Maintain clear activation descriptions in YAML frontmatter. Include practical trigger keywords users are likely to type.

Prefer explicit safety gates for destructive, customer-impacting, data-changing, deployment, rollback, restart, scaling, failover, config, permission, alerting, and resource-modifying actions.

Do not include secrets, internal URLs, company-specific commands, or private infrastructure names in examples.

Use placeholders such as `<SERVICE_NAME>`, `<NAMESPACE>`, `<ENVIRONMENT>`, `<DASHBOARD_URL>`, `<LOG_QUERY>`, `<ON_CALL_ALIAS>`, and `<ESCALATION_CHANNEL>`.

Validate Markdown formatting before finalizing changes.
