# Demo narration / caption script

This silent demo shows one validated Click task from the Lumon Harbor Task Factory prototype.

1. The task is pinned to a clean Click source snapshot and passes Harbor lint.
2. The unchanged source earns zero because Unicode case-insensitive completion does not match `Straße` with the prefix `STRASS`.
3. The reference patch uses Unicode case folding and earns one.
4. The mutation keeps the old matching behavior; the independent verifier catches it and gives zero.

This prototype currently validates one Click task. Five-task generation across Click, Zod, and jsoncpp remains planned work.
