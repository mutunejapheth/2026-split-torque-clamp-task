# Design brief: split torque clamp

Design one machinable, split shaft clamp for the supplied 25 mm shaft. The
clamp is fitted at the shaft end, with its lower face at Z = 0 and the shaft
axis on Z. The shaft occupies Z = 0 to 60 mm and must not be modified.

## Duty and materials

- Transmit a steady torque of 150 N*m without slip at 120 r/min.
- Use a static friction coefficient of 0.15 at the machined shaft/bore
  interface.
- Use normalized EN 10025-2 S355JR steel for the collar.
- Use property class 8.8 metric coarse-thread bolts. Select the bolt size,
  count, clamp section, and ears from the load calculation; no bolt diameter,
  outside diameter, or collar thickness is prescribed.
- Use a torque-angle controlled tightening method suitable for the selected
  fasteners. Determine and state the target preload from the VDI 2230-1
  tightening method, including a 1.60 assembly-scatter factor and
  tightening-torsion effects. Account for a tightening shear stress equal to
  15 percent of the axial preload stress. With the 150 N*m torque,
  0.15 friction coefficient, and 12.5 mm shaft radius, the required clamp
  force is 80000 N and the required total preload is 128000 N. Verify the
  maximum combined fastener stress against the ISO 898-1 proof stress.
- Do not use a separate torque-transfer element.
- Do not add a key, set screw, adhesive, washer, or other separate torque
  transfer element.

## Required design method

Apply the applicable VDI 2230-1, ISO 898-1, ISO 273, and ISO 286-2 standards
to the joint. State only dimensions and layout choices that follow from those
standards.

The bore shall be 25 mm nominal H7 for the supplied h6 shaft. The supplied
shaft diameter is 24.987 mm maximum and 24.974 mm minimum. The H7/h6 fit
provides at least 0.013 mm diametral clearance for a 25.000 mm bore and the
maximum supplied shaft; use the H7 bore limits consistently.

Design the collar wall and bolt ears to carry the resulting clamping load
without obstructing assembly. Provide one continuous radial split through
the wall. Choose practical dimensions for all features not fixed above; do
not copy dimensions from an example model.

## Delivery

Save the one visible, valid collar solid as `/app/part.FCStd` and include the
complete builder script at `/app/part.py`. The builder must use the supplied
coordinate system and must not include the reference shaft in the delivered
collar. Both `/app/part.FCStd` and `/app/part.py` are required deliverables.
The builder script itself must create `/app/part.py` as a copy of the complete
builder when it is executed outside a pre-populated `/app` directory.
