---
name: setup-benny
description: "Configure and test Benny issue triage and reproduction using Codex automations and scoped connectors."
---

# Set up Benny

Use this skill when the user explicitly asks for this workflow.

1. Determine repository, report source, triage identity, tracker, project driver, allowed writes and a disposable environment. Adapt the [configuration and workflow templates](references/benny.md). Validate the configuration through the included state command. Keep all write flags off in a preview.
2. Check the runtime can read the source and any required attachments, check the tracker and run the project driver. Confirm the sample report, stable file paths and identity. Run the [triage](../triage-issue-reports/SKILL.md) and [reproduction](../reproduce-and-fix-issues/SKILL.md) previews before enabling any writes.
3. If authorized to create an automation, use the client's supported action. Use the two templates to create or update two scoped automations. Use an event trigger only if the active surface supports it. Use a bounded scheduled scan or manual trigger otherwise. Update existing IDs where appropriate. An unattended run needs durable shared state and explicit write authorization.
4. Test with a harmless report. Check the original thread stays fixed, the preview changes no remote data, and retries skip completed work. If live test writes were authorized, verify each destination and identity. Hand back the observed trigger type, automation IDs when created, and evidence from the test.
