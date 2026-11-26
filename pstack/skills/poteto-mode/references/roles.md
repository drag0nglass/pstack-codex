# Roles and handoffs

Use agents when the user or current project authorizes delegation and the client has an agent tool. Otherwise run the same review questions locally. Treat one agent's report as a claim to check against the artifact.

| Role | Brief | Model choice |
| --- | --- | --- |
| Explorer | Trace specific entry points and return file pointers. Keep the working tree read-only. | Inherit the parent model. Lower effort for a narrow inventory when supported. |
| Implementer | Own named files. Deliver the change plus the command and observed result. Use a separate worktree when writers could overlap. | Inherit the parent model and effort. Increase effort when a difficult boundary or invariant justifies it. |
| Reviewer | Look for behavior regressions or missing evidence. Return findings ordered by impact, with a file pointer and a verification method. | Inherit the parent model. Vary review questions before varying models. |
| Candidate | Build an independent solution in a separate scope and run the common acceptance cases. | Inherit by default. If the user requests model diversity, choose available GPT models and record the choice. |

Give each agent the goal, scope, expected output, and exact acceptance evidence. Share only the relevant file pointers or excerpts. Tell writers what other work may be in flight. Collect each result and verify that integration still satisfies the common check. If a model or effort option is unavailable, omit the override and continue.

## Comment reviewer

Read the selected diff in context. For each candidate comment, say what it claims, whether that claim is missing from nearby code, and how a maintainer would preserve it. Keep instructions consumed by tools, legal notices, public contracts and explanations of constraints that the code cannot express. Suggest a name, domain type or executable check when it can make the comment redundant. Do not edit during the review.

## Project profiles

Use [Set Up pstack](../../setup-pstack/SKILL.md) for persisted project agents. For a feature, refactor, bug, performance task, hillclimb, or review, choose its configured profile if the current tool exposes it. For Swarm use the configured worker. Arena and Interrogate use their configured numbered seats subject to the client's allowed concurrency. Arena judges choose the first authorized profile that can provide a fresh read and did not author the candidate.

For a tool that accepts explicit spawn settings but has no custom profiles, read the matching project choice and pass only supported options. Omit unsupported overrides and continue on the parent model. Start fresh for independent candidates and reviewers. Continue a prior agent only when its live worktree or running state is needed.
