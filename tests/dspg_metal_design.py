"""The DSPG metal golden design (U8_Lite, 20:1), built as the optimiser's fresh actuator does, for the
DSPG metal tests (ISSUES.md, "Metal: realistic values")."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import gearbox_runner  # noqa: E402

# per stage: Ns, Np, Nr, module, planets
DESIGN = ((25, 32, 89, 0.7, 3), (26, 31, 88, 0.7, 3))

# Its metal mass, g, after each step: 1241 before (33/45/123 m0.5 + 27/30/87 m0.6, 8 mm planets);
# M1 one 688 per planet: 1200 (this design, 5 mm planets, 6 mm narrower); M2 2 mm motor-to-case gap: 1163;
# M3 3 mm secondary carriers and sun hub: 1095 (5 mm narrower); M4 2 mm case wall, 2.5 mm base: 1049;
# M7 3 mm ring walls (rim rule, each stage's own module): 993
GOLDEN_G = 993.0


def build(material, design=DESIGN, motor="U8_Lite"):
    actuator, _ = gearbox_runner.build("dspg", motor, material)
    gb = actuator.doubleStagePlanetaryGearbox
    for stage, (Ns, Np, Nr, module, n) in zip((gb.Stage1, gb.Stage2), design):
        stage.setNs(Ns), stage.setNp(Np), stage.setNr(Nr), stage.setModule(module), stage.setNumPlanet(n)
    actuator.setVariables()        # as the optimiser's fresh actuator: CAD values before the widths
    actuator.updateFacewidth()
    actuator.getMassKG_3DP()
    return actuator
