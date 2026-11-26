# Verify a reported behavior

Use a disposable test environment and documented test data. Identify the exact build and which settings distinguish the observed and expected result. Use the real product entry point. For a UI use the available browser or app control tool. For a CLI use a temporary data directory and the built command. For a service use its normal test host, with no live accounts or data.

Reset baseline state and run the case twice. Record steps, expected and observed values and a secret-free artifact. Run the normal path too. If an existing patch is available, repeat the same procedure at both revisions, each in an isolated environment. A driver that cannot reach the feature produces a blocked outcome.
