"""Cross-check my from-scratch word enumeration against m4's reported counts
(T 254628, U 254088) and dump both word lists."""
import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deflib import load, valid_words, ART

for tag, templ in (('T', 'k15_template_Tminus_aut2_m4.col'),
                   ('U', 'k15_template_Uminus_aut10_m4.col')):
    t0 = time.time()
    W = valid_words(load(ART + templ), cache=f'wit/words_{tag}.json')
    print(f"{tag}: {len(W)} valid words   ({time.time()-t0:.1f}s)")
