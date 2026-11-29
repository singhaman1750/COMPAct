"""The WPG metal golden design (U8_Lite, 20:1), built as the optimiser's fresh actuator does, for the
WPG metal tests (ISSUES.md, "Metal: realistic values")."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import gearbox_runner  # noqa: E402

# Ns, Np_b, Np_s, module_b, module_s, planets
DESIGN = (56, 48, 36, 0.5, 0.5, 4)


def build(material, design=DESIGN, motor="U8_Lite"):
    actuator, _ = gearbox_runner.build("wpg", motor, material)
    gb = actuator.wolfromPlanetaryGearbox
    Ns, Np_b, Np_s, m_b, m_s, n = design
    gb.setNs(Ns), gb.setNpBig(Np_b), gb.setNpSmall(Np_s)
    gb.setNrBig(Ns + 2 * Np_b), gb.setNrSmall(Ns + Np_b + Np_s)
    gb.setModuleBig(m_b), gb.setModuleSmall(m_s), gb.setNumPlanet(n)
    actuator.setVariables()        # as the optimiser's fresh actuator: CAD values before the widths
    actuator.updateFacewidth()
    actuator.getMassKG_3DP()
    return actuator
