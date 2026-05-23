# Kubernetes Deployment Rollback Runbook

## Purpose

Use this runbook to safely roll back a Kubernetes Deployment for `<SERVICE_NAME>` in namespace `<NAMESPACE>` when a recent rollout is causing impact in `<ENVIRONMENT>`.

## When to Use This Runbook

- Use when evidence links a recent Kubernetes Deployment rollout to user-visible impact or service health degradation.
- Use when `<DEPLOYMENT_NAME>` has a previous known-good revision available through the approved deployment or GitOps process.
- Use when rollback is the lowest-risk mitigation compared with feature flag, config, traffic, or dependency actions.

## When Not to Use This Runbook

- Do not use when the deployment, namespace, cluster, or environment is uncertain.
- Do not use when the previous revision is unknown, unavailable, or known unsafe.
- Do not use for StatefulSets, DaemonSets, Jobs, CronJobs, or non-Kubernetes rollback procedures unless an approved service-specific runbook says so.
- Do not bypass the approved deployment or GitOps process unless direct Kubernetes commands are explicitly approved.

## Preconditions

- Incident or ticket: `<INCIDENT_ID>`
- Service: `<SERVICE_NAME>`
- Environment: `<ENVIRONMENT>`
- Cluster or context: `<CLUSTER_OR_CONTEXT>`
- Namespace: `<NAMESPACE>`
- Deployment: `<DEPLOYMENT_NAME>`
- Current revision or version: `<CURRENT_REVISION_OR_VERSION>`
- Target known-good revision or version: `<PREVIOUS_KNOWN_GOOD_REVISION_OR_VERSION>`

## Required Access and Tools

- Alerting system with access to `<ALERT_OR_MONITOR_URL>`
- Service dashboard: `<DASHBOARD_URL>`
- Logs or traces with query: `<LOG_QUERY>`
- Deploy or change history: `<CHANGE_HISTORY_URL>`
- Approved deployment, release, or GitOps tool: `<DEPLOYMENT_OR_GITOPS_TOOL>`
- Kubernetes read access and approved rollback access for `<CLUSTER_OR_CONTEXT>` and `<NAMESPACE>`

## Safety Constraints

- Start with read-only diagnostics and preserve evidence before changing state.
- Redact secrets, tokens, credentials, customer data, manifests, environment variables, and command output before sharing evidence.
- Treat rollback, scaling, restart, config, and direct Kubernetes changes as risky actions.
- Do not perform rollback until approval is granted by `<APPROVER_ROLE_OR_ALIAS>`.
- Prefer `<DEPLOYMENT_OR_GITOPS_TOOL>` for rollback. Direct `kubectl` commands are placeholders and require explicit approval.
- Stop and escalate if cluster context, namespace, deployment, current revision, or target revision cannot be verified.

## Source Links

- Alert or monitor: `<ALERT_OR_MONITOR_URL>`
- Primary service dashboard: `<DASHBOARD_URL>`
- Logs or traces: `<LOG_OR_TRACE_URL>`
- Deploy or change history: `<CHANGE_HISTORY_URL>`
- Release or GitOps source: `<RELEASE_OR_GITOPS_URL>`

## Symptoms

- `<SERVICE_NAME>` shows degraded health after a Kubernetes Deployment rollout.
- Users, synthetic checks, or upstream callers observe errors, latency, failed jobs, or unavailable endpoints.
- Pods for `<DEPLOYMENT_NAME>` show readiness failures, crash loops, elevated restarts, or new error patterns.

## Initial Triage

1. Confirm the alert is active in `<ALERTING_SYSTEM>` using `<ALERT_OR_MONITOR_URL>`.
1. Identify the affected service, environment, cluster, namespace, deployment, version, and rollout time.
1. Open or update `<INCIDENT_ID>` if impact is user-visible, expanding, or unclear.
1. Record current time, alert link, dashboard link, rollout link, and initial service health state.

## Impact Assessment

- Affected users or tenants: `<AFFECTED_USERS>`
- Affected endpoints, jobs, or workloads: `<AFFECTED_ENDPOINTS_OR_WORKLOADS>`
- Affected region, zone, or cluster: `<AFFECTED_REGION_OR_CLUSTER>`
- Current impact: `<IMPACT_DESCRIPTION>`
- Related SLO or customer commitment: `<SLO_OR_COMMITMENT_URL>`

## Read-Only Diagnostics

1. Check service health on `<DASHBOARD_URL>`.

   - Expected: determine whether errors, latency, saturation, or availability degraded after the rollout.
   - Evidence to capture: dashboard link or screenshot with time range.

1. Query logs or traces with `<LOG_QUERY>`.

   - Expected: identify new error patterns, request IDs, trace IDs, exception names, or readiness failures.
   - Evidence to capture: query URL and redacted representative entries.

1. Confirm deployment identity and rollout status.

   ```text
   <KUBECTL_GET_DEPLOYMENT_COMMAND>
   ```

   - Expected: deployment, namespace, replicas, labels, and current image or version match the incident.
   - Evidence to capture: redacted command output and timestamp.

1. Check rollout history.

   ```text
   <KUBECTL_ROLLOUT_HISTORY_COMMAND>
   ```

   - Expected: current revision and candidate known-good revision are visible.
   - Evidence to capture: redacted rollout history and change metadata.

1. Check pod health.

   ```text
   <KUBECTL_GET_PODS_COMMAND>
   ```

   - Expected: identify readiness failures, crash loops, restart growth, or uneven availability.
   - Evidence to capture: redacted pod status output and timestamps.

1. Review `<CHANGE_HISTORY_URL>` and `<RELEASE_OR_GITOPS_URL>`.

   - Expected: recent rollout or config change aligns with the start of impact.
   - Evidence to capture: change IDs, revisions, authors, and timestamps.

## Decision Tree

- If the deployment identity, namespace, cluster, current revision, and target revision are verified, proceed to Mitigation 1.
- If rollback must be performed through GitOps or a release tool, use that approved path in Mitigation 1 and do not run direct `kubectl`.
- If a feature flag, traffic shift, or config revert is lower risk and approved, use the service-specific procedure instead of this rollback.
- If the previous revision is not known good, stop and escalate to `<ON_CALL_ALIAS>` in `<ESCALATION_CHANNEL>`.
- If impact is severe or diagnostics are inconclusive after `<TIMEBOX>`, escalate before changing state.

## Mitigation Steps

### Mitigation 1: Roll Back the Deployment

Safety classification: risky

Approval required: yes

Before action, state and record:

- Deployment: `<DEPLOYMENT_NAME>`
- Namespace: `<NAMESPACE>`
- Environment: `<ENVIRONMENT>`
- Cluster or context: `<CLUSTER_OR_CONTEXT>`
- Current revision or version: `<CURRENT_REVISION_OR_VERSION>`
- Target known-good revision or version: `<PREVIOUS_KNOWN_GOOD_REVISION_OR_VERSION>`
- Evidence supporting rollback: `<EVIDENCE_SUMMARY>`
- Approver: `<APPROVER_ROLE_OR_ALIAS>`

Action:

```text
<ROLLBACK_COMMAND_OR_PROCEDURE>
```

Expected result: `<DEPLOYMENT_NAME>` rolls back to `<PREVIOUS_KNOWN_GOOD_REVISION_OR_VERSION>` through the approved path.

Verification:

1. Watch rollout status.

   ```text
   <KUBECTL_ROLLOUT_STATUS_COMMAND>
   ```

1. Confirm deployment revision, image, or version matches the target.

   ```text
   <KUBECTL_GET_DEPLOYMENT_COMMAND>
   ```

1. Check pod health.

   ```text
   <KUBECTL_GET_PODS_COMMAND>
   ```

1. Check `<DASHBOARD_URL>` for service health recovery.

1. Query logs with `<LOG_QUERY>` and confirm the incident error pattern is no longer increasing.

1. Record approver, command output, rollout status, dashboard links, and timestamps.

Rollback / abort criteria:

- Abort if rollout status fails, times out, or moves toward an unexpected revision.
- Abort if pods fail readiness, enter crash loops, or service health worsens.
- Stop and escalate if the target revision does not match `<PREVIOUS_KNOWN_GOOD_REVISION_OR_VERSION>`.
- If rollback worsens impact, use `<ROLL_FORWARD_OR_REVERT_PROCEDURE>` only with explicit approval and recorded evidence.

### Mitigation 2: Pause or Hold Further Rollouts

Safety classification: risky

Approval required: yes

Action:

```text
<PAUSE_ROLLOUT_OR_GITOPS_SYNC_ACTION>
```

Expected result: automated rollout or sync does not reapply the faulty revision while the incident is active.

Verification:

1. Confirm rollout, release, or GitOps status in `<DEPLOYMENT_OR_GITOPS_TOOL>`.
1. Confirm `<DEPLOYMENT_NAME>` remains at the intended revision.
1. Check `<DASHBOARD_URL>` for stable service health.
1. Record approver, tool status, and timestamp.

Rollback / abort criteria:

- Abort if pausing rollout blocks an urgent fix or conflicts with the incident commander decision.
- Re-enable with `<RESUME_ROLLOUT_OR_GITOPS_SYNC_ACTION>` when the faulty revision is removed or an approved fix is ready.

## Escalation

Escalate when:

- Deployment, namespace, cluster, current revision, or target revision cannot be verified.
- The previous revision is unavailable or not known good.
- Required access, dashboards, logs, or approvers are unavailable.
- Rollback fails, stalls, or worsens service health.
- Direct Kubernetes changes are required but not explicitly approved.

Contact:

- Primary: `<ON_CALL_ALIAS>`
- Channel: `<ESCALATION_CHANNEL>`
- Backup: `<BACKUP_ALIAS>`

## Evidence to Preserve

- Alert link, alert payload, timestamps, and affected labels.
- Dashboard links or screenshots for the incident time range.
- Log or trace query URLs and redacted representative entries.
- Change IDs, deployment versions, GitOps commits, and rollout metadata.
- Kubernetes command outputs, redacted where needed.
- Approval records, commands or manual actions run, outputs, and timestamps.

## Completion Criteria

- The authoritative alert or monitor at `<ALERT_OR_MONITOR_URL>` has cleared or remained healthy for `<STABILITY_WINDOW>`.
- `<DEPLOYMENT_NAME>` is verified at the intended known-good revision or version.
- Pods are ready and stable without new crash loops or readiness failures.
- User-visible symptoms are resolved according to `<DASHBOARD_URL>` and `<LOG_QUERY>`.
- Any rollout pause or manual mitigation has been recorded and either intentionally left in place or reverted through the approved path.
