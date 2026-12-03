"""Actuator map: the best COMPAct actuator for a motor at any gear ratio, for co-design.

Standalone: needs only numpy and a map's fits.json (written by fit.py), so this file and a map
folder can be copied into another project.

    from map import ActuatorMap            # or: from tools.actuator_map.map import ActuatorMap
    amap = ActuatorMap("tools/actuator_map/runs/pilot")   # a run folder or a released map folder
    a = amap.actuator("U8_Lite", 14.6, "3dp")
    a.gb_type, a.mass, a.width, a.peak_torque, a.reflected_inertia

All values are SI: kg, m, N m, rad/s (speeds also in rpm), kg m^2. Output torque, speed and
reflected inertia are computed from the motor (values stored in fits.json):
    peak_torque   = motor peak torque x ratio x efficiency x torque_fraction
    rated_torque  = min(motor rated torque, torque_fraction x motor peak torque) x ratio x efficiency
    speeds        = motor speed / ratio
    reflected_inertia = ratio^2 x motor rotor inertia   (the gears' own inertia is not included)
    heat_coefficient  = 0.75 x R / (Kt x ratio x efficiency)^2, so that the winding's copper loss is
                        heat_coefficient x output torque^2 (W; see heat_coefficient() below)
The motor's own mass, diameter and length are on the Actuator too (motor_mass, ...; gearbox_mass is
the rest), for a two-body mass model.

The best type at a ratio: every type valid there gets the real-width score from its fitted values,
a type whose gears carry less than 80 % of the peak torque is only chosen if no type carries 80 %,
and the lowest score wins (rule="compact_cost": the optimiser's own cost instead).
Where two types are near-tied, the winner can flip over very short ratio ranges; fit.py merges
such slivers (shorter than 0.5) into the neighbour, and the best type follows those merged
intervals (flags["near_best"] still lists every type within 2 % of the best score).

Fits are smooth trends: where neighbouring designs scatter (e.g. small-motor WPG masses), a fit
can be several % off a single design. flags["fit_error_high"] lists the quantities whose fit is
more than 5 % off at some design; optimise with the fits, and read the final design with
method="interp".

Choosing a motor and ratio for a requirement:
    cands = amap.select(torque=30.0, speed=25.0, material="3dp")    # output N m and rad/s
    c = cands[0]; c.motor, c.gb_type, c.ratio, c.meets, c.window, c.actuator.mass
For every motor and type, select() samples the type's swept ratios (step 0.01) and keeps the ratios
where the output peak torque (motor peak x ratio x efficiency x torque_fraction, all from the fits)
and the output no-load speed (motor no-load speed / ratio) both reach the ask: the window. In it,
the ratio with the lowest score wins; the swept designs themselves are judged too, with their
exact values (method="interp"), since the smooth fit can average a good design away (e.g. a
torque_fraction that falls steeply). Where no ratio meets both, the ratio with the smallest
shortfall (1 - torque/ask, plus 1 - speed/ask, each only if short) is kept as a closest miss.
Candidates that meet the ask come first, best score first; then the misses, smallest shortfall
first. The 80 % torque rule is not applied here: the torque check already counts torque_fraction,
and a capped type still pays K_torque_shortfall in its score. No-load speeds are motors.json's
(KV x 48 V for the framed motors). The map covers only its swept ratios: a window outside them is
reported in flags["window_beyond_map"] (past the ratios any type of the motor was swept at) (run tools/actuator_map/choose.py --no-map for those).

method="fit" (default) uses the smooth fits (polynomial pieces, differentiable within a piece);
method="interp" interpolates linearly between the swept designs of the chosen type (exact at the
designs). derivative=True also returns d(value)/d(ratio) for every value.
"""
import json
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

RPM_TO_RAD_S = 2 * math.pi / 60
SUPPORTED_FORMATS = (1,)
FITTED = ("mass_kg", "width_body_m", "width_with_driver_m", "dia_body_m", "dia_widest_m",
          "efficiency", "torque_carried_fraction", "compact_cost")
KT_PER_KV = 15 * math.sqrt(3) / math.pi   # 8.27: Kt (N m/A) x KV (rpm/V), per amp of phase-current amplitude
RESISTANCE_ALPHA_PER_K = 3.93e-3          # copper: R(T) = R25 x (1 + alpha x (T - 25 C))


def kt_from_kv(kv_rpm_per_V):
    """Torque constant from KV (N m/A, per amp of phase-current amplitude), for a sinusoidal motor whose
    KV is no-load rpm per volt of line-to-line peak back-EMF. Datasheet Kt values and peak torque /
    peak current state no current convention, so the map uses this one."""
    return KT_PER_KV / kv_rpm_per_V


def motor_constant(resistance_ohm, kt):
    """Km (N m/sqrt(W)) at the motor: torque^2 / copper loss = Km^2."""
    return kt / math.sqrt(0.75 * resistance_ohm)


def heat_coefficient(resistance_ohm, kt, ratio, efficiency):
    """W/(N m)^2 at the output: copper loss = this x output torque^2, at the resistance's temperature.

    Three-phase, sinusoidal: loss = 1.5 x I_rms^2 x R = 0.75 x I_amp^2 x R, R line-to-line, I_amp =
    motor torque / Kt, motor torque = output torque / (ratio x efficiency) (the motor driving the load;
    when the load drives the motor it is output torque x efficiency / ratio). Iron and friction losses
    are not included."""
    return 0.75 * resistance_ohm / (kt * ratio * efficiency) ** 2


@dataclass
class Actuator:
    motor: str
    material: str
    gb_type: str
    ratio: float
    mass: float                 # kg, whole actuator (motor included)
    width: float                # m, along the axis, with the motor-driver mount
    width_body: float           # m, without the driver mount
    dia: float                  # m, body (largest round part)
    dia_widest: float           # m, incl. casing ears / bulges
    efficiency: float
    torque_fraction: float      # share of the motor's peak torque the gears carry (< 1: capped)
    peak_torque: float          # N m at the output
    rated_torque: float         # N m at the output (None if the motor has no rated torque)
    no_load_speed: float        # rad/s at the output
    rated_speed: float          # rad/s at the output (None if the motor has no rated speed)
    reflected_inertia: float    # kg m^2, ratio^2 x rotor inertia (None if unknown)
    score: float                # real-width score (or the optimiser's cost with rule="compact_cost")
    flags: dict = field(default_factory=dict)
    derivatives: dict = field(default_factory=dict)   # d(value)/d(ratio), with derivative=True
    heat_coefficient: float = None  # W/(N m)^2: copper loss = this x output torque^2 (None: no resistance)
    motor_constant: float = None    # N m/sqrt(W), the motor's Km (None: no resistance)
    motor_mass: float = None        # kg, the motor alone (in `mass`)
    motor_dia: float = None         # m, the motor alone
    motor_length: float = None      # m, the motor alone, along the axis

    @property
    def gearbox_mass(self):
        """kg, everything but the motor: gears, carriers, bearings, housing, driver mount."""
        return None if self.motor_mass is None else self.mass - self.motor_mass

    @property
    def no_load_speed_rpm(self):
        return self.no_load_speed / RPM_TO_RAD_S

    @property
    def rated_speed_rpm(self):
        return None if self.rated_speed is None else self.rated_speed / RPM_TO_RAD_S


@dataclass
class Candidate:
    """One (motor, type) answer of ActuatorMap.select()."""
    motor: str
    gb_type: str
    ratio: float                # the chosen ratio: lowest score in the window, or the closest miss
                                # (flags["swept_design"]: a design of the sweep, valued exactly)
    meets: bool                 # output peak torque and no-load speed both reach the ask
    shortfall: float            # 0 when it meets; else (1 - torque/ask) + (1 - speed/ask), short parts only
    window: list                # [[low, high], ...] ratios (of the swept range) that meet the ask
    torque_margin: float        # output peak torque / asked - 1 at the chosen ratio
    speed_margin: float         # output no-load speed / asked - 1 at the chosen ratio
    score: float
    actuator: Actuator          # every value at the chosen ratio (as actuator() gives it)
    flags: dict = field(default_factory=dict)


# ---- one fitted quantity ------------------------------------------------------------------------

def _piece(fit, x):
    return fit["pieces"][sum(1 for b in fit.get("breaks", []) if x >= b)]


def _poly(coef, x):
    return float(sum(c * x ** k for k, c in enumerate(coef)))


def _dpoly(coef, x):
    return float(sum(k * c * x ** (k - 1) for k, c in enumerate(coef) if k))


def _fit_values(fit, xs):
    """The smooth fit of one quantity at many ratios at once (numpy array)."""
    idx = np.searchsorted(np.asarray(fit.get("breaks", []), dtype=float), xs, side="right")
    out = np.empty_like(xs)
    for i, piece in enumerate(fit["pieces"]):
        sel = idx == i
        out[sel] = sum(c * xs[sel] ** k for k, c in enumerate(piece["coef"]))
    return out


def _runs(xs, mask, step):
    """[[low, high], ...] of the consecutive sampled ratios where mask holds."""
    runs = []
    for x, ok in zip(xs, mask):
        if ok and runs and x - runs[-1][1] <= step * 1.5:
            runs[-1][1] = round(float(x), 6)
        elif ok:
            runs.append([round(float(x), 6)] * 2)
    return runs


def _fit_value(fit, x, method):
    """(value, d/dx) of one quantity at ratio x."""
    if method == "interp":
        xs, ys = np.asarray(fit["x"]), np.asarray(fit["y"])
        value = float(np.interp(x, xs, ys))
        i = int(np.clip(np.searchsorted(xs, x, side="right") - 1, 0, len(xs) - 2)) if len(xs) > 1 else 0
        slope = 0.0 if len(xs) < 2 or xs[i + 1] == xs[i] else float((ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]))
        return value, slope
    coef = _piece(fit, x)["coef"]
    return _poly(coef, x), _dpoly(coef, x)


# ---- the map ------------------------------------------------------------------------------------

class ActuatorMap:
    def __init__(self, path):
        path = Path(path)
        data = json.loads((path / "fits.json" if path.is_dir() else path).read_text(encoding="utf-8"))
        meta = data["meta"]
        if meta.get("format") not in SUPPORTED_FORMATS:
            raise ValueError(f"fits.json format {meta.get('format')} not supported by this map.py "
                             f"(supports {SUPPORTED_FORMATS}); use the map.py of the same COMPAct version")
        self.meta = meta
        self.gains = meta["gains"]
        self.min_fraction = meta["min_carried_fraction_for_best"]
        self.near_rel = meta["near_best_rel"]
        self._motors = meta["motors"]
        self._fits = data["motors"]

    # -- lookup helpers --
    def motors(self):
        return sorted(self._fits)

    def materials(self, motor):
        return sorted(self._entry(motor, None))

    def types(self, motor, material):
        return sorted(self._entry(motor, material)["types"])

    def valid_range(self, motor, material, gb_type=None):
        """[[low, high], ...] ratio intervals where the type (or any type) has designs."""
        types = self._entry(motor, material)["types"]
        names = [gb_type] if gb_type else list(types)
        return sorted(iv for n in names for iv in self._type(motor, material, n)["valid_intervals"])

    def covered(self, motor, material, gb_type=None):
        """The valid ranges merged into non-overlapping [low, high] intervals."""
        merged = []
        for lo, hi in self.valid_range(motor, material, gb_type):
            if merged and lo <= merged[-1][1] + 1e-9:
                merged[-1][1] = max(merged[-1][1], hi)
            else:
                merged.append([lo, hi])
        return merged

    def _best_in(self, motor, material, rule, x):
        """Type of fit.py's best-type interval holding x (None if outside or in a gap)."""
        intervals = self._entry(motor, material)[f"best_{'real_width' if rule == 'real_width' else 'compact'}"]
        for i, (lo, hi, gb) in enumerate(intervals):
            if lo - 1e-9 <= x < hi or (i == len(intervals) - 1 and x <= hi + 1e-9):
                return None if gb == "none" else gb
        return None

    def _fit_error_high(self, type_fit):
        """Fitted quantities of this type whose largest error at the designs is above the flag level:
        there the fit is only a trend through scattered designs (cross-check with method='interp')."""
        limit = self.meta.get("fit_error_flag_rel", 0.05)
        return sorted(q for q, f in type_fit["quantities"].items()
                      if q != "compact_cost" and f.get("max_rel", 0.0) > limit)

    def best_types(self, motor, material, rule="real_width"):
        """[[from, to, type], ...] over the swept range, and the switch ratios (from fit.py)."""
        e = self._entry(motor, material)
        key = "real_width" if rule == "real_width" else "compact"
        return e[f"best_{key}"], e[f"switches_{key}"]

    def _entry(self, motor, material):
        if motor not in self._fits:
            raise KeyError(f"motor {motor!r} not in this map; motors: {', '.join(self.motors())}")
        if material is None:
            return self._fits[motor]
        if material not in self._fits[motor]:
            raise KeyError(f"{motor}: no {material!r} map; materials: {', '.join(sorted(self._fits[motor]))}")
        return self._fits[motor][material]

    def _type(self, motor, material, gb_type):
        types = self._entry(motor, material)["types"]
        if gb_type not in types:
            raise KeyError(f"{motor} {material}: no type {gb_type!r}; types: {', '.join(sorted(types))}")
        return types[gb_type]

    @staticmethod
    def _valid(type_fit, x):
        return any(lo - 1e-9 <= x <= hi + 1e-9 for lo, hi in type_fit["valid_intervals"])

    def _values(self, type_fit, x, method):
        vals, ders = {}, {}
        for q, fit in type_fit["quantities"].items():
            vals[q], ders[q] = _fit_value(fit, x, method)
        if "torque_carried_fraction" in vals:
            f = vals["torque_carried_fraction"]
            if f >= 1.0 or f <= 0.0:
                vals["torque_carried_fraction"], ders["torque_carried_fraction"] = min(1.0, max(0.0, f)), 0.0
        return vals, ders

    def _score(self, vals, rule):
        if rule == "compact_cost":
            return vals["compact_cost"]
        g = self.gains
        return (g["K_Mass"] * vals["mass_kg"] + g["K_Eff"] * vals["efficiency"]
                + g["K_Width_real"] * vals["width_with_driver_m"] * 1000
                + g["K_torque_shortfall"] * (1 - vals.get("torque_carried_fraction", 1.0)))

    def ranking(self, motor, ratio, material, types=None, rule="real_width"):
        """Valid types at this ratio, best first: [(score, gb_type, torque_fraction), ...], with the
        80 % torque rule applied (types below it come after every type that reaches it)."""
        entry = self._entry(motor, material)
        scored = []
        for gb, tf in entry["types"].items():
            if (types and gb not in types) or not self._valid(tf, ratio):
                continue
            vals, _ = self._values(tf, ratio, "fit")
            if rule == "real_width" and "width_with_driver_m" not in vals:
                continue
            scored.append((self._score(vals, rule), gb, vals.get("torque_carried_fraction", 1.0)))
        return sorted(scored, key=lambda s: (s[2] < self.min_fraction, s[0], s[1]))

    def motor(self, motor):
        """The motor's values stored with the map: torques, speeds, inertia, and (maps from v3) KV,
        currents, line-to-line resistance, the torque constants, mass and size, with their bases."""
        self._entry(motor, None)
        return dict(self._motors[motor])

    def fit_error(self, motor, material, gb_type, quantity=None):
        """How far the fit of a type's quantity is from the swept designs, over the type's whole
        range: {"rms", "max_abs"} in the quantity's units, {"rms_rel", "max_rel"} as fractions
        (rms_rel of the mean value, max_rel of each design's value). With quantity=None, a dict of
        every fitted quantity. These describe method="fit"; method="interp" is exact at the designs."""
        fits = self._type(motor, material, gb_type)["quantities"]
        if quantity is not None and quantity not in fits:
            raise KeyError(f"{motor} {material} {gb_type}: no fit of {quantity!r}; fitted: {', '.join(sorted(fits))}")
        errors = {q: {k: f[k] for k in ("rms", "rms_rel", "max_abs", "max_rel")} for q, f in fits.items()}
        return errors if quantity is None else errors[quantity]

    def select(self, torque, speed, material="3dp", motors=None, types=None, rule="real_width", top=None,
               step=0.01):
        """Every (motor, type) of this material ranked for an ask: output peak torque `torque` (N m) and
        output no-load speed `speed` (rad/s). Returns [Candidate, ...], those meeting the ask first.

        motors / types: only these;  rule: "real_width" (default) or "compact_cost";  top: keep the first n.
        """
        if rule not in ("real_width", "compact_cost"):
            raise ValueError("rule must be 'real_width' or 'compact_cost'")
        if torque <= 0 or speed <= 0:
            raise ValueError("torque and speed must be positive")
        cands = []
        for motor in (motors or self.motors()):
            if material not in self._entry(motor, None):
                continue
            m = self._motors[motor]
            tp, w0 = m["peak_torque_Nm"], m["no_load_speed_rpm"] * RPM_TO_RAD_S
            ideal = (torque / tp, w0 / speed)       # the window with efficiency and torque_fraction 1
            cov = self.covered(motor, material)
            for gb, tf in self._entry(motor, material)["types"].items():
                if (types and gb not in types) or (rule == "real_width" and "width_with_driver_m" not in tf["quantities"]):
                    continue
                xs = np.unique(np.round(np.concatenate([np.append(lo + step * np.arange(int((hi - lo) / step + 1e-9) + 1), hi)
                                                         for lo, hi in tf["valid_intervals"]]), 9))
                fits = tf["quantities"]

                def judge(q, x):
                    if "torque_carried_fraction" in q:
                        q["torque_carried_fraction"] = np.clip(q["torque_carried_fraction"], 0.0, 1.0)
                    t, w = tp * x * q["efficiency"] * q.get("torque_carried_fraction", 1.0), w0 / x
                    return (t, w, self._score(q, rule), (t >= torque) & (w >= speed),
                            np.maximum(0, 1 - t / torque) + np.maximum(0, 1 - w / speed))
                t_fit, w_fit, s_fit, ok_fit, sh_fit = judge({k: _fit_values(f, xs) for k, f in fits.items()}, xs)
                # the swept designs themselves, exact: a design the smooth fit averages away can be the best
                xd = np.asarray(fits["mass_kg"]["x"], dtype=float)
                t_d, w_d, s_d, ok_d, sh_d = judge({k: np.interp(xd, f["x"], f["y"]) for k, f in fits.items()}, xd)
                x_all, ok, score = np.concatenate([xs, xd]), np.concatenate([ok_fit, ok_d]), np.concatenate([s_fit, s_d])
                t_out, w_out, short = np.concatenate([t_fit, t_d]), np.concatenate([w_fit, w_d]), np.concatenate([sh_fit, sh_d])
                i = int(np.argmin(np.where(ok, score, np.inf))) if ok.any() else int(np.lexsort((score, short))[0])
                at_design = i >= len(xs)
                a = self.actuator(motor, float(x_all[i]), material, gb_type=gb, rule=rule,
                                  method="interp" if at_design else "fit")
                # the motor could meet the ask at ratios the map (any type) has not swept
                beyond = (not ok_fit.any() and ideal[0] <= ideal[1]
                          and (ideal[1] > cov[-1][1] + 1e-9 or ideal[0] < cov[0][0] - 1e-9))
                cands.append(Candidate(
                    motor=motor, gb_type=gb, ratio=float(x_all[i]), meets=bool(ok[i]), shortfall=float(short[i]),
                    window=_runs(xs, ok_fit, step), torque_margin=float(t_out[i] / torque - 1),
                    speed_margin=float(w_out[i] / speed - 1), score=float(score[i]), actuator=a,
                    flags={**a.flags, "window_beyond_map": bool(beyond), "swept_design": bool(at_design)}))
        cands.sort(key=lambda c: (not c.meets, round(c.shortfall, 12), c.score, c.motor, c.gb_type))
        return cands[:top] if top else cands

    # -- the main call --
    def actuator(self, motor, ratio, material="3dp", gb_type=None, types=None, rule="real_width",
                 method="fit", derivative=False):
        """The actuator at `ratio`: the best type (or `gb_type`), with every value in SI units.

        types:  only consider these gearbox types for "best"
        rule:   "real_width" (default) or "compact_cost"
        method: "fit" (smooth) or "interp" (exact at the swept designs)
        Raises ValueError if no (allowed) type has designs at this ratio.
        """
        if rule not in ("real_width", "compact_cost"):
            raise ValueError("rule must be 'real_width' or 'compact_cost'")
        if method not in ("fit", "interp"):
            raise ValueError("method must be 'fit' or 'interp'")
        ratio = float(ratio)
        ranking = self.ranking(motor, ratio, material, types, rule)
        best = ranking[0][1] if ranking else None
        if not types:  # follow fit.py's best-type intervals (slivers between near-ties merged)
            best = self._best_in(motor, material, rule, ratio) or best
        if gb_type is None:
            if not ranking:
                ranges = ", ".join(f"{lo:.2f}-{hi:.2f}" for lo, hi in self.covered(motor, material, None))
                if types:
                    ranges += f" (any type; allowed types: {', '.join(types)})"
                raise ValueError(f"{motor} {material}: no design at ratio {ratio:g}; map covers {ranges}")
            gb_type = best
        tf = self._type(motor, material, gb_type)
        if not self._valid(tf, ratio):
            ranges = ", ".join(f"{lo:.2f}-{hi:.2f}" for lo, hi in tf["valid_intervals"])
            raise ValueError(f"{motor} {material} {gb_type}: no design at ratio {ratio:g}; valid {ranges}")

        v, d = self._values(tf, ratio, method)
        m = self._motors[motor]
        eta, f = v["efficiency"], v.get("torque_carried_fraction", 1.0)
        deta, df = d["efficiency"], d.get("torque_carried_fraction", 0.0)
        tp, tr = m["peak_torque_Nm"], m.get("rated_torque_Nm")
        w0, wr, j = m["no_load_speed_rpm"] * RPM_TO_RAD_S, m.get("rated_speed_rpm"), m.get("rotor_inertia_kgm2")
        wr = None if wr is None else wr * RPM_TO_RAD_S
        res, kv = m.get("resistance_ohm"), m.get("kv_rpm_per_V")   # not in maps before v3
        kt = None if kv is None else kt_from_kv(kv)
        heat = None if res is None or kt is None else heat_coefficient(res, kt, ratio, eta)

        peak = tp * ratio * eta * f
        dpeak = tp * (eta * f + ratio * deta * f + ratio * eta * df)
        if tr is None:
            rated = drated = None
        elif tr <= f * tp:  # the gears carry the rated torque in full
            rated, drated = tr * ratio * eta, tr * (eta + ratio * deta)
        else:  # capped below the rated torque: the gears carry f x peak, which is the peak output
            rated, drated = peak, dpeak
        best_score = ranking[0][0] if ranking else None
        own = next((s for s in ranking if s[1] == gb_type), None)
        near = [gb for s, gb, _ in ranking if best_score is not None and s <= best_score + self.near_rel * abs(best_score)]
        flags = {
            "torque_capped": f < 1 - 1e-9,
            "no_full_torque_design": bool(ranking) and all(s[2] < self.min_fraction for s in ranking),
            "near_best": near,
            "cad_issues": tf.get("cad_issues", []),
            "geometry_approx": any(abs(r - ratio) <= self.meta.get("grid_step", 1.0) for r in tf.get("geometry_approx_ratios", [])),
            # a design within one grid step has a planet bearing below its peak pin load (SSPG metal; not in maps before v5)
            "planet_bearing_overloaded": any(abs(r - ratio) <= self.meta.get("grid_step", 1.0)
                                             for r in tf.get("planet_bearing_overloaded_ratios", [])),
            "rotor_inertia_basis": m.get("rotor_inertia_basis"),
            "fit_error_high": self._fit_error_high(tf) if method == "fit" else [],
            "method": method, "rule": rule, "best": gb_type == best,
        }
        act = Actuator(
            motor=motor, material=material, gb_type=gb_type, ratio=ratio,
            mass=v["mass_kg"], width=v["width_with_driver_m"], width_body=v["width_body_m"],
            dia=v["dia_body_m"], dia_widest=v["dia_widest_m"], efficiency=eta, torque_fraction=f,
            peak_torque=peak, rated_torque=rated, no_load_speed=w0 / ratio,
            rated_speed=None if wr is None else wr / ratio,
            reflected_inertia=None if j is None else ratio ** 2 * j,
            score=own[0] if own else self._score(v, rule), flags=flags,
            heat_coefficient=heat, motor_constant=None if heat is None else motor_constant(res, kt),
            motor_mass=m.get("mass_kg"), motor_dia=m.get("diameter_m"), motor_length=m.get("length_m"))
        if derivative:
            act.derivatives = {
                "mass": d["mass_kg"], "width": d["width_with_driver_m"], "width_body": d["width_body_m"],
                "dia": d["dia_body_m"], "dia_widest": d["dia_widest_m"], "efficiency": deta,
                "torque_fraction": df, "peak_torque": dpeak, "rated_torque": drated,
                "no_load_speed": -w0 / ratio ** 2, "rated_speed": None if wr is None else -wr / ratio ** 2,
                "reflected_inertia": None if j is None else 2 * ratio * j,
                "heat_coefficient": None if heat is None else -2 * heat * (1 / ratio + deta / eta)}
        return act
