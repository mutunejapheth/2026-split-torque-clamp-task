#!/usr/bin/env python3
import os

import FreeCAD as App
import Part


doc = App.newDocument("ShaftClamp")
thickness = 40.0

part = Part.makeCylinder(30.0, thickness)
part = part.cut(Part.makeCylinder(12.5105, thickness))

split = Part.makeBox(36.0, 6.0, thickness + 2.0,
                     App.Vector(0.0, -3.0, -1.0))
part = part.cut(split)

ear1 = Part.makeBox(42.0, 10.0, thickness,
                    App.Vector(20.0, 3.0, 0.0))
ear2 = Part.makeBox(42.0, 10.0, thickness,
                    App.Vector(20.0, -13.0, 0.0))
part = part.fuse(ear1).fuse(ear2)

for x, z in ((34.0, 12.0), (53.0, 28.0)):
    hole = Part.makeCylinder(
        7.75,
        30.0,
        App.Vector(x, -15.0, z),
        App.Vector(0.0, 1.0, 0.0),
    )
    part = part.cut(hole)

obj = doc.addObject("Part::Feature", "ShaftClamp")
obj.Shape = part
doc.recompute()

os.makedirs("/app", exist_ok=True)
doc.saveAs("/app/part.FCStd")
part.exportStep("/app/part.step")
