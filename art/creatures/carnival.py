"""30 anomalies: 1-15 in carnival_a.py, 16-30 in carnival_b.py. A broken half does not stop the other one."""
import importlib, traceback
for _m in ("carnival_a", "carnival_b"):
    try: globals().update({k: v for k, v in vars(importlib.import_module(_m)).items() if not k.startswith("__")})
    except Exception: print("ERR", _m); print("Trace", traceback.format_exc(), flush=True)
_ = """names for build.py
LIST = [cracked_clown, carousel_horse, slack_puppet, balloon_cluster, popcorn_cart, glove_crawler, laughing_head, tent_moth, empty_bear_suit, jack_in_the_box, ruff_hound, prize_heap, stilt_walker, ticket_taker, backbend_crawler, wax_fortune_teller, old_lion, mirror_man, organ_grinder, long_nose_harlequin, the_strongman, two_faced_dancer, the_elephant_that_stayed, puppet_master, the_calliope, the_ringmaster, the_big_top, carousel_beast, the_last_clown, the_audience]
"""
