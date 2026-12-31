import argparse,json
from aether_v6.bayes_rl_bbrl_gchain_fixture_v815 import build_gchain_faq_fixture,validate_gchain_faq_fixture
p=argparse.ArgumentParser(); p.add_argument("output"); a=p.parse_args(); x=build_gchain_faq_fixture(); v=validate_gchain_faq_fixture(x)
if not v["valid"]: raise SystemExit(json.dumps(v))
open(a.output,"w",encoding="utf-8").write(json.dumps(x,indent=2)+"\n"); print(json.dumps(v))
