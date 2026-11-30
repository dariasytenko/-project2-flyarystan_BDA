"""
FlyArystan delay-propagation project: simulated flight-level dataset.

WHY A SIMULATION: real operational flight-level data are not available.
All parameters below are ASSUMPTIONS calibrated to public figures:
  * average turnaround 30-40 min, planned ground time 30-40 min (FlyArystan / DKNews, Aug 2026)
  * OTP Jan-Aug 2025 = 76%, Jan-Aug 2026 = 81%; summer 2026 = 84% (FlyArystan / Eurocontrol)
  * ~68-70% of delays external to the airline (FlyArystan, 2024-2025)
  * OTP threshold = 15 minutes
  * low-cost carriers: ~50% of delays reactionary (Eurocontrol / RWTH Aachen, 2010)
  * winter de-icing adds ground time; at larger delays crews shorten turnarounds (Bracic et al.)
Routes / block times are ILLUSTRATIVE, not the real timetable.

STRUCTURE: flights are generated as AIRCRAFT-DAYS (rotation chains). Within a day the
aircraft flies base -> spoke -> base -> ..., so
   departure airport of leg k+1 = arrival airport of leg k,
   previous_arrival_delay of leg k+1 = arrival_delay of leg k,
   actual_departure >= previous actual arrival + turnaround_time.
First flight of each aircraft-day has no previous flight (previous_arrival_delay and
turnaround_time are empty); the Spearman tests use legs 2+ only.

Run:  python flyarystan_simulation.py
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from scipy.stats import spearmanr

SEED = 2026
N_TARGET = 1500
YEAR = 2026
rng = np.random.default_rng(SEED)

# ---- network (illustrative) -------------------------------------------------
BLOCK = {  # scheduled block time, minutes (symmetric)
    ("ALA", "NQZ"): 105, ("ALA", "SCO"): 165, ("ALA", "KSN"): 135, ("ALA", "CIT"): 85,
    ("NQZ", "SCO"): 140, ("NQZ", "CIT"): 125, ("NQZ", "GUW"): 150, ("SCO", "GUW"): 55,
}
BLOCK.update({(b, a): m for (a, b), m in list(BLOCK.items())})
SPOKES = {"ALA": ["NQZ", "SCO", "KSN", "CIT"],
          "NQZ": ["ALA", "SCO", "CIT", "GUW"],
          "SCO": ["ALA", "NQZ", "GUW"]}
FLEET = [(f"AC{i:02d}", "ALA") for i in range(1, 7)] + \
        [(f"AC{i:02d}", "NQZ") for i in range(7, 11)] + \
        [(f"AC{i:02d}", "SCO") for i in range(11, 13)]
AC_EFFECT = {ac: rng.normal(0, 1.5) for ac, _ in FLEET}  # small aircraft-level handling effect

# ---- seasons / weather ------------------------------------------------------
WEATHER = ["Clear", "Rain", "Snow", "Fog", "Strong wind"]
WEATHER_P = {
    "winter":   [0.45, 0.03, 0.30, 0.12, 0.10],
    "shoulder": [0.60, 0.20, 0.03, 0.05, 0.12],
    "summer":   [0.75, 0.13, 0.00, 0.02, 0.10],
}
P_EXTERNAL = {"Clear": 0.07, "Rain": 0.11, "Snow": 0.24, "Fog": 0.24, "Strong wind": 0.15}
PEAK_HOURS = {7, 8, 9, 17, 18, 19, 20}


def season_of(month):
    if month in (12, 1, 2):
        return "winter"
    if month in (6, 7, 8):
        return "summer"
    return "shoulder"


def gen_day(ac, base, date):
    """Generate one aircraft-day rotation chain."""
    season = season_of(date.month)
    n_rt = int(rng.choice([2, 3]))
    legs = []
    for s in rng.choice(SPOKES[base], n_rt):
        legs += [(base, s), (s, base)]

    first_min = int(rng.integers(66, 102)) * 5            # 05:30-08:25
    sched_dep = datetime(date.year, date.month, date.day) + timedelta(minutes=first_min)
    prev_actual_arr = prev_sched_arr = None
    prev_arr_delay = None
    rows = []
    for k, (dep, arr) in enumerate(legs, start=1):
        if k > 1:
            planned = int(rng.choice([30, 35, 40], p=[0.3, 0.5, 0.2]))
            sched_dep = prev_sched_arr + timedelta(minutes=planned)
        else:
            planned = np.nan
        if sched_dep.hour * 60 + sched_dep.minute > 22 * 60 + 30:
            break

        weather = str(rng.choice(WEATHER, p=WEATHER_P[season]))
        peak = int(sched_dep.hour in PEAK_HOURS)

        # external disruption (ATC, airport, weather holds): not controlled by the airline
        ext = int(rng.random() < P_EXTERNAL[weather] + 0.04 * peak)
        ext_min = int(round(6 + rng.exponential(20))) if ext else 0

        if k > 1:
            turn = planned + AC_EFFECT[ac] + rng.normal(0, 4) + 1.5 * peak
            turn += {"Snow": rng.exponential(6), "Fog": rng.exponential(2),
                     "Strong wind": rng.exponential(2), "Rain": rng.exponential(1.5),
                     "Clear": 0.0}[weather]
            if rng.random() < 0.03:                       # handling disruption (bags, catering, tech)
                turn += rng.exponential(9)
            turn -= 0.30 * min(max(prev_arr_delay, 0), 40)  # crews shorten turn when running late
            turn = int(round(min(max(turn, 22), 90)))
            ready = prev_actual_arr + timedelta(minutes=turn)
            internal = max(0.0, (ready - sched_dep).total_seconds() / 60)
        else:
            turn = np.nan
            internal = rng.exponential(8) if rng.random() < 0.04 else 0.0

        dep_delay = int(round(internal + ext_min))
        actual_dep = sched_dep + timedelta(minutes=dep_delay)

        # airborne phase: low-cost carriers recover some delay in the block phase
        block = BLOCK[(dep, arr)]
        arr_delay = int(round(dep_delay + rng.normal(-2, 4) - 0.12 * min(dep_delay, 60)))
        arr_delay = max(arr_delay, -15)
        sched_arr = sched_dep + timedelta(minutes=block)
        actual_arr = sched_arr + timedelta(minutes=arr_delay)

        rows.append(dict(
            aircraft_id=ac, flight_date=sched_dep.date(), route=f"{dep}-{arr}",
            departure_hour=sched_dep.hour,
            previous_arrival_delay=np.nan if k == 1 else prev_arr_delay,
            turnaround_time=turn, weather_condition=weather, airport=dep,
            scheduled_departure=sched_dep, actual_departure=actual_dep,
            departure_delay=dep_delay, external_delay=ext, peak_hour=peak,
            departure_status="Delayed" if dep_delay > 15 else "On-time",
            season=season, leg_number=k, planned_turnaround=planned,
            arrival_delay=arr_delay, external_delay_min=ext_min))
        prev_actual_arr, prev_sched_arr, prev_arr_delay = actual_arr, sched_arr, arr_delay
    return rows


def build():
    days = []
    for ac, base in FLEET:
        for d in rng.choice(365, 32, replace=False):
            days.append((ac, base, datetime(YEAR, 1, 1) + timedelta(days=int(d))))
    order = rng.permutation(len(days))
    rows, n = [], 0
    for i in order:                                       # whole aircraft-days until 1,500 flights
        r = gen_day(*days[i])
        rows += r
        n += len(r)
        if n >= N_TARGET:
            break
    df = pd.DataFrame(rows).sort_values(["scheduled_departure", "aircraft_id"]).reset_index(drop=True)
    df = df.iloc[:N_TARGET].copy()                        # trims only the tail of the last day
    df.insert(0, "flight_id", [f"SIM{i:04d}" for i in range(1, len(df) + 1)])
    return df


def validate(df):
    """Logical-consistency checks for rotation chains."""
    errs = 0
    for (ac, dt), g in df.groupby(["aircraft_id", "flight_date"]):
        g = g.sort_values("leg_number")
        for (_, a), (_, b) in zip(g.iloc[:-1].iterrows(), g.iloc[1:].iterrows()):
            if a["route"][4:] != b["airport"]:
                errs += 1
            if a["arrival_delay"] != b["previous_arrival_delay"]:
                errs += 1
            blk = BLOCK[(a["route"][:3], a["route"][4:])]
            prev_arr = a["scheduled_departure"] + timedelta(minutes=blk + int(a["arrival_delay"]))
            gap = (b["actual_departure"] - prev_arr).total_seconds() / 60
            if gap < b["turnaround_time"] - 1e-9:
                errs += 1
    return errs


if __name__ == "__main__":
    df = build()
    cols15 = ["flight_id", "aircraft_id", "flight_date", "route", "departure_hour",
              "previous_arrival_delay", "turnaround_time", "weather_condition", "airport",
              "scheduled_departure", "actual_departure", "departure_delay", "external_delay",
              "peak_hour", "departure_status"]
    extra = ["season", "leg_number", "planned_turnaround", "arrival_delay", "external_delay_min"]
    df = df[cols15 + extra]
    df.to_csv("flyarystan_simulated_flights.csv", index=False)

    print("rows:", len(df), "| core columns:", len(cols15), "| extra:", len(extra))
    print("rotation-logic errors:", validate(df))
    print("\nOTP (departure <=15 min) overall:", round((df.departure_status == "On-time").mean(), 3))
    print(df.groupby("season").apply(lambda g: round((g.departure_status == "On-time").mean(), 3)))
    d = df[df.departure_status == "Delayed"]
    print("\nDelayed flights:", len(d),
          "| share mostly external (ext minutes >= 50% of delay):",
          round((d.external_delay_min >= 0.5 * d.departure_delay).mean(), 3),
          "| share flagged external_delay=1:", round((d.external_delay == 1).mean(), 3))
    r = df[df.leg_number > 1]
    for x, name in [("turnaround_time", "H1"), ("previous_arrival_delay", "H2")]:
        rho, p = spearmanr(r[x], r["departure_delay"])
        print(f"\n{name}: Spearman({x}, departure_delay) rho={rho:.3f}, p={p:.2e}, n={len(r)}")
    rho, p = spearmanr(r.turnaround_time, r.previous_arrival_delay)
    print(f"check: Spearman(turnaround, prev_arrival_delay) rho={rho:.3f}")
    print("share of zero departure_delay:", round((df.departure_delay == 0).mean(), 3))
