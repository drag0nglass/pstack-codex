---
name: recall
description: "Recover work in progress from relevant chats and current artifacts when a task resumes."
---

# Recall

Start with the named topic, task or repository. Read available matching chats using the client's history tools and inspect the current branch, diff or run status as relevant. Prefer live state when sources disagree. Summarize the goal, completed evidence, active choices and next unfinished action. Say which expected sources were unavailable when that matters.

## Reconstruct a handoff

Scope history by workspace, topic, and time range. Default a request for recent work to seven days and state the window. Use the user's handoff directly when it already contains the working state. For a single known chat, use [Resume a session](../poteto-mode/references/delivery.md#resume-a-session).

Use the client's available chat history. Read matching portions in recency order and capture each chat's goal, decisions, open questions and artifacts. For a named feature, file or defect, also check relevant authorized records such as Git, issues and incidents for reverted fixes and recurring symptoms. Compare claims with the live branch, PR, artifact or run. Resolve disagreements in favor of current evidence and retain earlier decisions that still apply.

Return a short capsule, then one status line per in-scope work item, the recurring problems, and a single concrete next move. Mark items with their actual state, such as merged, open PR, in flight, verified locally, reverted, or planned. Cite the matching chat or shared record and identify unavailable sources that could change the answer.
