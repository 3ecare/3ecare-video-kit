"""V12 bending response in a brush-local frame. Use Blender Python + NumPy.
All distances in mm. No product mesh or footage is embedded. Run --self-test.
"""
import argparse
import numpy as np

PROFILE = "X-Bond V12"
FPS = 24


def _array(x, name):
    a = np.asarray(x, dtype=np.float64)
    if not np.isfinite(a).all():
        raise ValueError("Non-finite " + name)
    return a


def _smooth(a, passes):
    for _ in range(passes):
        a = np.concatenate([a[:1], .5*a[1:-1]+.25*(a[2:]+a[:-2]), a[-1:]])
    return a


def _ease(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)


def weight(s):
    """s is normalized undeformed height, from root (0) to tip (1)."""
    return np.clip(_array(s, "height"), 0, 1)**2.25


def bend(anchors, travel, compression, drive, *, fps=FPS):
    """Return lateral dx, dy [frames, bristles]. Positive Z points into the teeth.
    anchors [bristles,2], travel [frames,2], compression [frames,bristles]
    from the unbent surface query, and drive [frames] in [0,1].
    """
    if fps != FPS:
        raise ValueError("Solve at 24 Hz in physical time, then resample and check final frames")
    p = _array(anchors, "anchors")
    t = _array(travel, "travel")
    depth = _array(compression, "compression")
    strength = _array(drive, "drive")
    if p.ndim != 2 or p.shape[1] != 2 or len(p) == 0:
        raise ValueError("Expected XY root positions")
    if t.ndim != 2 or t.shape[1] != 2 or len(t) < 2:
        raise ValueError("Expected at least two XY travel samples")
    if depth.shape != (len(t),len(p)) or strength.shape != (len(t),):
        raise ValueError("Inconsistent frame or bristle count")
    if ((strength < 0) | (strength > 1)).any():
        raise ValueError("Drive must be in [0,1]")
    load = np.maximum(depth, 0)
    near = np.clip(1-np.linalg.norm(p[:,None]-p[None,:],axis=2)/3.48,0,1)
    near /= near.sum(axis=1, keepdims=True)
    press = _smooth(.33*load+.67*load@near.T,2)
    pad = _ease((press+.065)/.67)*(.70+.30*_ease(press/1.72))
    x,y = t.T
    vx,vy = np.gradient(x)[:,None],np.gradient(y)[:,None]
    lag = np.zeros_like(vx)
    for k in range(1,len(x)):
        lag[k] = np.clip(.88*lag[k-1]-1.05*(x[k]-x[k-1]),-3.85,3.85)
    dx = _smooth((lag-.58*np.tanh(1.45*vx))*pad,1)*strength[:,None]
    dy = _smooth((-1.08*np.tanh(vy*2.65)+np.sign(p[:,1])*np.minimum(.55,.12*press))*pad,2)*strength[:,None]
    for _ in range(2):
        dx = .49*dx+.51*dx@near.T
        dy = .62*dy+.38*dy@near.T
    return dx,dy


def minimum_relief(anchors, travel, rest_vertices, dx, dy, surface_z, margin=.045):
    """Query the tooth/gum envelope in brush-local millimetres for every bent shaft.
    anchors [B,3] includes root Z. Each vertex cloud is relative to its root.
    surface_z(X,Y) returns the first obstacle Z along +Z, beyond reach for a miss.
    """
    a = _array(anchors,"roots")
    t = _array(travel,"XYZ travel")
    x,y = _array(dx,"dx"),_array(dy,"dy")
    if a.ndim != 2 or t.ndim != 2 or a.shape[1]!=3 or t.shape[1]!=3:
        raise ValueError("Expected XYZ arrays")
    if x.shape != (len(t),len(a)) or y.shape != x.shape or len(rest_vertices)!=len(a):
        raise ValueError("Motion and geometry must share the same bristle order")
    if not np.isfinite(margin) or margin < 0:
        raise ValueError("Invalid clearance")
    result = np.full(x.shape,-np.inf)
    for j,mesh in enumerate(rest_vertices):
        v = _array(mesh,"rest mesh")
        if v.ndim!=2 or v.shape[1]!=3 or not len(v) or v[:,2].max()<=0:
            raise ValueError("Expected a root-relative mesh with positive height")
        origin = t + a[j]
        length = v[:,2].max()
        for start in range(0,len(v),256):
            xyz = v[start:start+256]
            w = weight(xyz[:,2]/length)
            u = origin[:,0,None]+xyz[:,0]+x[:,j,None]*w
            h = origin[:,1,None]+xyz[:,1]+y[:,j,None]*w
            obstacle = _array(surface_z(u,h),"envelope")
            if obstacle.shape != u.shape:
                raise ValueError("Surface query shape mismatch")
            need = origin[:,2,None]+xyz[:,2]+margin-obstacle
            fixed = w<=1e-8
            if (need[:,fixed]>0).any():
                raise ValueError("Root crosses surface. Reposition head.")
            if (~fixed).any():
                result[:,j] = np.maximum(result[:,j], (need[:,~fixed]/w[~fixed]).max(axis=1))
    return result


def mesh_hits(bristles, targets):
    """Inside Blender, check visible evaluated geometry after setting each frame."""
    import bpy
    from mathutils.bvhtree import BVHTree
    if not bristles or not targets:
        raise ValueError("Supply both bristles and contact surfaces")
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    def tree(obj):
        ref = obj.evaluated_get(dg)
        mesh = ref.to_mesh()
        try:
            if mesh is None or not len(mesh.polygons):
                raise ValueError("Empty contact geometry: "+obj.name)
            mesh.calc_loop_triangles()
            mat = ref.matrix_world.copy()
            return BVHTree.FromPolygons([mat @ v.co for v in mesh.vertices],
                                        [tuple(p.vertices) for p in mesh.loop_triangles],
                                        all_triangles=True)
        finally:
            ref.to_mesh_clear()
    obstacles = [(obj.name,tree(obj)) for obj in targets]
    rows = []
    for obj in bristles:
        tip = tree(obj)
        for name,obstacle in obstacles:
            if tip.overlap(obstacle):
                rows.append((obj.name,name))
    return rows



def support(dx,dy,minimum):
    """Given the signed axial relief needed AFTER lateral bending, return dz and a proximity mask."""
    x,y,z = [_array(a,"support") for a in (dx,dy,minimum)]
    if z.ndim != 2 or not z.size or x.shape != z.shape or y.shape != z.shape:
        raise ValueError("Expected equally sized frame by bristle arrays")
    dz = np.maximum(.060*(x**2+y**2),z)
    for k in (1,2,3):
        dz[k:] = np.maximum(dz[k:],dz[:-k]-.48*k)
        dz[:-k] = np.maximum(dz[:-k],dz[k:]-.48*k)
    dz = np.maximum(dz,_smooth(dz,2)*.967)
    return dz, z >= dz-.095


def inspect_motion(dx,dy,dz,minimum,contact,rest):
    """Check support and released frames. Mesh intersections must be checked separately."""
    a,b,c,z = [_array(v,"motion") for v in (dx,dy,dz,minimum)]
    q = np.asarray(contact,dtype=bool)
    r = np.asarray(rest,dtype=bool)
    if a.ndim != 2 or any(v.shape != a.shape for v in (b,c,z,q)) or r.shape != (len(a),):
        raise ValueError("Inconsistent motion or masks")
    if not q.any():
        raise ValueError("No surface engagement")
    if np.any(c+1e-6 < z) or np.any(c < 0):
        raise ValueError("Surface clearance failed")
    if r.any() and (q[r].any() or max(abs(v[r]).max() for v in (a,b,c)) > .01):
        raise ValueError("Motion or contact after release")
    return {"contact_samples": int(q.sum()), "rest_frames": int(r.sum()),
            "bend_mm_p50_p90": np.percentile(np.hypot(a,b)[q],[50,90]).tolist()}


def check_release(hits,frames):
    """hits must be actual tip/particle tests, not the proximity mask from support."""
    hits = np.asarray(hits,dtype=bool)
    f = np.asarray(frames)
    if hits.ndim != 2 or f.shape != (hits.shape[1],) or f.dtype.kind not in "iu":
        raise ValueError("Expected boolean hit table and one integer frame per particle")
    if (f < -1).any() or (f >= len(hits)).any():
        raise ValueError("Release frame out of range")
    cols = np.flatnonzero(f >= 0)
    if not hits[f[cols],cols].all():
        raise ValueError("Release without bristle contact")
    return len(cols)


def self_test():
    frames = np.arange(96)
    anchors = [[0,-1],[0,0],[0,1],[12,1]]
    travel = np.column_stack((3*np.sin(frames*.4),np.zeros(96)))
    active = _ease((frames-8)/9)*_ease((80-frames)/9)
    load = active[:,None]*np.array([1.8,1.4,1,0])
    dx,dy = bend(anchors,travel,load,active)
    minimum = np.where(load>0,load,-5)
    dz,near = support(dx,dy,minimum)
    test_grid = minimum_relief([[0,0,0]],np.zeros((2,3)),[[[0,0,0],[0,0,10]]],
                               np.zeros((2,1)),np.zeros((2,1)),lambda u,v: np.full_like(u,9))
    if not np.allclose(test_grid,1.045):
        raise RuntimeError("Axial support failed")
    report = inspect_motion(dx,dy,dz,minimum,near,frames>=88)
    if not (dx[:,0].min() < -1 and dx[:,0].max() > 1 and weight(0)==0 and weight(1)==1):
        raise RuntimeError("Root, tip or reversal failed")
    if check_release([[False,False],[True,False]],[1,-1]) != 1:
        raise RuntimeError("Unexpected particle count")
    try:
        check_release([[False],[True]],[0])
    except ValueError:
        pass
    else:
        raise RuntimeError("False release accepted")
    print(PROFILE,"self-test passed",report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test",action="store_true",required=True)
    parser.parse_args()
    self_test()
