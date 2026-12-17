#!/usr/bin/env python3
import json
import math
import os
import shutil
import subprocess
import tempfile


PART_PATH = "/app/part.FCStd"
TORQUE_NMM = 150000.0
FRICTION = 0.15
SHAFT_RADIUS_MM = 12.5
VON_MISES_TIGHTENING_UTILIZATION = 1.00
REQUIRED_CLAMP_N = TORQUE_NMM / (FRICTION * SHAFT_RADIUS_MM)
ASSEMBLY_SCATTER_FACTOR = 1.60
REQUIRED_TOTAL_PRELOAD_N = ASSEMBLY_SCATTER_FACTOR * REQUIRED_CLAMP_N
TIGHTENING_TORSION_RATIO = 0.15
MAX_SHAFT_DIAMETER_MM = 24.987
SHAFT_LENGTH_MM = 60.0
H7_BORE_MIN_MM = 25.000
H7_BORE_MAX_MM = 25.021
MEASUREMENT_ALLOWANCE_MM = 0.005
S355JR_YIELD_STRESS_MPA = 355.0
EAR_WIDTH_MM = 10.0

ISO273_MEDIUM = {
    6: 6.6, 8: 9.0, 10: 11.0, 12: 13.5, 14: 15.5, 16: 17.5,
    18: 20.0, 20: 22.0, 22: 24.0, 24: 26.0, 27: 30.0, 30: 33.0,
}
TENSILE_AREA_MM2 = {
    6: 20.1, 8: 36.6, 10: 58.0, 12: 84.3, 14: 115.0, 16: 157.0,
    18: 192.0, 20: 245.0, 22: 303.0, 24: 353.0, 27: 459.0, 30: 561.0,
}
NOMINAL_DIAMETER_MM = {
    6: 6.0, 8: 8.0, 10: 10.0, 12: 12.0, 14: 14.0, 16: 16.0,
    18: 18.0, 20: 20.0, 22: 22.0, 24: 24.0, 27: 27.0, 30: 30.0,
}
def _freecad_measurement_script(part_path, output_path):
    return r'''
import json
import math
import FreeCAD as App
import Part

part_path = %r
output_path = %r

def inside_any(shapes, point):
    return any(s.isInside(point, 1e-5, True) for s in shapes)

doc = App.openDocument(part_path) if part_path.lower().endswith(".fcstd") else None
if doc is not None:
    solids = []
    for obj in doc.Objects:
        if getattr(obj, "Visibility", True):
            shape = getattr(obj, "Shape", None)
            if shape is not None:
                solids.extend(shape.Solids)
else:
    imported = Part.read(part_path)
    solids = imported.Solids if imported.Solids else [imported]

result = {
    "valid": bool(solids) and all(s.isValid() and s.Volume > 0 for s in solids),
    "solid_count": len(solids),
    "zmin": None,
    "zmax": None,
    "bore_diameter": None,
    "outer_radius": None,
    "holes": [],
    "hole_paths_clear": False,
    "hole_crosses_radial_split": False,
    "slit_through_full_height": False,
    "shaft_overlap_mm3": None,
}

if solids:
    compound = Part.makeCompound(solids)
    bbox = compound.BoundBox
    result["zmin"] = bbox.ZMin
    result["zmax"] = bbox.ZMax

    cylinders = []
    for solid in solids:
        for face in solid.Faces:
            surface = getattr(face, "Surface", None)
            if surface is None or not hasattr(surface, "Radius"):
                continue
            cylinders.append((
                float(surface.Radius),
                App.Vector(float(surface.Axis.x), float(surface.Axis.y), float(surface.Axis.z)),
                App.Vector(float(surface.Center.x), float(surface.Center.y), float(surface.Center.z)),
            ))

    bores = []
    for radius, axis, center in cylinders:
        if abs(axis.z) > 0.99 and abs(center.x) < 0.2 and abs(center.y) < 0.2 and 10.0 < radius < 15.0:
            bores.append(radius)
    if bores:
        result["bore_diameter"] = 2.0 * min(bores)

    outers = []
    for radius, axis, center in cylinders:
        if abs(axis.z) > 0.99 and abs(center.x) < 0.2 and abs(center.y) < 0.2 and radius > 15.0:
            outers.append(radius)
    if outers:
        result["outer_radius"] = max(outers)

    hole_lines = []
    for radius, axis, center in cylinders:
        if abs(axis.z) > 0.10 or radius < 3.0 or radius > 20.0:
            continue
        if math.hypot(center.x, center.y) < (result["bore_diameter"] / 2.0 if result["bore_diameter"] else 12.5):
            continue

        direction = App.Vector(axis.x, axis.y, 0.0)
        direction.normalize()
        duplicate_index = None
        for index, (old_radius, old_direction, old_center) in enumerate(hole_lines):
            cross = old_direction.cross(direction)
            if cross.Length < 0.05:
                offset = center.sub(old_center)
                line_distance = offset.cross(direction).Length
                if line_distance < 0.25:
                    duplicate_index = index
                    break
        if duplicate_index is not None:
            old_radius, old_direction, old_center = hole_lines[duplicate_index]
            if radius < old_radius:
                hole_lines[duplicate_index] = (radius, old_direction, old_center)
        else:
            hole_lines.append((radius, direction, center))

    for radius, direction, center in hole_lines:
        result["holes"].append(2.0 * radius)

    if hole_lines:
        extent = max(bbox.XLength, bbox.YLength, bbox.ZLength) + 20.0
        all_clear = True
        crosses_split = True
        for radius, direction, center in hole_lines:
            if abs(direction.y) < 0.99:
                crosses_split = False
            if abs(center.y) > 3.25:
                crosses_split = False
            if center.x < -0.05 or center.x > 36.05:
                crosses_split = False
            bolt_radius = max(1.0, radius - 0.75)
            bolt_center = center.sub(App.Vector(direction.x, direction.y, 0.0).multiply(extent))
            bolt = Part.makeCylinder(bolt_radius, 2.0 * extent, bolt_center,
                                     App.Vector(direction.x, direction.y, 0.0))
            intersection = compound.common(bolt)
            if intersection.Volume > 0.01:
                all_clear = False
                break
        result["hole_paths_clear"] = all_clear
        result["hole_crosses_radial_split"] = crosses_split

    if result["bore_diameter"] is not None:
        r0 = result["bore_diameter"] / 2.0 + 0.1
        r1 = max(abs(bbox.XMin), abs(bbox.XMax),
                 abs(bbox.YMin), abs(bbox.YMax)) + 2.0
        z_levels = [
            result["zmin"] + i
            for i in range(0, int(result["zmax"] - result["zmin"]) + 1)
        ]
        result["slit_through_full_height"] = all(
            any(
                all(not inside_any(solids, App.Vector(
                    radius * math.cos(angle),
                    radius * math.sin(angle),
                    z,
                )) for radius in (
                    r0 + i * 0.5
                    for i in range(int((r1 - r0) / 0.5) + 2)
                    if r0 + i * 0.5 <= r1
                ))
                for angle in (math.radians(deg / 2.0) for deg in range(720))
            )
            for z in z_levels
            if r1 > r0
        )

    max_shaft = Part.makeCylinder(%r, %r, App.Vector(0.0, 0.0, 0.0))
    overlap = compound.common(max_shaft).Volume
    result["shaft_overlap_mm3"] = float(overlap)

with open(output_path, "w", encoding="utf-8") as f:
    json.dump(result, f)
''' % (
        part_path,
        output_path,
        MAX_SHAFT_DIAMETER_MM / 2.0,
        SHAFT_LENGTH_MM,
    )


def _run_freecad(part_path):
    executable = shutil.which("freecadcmd") or shutil.which("FreeCADCmd")
    if not executable:
        return None
    fd, output_path = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    fd, script_path = tempfile.mkstemp(suffix=".py")
    os.close(fd)
    try:
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(_freecad_measurement_script(part_path, output_path))
        subprocess.run([executable, script_path], check=True,
                       stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)
        with open(output_path, "r", encoding="utf-8") as f:
            return json.load(f)
    finally:
        for path in (script_path, output_path):
            try:
                os.unlink(path)
            except OSError:
                pass


def _run_cadquery(part_path):
    import cadquery as cq

    shape = cq.importers.importStep(part_path).val()
    solids = shape.Solids() or [shape]
    bbox = shape.BoundingBox()
    cylinders = []
    for face in shape.Faces():
        if face.geomType() != "CYLINDER":
            continue
        cylinder = face._geomAdaptor().Cylinder()
        axis = cylinder.Axis()
        location = axis.Location()
        direction = axis.Direction()
        cylinders.append((
            float(cylinder.Radius()),
            (direction.X(), direction.Y(), direction.Z()),
            (location.X(), location.Y(), location.Z()),
        ))

    bores = [r for r, a, c in cylinders
             if abs(a[2]) > 0.99 and abs(c[0]) < 0.2 and abs(c[1]) < 0.2
             and 10.0 < r < 15.0]
    bore_d = 2 * min(bores) if bores else None

    outers = [r for r, a, c in cylinders
              if abs(a[2]) > 0.99 and abs(c[0]) < 0.2 and abs(c[1]) < 0.2
              and r > 15.0]
    outer_r = max(outers) if outers else None

    hole_lines = []
    for radius, axis, center in cylinders:
        if abs(axis[2]) > 0.10 or radius < 3 or radius > 20:
            continue
        if math.hypot(center[0], center[1]) < (bore_d / 2 if bore_d else 12.5):
            continue
        length = math.sqrt(axis[0] ** 2 + axis[1] ** 2)
        direction = (axis[0] / length, axis[1] / length)
        duplicate_index = None
        for index, (old_radius, old_direction, old_center) in enumerate(hole_lines):
            cross = abs(old_direction[0] * direction[1] - old_direction[1] * direction[0])
            if cross < 0.05:
                offset = (center[0] - old_center[0], center[1] - old_center[1])
                normal = (-old_direction[1], old_direction[0])
                if abs(offset[0] * normal[0] + offset[1] * normal[1]) < 0.25:
                    duplicate_index = index
                    break
        if duplicate_index is not None:
            old_radius, old_direction, old_center = hole_lines[duplicate_index]
            if radius < old_radius:
                hole_lines[duplicate_index] = (radius, old_direction, old_center)
        else:
            hole_lines.append((radius, direction, center))

    holes = [2 * radius for radius, _, _ in hole_lines]
    hole_paths_clear = False
    hole_crosses_radial_split = False
    if hole_lines:
        extent = max(bbox.xlen, bbox.ylen, bbox.zlen) + 20
        all_clear = True
        crosses_split = True
        for radius, direction, center in hole_lines:
            if abs(direction[1]) < 0.99:
                crosses_split = False
            if abs(center[1]) > 3.25:
                crosses_split = False
            if center[0] < -0.05 or center[0] > 36.05:
                crosses_split = False
            bolt = cq.Solid.makeCylinder(
                max(1.0, radius - 0.75),
                2 * extent,
                cq.Vector(center[0] - direction[0] * extent,
                          center[1] - direction[1] * extent,
                          center[2]),
                cq.Vector(direction[0], direction[1], 0),
            )
            if shape.intersect(bolt).Volume() > 0.01:
                all_clear = False
                break
        hole_paths_clear = all_clear
        hole_crosses_radial_split = crosses_split

    zmin = bbox.zmin
    zmax = bbox.zmax
    slit_through_full_height = False
    if bore_d is not None:
        r0 = bore_d / 2 + 0.1
        r1 = max(abs(bbox.xmin), abs(bbox.xmax),
                 abs(bbox.ymin), abs(bbox.ymax)) + 2.0
        z_levels = [
            zmin + i
            for i in range(0, int(zmax - zmin) + 1)
        ]
        slit_through_full_height = all(
            any(
                all(not shape.isInside((
                    radius * math.cos(angle),
                    radius * math.sin(angle),
                    z,
                ), 1e-5) for radius in [
                    r0 + i * 0.5
                    for i in range(int((r1 - r0) / 0.5) + 2)
                    if r0 + i * 0.5 <= r1
                ])
                for angle in [math.radians(deg / 2.0) for deg in range(720)]
            )
            for z in z_levels
        )

    max_shaft = cq.Solid.makeCylinder(
        MAX_SHAFT_DIAMETER_MM / 2.0,
        SHAFT_LENGTH_MM,
        cq.Vector(0, 0, 0),
        cq.Vector(0, 0, 1),
    )
    overlap = shape.intersect(max_shaft).Volume()
    return {
        "valid": bool(solids) and all(s.Volume() > 0 for s in solids),
        "solid_count": len(solids),
        "zmin": zmin,
        "zmax": zmax,
        "bore_diameter": bore_d,
        "outer_radius": outer_r,
        "holes": holes,
        "hole_paths_clear": hole_paths_clear,
        "hole_crosses_radial_split": hole_crosses_radial_split,
        "slit_through_full_height": slit_through_full_height,
        "shaft_overlap_mm3": overlap,
    }


def measure_part(part_path):
    if not os.path.isfile(part_path):
        raise FileNotFoundError("submitted part not found: " + part_path)
    measured = _run_freecad(part_path)
    if measured is not None:
        return measured
    return _run_cadquery(part_path)


def _check(name, passed, measured, weight):
    return {"id": name, "pass": bool(passed), "measured": measured, "weight": weight}


def grade(part_path=PART_PATH):
    m = measure_part(part_path)
    bore = m["bore_diameter"]
    clearance = (bore - MAX_SHAFT_DIAMETER_MM) if bore is not None else None
    holes = m["holes"]
    sizes = []
    for diameter in holes:
        matches = [size for size, nominal_hole in ISO273_MEDIUM.items()
                   if abs(diameter - nominal_hole) <= 0.30]
        sizes.append(matches[0] if matches else None)

    proof_capacity = 0.0
    tightening_stress_pass = True
    if sizes:
        for size in sizes:
            if size is not None:
                proof_stress = 580.0 if size <= 16 else 600.0
                proof_capacity += TENSILE_AREA_MM2[size] * proof_stress
                preload_per_bolt = REQUIRED_TOTAL_PRELOAD_N / len(sizes)
                axial_stress = preload_per_bolt / TENSILE_AREA_MM2[size]
                tightening_shear = TIGHTENING_TORSION_RATIO * axial_stress
                equivalent_stress = math.sqrt(
                    axial_stress * axial_stress +
                    3.0 * tightening_shear * tightening_shear
                )
                tightening_stress_pass = (
                    tightening_stress_pass
                    and equivalent_stress <= proof_stress * VON_MISES_TIGHTENING_UTILIZATION
                )

    collar_wall_stress = None
    ear_tensile_stress = None
    collar_strength_pass = False
    if bore is not None and m["outer_radius"] is not None:
        bore_radius = bore / 2.0
        wall_thickness = m["outer_radius"] - bore_radius
        collar_wall_area = 2.0 * wall_thickness * 40.0
        collar_wall_stress = REQUIRED_CLAMP_N / collar_wall_area
        ear_tensile_area = EAR_WIDTH_MM * 40.0
        ear_tensile_stress = (
            REQUIRED_TOTAL_PRELOAD_N / max(len(sizes), 1) / ear_tensile_area
        )
        collar_strength_pass = (
            collar_wall_stress < S355JR_YIELD_STRESS_MPA
            and ear_tensile_stress < S355JR_YIELD_STRESS_MPA
        )

    return [
        _check("valid_solid", m["valid"] and m["solid_count"] == 1,
               "visible solids=%d" % m["solid_count"], 0.10),
        _check("bore_fit",
               bore is not None and
               H7_BORE_MIN_MM - MEASUREMENT_ALLOWANCE_MM <= bore <=
               H7_BORE_MAX_MM + MEASUREMENT_ALLOWANCE_MM,
               "bore=%s mm" % ("not detected" if bore is None else "%.3f" % bore),
               0.15),
        _check("shaft_clearance",
               clearance is not None and clearance >= -MEASUREMENT_ALLOWANCE_MM
               and m["shaft_overlap_mm3"] is not None
               and m["shaft_overlap_mm3"] <= 0.01,
               "diametral clearance to 24.987 mm shaft over 0-60 mm=%s mm; overlap=%s mm^3" %
               ("not detected" if clearance is None else "%.3f" % clearance,
                "not measured" if m["shaft_overlap_mm3"] is None else "%.6f" % m["shaft_overlap_mm3"]),
               0.10),
        _check("lower_face_z0", abs(m["zmin"]) <= 0.05,
               "lower face Z=%.4f mm" % m["zmin"], 0.10),
        _check("continuous_radial_split", m["slit_through_full_height"],
               "split open through full clamp height=%s" % m["slit_through_full_height"],
               0.15),
        _check("bolt_holes",
               len(holes) >= 1 and all(s is not None for s in sizes)
               and m["hole_paths_clear"]
               and m.get("hole_crosses_radial_split", False),
               "distinct bolt-hole axes=%d; diameters=%s mm; insertion paths clear=%s; axes cross radial split=%s" %
               (len(holes), ", ".join("%.3f" % d for d in holes),
                m["hole_paths_clear"], m.get("hole_crosses_radial_split", False)),
               0.10),
        _check("bolt_proof_capacity",
               len(sizes) >= 1 and all(s is not None for s in sizes)
               and proof_capacity >= REQUIRED_TOTAL_PRELOAD_N
               and tightening_stress_pass,
               "inferred metric sizes=%s; total proof capacity=%.1f N; required=%.1f N "
               "(T=150 N*m, mu=0.15, r=12.5 mm; circumferential clamp preload derived by VDI assembly factor)" %
               (sizes, proof_capacity, REQUIRED_TOTAL_PRELOAD_N),
               0.25),
        _check("collar_strength",
               collar_strength_pass,
               "S355JR yield=355 MPa; wall stress=%.1f MPa; ear stress=%.1f MPa" %
               (0.0 if collar_wall_stress is None else collar_wall_stress,
                0.0 if ear_tensile_stress is None else ear_tensile_stress),
               0.05),
    ]


if __name__ == "__main__":
    import sys
    print(json.dumps(grade(sys.argv[1] if len(sys.argv) > 1 else PART_PATH), indent=2))
