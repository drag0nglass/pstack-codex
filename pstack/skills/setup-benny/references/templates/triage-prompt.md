# Triage new reports

Use the installed Benny triage skill. Use the configured source workspace, channel, tracker project and routing map. For a scheduled scan, bound the lookback and claim each original report by its thread key in the durable state store. For an event trigger, verify its coordinates with the read connector. Ignore replies, notifications, completed jobs, and out-of-scope events.

Read the original thread and attachments, classify the behavior, search for duplicates and prepare the tracker artifact. Keep the original thread fixed. Write only to configured destinations and within the stated authorization. If authorized to reply, post one terminal marker in the source thread. Leave a secret-free result and a stable link. Never post a channel root message. A failed connector is a blocked run.
