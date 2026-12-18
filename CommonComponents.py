import functools
import json
import os
import sys

import numpy as np

# -------------------------------------------------------------------------
# restores_stdout
# -------------------------------------------------------------------------
# The optimisers redirect sys.stdout to their CSV/log file. This decorator
# puts the previous stream back when the method returns or raises, so a
# crash mid-run doesn't leave all later output going into a closed file.
def restores_stdout(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        previous_stdout = sys.stdout
        try:
            return func(*args, **kwargs)
        finally:
            sys.stdout = previous_stdout
    return wrapper

# -------------------------------------------------------------------------
# cad_path
# -------------------------------------------------------------------------
# Where a CAD equations file is written: the repo's CADs/ folder, or
# $COMPACT_CAD_DIR when it is set (the golden check gives every case its own
# folder, so cases can run in parallel without touching CADs/). Creates the
# file's folder if needed.
CAD_DIR_ENV = "COMPACT_CAD_DIR"
REPO_CAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "CADs")


def cad_path(*parts):
    path = os.path.join(os.environ.get(CAD_DIR_ENV) or REPO_CAD_DIR, *parts)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path

# -------------------------------------------------------------------------
# class material
# -------------------------------------------------------------------------


class material:
    def __init__(
        self,
        density,
        maxAllowableStressMPa=400,
        bhn=2,
        youngsModulus=10
    ):

        self.maxAllowableStressMPa = maxAllowableStressMPa
        self.bhn = bhn
        self.youngsModulus = youngsModulus
        self.density = density


# -------------------------------------------------------------------------
# class bearings
# -------------------------------------------------------------------------


class bearings_discrete:
    def __init__(self, idRequiredMM, odRequiredMM=0):
        # Bearing dataset entered according to e1102 in 
        # [idMM,odMM,widthMM,massKG] format pg no b10-12
        if odRequiredMM != 0:
            self.data_bearings = [
               [10, 19, 5, 0.005],
               [12, 21, 5, 0.006],
               [15, 24, 5, 0.007],
               [17, 26, 5, 0.007],
               [20, 32, 7, 0.017],
               [25, 37, 7, 0.021],
               [30, 42, 7, 0.024],
               [35, 47, 7, 0.027],
               [40, 50, 6, 0.023],
               [40, 52, 7, 0.031],
               [44.45, 53.975, 6.35, 0.031],
               [45, 58, 7, 0.038],
               [50, 62, 6, 0.036],
               [50, 65, 7, 0.050],
               [55, 72, 9, 0.081],
               [60, 78, 10, 0.103],
               [63.5, 76.2, 6.35, 0.07],
               [65, 85, 10, 0.128],
               [70, 90, 10, 0.134],
               [75, 95, 10, 0.149],
               [80, 100, 10, 0.151],
               [85, 110, 13, 0.263],
               [90, 115, 13, 0.276],
               [95, 120, 13, 0.297],
               [100, 125, 13, 0.31],
               [105, 130, 13, 0.324],
               [110, 140, 16, 0.497],
               [120, 150, 16, 0.537],
               [130, 165, 18, 0.758],
               [140, 170, 18, 0.832],
               [150, 190, 20, 1.15],
               [160, 200, 20, 1.23]
            ]
            self.indexBearing = 0
            while (self.indexBearing < len(self.data_bearings) - 1
                   and self.data_bearings[self.indexBearing][1] < odRequiredMM):
                self.indexBearing += 1
        else:
            self.data_bearings = [[10, 19, 5, 0.005],
                                  [12, 21, 5, 0.006],
                                  [15, 24, 5, 0.007],
                                  [17, 26, 5, 0.007],
                                  [20, 32, 7, 0.017],
                                  [25, 32, 4, 0.021],
                                  [25, 37, 7, 0.021],
                                  [28, 52, 12, 0.096],
                                  [30, 42, 7, 0.024],
                                  [32, 58, 13, 0.122],
                                  [35, 47, 7, 0.027],
                                  [40, 50, 6, 0.023],
                                  [40, 52, 7, 0.031],
                                  [45, 58, 7, 0.038],
                                  [50, 65, 7, 0.050],
                                  [55, 72, 9, 0.081],
                                  [60, 78, 10, 0.103],
                                  [65, 85, 10, 0.128],
                                  [70, 90, 10, 0.134],
                                  [75, 95, 10, 0.149],
                                  [76.2, 88.9, 6.35, 0.07],
                                  [80, 100, 10, 0.151],
                                  [85, 110, 13, 0.263],
                                  [88.9, 101.6, 6.35, 0.0816],
                                  [90, 115, 13, 0.276],
                                  [95, 120, 13, 0.297],
                                  [100, 125, 13, 0.31],
                                  [105, 130, 13, 0.324],
                                  [110, 140, 16, 0.497],
                                  [120, 150, 16, 0.537],
                                  [130, 165, 18, 0.758],
                                  [140, 170, 18, 0.832],
                                  [150, 190, 20, 1.15],
                                  [160, 200, 20, 1.23]]
            self.idRequiredMM = idRequiredMM
            self.indexBearing = 0
            while (self.indexBearing < len(self.data_bearings) - 1
                   and self.data_bearings[self.indexBearing][0] < self.idRequiredMM):
                self.indexBearing += 1
        # # Extract columns
        # data_bearings = np.array(self.data_bearings)
        # self.d = data_bearings[:, 0].reshape(-1, 1)  # Inner diameters
        # self.D = data_bearings[:, 1]  # Outer diameters
        # self.B = data_bearings[:, 2]  # Widths
        # self.L = data_bearings[:, 3]  # Load ratings

        # # Create linear regression models
        # self.lr_D = LinearRegression().fit(self.d, self.D)
        # self.lr_B = LinearRegression().fit(self.d, self.B)
        # self.lr_L = LinearRegression().fit(self.d, self.L)

    def getBearingIDMM(self):
        return self.data_bearings[self.indexBearing][0]

    def getBearingODMM(self):
        return self.data_bearings[self.indexBearing][1]

    def getBearingWidthMM(self):
        return self.data_bearings[self.indexBearing][2]

    def getBearingMassKG(self):
        return self.data_bearings[self.indexBearing][3]

    # # Continuous functions
    # def getBearingIDMM(self):
    #     return self.idRequiredMM  # Identity function for d

    # def getBearingODMM(self):
    #     return np.round(self.lr_D.predict(np.array([[self.idRequiredMM]]))[0],3)

    # def getBearingWidthMM(self):
    #     return np.round(self.lr_B.predict(np.array([[self.idRequiredMM]]))[0],2)

    # def getBearingMassKG(self):
    #     return np.round(self.lr_L.predict(np.array([[self.idRequiredMM]]))[0],3)


# -------------------------------------------------------------------------
# lightest_bearing_by_id
# -------------------------------------------------------------------------
# Metal-only choice: the lightest bearing in bearings_discrete's ID table whose
# bore is between the required bore and the required bore + slackMM (a thin
# bearing with a slightly larger bore can be much lighter than the smallest-bore
# one, e.g. 76.2x88.9x6.35 at 70 g against 75x95x10 at 149 g). Ties go to the
# smaller bore. With no bearing in that range it falls back to bearings_discrete's
# own choice (the smallest bore >= the request). Returns a bearings_discrete, so
# the getBearing*() calls work as before. 3dp never calls it.
def lightest_bearing_by_id(idRequiredMM, slackMM):
    bearing = bearings_discrete(idRequiredMM=idRequiredMM)
    in_range = [i for i, row in enumerate(bearing.data_bearings)
                if idRequiredMM <= row[0] <= idRequiredMM + slackMM]
    if in_range:
        bearing.indexBearing = min(in_range, key=lambda i: (bearing.data_bearings[i][3], bearing.data_bearings[i][0]))
    return bearing


# -------------------------------------------------------------------------
# bearing_mass_kg
# -------------------------------------------------------------------------
# Mass of a bearing given by its full size, e.g. one fixed in a config file.
# Matching bore, OD and width together avoids bearings_discrete's ID and OD
# lookups, which use different tables and can return a different bearing.
# Bearings that are only ever fixed in a config file, never picked by size
# (adding them to bearings_discrete's tables would change which bearing the
# other gearboxes pick). [idMM, odMM, widthMM, massKG]
FIXED_ONLY_BEARINGS = [
    [20, 27, 4, 0.005],  # 6704; INCPG/INWPG dependent rotor bottom bearing (INWPG dependent's 0.005 kg)
]


def bearing_mass_kg(id_mm, od_mm, width_mm):
    all_bearings = (bearings_discrete(idRequiredMM=0).data_bearings
                    + bearings_discrete(idRequiredMM=0, odRequiredMM=1).data_bearings
                    + FIXED_ONLY_BEARINGS)
    for bearing_id, bearing_od, bearing_width, mass in all_bearings:
        if (bearing_id, bearing_od, bearing_width) == (id_mm, od_mm, width_mm):
            return mass
    raise ValueError(f"No bearing {id_mm}x{od_mm}x{width_mm} mm in the bearings_discrete tables")


# -------------------------------------------------------------------------
# per_motor_value
# -------------------------------------------------------------------------
# A design parameter that depends on the motor, written in the params file as
# {"RI100": 25, "RI80": 0}. A motor that isn't listed is an error, so a new
# motor never silently gets another motor's value.
def per_motor_value(design_params, key, motor_name):
    values = design_params[key]
    if motor_name not in values:
        raise ValueError(
            f"{key} has no value for motor {motor_name!r} (listed: {', '.join(values)}). "
            "Add it in the gearbox's params file.")
    return values[motor_name]


# -------------------------------------------------------------------------
# Nuts and bolts class
# -------------------------------------------------------------------------


class nuts_and_bolts_dimensions:
    def __init__(self, bolt_dia, bolt_type="socket_head"):
        self.bolt_dia = bolt_dia
        self.bolt_type = bolt_type
        self.bolt_head_dia, self.bolt_head_height = self.get_bolt_head_dimensions(diameter=self.bolt_dia,
                                                                                  bolt_type=self.bolt_type)
        self.nut_width_across_flats, self.nut_thickness = self.get_nut_dimensions(diameter=self.bolt_dia)

    def get_bolt_head_dimensions(self, diameter, bolt_type="socket_head"):
        diameter = float(diameter)

        socket_head_table = {
            1.6: {"d2": (3.00), "k": (1.60)},
            2.0: {"d2": (3.80), "k": (2.00)},
            2.5: {"d2": (4.50), "k": (2.50)},
            3.0: {"d2": (5.50), "k": (3.00)},
            4.0: {"d2": (7.00), "k": (4.00)},
            5.0: {"d2": (8.50), "k": (5.00)},
            6.0: {"d2": (10.00), "k": (6.00)},
            8.0: {"d2": (13.00), "k": (8.00)},
            10.0: {"d2": (16.00), "k": (10.00)}
        }

        # Only dk is stored for CSK, t is calculated as (dk - d) / 2
        csk_table = {
            3.0: {"dk": 6},
            4.0: {"dk": 8},
            5.0: {"dk": 10},
            6.0: {"dk": 12},
            8.0: {"dk": 16},
            10.0: {"dk": 20},
            12.0: {"dk": 24},
            16.0: {"dk": 30},
            20.0: {"dk": 36}
        }

        if bolt_type == "socket_head":
            spec = socket_head_table.get(diameter)
            if not spec:
                raise ValueError(f"Socket head bolt M{diameter} not found.")
            return [spec["d2"], spec["k"]]  # Return d2, k

        elif bolt_type == "CSK":
            spec = csk_table.get(diameter)
            if not spec:
                raise ValueError(f"CSK bolt M{diameter} not found.")
            dk = spec["dk"]
            t = (dk - diameter) / 2
            return [dk, round(t, 3)]  # Rounded for clarity

        else:
            raise ValueError("bolt_type must be 'socket_head' or 'CSK'")

    def get_nut_dimensions(self, diameter):
        diameter = float(diameter)

        nut_table = {
            2.0: {"width_across_flats": 4, "height": 1.6},
            2.5: {"width_across_flats": 5, "height": 2},
            3.0: {"width_across_flats": 5.5, "height": 2.4},
            4.0: {"width_across_flats": 7, "height": 3.2},
            5.0: {"width_across_flats": 8, "height": 4},
            6.0: {"width_across_flats": 10, "height": 5},
            7.0: {"width_across_flats": None, "height": 5.5},  # ISO not defined
            8.0: {"width_across_flats": 13, "height": 6.5},
            10.0: {"width_across_flats": 16, "height": 8},
            12.0: {"width_across_flats": 18, "height": 10},
            14.0: {"width_across_flats": 21, "height": 13},
            16.0: {"width_across_flats": 24, "height": 13},
            18.0: {"width_across_flats": 27, "height": 15},
            20.0: {"width_across_flats": 30, "height": 16},
            24.0: {"width_across_flats": 36, "height": 18},
            27.0: {"width_across_flats": 40, "height": 20},
            30.0: {"width_across_flats": 43, "height": 22},
        }

        spec = nut_table.get(diameter)
        if not spec:
            raise ValueError(f"No nut data found for bolt diameter M{diameter}")

        width_across_flats = spec["width_across_flats"]
        height = spec["height"]

        return [width_across_flats, height]


# -------------------------------------------------------------------------
# Motor Driver class
# -------------------------------------------------------------------------
class motor_driver:
    def __init__(self, driver_name, motor_driver_data):
        self.driver_name                          = driver_name
        self.driver_upper_holes_dist_from_center  = motor_driver_data["driver_upper_holes_dist_from_center"]
        self.driver_lower_holes_dist_from_center  = motor_driver_data["driver_lower_holes_dist_from_center"]
        self.driver_side_holes_dist_from_center   = motor_driver_data["driver_side_holes_dist_from_center"]
        self.driver_mount_holes_dia               = motor_driver_data["driver_mount_holes_dia"]
        self.driver_mount_inserts_OD              = motor_driver_data["driver_mount_inserts_OD"]
        self.driver_mount_thickness               = motor_driver_data["driver_mount_thickness"]
        self.driver_mount_height                  = motor_driver_data["driver_mount_height"]

        # self.print_vars()

    def print_vars(self):
        print("driver_name:", self.driver_name)
        print("driver_upper_holes_dist_from_center: ", self.driver_upper_holes_dist_from_center)
        print("driver_lower_holes_dist_from_center: ", self.driver_lower_holes_dist_from_center)
        print("driver_side_holes_dist_from_center: ", self.driver_side_holes_dist_from_center)
        print("driver_mount_holes_dia: ", self.driver_mount_holes_dia)
        print("driver_mount_inserts_OD: ", self.driver_mount_inserts_OD)
        print("driver_mount_thickness: ", self.driver_mount_thickness)
        print("driver_mount_height: ", self.driver_mount_height)
        print("---")


# =========================================================================
# Motor classes (5 distinct motor construction types)
# =========================================================================

# -------------------------------------------------------------------------
# Framed Outrunner motor — used by SSPG, CPG, DSPG, WPG (from ActuatorAndGearbox.py)
# -------------------------------------------------------------------------
class motor_framed_outrunner:
    def __init__(self, 
                 maxMotorAngVelRPM, # RPM
                 maxMotorTorque, # Nm
                 maxMotorPower, # W 
                 motorMass, # KG
                 motorDia, # mm
                 motorLength,  # mm
                 motor_mount_hole_PCD,
                 motor_mount_hole_dia,
                 motor_mount_hole_num,
                 motor_output_hole_PCD,
                 motor_output_hole_dia,
                 motor_output_hole_num,
                 wire_slot_dist_from_center,
                 wire_slot_length,
                 wire_slot_radius,
                 motorName):
        
        # Name of the motor
        self.motorName                  = motorName

        # Electrical and performance parameters of the motor
        self.maxMotorAngVelRPM          = maxMotorAngVelRPM
        self.maxMotorAngVelRadPerSec    = maxMotorAngVelRPM * (2 * np.pi / 60)
        self.maxMotorTorque             = maxMotorTorque
        self.maxMotorPower              = maxMotorPower
        self.massKG                     = motorMass     # kg
        
        # Geometrical parameters of the motor
        self.motorDiaMM                 = motorDia      # mm #TODO: make use of this parameter
        self.motorLengthMM              = motorLength   # mm #TODO: make use of this parameter
        self.motor_mount_hole_PCD       = motor_mount_hole_PCD 
        self.motor_mount_hole_dia       = motor_mount_hole_dia
        self.motor_mount_hole_num       = motor_mount_hole_num
        self.motor_output_hole_PCD      = motor_output_hole_PCD 
        self.motor_output_hole_dia      = motor_output_hole_dia
        self.motor_output_hole_num      = motor_output_hole_num
        self.wire_slot_dist_from_center = wire_slot_dist_from_center 
        self.wire_slot_length           = wire_slot_length 
        self.wire_slot_radius           = wire_slot_radius

    def getMaxMotorAngVelRadPerSec(self): return self.maxMotorAngVelRadPerSec # Maximum motor angular velocity in rad/s
    def getMaxMotorPower(self): return self.maxMotorPower # Maximum motor power in W
    def getMaxMotorTorque(self): return self.maxMotorTorque # Maximum motor torque in Nm
    def getMassKG(self): return self.massKG # Mass of the motor in kg
    def getDiaMM(self): return self.motorDiaMM # dimension of the motor in MM
    
    def getLengthMM(self): return self.motorLengthMM

    #dimensions of Stator
    def getStatorIDMM(self): return self.motorStatorIDMM
    def getStatorODMM(self): return self.motorStatorODMM
    def getStatorHeight(self): return self.motorStatorHeightMM
    
    # Print the motor parameters
    def printParameters(self):
        print("Maximum motor angular velocity = ", self.maxMotorAngVelRPM, " RPM")
        print("Maximum motor power = ", self.maxMotorPower, " W")
        print("Maximum motor torque = ", self.maxMotorTorque, " Nm")
        print("Maximum motor angular velocity = ", self.maxMotorAngVelRadPerSec, " rad/s")
        print("Mass of the motor = ", self.massKG, " kg")
        print ('Diameter of the motor = ', self.motorDiaMM, ' mm')
        print( " Length of the motor = ", self.motorLengthMM, ' mm')
        if (self.motorStatorIDMM != 0 and self.motorStatorODMM != 0 and self.motorStatorHeightMM !=0):
            print (' Inner Diameter of Stator = ', self.motorStatorIDMM, ' mm')
            print (' Outer Diameter of Stator = ', self.motorStatorODMM, ' mm')
            print (' Height of Stator = ', self.motorStatorIDMM, ' mm')


# -------------------------------------------------------------------------
# Frameless Outrunner motor (from ActuatorandGearbox_ICPG.py / ActuatorAndGearbox_ISSPG_inside.py / ActuatorAndGearbox_ISSPG_compact.py / ActuatorAndGearbox_IDSPG.py)
# -------------------------------------------------------------------------
class motor_frameless_outrunner:
    """
    Stores all motor geometry and performance data.

    Sections
    ─────────
    • Identification
    • Performance parameters (Kv, torque, speed)
    • Stator dimensions
    • Rotor dimensions
    • Compatibility aliases
    """

    def __init__(self,
                 maxMotorAngVelRPM,  # RPM
                 maxMotorTorque,  # Nm
                 maxMotorPower,  # W                      #TODO : check if this is correct  
                 motorMass, # KG
                 # ── Stator ──────────────────────────────────────────────
                 stator_OD,
                 stator_ID,
                 stator_height,
                 stator_hole_PCD,
                 motor_stator_extrusion_dia,
                 motor_stator_extrusion_depth,
                 # ── Rotor ───────────────────────────────────────────────
                 motor_OD,
                 rotor_ID,
                 rotor_height,
                 motor_rotor_base_ID,
                 motor_rotor_base_thickness,
                 rotorCSKHeadUpperDiaMM,
                 rotorCSKHeadHeightMM,
                 motor_rotor_hole_PCD,
                 motor_rotor_hole_dia,
                 stator_top_rotor_top_offset,
                 stator_hole_dia,
                 stator_hole_num,       # wrong
                 motor_rotor_hole_num,
                 stator_mounitng_holes_head_socket_dia,
                 # ── Overall envelope ────────────────────────────────────
                 motor_height,
                 motorName):

        # ── Identification ─────────────────────────────────────────────────
        self.motorName = motorName

        # ── Performance parameters ─────────────────────────────────────────
        self.maxMotorAngVelRPM       = maxMotorAngVelRPM
        self.maxMotorAngVelRadPerSec = maxMotorAngVelRPM * (2 * np.pi / 60)
        self.maxMotorTorque          = maxMotorTorque
        self.maxMotorPower           = maxMotorPower
        self.massKG                  = motorMass

        # ── Stator dimensions ──────────────────────────────────────────────
        self.stator_OD                     = stator_OD
        self.stator_ID                     = stator_ID
        self.stator_height                 = stator_height
        self.stator_hole_PCD               = stator_hole_PCD
        self.motor_stator_extrusion_dia   = motor_stator_extrusion_dia
        self.motor_stator_extrusion_depth = motor_stator_extrusion_depth

        # ── Rotor dimensions ───────────────────────────────────────────────
        self.motor_OD                      = motor_OD
        self.rotor_ID                       = rotor_ID
        self.rotor_height                   = rotor_height
        self.motor_rotor_base_ID           = motor_rotor_base_ID
        self.motor_rotor_base_thickness    = motor_rotor_base_thickness
        self.motor_rotor_hole_PCD          = motor_rotor_hole_PCD
        self.motor_rotor_hole_dia          = motor_rotor_hole_dia

        # ── Overall envelope ───────────────────────────────────────────────
        self.motor_height  = motor_height

        # ── Compatibility aliases (used by Actuator class) ─────────────────
        self.motorDiaMM    = motor_OD
        self.motorLengthMM = motor_height

        # ---------------Extra missing parameters from The other version-----
        self.rotorCSKHeadUpperDiaMM   = rotorCSKHeadUpperDiaMM

        # -----------------Variables needed ------------------
        # TODO:not used in CAD
        self.motor_rotor_hole_num = motor_rotor_hole_num
        self.stator_top_rotor_top_offset = stator_top_rotor_top_offset
        self.stator_hole_dia = stator_hole_dia
        self.stator_hole_num = stator_hole_num
        self.rotorCSKHeadHeightMM = rotorCSKHeadHeightMM
        self.stator_mounitng_holes_head_socket_dia = stator_mounitng_holes_head_socket_dia


    # ── Getters ────────────────────────────────────────────────────────────
    def getMaxMotorAngVelRadPerSec(self): return self.maxMotorAngVelRadPerSec
    def getMaxMotorAngVelRPM(self):       return self.maxMotorAngVelRPM
    def getMaxMotorPower(self):           return self.maxMotorPower
    def getMaxMotorTorque(self):          return self.maxMotorTorque
    def getMassKG(self):                  return self.massKG
    def getMotorODMM(self):               return self.motorDiaMM
    def getMotorHeightMM(self):           return self.motorLengthMM

    # ─ Stator getters
    def getStatorODMM(self):              return self.stator_OD
    def getStatorIDMM(self):              return self.stator_ID
    def getStatorHeightMM(self):          return self.stator_height
    def getStatorMountingHolePCD(self):   return self.stator_hole_PCD
    def getMotorStatorExtrusionDia(self): return self.motor_stator_extrusion_dia
    def getMotorStatorExtrusionDepth(self): return self.motor_stator_extrusion_depth
    def getStatorTopRotorTopOffset(self): return self.stator_top_rotor_top_offset
    def getStatorHoleDia(self):           return self.stator_hole_dia

    # ─ Rotor getters
    def getRotorODMM(self):               return self.motor_OD
    def getRotorIDMM(self):               return self.rotor_ID
    def getRotorHeightMM(self):           return self.rotor_height
    def getRotorBottomIDMM(self):         return self.motor_rotor_base_ID
    def getRotorBottomThicknessMM(self):  return self.motor_rotor_base_thickness
    def getRotorCSKHeadUpperDiaMM(self):  return self.rotorCSKHeadUpperDiaMM
    def getRotorCSKHeadHeightMM(self):    return self.rotorCSKHeadHeightMM
    def getRotorMountHolePCDMM(self):     return self.motor_rotor_hole_PCD
    def getRotorMountHoleDiaMM(self):     return self.motor_rotor_hole_dia
    def getMotorRotorHoleNum(self):       return self.motor_rotor_hole_num

    # ── Print ──────────────────────────────────────────────────────────────
    def printParameters(self):
        print("Maximum motor angular velocity = ", round(self.maxMotorAngVelRPM, 2),         " RPM")
        print("Maximum motor power            = ", self.maxMotorPower,                        " W")
        print("Maximum continuous torque      = ", round(self.maxMotorTorque, 3),             " Nm")
        print("Maximum angular velocity       = ", round(self.maxMotorAngVelRadPerSec, 2),    " rad/s")
        print("Mass                           = ", self.massKG,                               " kg")
        print("── Stator ──────────────────────────────────────────────")
        print("  Outer Diameter = ", self.stator_OD, " mm")
        print("  Inner Diameter = ", self.stator_ID, " mm")
        print("  Height         = ", self.stator_height, " mm")
        print("── Rotor ───────────────────────────────────────────────")
        print("  Outer Diameter = ", self.motor_OD, " mm")
        print("  Inner Diameter = ", self.rotor_ID, " mm")
        print("  Height         = ", self.rotor_height, " mm")


# -------------------------------------------------------------------------
# Frameless Inrunner motor (from ActuatorandGearbox_INSSPG.py / ActuatorAndGearbox_INCPG_dependent.py / ActuatorAndGearbox_INCPG_independent.py)
# -------------------------------------------------------------------------
class motor_frameless_inrunner:

    def __init__(self,
                 rotor_OD,
                 stator_ID,
                 rotor_height,
                 rotor_ID,
                 stator_height,
                 stator_OD,
                 stator_hole_dia,
                 stator_wire_top_height,
                 stator_mid_height,
                 stator_wire_bottom_height,
                 stator_wire_OD,
                 stator_hole_num,
                 stator_wire_ID,
                 maxMotorAngVelRPM,  # RPM
                 maxMotorTorque,   # Nm
                 maxMotorPower,  # W
                 motorMass, # KG
                 motorName):

        self.motorName = motorName

        # Physical geometry
        self.rotor_OD      = rotor_OD
        self.stator_ID     = stator_ID
        self.rotor_height  = rotor_height
        self.rotor_ID      = rotor_ID
        self.stator_height = stator_height
        self.stator_OD     = stator_OD
        self.motorDiaMM    = self.stator_OD

        # Stator parameters
        self.stator_hole_dia           = stator_hole_dia
        self.stator_wire_top_height    = stator_wire_top_height
        self.stator_wire_bottom_height = stator_wire_bottom_height
        self.stator_wire_ID            = stator_wire_ID
        self.stator_wire_OD            = stator_wire_OD
        self.stator_mid_height         = stator_mid_height
        self.stator_hole_num           = stator_hole_num

        # Motor length same as stator_height
        self.motorLengthMM = (self.stator_wire_top_height +
                              self.stator_mid_height +
                              self.stator_wire_bottom_height)

        # Motor other param
        self.maxMotorAngVelRPM       = maxMotorAngVelRPM
        self.maxMotorAngVelRadPerSec = maxMotorAngVelRPM * (2 * np.pi / 60)
        self.maxMotorTorque          = maxMotorTorque
        self.maxMotorPower           = maxMotorPower
        self.massKG                  = motorMass     # kg

    # ------------------------------------------------------------------
    # Convenience getters (mirror reference code style)
    # ------------------------------------------------------------------
    
    # Maximum motor angular velocity in rad/s
    def getMaxMotorAngVelRadPerSec(self): return self.maxMotorAngVelRadPerSec
    # Maximum motor power in W
    def getMaxMotorPower(self):  return self.maxMotorPower
    # Maximum motor torque in Nm
    def getMaxMotorTorque(self): return self.maxMotorTorque
    # Mass of the motor in kg
    def getMassKG(self):         return self.massKG
    def getDiaMM(self):          return self.motorDiaMM
    def getLengthMM(self):       return self.motorLengthMM
    def getRotorIDMM(self):      return self.rotor_ID
    def getStatorODMM(self):     return self.stator_OD
    def getStatorIDMM(self):     return self.stator_ID
    def getStator_wire_OD(self): return self.stator_wire_OD
    def getStatorHeightMM(self): return self.stator_height
    def getRotorODMM(self):      return self.rotor_OD
    def getRotorHeightMM(self):  return self.rotor_height

    def printParameters(self):
        print(f"Motor: {self.motorName}")
        print("Maximum motor angular velocity = ", round(self.maxMotorAngVelRPM, 2),         " RPM")
        print("Maximum motor power            = ", self.maxMotorPower,                       " W")
        print("Maximum continuous torque      = ", round(self.maxMotorTorque, 3),            " Nm")
        print("Maximum angular velocity       = ", round(self.maxMotorAngVelRadPerSec, 2),    " rad/s")
        print("Mass                           = ", self.massKG,                              " kg")
        print(f"  rotor_OD              = {self.rotor_OD} mm")
        print(f"  stator_ID             = {self.stator_ID} mm")
        print(f"  rotor_height          = {self.rotor_height} mm")
        print(f"  rotor_ID              = {self.rotor_ID} mm")
        print(f"  stator_height         = {self.stator_height} mm")
        print(f"  stator_OD             = {self.stator_OD} mm")
        print(f"  stator_hole_dia       = {self.stator_hole_dia} mm")
        print(f"  stator_wire_top_height     = {self.stator_wire_top_height} mm")
        print(f"  stator_mid_height     = {self.stator_mid_height} mm")
        print(f"  stator_wire_bottom_height  = {self.stator_wire_bottom_height} mm")
        print(f"  stator_wire_OD      = {self.stator_wire_OD} mm")
        print(f"  stator_hole_num       = {self.stator_hole_num}")
        print(f"  stator_wire_ID      = {self.stator_wire_ID} mm")


# -------------------------------------------------------------------------
# load_motor — build a motor object from config_files/motors.json
# -------------------------------------------------------------------------
MOTORS_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config_files", "motors.json")

MOTOR_CLASSES = {
    "framed_outrunner":    motor_framed_outrunner,
    "frameless_outrunner": motor_frameless_outrunner,
    "frameless_inrunner":  motor_frameless_inrunner,
}


def load_motor(name, motor_type=None, rating=None, path=MOTORS_JSON):
    """Return the motor object for `name` from motors.json.

    motor_type, if given, must match the entry's type (e.g. "frameless_outrunner").
    rating "peak" sizes the gears with peak torque and uses the no-load speed;
    "rated" uses rated torque and rated speed. Default: the file's "rating".
    """
    with open(path, "r") as motors_file:
        motors_data = json.load(motors_file)
    motors = motors_data["motors"]
    if name not in motors:
        raise ValueError(f"Unknown motor {name!r}. Known motors: {', '.join(sorted(motors))}")

    entry      = motors[name]
    if motor_type is not None and entry["type"] != motor_type:
        matching = sorted(n for n, e in motors.items() if e["type"] == motor_type)
        raise ValueError(f"Motor {name!r} is a {entry['type']} motor; this gearbox needs a {motor_type} "
                         f"motor: {', '.join(matching)}")
    electrical = entry["electrical"]
    rating     = rating or motors_data["rating"]
    if rating == "peak":
        torque, speed_rpm = electrical["peak_torque_Nm"], electrical["no_load_speed_rpm"]
    elif rating == "rated":
        if "rated_torque_Nm" not in electrical or "rated_speed_rpm" not in electrical:
            raise ValueError(f"Motor {name!r} has no rated torque/speed in motors.json")
        torque, speed_rpm = electrical["rated_torque_Nm"], electrical["rated_speed_rpm"]
    else:
        raise ValueError(f"rating must be 'peak' or 'rated', not {rating!r}")

    return MOTOR_CLASSES[entry["type"]](
        maxMotorTorque    = torque,
        maxMotorAngVelRPM = speed_rpm,
        maxMotorPower     = torque * speed_rpm * 2 * np.pi / 60,
        motorMass         = entry["mass_kg"],
        motorName         = name,
        **entry["geometry"],
    )


def max_gearbox_dia_mult_factor(motor, optimization_params):
    """Allowed gearbox diameter as a multiple of the motor diameter. Motors smaller
    than SMALL_MOTOR_DIA_MM may have a gearbox wider than the motor."""
    if motor.motorDiaMM < optimization_params["SMALL_MOTOR_DIA_MM"]:
        return optimization_params["MAX_GB_DIA_MULT_FACTOR_SMALL_MOTOR"]
    return optimization_params["MAX_GB_DIA_MULT_FACTOR"]
