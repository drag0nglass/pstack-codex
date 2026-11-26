---
name: automate-me
description: "Turn repeated user preferences into a reusable personal skill."
---

# Automate me

Turn repeated working conventions into one personal `<handle>-mode` skill. Use this route for a style that spans tasks. A single repeatable task is better served by a focused skill.

1. Find the existing mode in the current project's `.agents/skills` or the user's authorized skills directory. Preserve its location and unrelated rules on update. Use the skill's last edit as the start of an update pass when that date is available.
2. Use supplied examples and scoped chat history available in the current client. Look for recurring conventions about communication, autonomy, delegation, verification, code and prose, and delivery. Cross-check repeated evidence across sessions and distinguish a stable preference from an instruction for one task. When history is unavailable, use the user's examples.
3. Confirm ambiguous or conflicting conventions with focused questions. Cluster the confirmed ones by decisions the mode will change. Keep references to reusable skills and project rules instead of repeating them.
4. Draft or update the mode under `.agents/skills/<handle>-mode/SKILL.md` for a project, or in the user's skills directory when they choose a personal installation. Give it a distinctive name and a description triggered by the user's handle or a request to work in their style. Use `agents/openai.yaml` with `policy.allow_implicit_invocation: false` by default. Preserve the existing invocation policy unless the user asks to change it.
5. Compare the draft with a representative request and an unrelated request. Ask whether the resulting decisions reflect the user's conventions, revise from concrete feedback, and save or update the skill when the request calls for it. Check discovery in a fresh chat when the client exposes it.

Use [Unslop](../unslop/SKILL.md) during the final edit.
