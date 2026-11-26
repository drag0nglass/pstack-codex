---
name: make-bot-ui
description: "Build an operator UI with scoped actions, visible run status, and a verified connection to an agent workflow."
---

# Make a bot UI

1. Identify the decisions the operator needs, the status source, and which actions are allowed. Build a small interface with clear progress and error states. Keep privileges and integration secrets on the application side. Give consequential actions their own authorization.
2. Choose the wake mechanism supported by the current client. For a supported authenticated event, validate its signing or sender identity server-side and map the accepted event to a single fixed action. Restrict URLs and sharing to the authorized audience. Use a client's manual or scheduled action when no incoming event surface is available.
3. Use the [loopback board](scripts/board.py) and [allowlist example](references/actions.example.json) for a local instance. The board presents status and queues requests. An authorized operator or client automation claims one approved action, runs the corresponding workflow and records the outcome. The board never executes a shell command supplied by a page.
4. Verify the normal path from click to result. Attempt an unknown action, a duplicate, a failed run and an untrusted origin. Check the visible states. Show the actual interface and identify any part that still needs an authorized connector.

```sh
python3 <skill-dir>/scripts/board.py --actions actions.json --state action-board.sqlite serve
python3 <skill-dir>/scripts/board.py --actions actions.json --state action-board.sqlite claim
python3 <skill-dir>/scripts/board.py --actions actions.json --state action-board.sqlite finish ID RECEIPT done
```

Run the example on loopback. A shared deployment needs the authenticated hosting and access scope approved for the project. A retried or expired action claim must reconcile earlier effects before repeating any work.
