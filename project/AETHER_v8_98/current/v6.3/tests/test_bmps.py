import numpy as np
from aether_v6.bmps import terminal_value, vpi, voi1, bmps_voc, run_episode

def test_bmps_feature_properties():
    assert abs(terminal_value(4,2)-1/3)<1e-12
    assert abs(vpi(1,1)-.5)<1e-8
    assert abs(voi1(1,1)-1/3)<1e-10
    assert vpi(2,2)>0
    assert voi1(2,2)>=0
    assert bmps_voc(2,2,.01,(.5,2)) == bmps_voc(2,2,.01,(.5,2))

def test_bmps_episode_is_reproducible():
    x=run_episode(42,(.5,2.0)); y=run_episode(42,(.5,2.0))
    assert x==y and x[1]>=0
