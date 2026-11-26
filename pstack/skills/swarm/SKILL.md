---
name: swarm
description: "Run independent work in parallel and reconcile the results into one verified outcome."
---

# Swarm

Split the task into independent questions or non-overlapping write scopes. Use the local role guidance for task briefs and isolated worktrees where writing can conflict. Respect authorization and concurrency limits. Track and collect every worker, review findings against actual artifacts, and run a combined check. When delegation is unavailable, work through the same slices sequentially.

Use the [agent role guidance](../poteto-mode/references/roles.md).

## Run slices to completion

Ask first whether tasks share state. Split by file ownership, feature or independent review question. Write one common goal and a separate brief for each lane, with expected output, evidence, read/write permissions and a cap on parallelism.

Assign independent worktrees for authorized writers. Use the configured worker, or run sequentially in isolated scopes if delegation is unavailable. Give each owner only the inputs they need. Keep a list of all running lanes. Collect their reports, distinguish finished work from waiting work, and stop or recover a worker only within the user's scope.

Verify claims against actual artifacts. Resolve overlapping findings and order dependent results before integration. Run a combined check and report which lanes passed, failed or remain blocked.
