# External benchmark feasibility assessment

## microRTS
Public repository documentation describes microRTS as a Java RTS research environment with a forward game implementation, game-tree/search baselines, and configurable partially observable and non-deterministic settings. However, the Farama-Foundation repository states that the project was deprecated on 11 August 2025 and is no longer planned for updates/support. The default environment is deterministic; stochasticity requires configuration. It is therefore a possible research testbed but not a drop-in match for the Beta-Bernoulli opponent-posterior decomposition. It would require a new opponent parameterization, seed-control verification, and a generative-model audit.

## FightingICE
The official FightingICE repository describes a Java 2D fighting-game AI platform; the project provides Java and Python-facing interfaces, and the official Gym wrapper documents opponent selection and environment setup. This is the stronger external candidate for opponent modelling, but the current documentation inspected here does not establish deterministic reset-seed control, a complete forward model accessible to the planner, or an opponent posterior that matches the Track B estimand. These must be tested in a dedicated feasibility prototype before any external confirmatory hypothesis is added.

## Decision
Neither external benchmark is currently integrated or validated. FightingICE is the preferred candidate for a future feasibility prototype; microRTS is lower priority due its deprecation and default deterministic dynamics. No external-benchmark result or TB-H6 is claimed.

## Sources checked
- microRTS repository: https://github.com/Farama-Foundation/MicroRTS
- microRTS wiki: https://github-wiki-see.page/m/Farama-Foundation/MicroRTS/wiki
- FightingICE repository: https://github.com/TeamFightingICE/FightingICE
- Official Fighting Game AI Competition page: https://www.ice.ci.ritsumei.ac.jp/~ftgaic/
- Gym-FightingICE repository: https://github.com/TeamFightingICE/Gym-FightingICE
