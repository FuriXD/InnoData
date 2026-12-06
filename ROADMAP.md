# Roadmap

The repository currently implements one Click validation task. The project brief describes a broader automated task factory. The next implementation stages are:

1. Add a clean-commit ingestion interface and a repository manifest for Click, Zod, and jsoncpp.
2. Add deterministic feature specifications and task generation that produces five behaviorally distinct packages per selected repository.
3. Run each generated package through Harbor lint, `nop`, oracle, and deliberate fault injection.
4. Add bounded repair retries and publish a machine-readable validation report.

LLM-backed task planning is not part of this prototype. No API credentials or external model calls are required by the checked-in task.
