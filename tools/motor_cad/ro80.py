"""Simple STEP models of the CubeMars RO80 KV105 frameless motor: Standard and Lite.

Run with the write2cad conda environment (it has build123d):
    E:\\conda\\envs\\write2cad\\python.exe tools/motor_cad/ro80.py

Writes CADs/motors/RO80_standard.step and RO80_lite.step, prints each part's volume and
mass against the datasheet, and saves a half-section SVG of each next to the STEP.

Only rings and discs: no teeth, slots or separate magnets. 36 slots / 42 poles (21 pole
pairs; slot count from a photo of the stator), recorded here only as a note.

Sources: CubeMars drawings and specifications for both versions; for the Standard, the
RO80 entry of config_files/motors.json (stator 81/55, rotor 82.6/92.6, end plate 51 bore
x 2.6, 6 x 4 mm holes at PCD 62, 3 x M3 at PCD 63, 68 mm spigot, 4.8 mm offset, 26.4 mm
height). Assumed values are marked ASSUMED.
"""
from pathlib import Path

from build123d import (Align, Box, Color, Compound, Cylinder, ExportSVG, LineType,
                       PolarLocations, Pos, export_step)
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps

REPO = Path(__file__).resolve().parents[2]
OUT_DIR = REPO / "CADs" / "motors"

# Densities, g/mm^3
RHO = {
    "aluminium": 2.70e-3,
    "steel_ndfeb": 7.60e-3,   # magnets + rotor yoke as one ring (NdFeB 7.5, steel 7.85)
    # ASSUMED: stack ring is laminations + copper in the slots: 60 % iron (7.65),
    # 40 % slot area with 45 % copper fill (8.9)
    "stack": 0.60 * 7.65e-3 + 0.40 * 0.45 * 8.9e-3,
    # ASSUMED: end-turn envelope is about half copper, half air
    "end_turns": 0.50 * 8.9e-3,
}

COMMON = dict(
    stack=12.0,          # lamination stack (drawing "12")
    mag_len=14.0,        # magnets (drawing "14"), centred on the stack
    lam_od=81.0,
    lam_id=58.5,         # Lite bore; the Standard's hub fills 55-58.5 (ASSUMED same core)
    et_id=60.5,          # end-turn envelope, Lite drawing 60.5 / 79
    et_od=79.0,
    et_low=3.0,          # end turns above the lamination face, end-plate side
    et_high=4.0,         # and on the stator-mount side
)

STANDARD = dict(
    COMMON,
    name="RO80_standard",
    act_id=82.6, act_od=88.6,   # magnets + yoke as in the Lite; the Al cup is 88.6-92.6 (user, 2026-11-29)
    housing=dict(               # aluminium rotor cup + end plate, one part
        od=92.6, plate_t=2.6, plate_id=51.0,
        hole_n=6, hole_d=4.0, hole_pcd=62.0,
        top_above_magnets=1.2,  # cup top 21.6 from the plate face, magnets end at 20.4
    ),
    gap_plate_winding=1.8,      # ASSUMED: end plate to lower end turns
    hub=dict(                   # aluminium stator hub: ring 55-58.5 + top disc with M3 holes
        id=55.0, top_od=68.0, top_t=3.0,   # top_t ASSUMED from "3 x M3 depth 3"
        hole_n=3, hole_d=2.5, hole_pcd=63.0, hole_depth=3.0,   # M3 tap drill
    ),
    datasheet=dict(rotor_g=148, stator_g=204, total_g=352, inertia_gcm2=2612,
                   height_mm=26.4),
)

LITE = dict(
    COMMON,
    name="RO80_lite",
    act_id=82.7, act_od=88.6,   # magnets + yoke, no housing
    housing=None,
    gap_plate_winding=0.0,
    hub=None,
    datasheet=dict(rotor_g=85, stator_g=180, total_g=265, inertia_gcm2=1600,
                   height_mm=17.7),
)


def ring(id_, od, z0, h):
    a = (Align.CENTER, Align.CENTER, Align.MIN)
    return Pos(0, 0, z0) * (Cylinder(od / 2, h, align=a) - Cylinder(id_ / 2, h, align=a))


def drill(part, n, d, pcd, z0, h):
    a = (Align.CENTER, Align.CENTER, Align.MIN)
    for loc in PolarLocations(pcd / 2, n):
        part = part - Pos(0, 0, z0) * loc * Cylinder(d / 2, h, align=a)
    return part


def build(p):
    """Return [(label, material, solid, rotor?)], z = 0 at the rotor end plate's outer face."""
    h = p["housing"]
    z = (h["plate_t"] if h else 0.0) + p["gap_plate_winding"]
    et_lo = ring(p["et_id"], p["et_od"], z, p["et_low"])
    z_stack = z + p["et_low"]
    stack = ring(p["lam_id"], p["lam_od"], z_stack, p["stack"])
    z_et_hi = z_stack + p["stack"]
    et_hi = ring(p["et_id"], p["et_od"], z_et_hi, p["et_high"])
    z_mag = z_stack + (p["stack"] - p["mag_len"]) / 2
    active = ring(p["act_id"], p["act_od"], z_mag, p["mag_len"])

    parts = [("stator_stack", "stack", stack, False),
             ("end_turns_plate_side", "end_turns", et_lo, False),
             ("end_turns_mount_side", "end_turns", et_hi, False),
             ("magnets_and_yoke", "steel_ndfeb", active, True)]

    if h:
        cup_top = z_mag + p["mag_len"] + h["top_above_magnets"]
        housing = ring(p["act_od"], h["od"], 0, cup_top) + ring(h["plate_id"], p["act_od"], 0, h["plate_t"])
        housing = drill(housing, h["hole_n"], h["hole_d"], h["hole_pcd"], 0, h["plate_t"])
        parts.append(("rotor_housing", "aluminium", housing, True))

    if p["hub"]:
        hb = p["hub"]
        z_top = z_et_hi + p["et_high"]
        hub = ring(hb["id"], p["lam_id"], z, z_top - z) + ring(hb["id"], hb["top_od"], z_top, hb["top_t"])
        top = z_top + hb["top_t"]
        hub = drill(hub, hb["hole_n"], hb["hole_d"], hb["hole_pcd"], top - hb["hole_depth"], hb["hole_depth"])
        parts.append(("stator_hub", "aluminium", hub, False))

    colours = {"stack": Color(0.35, 0.35, 0.38), "end_turns": Color(0.80, 0.45, 0.20),
               "steel_ndfeb": Color(0.25, 0.25, 0.30), "aluminium": Color(0.82, 0.83, 0.85)}
    parts = [(label, mat, solid.solid(), r) for label, mat, solid, r in parts]   # Solid keeps its colour in STEP
    for label, mat, solid, _ in parts:
        solid.label = label
        solid.color = colours[mat]
    return parts


def inertia_z_gcm2(solid, rho):
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(solid.wrapped, props)
    return props.MatrixOfInertia().Value(3, 3) * rho / 100   # g mm^2 -> g cm^2


def section_svg(parts, path):
    keep = Pos(0, -100, 0) * Box(300, 200, 300)          # the y < 0 half
    cut = Compound(children=[s & keep for _, _, s, _ in parts])
    visible, hidden = cut.project_to_viewport((150, -220, 120))
    size = max(*Compound(children=visible).bounding_box().size)
    svg = ExportSVG(scale=100 / size)
    svg.add_layer("Visible")
    svg.add_layer("Hidden", line_color=(99, 99, 99), line_type=LineType.ISO_DOT)
    svg.add_shape(visible, layer="Visible")
    svg.add_shape(hidden, layer="Hidden")
    svg.write(str(path))


def report(p, parts):
    ds = p["datasheet"]
    print(f"\n{p['name']}")
    print(f"  {'part':24}{'material':13}{'volume mm3':>12}{'mass g':>9}")
    tot = {True: 0.0, False: 0.0}
    inertia = 0.0
    for label, mat, solid, is_rotor in parts:
        m = solid.volume * RHO[mat]
        tot[is_rotor] += m
        if is_rotor:
            inertia += inertia_z_gcm2(solid, RHO[mat])
        print(f"  {label:24}{mat:13}{solid.volume:12.0f}{m:9.1f}")
    bb = Compound(children=[s for _, _, s, _ in parts]).bounding_box()
    for name, model, sheet in (("rotor", tot[True], ds["rotor_g"]), ("stator", tot[False], ds["stator_g"]),
                               ("total", tot[True] + tot[False], ds["total_g"])):
        print(f"  {name:8} model {model:6.1f} g   datasheet {sheet:4d} g   {100 * (model / sheet - 1):+5.1f} %")
    print(f"  rotor inertia model {inertia:6.0f} g cm^2   datasheet {ds['inertia_gcm2']} g cm^2"
          f"   {100 * (inertia / ds['inertia_gcm2'] - 1):+5.1f} %")
    print(f"  size: OD {bb.size.X:.1f} mm, height {bb.size.Z:.1f} mm (drawing {ds['height_mm']} mm)")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for p in (STANDARD, LITE):
        parts = build(p)
        export_step(Compound(children=[s for _, _, s, _ in parts], label=p["name"]),
                    str(OUT_DIR / f"{p['name']}.step"))
        section_svg(parts, OUT_DIR / f"{p['name']}_section.svg")
        report(p, parts)


if __name__ == "__main__":
    main()
