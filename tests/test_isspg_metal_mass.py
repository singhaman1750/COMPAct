"""ISSPG metal weight reduction (docs/metal_isspg_mass.md), both variants. Shapes with no CAD (metal writes
none) are modelling assumptions on the mass only; 3D-printed mode keeps today's values (the golden baselines
check that bit for bit).
"""
import math
import os
import tempfile

import pytest

import gearbox_runner

TYPES = ("isspg_inside", "isspg_compact")
DESIGN = (24, 54, 132, 0.5, 3)          # RO100 6.5:1 golden set: Ns, Np, Nr, module, planets


def build(gb, material, motor="RO100", design=DESIGN):
    os.environ.setdefault("COMPACT_CAD_DIR", tempfile.mkdtemp())
    a, _ = gearbox_runner.build(gb, motor, material)
    Ns, Np, Nr, module, n = design
    g = a.planetaryGearbox
    g.setNs(Ns), g.setNp(Np), g.setNr(Nr), g.setModule(module), g.setNumPlanet(n)
    a.updateFacewidth()
    a.getMassKG_3DP()
    return a


# ---- X5: carrier fill as a tube ------------------------------------------------------------------
@pytest.mark.parametrize("gb", TYPES)
def test_metal_carrier_fill_is_a_tube(gb):
    a = build(gb, "metal")
    assert a.carrier_fill_wall_mm == 3.0
    assert a.carrier_thickness_mid > a.carrier_thickness_mid_min      # RO100: the ring hub is at its minimum
    solid = a.carrier_mass
    a.design_params = {**a.design_params, "carrier_fill_wall_mm": None}   # setVariables() re-reads it
    a.getMassKG_3DP()
    g = a.planetaryGearbox
    od = g.module * (g.Ns + g.Np) + a.planet_pin_socket_head_dia + 2 * a.standard_clearance_1_5mm
    fill = a.carrier_thickness_mid - a.carrier_thickness_mid_min
    cut = math.pi / 4 * ((od - 6) ** 2 - a.sun1_bearing_OD ** 2) * fill * 1e-9 * g.densityStructure
    assert solid == pytest.approx(a.carrier_mass - cut, rel=1e-9)


@pytest.mark.parametrize("gb", TYPES)
def test_3dp_carrier_fill_stays_solid(gb):
    assert build(gb, "3dp").carrier_fill_wall_mm is None
