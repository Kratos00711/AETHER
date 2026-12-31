"""Versioned algorithm status registry for AETHER v7.80."""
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
        "source": "Castronovo et al. (2016), Algorithm 11, lines 1025-1042 in the accessible author manuscript",
        "known_issue": "The pseudocode does not state how c=0 is handled, nor whether prior FDM concentration is included in c.",
        "implementation": "NOT_IMPLEMENTED",
    },
    "SBOSS_CASTRO_PRECUP_2010_PSEUDOCODE_PORT": {
        "status": "INDEPENDENT_PYTHON_REFERENCE_PORT_TESTED",
        "source": "Castronovo et al. (2016), Algorithms 9-10",
        "known_deviations": ["integer sample count rounding is explicit", "safety cap is explicit", "not author C++ parity"],
    },
    "BFS3_FSSS_PSEUDOCODE_PORT": {
        "status": "INDEPENDENT_PYTHON_REFERENCE_PORT_TESTED",
        "source": "Castronovo et al. (2016), Algorithms 6-8",
        "known_deviations": ["bounded Python FSSS implementation", "explicit node cap", "not author C++ parity"],
    },
}
