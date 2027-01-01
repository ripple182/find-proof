"""30 anomalies, six in each of rooms_a.py .. rooms_e.py (order of BIBLE.md). A broken part does not stop the others."""
import importlib, traceback
for _m in ("rooms_a", "rooms_b", "rooms_c", "rooms_d", "rooms_e"):
    try: globals().update({k: v for k, v in vars(importlib.import_module(_m)).items() if not k.startswith("__")})
    except ModuleNotFoundError as e:
        if e.name != _m: print("ERR", _m); print("Trace", traceback.format_exc(), flush=True)
    except Exception: print("ERR", _m); print("Trace", traceback.format_exc(), flush=True)
_ = """names for build.py
LIST = [backward_man, coat_stand, carpet_crawler, chair_spider, lamp_neck, drawer_snail, party_line, wall_hands, filing_mouth, pale_cleaner, hall_clock, wrong_way_cat, the_receptionist, door_man, stair_thing, radiator_dog, the_portrait_guest, switchboard_lady, walking_bed, the_lost_guest, the_night_porter, back_to_back, chandelier_widow, upside_down_butler, the_settee, the_housekeeper, the_moving_house, the_corridor, the_other_ranger, the_landlord]
"""
