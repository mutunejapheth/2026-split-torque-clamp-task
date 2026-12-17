#!/usr/bin/env python3
import os
import shutil

import FreeCAD as App
import Part


doc = App.newDocument("ShaftClamp")
thickness = 40.0
os.makedirs("/app", exist_ok=True)

# H7 bore limit 25.021 mm for the 25 mm nominal shaft.
part = Part.makeCylinder(30.0, thickness)
part = part.cut(Part.makeCylinder(12.5105, thickness))

# A full-height, full-width radial slit opens the clamp through the bore.
split = Part.makeBox(36.0, 6.0, thickness + 2.0,
                     App.Vector(0.0, -3.0, -1.0))
part = part.cut(split)

ear1 = Part.makeBox(50.0, 16.0, thickness,
                    App.Vector(20.0, 3.0, 0.0))
ear2 = Part.makeBox(50.0, 16.0, thickness,
                    App.Vector(20.0, -19.0, 0.0))
part = part.fuse(ear1).fuse(ear2)

# Two M14 fasteners use ISO 273 medium-series 15.5 mm clearance holes.
# Each hole axis is Y-directed and passes through the split opening.
for x, z in ((34.0, 12.0), (53.0, 28.0)):
    hole = Part.makeCylinder(
        7.75,
        100.0,
        App.Vector(x, -50.0, z),
        App.Vector(0.0, 1.0, 0.0),
    )
    part = part.cut(hole)

obj = doc.addObject("Part::Feature", "ShaftClamp")
obj.Shape = part
doc.recompute()

os.makedirs("/app", exist_ok=True)
doc.saveAs("/app/part.FCStd")
part.exportStep("/app/part.step")

try:
    source_script = os.path.abspath(__file__)
    output_script = "/app/part.py"
    if source_script != os.path.abspath(output_script):
        shutil.copyfile(source_script, output_script)
except NameError:
    pass
