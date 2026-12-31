"""30 anomalies: 1-15 in factory_a.py, 16-30 in factory_b.py. A broken half does not stop the other one."""
import importlib, traceback
for _m in ("factory_a", "factory_b"):
    try: globals().update({k: v for k, v in vars(importlib.import_module(_m)).items() if not k.startswith("__")})
    except Exception: print("ERR", _m); print("Trace", traceback.format_exc(), flush=True)
_ = """names for build.py
LIST = [hazmat_walker, two_headed_guard_dog, barrel_crab, sludge_man, pipe_worm, glow_roach, pale_newt, cable_spider, locker_thing, drum_stack, scrap_crow, concrete_face, valve_head, fungus_worker, ash_deer, control_desk, the_welder, tank_thing, the_inspector, bald_boar, the_foreman, cable_mother, waste_slug, yard_crane, the_night_crew, the_core, smokestack_man, the_rust_king, the_last_technician, the_glow]
"""
