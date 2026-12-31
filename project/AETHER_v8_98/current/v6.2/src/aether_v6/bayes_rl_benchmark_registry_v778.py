"""Source/implementation registry for BEB, SBOSS and BFS3 ports (v7.78)."""
ALGORITHMS={
 "BEB_KOLTER_NG_2009":{
  "source":"Kolter & Ng (2009), Near-Bayesian Exploration in Polynomial Time, Eq. (1)",
  "core":"posterior-mean MDP; reward bonus beta/(1+alpha_0(s,a)); value iteration",
  "status":"INDEPENDENT_PYTHON_REFERENCE_PORT_TESTED",
  "deviations":["not BBRL C++ binary parity","uses known transition reward tensor and independent Dirichlet rows"]},
 "SBOSS_CASTRO_PRECUP_2010_PSEUDOCODE_PORT":{
  "source":"Castronovo et al. (2016), Algorithms 9-10; cites Castro & Precup (2010)",
  "core":"mean-MDP drift trigger; variance/epsilon posterior transition-row samples; merged MDP; value iteration; action projection",
  "status":"INDEPENDENT_PYTHON_REFERENCE_PORT_TESTED",
  "deviations":["K rounded upward and lower-bounded at one","per-row sample safety cap","not BBRL C++ parity","requires Dirichlet transition posterior"]},
 "BEB_BBRL_2016_TRANSITION_BONUS":{
  "source":"Castronovo et al. (2016), Algorithm 11 and Section 5.1.8",
  "core":"transition-specific bonus beta/c_<s,a,s'>",
  "status":"NOT_IMPLEMENTED_AS_CANONICAL_VARIANT",
  "blocker":"the benchmark pseudocode does not fully specify zero-count/prior-pseudocount treatment; do not conflate with Kolter-Ng state-action bonus"},
 "BFS3_FSSS_PSEUDOCODE_PORT":{
  "source":"Castronovo et al. (2016), Algorithms 6-8; Asmuth & Littman (2011)",
  "core":"posterior-sampled model; C-branching FSSS; upper/lower bounds; optimistic action and successor expansion",
  "status":"INDEPENDENT_PYTHON_REFERENCE_PORT_TESTED",
  "deviations":["bounded Python FSSS implementation","explicit node safety cap","not BBRL C++ parity","finite tabular independent-Dirichlet scope"]},
}

BBRL_SOURCE={
 "repository":"https://github.com/mcastron/BBRL",
 "license":"GPL-2.0",
 "public_readme_confirms":"C++ library includes BAMCPAgent, BFS3Agent, SBOSSAgent and BEBAgent",
 "source_checkout_in_this_runtime":"NOT_AVAILABLE",
 "code_copied":"NO",
 "parity_claim":"NONE",
}

GUEZ_SOURCE={
 "repository":"https://github.com/acguez/bamcp",
 "license":"MIT",
 "public_readme_confirms":"BAMCP and other BRL algorithms including BEB, BOSS and BFS3",
 "source_checkout_in_this_runtime":"NOT_AVAILABLE",
 "exact_C++_settings":"NOT_RECOVERED",
}
