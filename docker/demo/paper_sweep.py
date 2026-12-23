"""Run one optimisation script of the paper version (commit 1ef7605) for chosen motors.

The script is executed as it is, except that its calls to optimizeActuator() are held
back; the actuator and optimiser objects it built are then run for the chosen motors.

The DSPG search of that version nests all stage-2 designs inside all stage-1 designs for
every gear ratio (the stored run took 11.7 h). By default the same pairs are evaluated in
the same order through two_stage_search.py, the authors' own later module;
--original-loops runs the search as it was, and --bins limits the ratio range.
"""

import argparse
import os
import runpy
import sys
import time

SCRIPTS = {
    "SSPG": ("Opt_singleStagePlanetaryGBOptimization.py", "optimizationSingleStageActuator"),
    "CPG": ("Opt_compoundPlanetaryGBOptimization.py", "optimizationCompoundPlanetaryActuator"),
    "WPG": ("Opt_wolfromPlanetaryGBOptimization.py", "optimizationWolfromPlanetaryActuator"),
    "DSPG": ("Opt_doubleStagePlanetaryGBOptimization.py", "optimizationDoubleStagePlanetaryActuator"),
}


def fast_dspg_search(optimizer, actuator, module, search):
    """optimizeActuatorWithoutPSC of the DSPG optimiser, visiting only feasible pairs."""
    start = time.time()
    gearbox = actuator.doubleStagePlanetaryGearbox

    def designs(stage, interference, limits):
        def checks():
            return (stage.geometricConstraint() and stage.meshingConstraint() and interference())
        return search.stage_designs(stage, *limits, actuator.maxGearboxDiameter, checks)

    teeth = (optimizer.NUM_TEETH_SUN_MIN, optimizer.NUM_TEETH_PLANET_MIN)
    stage1 = designs(gearbox.Stage1, gearbox.noPlanetInterferenceConstraintStg1,
                     (optimizer.MODULE_STAGE1_MIN, optimizer.MODULE_STAGE1_MAX, *teeth,
                      optimizer.NUM_PLANET_STAGE1_MIN, optimizer.NUM_PLANET_STAGE1_MAX))
    stage2 = designs(gearbox.Stage2, gearbox.noPlanetInterferenceConstraintStg2,
                     (optimizer.MODULE_STAGE2_MIN, optimizer.MODULE_STAGE2_MAX, *teeth,
                      optimizer.NUM_PLANET_STAGE2_MIN, optimizer.NUM_PLANET_STAGE2_MAX))
    name = actuator.motor.motorName
    path = f"./results/results_BruteForce_{name}/DSPG_BRUTEFORCE_MIT_{name}.csv"
    with open(path, "w") as out:
        sys.stdout = out
        optimizer.printOptimizationParameters(actuator, 0, 1)
        print(" ")
        print("iter, gearRatio, module1, module2, Ns1, Np1, Nr1, numPlanet1, Ns2, Np2, Nr2, numPlanet2, "
              "fwSun1MM, fwPlanet1MM, fwRing1MM, fwSun2MM, fwPlanet2MM, fwRing2MM, mass, eff, peakTorque, "
              "Cost, Torque_Density, Outer_Bearing_mass_stg1, Outer_Bearing_mass_stg2, Actuator_width")
        low = optimizer.GEAR_RATIO_MIN
        while low <= optimizer.GEAR_RATIO_MAX:
            optimizer.iter, best, best_cost = 0, None, 100000
            for module1, design1, module2, design2 in search.pairs_in_ratio_bin(stage1, stage2, low, low + 1):
                search.set_stage(gearbox.Stage1, module1, design1)
                search.set_stage(gearbox.Stage2, module2, design2)
                actuator.updateFacewidth()
                optimizer.Cost = optimizer.cost(Actuator=actuator)
                if optimizer.Cost < best_cost:
                    best_cost = optimizer.Cost
                    optimizer.iter += 1
                    actuator.genEquationFile(motor_name=name, gearRatioLL=round(low, 1),
                                             gearRatioUL=round(low + optimizer.GEAR_RATIO_STEP, 1))
                    best = fresh_dspg(optimizer, actuator, module)
            if best is not None:
                optimizer.printOptimizationResults(best, 0, 1)
            low += optimizer.GEAR_RATIO_STEP
        print("\n\nRunning Time (sec)")
        print(time.time() - start)
    sys.stdout = sys.__stdout__
    return time.time() - start


def fresh_dspg(optimizer, actuator, module):
    """A new actuator holding the current design, as the original loop makes for its report."""
    old = actuator.doubleStagePlanetaryGearbox
    one, two = old.Stage1, old.Stage2
    gearbox = module.doubleStagePlanetaryGearbox(
        design_parameters=optimizer.design_parameters,
        gear_standard_parameters=optimizer.gear_standard_parameters,
        Ns1=one.Ns, Np1=one.Np, Nr1=one.Nr, Ns2=two.Ns, Np2=two.Np, Nr2=two.Nr,
        numPlanet1=one.numPlanet, numPlanet2=two.numPlanet, module1=one.module, module2=two.module,
        densityGears=one.densityGears, densityStructure=one.densityStructure,
        fwSun1MM=one.fwSunMM, fwPlanet1MM=one.fwPlanetMM, fwRing1MM=one.fwRingMM,
        fwSun2MM=two.fwSunMM, fwPlanet2MM=two.fwPlanetMM, fwRing2MM=two.fwRingMM,
        maxGearAllowableStressMPa=one.maxGearAllowableStressMPa)
    new = module.doubleStagePlanetaryActuator(
        design_parameters=optimizer.design_parameters, motor=actuator.motor,
        motor_driver_params=actuator.motor_driver_params, doubleStagePlanetaryGearbox=gearbox,
        FOS=actuator.FOS, serviceFactor=actuator.serviceFactor,
        maxGearboxDiameter=actuator.maxGearboxDiameter, stressAnalysisMethodName="MIT")
    new.updateFacewidth()
    new.getMassKG_3DP()
    return new


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=SCRIPTS)
    parser.add_argument("motors", nargs="+", help="U8 U10 MN8014 VT8020 U12 MAD_M6C12")
    parser.add_argument("--paper", required=True, help="writable copy of the paper version")
    parser.add_argument("--search", required=True, help="folder with two_stage_search.py")
    parser.add_argument("--bins", nargs=2, type=float, metavar=("FIRST", "LAST"))
    parser.add_argument("--original-loops", action="store_true")
    args = parser.parse_args()

    paper = os.path.abspath(args.paper)
    sys.path.insert(0, paper)
    sys.path.append(os.path.abspath(args.search))
    os.chdir(paper)
    import ActuatorAndGearbox as module
    script, class_name = SCRIPTS[args.kind]
    optimizer_class = getattr(module, class_name)
    original = optimizer_class.optimizeActuator
    optimizer_class.optimizeActuator = lambda self, *a, **k: 0      # hold the script's own calls
    with open(os.devnull, "w") as quiet:
        sys.stdout = quiet
        names = runpy.run_path(os.path.join(paper, script))
        sys.stdout = sys.__stdout__
    optimizer_class.optimizeActuator = original

    for motor in args.motors:
        optimizer, actuator = names[f"Optimizer_{motor}"], names[f"Actuator_{motor}"]
        os.makedirs(f"results/results_BruteForce_{motor}", exist_ok=True)
        os.makedirs(f"CADs/{args.kind}/Equation_Files/{motor}", exist_ok=True)
        if args.bins:
            optimizer.GEAR_RATIO_MIN, optimizer.GEAR_RATIO_MAX = args.bins
        if args.kind == "DSPG" and not args.original_loops:
            import two_stage_search
            optimizer.UsePSCasVariable = 0
            optimizer.gearRatioReq = 0
            seconds = fast_dspg_search(optimizer, actuator, module, two_stage_search)
        else:
            seconds = optimizer.optimizeActuator(actuator, UsePSCasVariable=0, log=0, csv=1,
                                                 printOptParams=1, gearRatioReq=0)
        print(f"[sweep] {args.kind} {motor}: {seconds:.1f} s", flush=True)


if __name__ == "__main__":
    main()
