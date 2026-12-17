#!/usr/bin/env python3
# FreeCAD-only build: rebuilt for the FreeCAD 1.1 grader image.
import json
import os
import runpy
import shutil
import subprocess


RULES = {
    "units": "mm",
    "checks": [
        {"id": "valid_solid", "weight": 0.10},
        {"id": "bore_fit", "weight": 0.15, "min_mm": 25.000, "max_mm": 25.021, "measurement_allowance_mm": 0.005},
        {"id": "shaft_clearance", "weight": 0.10, "max_shaft_diameter_mm": 24.987, "shaft_length_mm": 60.0},
        {"id": "lower_face_z0", "weight": 0.10, "target_mm": 0.0, "allowance_mm": 0.05},
        {"id": "continuous_radial_split", "weight": 0.20},
        {"id": "bolt_holes", "weight": 0.10, "count": "one or more"},
        {"id": "bolt_proof_capacity", "weight": 0.25, "torque_model": "circumferential friction", "tightening_standard": "VDI 2230-1"}
    ]
}


def find_freecad_cmd():
    for name in ("freecadcmd", "FreeCADCmd"):
        path = shutil.which(name)
        if path:
            return path
    return None


def build(out_dir="/tmp/gold"):
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs("/app", exist_ok=True)
    answer_path = "/app/part.FCStd"
    script = os.path.join(out_dir, "build_freecad.py")
    with open(script, "w", encoding="utf-8") as f:
        f.write("""
import FreeCAD as App
import Part

doc = App.newDocument("ShaftClamp")
thickness = 40.0
part = Part.makeCylinder(30.0, thickness)
part = part.cut(Part.makeCylinder(12.5105, thickness))

slit = Part.makeBox(36.0, 6.0, thickness + 2.0, App.Vector(0.0, -3.0, -1.0))
part = part.cut(slit)

ear1 = Part.makeBox(42.0, 10.0, thickness, App.Vector(20.0, 3.0, 0.0))
ear2 = Part.makeBox(42.0, 10.0, thickness, App.Vector(20.0, -13.0, 0.0))
part = part.fuse(ear1).fuse(ear2)

for x, z in ((34.0, 12.0), (53.0, 28.0)):
    hole = Part.makeCylinder(
        7.75, 100.0,
        App.Vector(x, -50.0, z),
        App.Vector(0.0, 1.0, 0.0)
    )
    part = part.cut(hole)

obj = doc.addObject("Part::Feature", "ShaftClamp")
obj.Shape = part
doc.recompute()
doc.saveAs("/app/part.FCStd")
part.exportStep(%r)

scene = App.newDocument("Scene")
shaft = Part.makeCylinder(12.4935, 60.0)
shaft_obj = scene.addObject("Part::Feature", "Shaft25")
shaft_obj.Shape = shaft
clamp_obj = scene.addObject("Part::Feature", "ShaftClamp")
clamp_obj.Shape = part
scene.recompute()
scene.saveAs("/app/scene.FCStd")
""" % os.path.join(out_dir, "gold.step"))

    executable = find_freecad_cmd()
    if executable:
        subprocess.run([executable, script], check=True)
    else:
        try:
            import FreeCAD
            import Part
        except ImportError as exc:
            raise RuntimeError(
                "FreeCAD is required to build the gold FCStd artifact"
            ) from exc
        runpy.run_path(script, run_name="__main__")

    with open("/app/rules.json", "w", encoding="utf-8") as f:
        json.dump(RULES, f, indent=2)
    with open(os.path.join(out_dir, "rules.json"), "w", encoding="utf-8") as f:
        json.dump(RULES, f, indent=2)
    with open("/app/part.py", "w", encoding="utf-8") as f:
        f.write(open(script, "r", encoding="utf-8").read())
    os.makedirs("/reference", exist_ok=True)
    with open("/reference/answer.txt", "w", encoding="utf-8") as f:
        f.write(answer_path + "\n")


if __name__ == "__main__":
    build(os.environ.get("GOLD_OUT", "/tmp/gold"))
