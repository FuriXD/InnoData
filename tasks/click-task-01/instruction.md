# Make case-insensitive Choice completion Unicode-aware

In Click's `Choice.shell_complete` implementation, case-insensitive completion should use the same Unicode-aware normalization as `Choice.convert`.

Update completion matching so that a choice containing `Straße` matches the incomplete input `STRASS` when `case_sensitive=False`. Preserve the returned completion value exactly as declared (`Straße`) and keep case-sensitive completion unchanged. Add or update regression tests in the repository if useful.

The repository is at `/workspace/click`. The verifier checks Unicode case folding, ordinary ASCII case-insensitive completion, and that case-sensitive completion does not match a differently cased prefix.
