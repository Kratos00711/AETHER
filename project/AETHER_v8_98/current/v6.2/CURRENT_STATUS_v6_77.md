# AETHER v6.77 — Current Status

v6.77 audited the complete comparator measurement path. It found that resource helpers are not integrated into the active experiment scripts: 33 Python experiment scripts were inspected and zero directly import the instrumentation modules. Individual adapters measure decisions/searches/phases, not complete comparator pipelines. The audit also found missing phase-coverage/chronology checks, a DQN training phase mislabel, the BMPS global-patching serial-use constraint, and differing CPU measurement scopes.

See `current/v6.2/docs/review/AETHER_v6_77_Comparator_Pipeline_Coverage_Audit.md`.

No benchmark or confirmatory execution and no gate promotion.
