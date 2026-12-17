#!/usr/bin/env python3
import os
import shutil
import subprocess


def main():
    os.makedirs("/app", exist_ok=True)
    script = "/tmp/naive_b_freecad.py"
    with open(script, "w", encoding="utf-8") as f:
        f.write("""
import FreeCAD as App
import Part

doc = App.newDocument("NaiveB")
thickness = 40.0
part = Part.makeCylinder(30.0, thickness)
part = part.cut(Part.makeCylinder(12.5105, thickness))
# The slot stops short of the bore, leaving a continuous steel ligament.
part = part.cut(Part.makeBox(22.0, 6.0, thickness + 2.0, App.Vector(14.0, -3.0, -1.0)))
part = part.fuse(Part.makeBox(42.0, 10.0, thickness, App.Vector(20.0, 3.0, 0.0)))
part = part.fuse(Part.makeBox(42.0, 10.0, thickness, App.Vector(20.0, -13.0, 0.0)))
for x, z in ((34.0, 12.0), (53.0, 28.0)):
    part = part.cut(Part.makeCylinder(7.75, 30.0, App.Vector(x, -15.0, z), App.Vector(0.0, 1.0, 0.0)))
obj = doc.addObject("Part::Feature", "NaiveBClamp")
obj.Shape = part
doc.recompute()
doc.saveAs("/app/part.FCStd")
part.exportStep("/tmp/naive_b.step")
""")
    executable = shutil.which("freecadcmd") or shutil.which("FreeCADCmd")
    answer_path = "/app/part.FCStd"
    if executable:
        subprocess.run([executable, script], check=True)
    else:
        import cadquery as cq
        part = cq.Workplane("XY").circle(30.0).circle(12.5105).extrude(40.0)
        part = part.cut(cq.Workplane("XY").box(22.0, 6.0, 42.0).translate((25.0, 0.0, 20.0)))
        part = part.union(cq.Workplane("XY").box(42.0, 10.0, 40.0).translate((41.0, 8.0, 20.0)))
        part = part.union(cq.Workplane("XY").box(42.0, 10.0, 40.0).translate((41.0, -8.0, 20.0)))
        for x, z in ((34.0, 12.0), (53.0, 28.0)):
            hole = cq.Workplane("XZ").workplane(offset=-15.0).center(x, z).circle(7.75).extrude(30.0)
            part = part.cut(hole)
        cq.exporters.export(part.clean(), "/tmp/naive_b.step")
        answer_path = "/app/part.step"
        cq.exporters.export(part.clean(), "/app/part.step")
    shutil.copyfile(script, "/app/part.py")
    os.makedirs("/reference", exist_ok=True)
    with open("/reference/answer.txt", "w", encoding="utf-8") as f:
        f.write(answer_path + "\n")


if __name__ == "__main__":
    main()
