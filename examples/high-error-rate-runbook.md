# High HTTP 5xx Error Rate Runbook

## Purpose

Use this runbook to investigate and mitigate elevated HTTP 5xx responses for `<SERVICE_NAME>` in `<ENVIRONMENT>`.

## When to Use This Runbook

- Use when the authoritative alert or monitor for high HTTP 5xx responses is active for `<SERVICE_NAME>`.
- Use when users, synthetic checks, or upstream callers report server errors from `<SERVICE_NAME>`.
- Use when the affected component is an HTTP service, API, or ingress path owned by `<SERVICE_NAME>`.

## When Not to Use This Runbook

- Do not use for client-side 4xx errors unless they accompany server-side failures.
- Do not use when the primary symptom is latency, saturation, or dependency outage without elevated 5xx responses.
- Stop and escalate when the affected service, environment, or owner cannot be identified.

## Preconditions

- Incident or ticket: `<INCIDENT_ID>`
- Service: `<SERVICE_NAME>`
- Environment: `<ENVIRONMENT>`
- Affected endpoint or route: `<ENDPOINT_OR_ROUTE>`
- On-call owner: `<ON_CALL_ALIAS>`

## Required Access and Tools

- Alerting system with access to `<ALERT_OR_MONITOR_URL>`
- Service dashboard: `<DASHBOARD_URL>`
- Logs or traces with query: `<LOG_QUERY>`
- Dependency dashboards: `<DEPENDENCY_DASHBOARD_URL>`
- Change or deploy history: `<CHANGE_HISTORY_URL>`
- Approved deployment, feature flag, or traffic management tool: `<DEPLOYMENT_OR_TRAFFIC_TOOL>`

## Safety Constraints

- Start with read-only diagnostics and preserve evidence before changing state.
- Redact secrets, tokens, credentials, customer data, request payloads, and sensitive headers before sharing evidence.
- Treat rollbacks, config changes, traffic shifts, feature flag changes, restarts, and scaling as risky actions.
- Do not run risky actions until approval is granted by `<APPROVER_ROLE_OR_ALIAS>`.
- Use the approved deployment, release, GitOps, feature flag, or traffic management tool unless direct platform commands are explicitly approved.
- Stop and escalate if observed service state does not match this runbook.

## Source Links

- Alert or monitor: `<ALERT_OR_MONITOR_URL>`
- Primary service dashboard: `<DASHBOARD_URL>`
- Endpoint or route breakdown: `<ENDPOINT_DASHBOARD_URL>`
- Logs or traces: `<LOG_OR_TRACE_URL>`
- Dependency health: `<DEPENDENCY_DASHBOARD_URL>`
- Deploy or change history: `<CHANGE_HISTORY_URL>`

## Symptoms

- HTTP 5xx responses are elevated for `<SERVICE_NAME>`.
- Users, synthetic checks, or upstream callers observe failed requests.
- Logs or traces show server-side exceptions, dependency failures, timeouts, or failed health checks.

## Initial Triage

1. Confirm the alert is active in `<ALERTING_SYSTEM>` using `<ALERT_OR_MONITOR_URL>`.
1. Identify the affected environment, region, endpoint, route, version, and upstream caller from `<DASHBOARD_URL>`.
1. Open or update `<INCIDENT_ID>` if impact is user-visible, expanding, or unclear.
1. Record the current time, alert link, dashboard link, affected labels, and initial metric state.

## Impact Assessment

- Affected users or tenants: `<AFFECTED_USERS>`
- Affected endpoints or routes: `<AFFECTED_ENDPOINTS>`
- Affected regions or zones: `<AFFECTED_REGIONS>`
- Current user-visible impact: `<IMPACT_DESCRIPTION>`
- Related SLO or customer commitment: `<SLO_OR_COMMITMENT_URL>`

## Read-Only Diagnostics

1. Check `<DASHBOARD_URL>` for error rate, latency, traffic, and saturation.
   - Expected: identify whether failures are isolated to one endpoint, region, version, caller, or instance group.
   - Evidence to capture: dashboard link or screenshot with time range.
1. Query logs or traces with `<LOG_QUERY>`.
   - Expected: representative 5xx errors, request IDs, trace IDs, exception names, dependency names, and timestamps are visible or absence is noted.
   - Evidence to capture: query URL and redacted representative entries.
1. Check dependency health using `<DEPENDENCY_DASHBOARD_URL>`.
   - Expected: identify whether database, cache, queue, external API, or storage health aligns with the 5xx spike.
   - Evidence to capture: dependency dashboard links and relevant timestamps.
1. Review recent deploys, config changes, and feature flag changes using `<CHANGE_HISTORY_URL>`.
   - Expected: identify whether a recent change temporally aligns with the 5xx increase.
   - Evidence to capture: change IDs, versions, authors, and timestamps.

## Decision Tree

- If failures are isolated to a newly changed code path, proceed to Mitigation 1.
- If failures began after a recent deploy and the previous version is known good, proceed to Mitigation 2.
- If a dependency is degraded, escalate to the dependency owner and use Mitigation 3 only when a safe fallback exists.
- If failures are caused by saturation and downstream capacity is healthy, proceed to Mitigation 4.
- If diagnostics are inconclusive after `<TIMEBOX>` or impact is severe, escalate to `<ON_CALL_ALIAS>` in `<ESCALATION_CHANNEL>`.

## Mitigation Steps

### Mitigation 1: Disable or Bypass the Failing Path

Safety classification: risky

Approval required: yes

Action:

```text
<FEATURE_FLAG_OR_TRAFFIC_BYPASS_ACTION>
```

Expected result: requests stop using the failing path, feature, dependency route, or traffic segment.

Verification:

1. Check `<DASHBOARD_URL>` and `<ENDPOINT_DASHBOARD_URL>` for reduced 5xx responses on the affected path.
1. Query logs with `<LOG_QUERY>` and confirm the previous error pattern is no longer increasing.
1. Confirm latency, traffic, and saturation do not degrade for unaffected paths.
1. Record the action, approver, timestamp, and verification links.

Rollback / abort criteria:

- Abort if the bypass increases 5xx responses, redirects traffic to an unhealthy dependency, or affects more users.
- Roll back with `<FEATURE_FLAG_OR_TRAFFIC_REVERT_ACTION>` if verification fails or the expected result is not observed within `<OBSERVATION_WINDOW>`.

### Mitigation 2: Roll Back the Recent Service Change

Safety classification: risky

Approval required: yes

Action:

```text
<ROLLBACK_COMMAND_OR_PROCEDURE>
```

Expected result: `<SERVICE_NAME>` returns to `<PREVIOUS_KNOWN_GOOD_VERSION>` through the approved release path.

Verification:

1. Confirm deploy status in `<DEPLOYMENT_OR_TRAFFIC_TOOL>`.
1. Check `<DASHBOARD_URL>` for recovery of 5xx responses, latency, traffic, and saturation.
1. Query logs with `<LOG_QUERY>` for continued or new error patterns.
1. Record the rollback version, approver, command output, and dashboard links.

Rollback / abort criteria:

- Abort if rollout health checks fail, the target version is not known good, or deployment identity is uncertain.
- Escalate if rollback completes but 5xx responses remain elevated through `<OBSERVATION_WINDOW>`.

### Mitigation 3: Route Around or Degrade a Failed Dependency

Safety classification: risky

Approval required: yes

Action:

```text
<DEPENDENCY_FALLBACK_OR_DEGRADE_ACTION>
```

Expected result: `<SERVICE_NAME>` reduces calls to the degraded dependency or serves a documented degraded mode.

Verification:

1. Check `<DEPENDENCY_DASHBOARD_URL>` and `<DASHBOARD_URL>` for reduced dependency failures and lower 5xx responses.
1. Query logs with `<LOG_QUERY>` for fallback success and unexpected errors.
1. Confirm the degraded behavior is acceptable for `<USER_JOURNEY>`.
1. Record the user-visible tradeoff and approval.

Rollback / abort criteria:

- Abort if degraded mode violates safety, data integrity, or customer-impact constraints.
- Revert with `<DEPENDENCY_FALLBACK_REVERT_ACTION>` when the dependency recovers or if service health worsens.

### Mitigation 4: Increase Safe Capacity

Safety classification: risky

Approval required: yes

Action:

```text
<SCALING_COMMAND_OR_PROCEDURE>
```

Expected result: capacity for `<SERVICE_NAME>` increases within approved limits.

Verification:

1. Confirm new capacity is active in `<DEPLOYMENT_OR_TRAFFIC_TOOL>`.
1. Check `<DASHBOARD_URL>` for reduced saturation and 5xx responses.
1. Confirm dependencies remain healthy on `<DEPENDENCY_DASHBOARD_URL>`.
1. Record previous and current capacity, approver, and dashboard links.

Rollback / abort criteria:

- Abort if scaling increases dependency errors, cost or quota limits are exceeded, or saturation does not improve.
- Revert with `<SCALE_DOWN_COMMAND_OR_PROCEDURE>` when the service is stable or if scaling worsens impact.

## Escalation

Escalate when:

- Customer impact is severe, expanding, or unclear.
- Required access, dashboards, logs, or approvers are unavailable.
- A risky action is required and no approver is available.
- Diagnostics contradict this runbook.
- Mitigation fails after `<TIMEBOX>`.

Contact:

- Primary: `<ON_CALL_ALIAS>`
- Channel: `<ESCALATION_CHANNEL>`
- Backup: `<BACKUP_ALIAS>`

## Evidence to Preserve

- Alert link, alert payload, timestamps, and affected labels.
- Dashboard links or screenshots for the incident time range.
- Log or trace query URLs and redacted representative entries.
- Change IDs, deploy versions, config diffs, and feature flag changes.
- Commands or manual actions run, outputs, approvers, and timestamps.
- Redacted customer-impact examples and support references.

## Completion Criteria

- The authoritative alert or monitor at `<ALERT_OR_MONITOR_URL>` has cleared or remained healthy for `<STABILITY_WINDOW>`.
- User-visible 5xx symptoms are resolved for affected endpoints or routes.
- Logs or traces no longer show the incident error pattern increasing.
- Any risky mitigation has been verified, recorded, and either left intentionally in place or reverted through the approved path.
