# Prospective execution amendments

## 30 November 2026 — primary service feasibility failure

Registered attempt `runs/01/primary` stopped after its first request with exit code 1. The service returned HTTP 400 `model_not_found`: `gpt-6.1-sol` is not supported for this authenticated ChatGPT account. No primary judgment or valid verdict was returned. The runner did not retry or substitute another judge. Its manifest, raw stdout/stderr, decision and stopped state remain preserved. Error notification items were collected in the first client's broad `tool_items` field; these are warning/error events, **not evidence that tools were invoked**.

The same attempt also exposed a context-isolation problem: the experimental `skip_host_skill_discovery` feature did not suppress local skill catalog construction. A shortened-skills warning appeared. Thus neither model availability nor intended context isolation was established by that attempt. The registered primary comparison is incomplete and cannot meet its favorable-result criterion. The independently running local replication remains secondary and is not promoted to primary.

## Prospective amended primary — still UNRUN when this amendment was written

An explicit new attempt `runs/02/primary` will use `gpt-6-astra`, the default model advertised by the service's read-only `model/list` response. The response is frozen in `primary-model-catalog.json`. This is a supported-model check, not a favorable-output model sweep. No successful primary judgments or local-replication verdicts were inspected before this amendment.

Use the unchanged 153 cases, 459 prompts/call order, response schema, medium reasoning, analysis rules and stopping rule. The amended invocation additionally sets documented `skills.include_instructions=false`, `skills.bundled.enabled=false`, and disables all discovered local skill paths through per-invocation `skills.config`. It does not modify the user's configuration, credentials, installed skills or default model. Retain the existing empty context, ephemeral session and tool restrictions. Freeze the context configuration and new runner in Git before the first amended request.

The new runner distinguishes error notifications from tool operations. Any non-message/non-reasoning/non-error item, skill-context-budget warning or fallback-model-metadata warning invalidates the request and stops this attempt. Service/auth/quota errors also stop it, without automatic restart. Preserve all raw records, including any failure. No additional model fallback is authorized by this amendment.

Report the original primary feasibility stop, this prospective amendment and the local replication separately. A completed amended comparison may be interpreted under the same criterion, labeled **prospectively amended primary**; it must never be described as the originally registered model run. This repairs an execution prerequisite before any observed primary outcome, rather than tuning prompts or choosing among scored results.
