"""Step 1: target geometry + tet mesh (run with the fenicsx-sim env: CadQuery + gmsh).

Target (deformed) shape = the CAD rhombic liner built for a 15 mm bore (bore_d=15, everything
else default: wall 3, height 15, n_theta 12, n_z 2, t 0.8, cell="rhombic", wings=False), i.e. the
liner sitting perfectly on the 15 mm cap. Meshed with gmsh into linear tets.

    ../../../../fenicsx-sim/env/bin/python make_mesh.py [h_mm] [t_mm]   (default h = 0.38 mm, t = 0.8 mm)

Writes liner_target.step and mesh.npz (x [N,3] mm, tets [T,4], tri [F,3] boundary faces,
tag [F]: 1 = bore (r = R), 2 = outer (r = R + wall), 0 = other).
"""
import os, sys, math, time
import numpy as np
import cadquery as cq
from cadquery import exporters
import gmsh

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.normpath(os.path.join(HERE, "..", "..", "cad"))
sys.path.insert(0, CAD)
import sleeve  # noqa: E402

H_MESH = float(sys.argv[1]) if len(sys.argv) > 1 else 0.38
T_STRUT = float(sys.argv[2]) if len(sys.argv) > 2 else 0.8   # target strut width; the rest shape thins it

t0 = time.time()
pl = sleeve.plan(bore_d=15.0, t=T_STRUT)
wp = sleeve.build(bore_d=15.0, t=T_STRUT)
s = wp.val()
print(f"CAD: valid={s.isValid()} solids={len(wp.solids().vals())} vol={s.Volume():.1f} mm^3 "
      f"r_in={pl['r_in']} r_out={pl['r_out']} strut angle {pl['strut_angle_deg']:.1f} deg "
      f"min bore opening {pl['hole_inscribed_bore']:.2f} mm ({time.time()-t0:.1f}s)")
step = os.path.join(HERE, "liner_target.step")
exporters.export(wp, step)

gmsh.initialize()
gmsh.option.setNumber("General.Terminal", 0)
gmsh.model.add("liner")
gmsh.model.occ.importShapes(step)
gmsh.model.occ.synchronize()
gmsh.option.setNumber("Mesh.MeshSizeMax", H_MESH)
gmsh.option.setNumber("Mesh.MeshSizeMin", 0.5 * H_MESH)
gmsh.option.setNumber("Mesh.Algorithm3D", 10)      # HXT
gmsh.option.setNumber("Mesh.Optimize", 1)
gmsh.option.setNumber("Mesh.OptimizeNetgen", 1)
gmsh.model.mesh.generate(3)
tags, coords, _ = gmsh.model.mesh.getNodes()
x = coords.reshape(-1, 3)
et, etags, enodes = gmsh.model.mesh.getElements(3)
assert list(et) == [4], et
tets = enodes[0].reshape(-1, 4).astype(np.int64)
gmsh.finalize()
# compact node numbering
idmap = -np.ones(int(tags.max()) + 1, dtype=np.int64); idmap[tags.astype(np.int64)] = np.arange(len(tags))
tets = idmap[tets]
used = np.unique(tets); remap = -np.ones(len(x), dtype=np.int64); remap[used] = np.arange(len(used))
x = x[used]; tets = remap[tets]

# boundary faces (appear once)
F = np.sort(np.concatenate([tets[:, [1, 2, 3]], tets[:, [0, 3, 2]], tets[:, [0, 1, 3]], tets[:, [0, 2, 1]]]), axis=1)
Fo = np.concatenate([tets[:, [1, 2, 3]], tets[:, [0, 3, 2]], tets[:, [0, 1, 3]], tets[:, [0, 2, 1]]])
_, idx, cnt = np.unique(F, axis=0, return_index=True, return_counts=True)
tri = Fo[idx[cnt == 1]]                                 # outward-oriented if tets positive
# orient: make the face normal point away from its tet's 4th node (robust to tet sign)
tet_of = np.concatenate([np.arange(len(tets))] * 4)[idx[cnt == 1]]
c_tet = x[tets[tet_of]].mean(1)
n = np.cross(x[tri[:, 1]] - x[tri[:, 0]], x[tri[:, 2]] - x[tri[:, 0]])
flip = np.einsum("ij,ij->i", n, x[tri].mean(1) - c_tet) < 0
tri[flip] = tri[flip][:, [0, 2, 1]]
r = np.hypot(x[:, 0], x[:, 1])
R_in, R_out = pl["r_in"], pl["r_out"]
rf = r[tri]
tag = np.zeros(len(tri), dtype=np.int64)
tag[np.all(np.abs(rf - R_in) < 1e-4, axis=1)] = 1
tag[np.all(np.abs(rf - R_out) < 1e-4, axis=1)] = 2

# quality: element size across a strut ~ edge lengths
e = np.concatenate([x[tets[:, a]] - x[tets[:, b]] for a, b in [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]])
L = np.linalg.norm(e, axis=1)
Ds = np.stack([x[tets[:, j]] - x[tets[:, 0]] for j in (1, 2, 3)], axis=-1)
vol = np.abs(np.linalg.det(Ds)) / 6
print(f"mesh h={H_MESH}: {len(x)} nodes, {len(tets)} tets, {len(tri)} boundary faces "
      f"(bore {np.sum(tag==1)}, outer {np.sum(tag==2)}); edge len mean {L.mean():.3f} max {L.max():.3f}; "
      f"volume {vol.sum():.1f} mm^3 (CAD {s.Volume():.1f}); max node |r-R_in| on bore "
      f"{np.abs(r[np.unique(tri[tag==1])]-R_in).max():.1e}; t={time.time()-t0:.0f}s")
np.savez(os.path.join(HERE, "mesh.npz"), x=x, tets=tets, tri=tri, tag=tag, R_in=R_in, R_out=R_out,
         H=pl["band_h"], h_mesh=H_MESH, t_strut=pl["params"]["t"], n_theta=pl["params"]["n_theta"],
         pitch_s=pl["pitch_s"], r_ref=pl["r_ref"])
