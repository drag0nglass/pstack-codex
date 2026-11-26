# Engineering playbook

Pick the section that matches the next result you need. State one check that could disprove the current approach.

## Investigate

Collect one observed symptom and its boundary. Write a short list of plausible causes, then test the cheapest distinguishing case. Keep observations separate from interpretation. Use [How](../../how/SKILL.md) for execution and [Why](../../why/SKILL.md) for decisions. Deliver the observed mechanism, the evidence that rules out alternatives, and the next discriminating check if the result is inconclusive.

## Fix a bug

Capture the failure on the matching product surface with benign inputs. Use repeated runs, comparison with a working case or temporary instrumentation to narrow the candidate causes. Confirm the mechanism before changing the design. Fix the first broken boundary, discard investigative edits the evidence discredited, and rerun the same case and normal behavior. Use [TDD](../../tdd/SKILL.md) when requested. Keep the failing and passing evidence together. When commits are in scope, put the reproducible change and fix in reviewable order.

## Improve performance

Reproduce the problem and keep the original command, workload and baseline trace. Use the [benchmark checklist](../../benchmark-checklist/SKILL.md) to validate the measurement. Consider omitting unnecessary work first, then avoiding repeats, reducing or deferring work, moving it off the interaction path, running independent work concurrently, and lowering per-operation cost. Change one limiting factor at a time. Confirm the same useful work completes. Report before and after values, the delta and the recorded traces.

## Iterate on a metric

Use this route for a hillclimb with more than one attempt. Choose a realistic workload, a metric, a target, and enough samples to separate improvement from noise. Confirm the harness distinguishes the target from an easier case and measures completed work and errors. Freeze the command and record a baseline and a passing correctness gate.

For each attempt, record the hypothesis, patch, before and after values, regression result, and keep or revert decision in the [decision log](../../show-me-your-work/SKILL.md). Keep an attempt only if it clears noise and preserves correctness. If progress stalls, try a different mechanism while worthwhile candidates remain. Stop at the agreed predicate or report the best measured result and the remaining gap. Check the final result against a second workload.

## Inspect a runtime

Capture the narrowest live observation that distinguishes likely causes. Inspect logs, resource use or a debugger trace through the current client's tools. Protect private inputs and avoid changing the observed process without authorization. Replay the observation under controlled conditions.

## Analyze a trace

Find a representative request or correlation ID. Build a timeline across boundaries and mark gaps, clock skew and retries. Point to the event that explains the discrepancy and check the same path with a normal request.

## Build a feature

Trace the subsystem. Describe the main flow and a failure or recovery path. Use [Architect](../../architect/SKILL.md) to settle model, ownership and interfaces. In the plan, name prerequisites, independent work, shared mutable resources and the smallest safe split. Give one scope to coupled writes and disjoint scopes to independent work. Use [Arena](../../arena/SKILL.md) for competing designs and [Interrogate](../../interrogate/SKILL.md) when a consequential tradeoff is contested. Implement and verify one complete slice before extending it. Exercise the feature through a real entry point and report the result alongside the design tradeoff.

## Refactor

Pin observable behavior with a characterization case, snapshot or replay before moving code. Map the callers and state ownership. State the simpler target shape before introducing it. Remove redundant paths first, migrate all callers and remove the retired interface with its last caller. Run the same observable check after each slice and compare the real entry point at the end. Track behavior changes independently and explain where the final structure reduces traversal or removes invalid states.

## Prototype

Pick the uncertainty that matters most. Build the cheapest reversible experiment with fixed inputs in scratch space. Set the expected observation for each option before running it. Keep the evidence, record which option it supports and clean up only disposable work created for the experiment. Promote the result to production work only through its normal verification route.

## Check visual parity

Freeze a screenshot baseline on the supplied or authorized reference before changing the implementation. Pin viewport, device scale, fonts, data, UI state and capture timing. Exercise the matching user interaction and compare pixels through a stable harness for each state. Migrate shared components first and rerun each changed component against the same captures. Report the harness, states, measured differences, and any explicitly agreed tolerance.

## Author a skill

Write a narrow trigger, required inputs, steps, output and capability fallback. Bundle only the reference or deterministic script needed for execution. Try a representative request and a similar request that should not activate it.

## Evaluate alternatives

Set fixed cases, observable criteria and comparable budgets. Put each candidate in a separate project-shaped environment. Give each the same natural user prompt and hold back the evaluation rubric and other candidates' identities. Use [Arena](../../arena/SKILL.md) for independent implementations when appropriate. Give the judge anonymized artifacts and the same rubric for all candidates. Inspect the actual outputs and permitted execution evidence yourself. Explain disagreements with the judge and which result justifies a choice.
