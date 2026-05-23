# Kafka Consumer Lag Runbook

## Purpose

Use this runbook to investigate and mitigate consumer lag for `<CONSUMER_GROUP>` consuming `<TOPIC_NAME>` in `<ENVIRONMENT>`.

## When to Use This Runbook

- Use when the authoritative consumer lag alert or monitor is active for `<CONSUMER_GROUP>`.
- Use when message processing for `<TOPIC_NAME>` is delayed, stale, or missing.
- Use when consumers are unhealthy, falling behind, or unable to process partitions at the incoming rate.

## When Not to Use This Runbook

- Do not use for producer-only incidents unless consumer lag is also present.
- Do not use for Kafka broker outages without an affected consumer group; escalate to the Kafka platform owner instead.
- Do not reset offsets, delete messages, replay messages, or change partitioning from this runbook without a separate approved procedure.

## Preconditions

- Incident or ticket: `<INCIDENT_ID>`
- Topic: `<TOPIC_NAME>`
- Consumer group: `<CONSUMER_GROUP>`
- Environment: `<ENVIRONMENT>`
- Owning service: `<SERVICE_NAME>`
- On-call owner: `<ON_CALL_ALIAS>`

## Required Access and Tools

- Alerting system with access to `<ALERT_OR_MONITOR_URL>`
- Consumer lag dashboard: `<DASHBOARD_URL>`
- Kafka consumer group read-only tooling: `<CONSUMER_GROUP_DESCRIBE_COMMAND>`
- Logs or traces with query: `<LOG_QUERY>`
- Producer and dependency dashboards: `<PRODUCER_DASHBOARD_URL>`, `<DEPENDENCY_DASHBOARD_URL>`
- Change history: `<CHANGE_HISTORY_URL>`
- Config or feature flag tool: `<CONFIG_OR_FEATURE_FLAG_TOOL>`
- Approved deployment or scaling tool: `<DEPLOYMENT_OR_SCALING_TOOL>`

## Safety Constraints

- Start with read-only diagnostics and preserve evidence before changing state.
- Redact secrets, tokens, credentials, customer data, message payloads, and sensitive headers before sharing evidence.
- Treat scaling, restarts, config changes, offset resets, message deletion, replay, and partition changes as risky actions.
- Do not run risky actions until approval is granted by `<APPROVER_ROLE_OR_ALIAS>`.
- Do not reset offsets, delete messages, or replay data unless an approved data-recovery procedure explicitly applies.
- Do not scale consumers if downstream dependencies are saturated or processing is not idempotent.
- Stop and escalate if consumer group identity, topic identity, or environment is uncertain.

## Source Links

- Alert or monitor: `<ALERT_OR_MONITOR_URL>`
- Consumer lag dashboard: `<DASHBOARD_URL>`
- Lag by partition: `<PARTITION_LAG_DASHBOARD_URL>`
- Producer rate dashboard: `<PRODUCER_DASHBOARD_URL>`
- Logs or traces: `<LOG_OR_TRACE_URL>`
- Dependency health: `<DEPENDENCY_DASHBOARD_URL>`
- Deploy or change history: `<CHANGE_HISTORY_URL>`
- Config or feature flag state: `<CONFIG_OR_FEATURE_FLAG_URL>`

## Symptoms

- `<CONSUMER_GROUP>` is accumulating lag on `<TOPIC_NAME>`.
- Message processing is delayed for `<USER_JOURNEY_OR_JOB>`.
- Consumers may show errors, crashes, rebalances, slow processing, or dependency timeouts.

## Initial Triage

1. Confirm the alert is active in `<ALERTING_SYSTEM>` using `<ALERT_OR_MONITOR_URL>`.
1. Identify the affected topic, consumer group, environment, region, partitions, and owning service.
1. Open or update `<INCIDENT_ID>` if processing delay is user-visible, threatens data freshness, or may hit retention limits.
1. Record current time, alert link, dashboard links, affected labels, and initial lag state.

## Impact Assessment

- Affected topic: `<TOPIC_NAME>`
- Affected consumer group: `<CONSUMER_GROUP>`
- Affected users, workflows, or jobs: `<AFFECTED_WORKFLOWS>`
- Oldest unprocessed message age or freshness impact: `<MESSAGE_AGE_METRIC_OR_DASHBOARD>`
- Data retention or processing deadline risk: `<RETENTION_OR_DEADLINE_RISK>`

## Read-Only Diagnostics

1. Check `<DASHBOARD_URL>` and `<PARTITION_LAG_DASHBOARD_URL>`.

   - Expected: identify whether lag is global, isolated to partitions, or tied to a specific consumer instance.
   - Evidence to capture: dashboard link or screenshot with time range.

1. Describe the consumer group.

   ```text
   <CONSUMER_GROUP_DESCRIBE_COMMAND>
   ```

   - Expected: consumers are present, assignments are visible, and lag distribution is understood.
   - Evidence to capture: redacted command output and timestamp.

1. Query consumer logs or traces with `<LOG_QUERY>`.

   - Expected: identify processing errors, poison-message symptoms, rebalance loops, dependency failures, or slow handlers.
   - Evidence to capture: query URL and redacted representative entries.

1. Check producer rate and message characteristics using `<PRODUCER_DASHBOARD_URL>`.

   - Expected: determine whether input rate, message size, schema changes, or producer retries changed.
   - Evidence to capture: producer dashboard links and relevant change IDs.

1. Check downstream dependencies using `<DEPENDENCY_DASHBOARD_URL>`.

   - Expected: determine whether database, API, storage, or queue latency and errors are limiting processing.
   - Evidence to capture: dependency dashboard links and timestamps.

1. Review recent deploys, config changes, and feature flag changes using `<CHANGE_HISTORY_URL>` and `<CONFIG_OR_FEATURE_FLAG_URL>`.

   - Expected: identify whether a recent consumer change, config change, or optional processing path change aligns with the lag increase.
   - Evidence to capture: change IDs, versions, config diffs, feature flag state, authors, and timestamps.

## Decision Tree

- If lag is spread across partitions, consumers are saturated, and downstream dependencies have capacity, proceed to Mitigation 1.
- If consumers are crash looping or stuck after a recent deploy, proceed to Mitigation 2.
- If logs indicate poison messages, stop normal scaling and escalate for the approved data-handling procedure.
- If one partition is hot, scaling may not help; escalate to the service owner and producer owner with partition evidence.
- If downstream dependencies are degraded, escalate to the dependency owner before changing consumer capacity.
- If lag threatens retention or processing deadlines, escalate immediately to `<ON_CALL_ALIAS>` in `<ESCALATION_CHANNEL>`.

## Mitigation Steps

### Mitigation 1: Scale Consumers Within Approved Limits

Safety classification: risky

Approval required: yes

Action:

```text
<SCALING_COMMAND_OR_PROCEDURE>
```

Expected result: additional consumer capacity is active and assigned across available partitions.

Verification:

1. Confirm consumer count and assignments in `<DEPLOYMENT_OR_SCALING_TOOL>` and with `<CONSUMER_GROUP_DESCRIBE_COMMAND>`.
1. Check `<DASHBOARD_URL>` for lag decreasing over `<OBSERVATION_WINDOW>`.
1. Confirm downstream error rate, latency, and saturation remain healthy on `<DEPENDENCY_DASHBOARD_URL>`.
1. Query logs with `<LOG_QUERY>` for new errors, rebalance loops, or dead-letter growth.
1. Record approver, previous capacity, current capacity, and dashboard links.

Rollback / abort criteria:

- Abort if downstream dependencies degrade, consumers rebalance continuously, dead-letter volume increases, or lag does not improve.
- Revert with `<SCALE_DOWN_COMMAND_OR_PROCEDURE>` if scaling worsens service health or exceeds approved capacity.

### Mitigation 2: Roll Back the Consumer Deployment

Safety classification: risky

Approval required: yes

Action:

```text
<ROLLBACK_COMMAND_OR_PROCEDURE>
```

Expected result: `<SERVICE_NAME>` consumers return to `<PREVIOUS_KNOWN_GOOD_VERSION>` through the approved release path.

Verification:

1. Confirm the consumer deployment reaches the target version in `<DEPLOYMENT_OR_SCALING_TOOL>`.
1. Check `<DASHBOARD_URL>` and `<PARTITION_LAG_DASHBOARD_URL>` for lag recovery.
1. Query logs with `<LOG_QUERY>` for reduced processing errors and healthy commits.
1. Confirm downstream dependencies remain healthy on `<DEPENDENCY_DASHBOARD_URL>`.
1. Record rollback version, approver, command output, and timestamps.

Rollback / abort criteria:

- Abort if the target version is not known good, consumers fail readiness, or lag accelerates after rollback.
- Escalate if rollback completes but lag does not improve within `<OBSERVATION_WINDOW>`.

### Mitigation 3: Pause Optional Processing Path

Safety classification: risky

Approval required: yes

Action:

```text
<OPTIONAL_PATH_DISABLE_ACTION>
```

Expected result: consumers reduce nonessential work while preserving required processing semantics.

Verification:

1. Confirm the optional path is disabled in `<CONFIG_OR_FEATURE_FLAG_TOOL>`.
1. Check `<DASHBOARD_URL>` for improved processing rate and decreasing lag.
1. Query logs with `<LOG_QUERY>` and confirm required processing continues without new errors.
1. Record the user-visible tradeoff, approver, and timestamp.

Rollback / abort criteria:

- Abort if required processing, ordering, idempotency, or data integrity is affected.
- Revert with `<OPTIONAL_PATH_ENABLE_ACTION>` when lag is stable or if disabling the path worsens impact.

## Escalation

Escalate when:

- Lag threatens data retention, data freshness, or customer commitments.
- Poison messages, offset changes, message deletion, replay, or partition changes are suspected or required.
- Required access, dashboards, logs, or approvers are unavailable.
- Scaling would overload downstream dependencies or violate processing semantics.
- Mitigation fails after `<TIMEBOX>`.

Contact:

- Primary: `<ON_CALL_ALIAS>`
- Channel: `<ESCALATION_CHANNEL>`
- Backup: `<BACKUP_ALIAS>`

## Evidence to Preserve

- Alert link, alert payload, timestamps, and affected labels.
- Lag dashboard links or screenshots for the incident time range.
- Consumer group command output, redacted where needed.
- Log or trace query URLs and redacted representative entries.
- Producer, dependency, deploy, and config change links.
- Commands or manual actions run, outputs, approvers, and timestamps.

## Completion Criteria

- The authoritative alert or monitor at `<ALERT_OR_MONITOR_URL>` has cleared or remained healthy for `<STABILITY_WINDOW>`.
- Consumer lag and message freshness are recovering or healthy according to `<DASHBOARD_URL>`.
- Consumers remain stable without crash loops, rebalance loops, or new processing errors.
- Downstream dependencies remain healthy.
- Any risky mitigation has been verified, recorded, and either left intentionally in place or reverted through the approved path.
