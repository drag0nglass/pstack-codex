---
name: no-comments
description: "Review a diff for comments that obscure behavior or repeat code, and remove them when asked."
---

# No comments

Read the diff as a first-time maintainer. Keep legal notices, public contracts, tool directives and explanations of non-obvious constraints. Remove duplication when names or structure already carry the information. If delegation is authorized, assign a read-only pass using the local comment reviewer brief. Verify each accepted edit against repo policy and ordinary checks.

The [comment reviewer brief](../poteto-mode/references/roles.md#comment-reviewer) defines candidate findings.

## Review, classify, and act

Review only scoped comments and their current surrounding code. Keep license notices, tool directives, public contracts and non-obvious external constraints. For a claimed workaround, follow the underlying path and check the current constraint. If a rename, type, smaller shape, or check would carry the fact more faithfully, propose it with a line pointer.

When delegation is authorized, use the configured comment reviewer in read-only mode. Review findings yourself before editing. Make accepted deletions within scope. Run the appropriate check and return the removed comments, facts deliberately kept, and structural alternatives.
