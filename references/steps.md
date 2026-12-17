# Design rationale and validation record

## Idea

The design decision is to select bolts whose total ISO 898-1 proof load can
withstand the clamp force required at the lowest preload after applying the
specified VDI 2230-1 tightening factor; selecting a visually plausible bolt
size without accounting for tightening scatter is inadequate.

## Deciding procedure

- **VDI 2230-1**, systematic calculation of high-duty bolted joints: establish
  the required minimum preload, include the assembly tightening factor, and
  verify the maximum preload against bolt proof load.
- **ISO 273**, medium-series clearance holes: the measured hole diameter is
  mapped to its standard metric bolt size.
- **ISO 898-1**, property class 8.8: the selected bolt size determines tensile
  stress area and proof stress.
- A second engineering source is the clamp-joint torque relation in a machine
  design handbook: transmitted torque is friction coefficient times normal
  force times shaft radius.

The clamp-force model is the total cylindrical shaft/collar contact interface:
`T = mu * Fclamp * r`. From the supplied torque and coefficients,
`Fclamp,min = 150000 / (0.15 * 12.5) = 80000 N`.
For the complete circumferential split-clamp interface, the model is
`T = mu * Fclamp * r`; the bolt assembly must provide the increased minimum
assembly preload obtained from the applicable VDI 2230-1 tightening factor.
The resulting preload and tightening-torsion effects are checked as combined
von-Mises fastener stress against the ISO 898-1 proof stress.

This model is consistent with standard machine-design clamp torque relations,
where transmitted torque equals interface friction force multiplied by shaft
radius. The selected gold uses two M14 class 8.8 bolts:
`2 * 115 mm^2 * 580 MPa = 133400 N`, which exceeds the VDI-adjusted
total preload requirement established by the supplied torque and friction
data.

## Requirements mapped to checks

| Brief obligation | Check |
|---|---|
| One valid delivered collar solid | `valid_solid` |
| 25 mm H7 bore for the h6 shaft | `bore_fit` |
| No shaft interference, with positive clearance to maximum h6 shaft | `shaft_clearance` |
| Lower face at Z=0 | `lower_face_z0` |
| Continuous split from bore to outside wall | `continuous_radial_split` |
| One or more clear, distinct clearance-hole axes | `bolt_holes` |
| ISO 273 medium holes and adequate class 8.8 proof capacity | `bolt_proof_capacity` |

The grader reads only the visible geometry in `/app/part.FCStd`; it never
substitutes the hidden gold model for the submitted file.

## Gold design

- Bore: 25.021 mm, within the 25.000-25.021 mm H7 limits.
- Maximum supplied shaft diameter: 24.987 mm; diametral clearance: 0.034 mm
  at the gold bore maximum.
- Clearance is checked against the true 24.987 mm maximum supplied shaft
  cylindrical envelope over Z = 0 to 60 mm.
- Bolt holes: two 15.5 mm medium-clearance holes for M14.
- Proof capacity: 133400 N; the VDI-adjusted total bolt requirement is
  derived from the supplied torque and friction data.
- User-selected collar OD and axial thickness are intentionally not fixed or
  separately scored.

## Common mistakes

- `naive_a`: otherwise compliant split clamp with two M12 medium-clearance
  holes. It fails only `bolt_proof_capacity`: 2 * 84.3 * 580 = 97788 N, below
  the VDI-adjusted proof-load requirement. Expected score: 0.75.
- `naive_b`: otherwise compliant collar with M14 holes, clear insertion paths,
  and capacity, but its radial slot stops short of the bore and leaves a steel
  ligament. It fails only `continuous_radial_split`. Expected score: 0.80.
