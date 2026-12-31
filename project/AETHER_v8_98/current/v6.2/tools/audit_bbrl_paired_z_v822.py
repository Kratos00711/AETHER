#!/usr/bin/env python3
import argparse,json
from aether_v6.bayes_rl_bbrl_paired_z_v822 import paired_sampled_z
p=argparse.ArgumentParser(); p.add_argument('--a',nargs='+',type=float,required=True); p.add_argument('--b',nargs='+',type=float,required=True); p.add_argument('--dispersion',choices=['conventional_sample_sd','paper_literal_mean_square_as_sigma'],default='conventional_sample_sd'); a=p.parse_args(); print(json.dumps(paired_sampled_z(a.a,a.b,dispersion=a.dispersion),indent=2))
