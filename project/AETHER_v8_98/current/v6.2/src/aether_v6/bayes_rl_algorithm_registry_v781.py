"""Algorithm identity and evidence status registry for AETHER v7.81."""
ALGORITHMS = {
    "BEB_KOLTER_NG_2009": {
        "status": "INDEPENDENT_PYTHON_REFERENCE_PORT_TESTED",
        "bonus": "beta/(1 + total posterior state-action Dirichlet mass)",
        "source": "Kolter & Ng (2009)",
        "not_equivalent_to": "BEB_BBRL_2016_TRANSITION_BONUS",
    },
    "BEB_BBRL_2016_TRANSITION_BONUS": {
        "status": "BLOCKED_ZERO_COUNT_SEMANTICS_UNRESOLVED",
        "bonus_pseudocode": "beta / c_<s,a,s'>^(t)",
        "count_definition": "number of times the transition has been observed at time t",
        "prior_concentration_in_count": "not established by accessible source text",
        "zero_count": "undefined in pseudocode and prose",
        "implementation": "NOT_IMPLEMENTED",
    },
    "SBOSS_CASTRO_PRECUP_2010_PSEUDOCODE_PORT": {
        "status": "INDEPENDENT_PYTHON_REFERENCE_PORT_TESTED",
        "source": "Castronovo et al. (2016), Algorithm 9-10 description; S1 PDF not directly retrieved",
        "known_deviations": ["integer sample count ceiling/minimum-one convention is explicit", "safety cap is explicit", "original action labels are retained instead of reproducing expanded-action modulo mapping", "not author C++ parity"],
    },
    "BFS3_FSSS_PSEUDOCODE_PORT": {
        "status": "INDEPENDENT_PYTHON_REFERENCE_PORT_TESTED",
        "source": "Castronovo et al. (2016), Algorithms 6-8 description; S1 PDF not directly retrieved",
        "known_deviations": ["bounded Python FSSS implementation", "one posterior-sampled transition model held fixed per planning call", "explicit node cap", "not author C++ parity"],
    },
}
