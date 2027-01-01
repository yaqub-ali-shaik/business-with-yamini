"""Props for reel 19: tin trunk, passbooks, garlanded photo, year calendar, cash vault. Reusable."""
import bpy, bmesh, math, os, random
from mathutils import Vector
import scene as S
from auto import mat_simple, rounded_box, cylinder
from props import img_mat, quad, UI
from auction import light


def root_at(name, loc=(0, 0, 0), parent=None):
    r = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(r); r.location = loc; r.parent = parent
    return r


def ui(n):
    return os.path.join(UI, "b19_" + n + ".png")


def passbook(name, cover, parent=None, loc=(0, 0, 0), rz=0.0):
    """Closed passbook 105 x 150 mm, 5 mm thick, cover up; origin at the bottom centre."""
    r = root_at(name, loc, parent); r.rotation_euler = (0, 0, rz)
    pg = mat_simple("pb_pages", (0.72, 0.66, 0.52), rough=0.9)
    o = S.box(name + ".p", (0.102, 0.147, 0.0046), pg, (0, 0, 0.0023)); o.parent = r
    quad(name + ".c", 0.105, 0.150, img_mat("m_" + cover, ui(cover), rough=0.55), r, (0, 0, 0.0050), (0, 0, 0))
    return r


def trunk(name, parent=None, loc=(0, 0, 0)):
    """Old painted tin trunk 0.62 x 0.38 x 0.25, front faces -Y, lid hinged at +Y. Returns root, lid (rotate x: 0 shut, -1.8 open)."""
    r = root_at(name, loc, parent); W, D, H, t = 0.62, 0.38, 0.20, 0.006
    tin = S.pbr("green_metal_rust", scale=1.6, tint=(2.2, 3.2, 4.2), rough_mult=0.9)
    edge = mat_simple("trunk_edge", (0.30, 0.31, 0.32), rough=0.4, metal=0.9)

    def B(n, size, m, l, p=r):
        o = S.box(name + n, size, m, l); o.parent = p; return o
    B(".bot", (W, D, t), tin, (0, 0, t / 2))
    for s in (-1, 1):
        B(".sx", (t, D, H), tin, (s * (W - t) / 2, 0, H / 2)); B(".sy", (W, t, H), tin, (0, s * (D - t) / 2, H / 2))
        for q in (-1, 1):
            B(".cor", (0.022, 0.022, H + 0.002), edge, (s * (W / 2 - 0.009), q * (D / 2 - 0.009), H / 2))
    lid = root_at(name + ".lid", (0, D / 2, H), r); h = 0.05
    B(".lt", (W + 0.012, D + 0.012, t), tin, (0, -D / 2, h), lid)
    for s in (-1, 1):
        B(".lx", (t, D + 0.012, h), tin, (s * (W / 2 + 0.003), -D / 2, h / 2), lid)
        B(".ly", (W + 0.012, t, h), tin, (0, -D / 2 + s * (D / 2 + 0.003), h / 2), lid)
    B(".rim", (W + 0.016, D + 0.016, 0.008), edge, (0, -D / 2, 0.004), lid) if False else None
    for x in (-0.17, 0.17):
        B(".hasp", (0.035, 0.006, 0.05), edge, (x, -D - 0.009, 0.012), lid)
    B(".hdl", (0.10, 0.012, 0.018), edge, (0, -D / 2 - 0.008, 0.11))
    # folded clothes fill the bottom
    cl = mat_simple("cloth_maroon", (0.26, 0.035, 0.05), rough=1.0, bump=0.5, bump_scale=300)
    cw = mat_simple("cloth_white", (0.62, 0.58, 0.48), rough=1.0, bump=0.5, bump_scale=300)
    rounded_box(name + ".c1", (0.58, 0.34, 0.07), 0.025, [cl], r, loc=(0, 0, 0.045)); rounded_box(name + ".c2", (0.30, 0.31, 0.035), 0.016, [cw], r, loc=(-0.13, 0, 0.096))
    return r, lid, 0.114     # height of the white cloth top


def cash_print(name, px, py, voff):
    """Bundles in a mesh without UVs: printed note on top faces (one per grid cell px x py), paper edges on the sides."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.8
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / px, 1 / py, 1); mp.inputs["Location"].default_value = (0.5, voff, 0)
    L.new(tc.outputs["Object"], mp.inputs[0]); t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(ui("note"), check_existing=True); L.new(mp.outputs[0], t.inputs[0])
    w = N.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.bands_direction = "Z"; w.inputs["Scale"].default_value = 26; w.inputs["Distortion"].default_value = 0.6; L.new(tc.outputs["Object"], w.inputs["Vector"])
    r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (0.20, 0.22, 0.17, 1); r.color_ramp.elements[1].color = (0.42, 0.43, 0.35, 1); L.new(w.outputs["Fac"], r.inputs[0])
    g = N.new("ShaderNodeNewGeometry"); z = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Normal"], z.inputs[0]); c = N.new("ShaderNodeMath"); c.operation = "GREATER_THAN"; c.inputs[1].default_value = 0.5; L.new(z.outputs[2], c.inputs[0])
    x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; L.new(c.outputs[0], x.inputs["Factor"]); L.new(r.outputs[0], x.inputs["A"]); L.new(t.outputs[0], x.inputs["B"]); L.new(x.outputs["Result"], b.inputs["Base Color"])
    return m


def photo_frame(name, parent, loc, garland=True):
    """Framed portrait (faces +Y) with a marigold garland."""
    r = root_at(name, loc, parent); r.rotation_euler = (0, 0, math.pi)       # local front is -Y
    w, h = 0.36, 0.45
    o = S.box(name + ".fr", (w + 0.05, 0.025, h + 0.05), mat_simple("photo_wood", (0.20, 0.10, 0.05), rough=0.35, coat=0.5), (0, 0, 0)); o.parent = r
    quad(name + ".im", w, h, img_mat("m_father", ui("father"), rough=0.35), r, (0, -0.0135, 0), (math.pi / 2, 0, 0))
    if garland:
        rnd = random.Random(2); pts = []
        n = 58
        for i in range(n + 1):
            u = i / n * 2 - 1                                               # drape: down one side, across below the face, up the other
            x = 0.205 * (1 - abs(u) ** 9 * 0.0) * math.sin(u * math.pi / 2)
            z = 0.25 - 0.47 * (1 - abs(math.sin(u * math.pi / 2)) ** 3.2)
            pts.append((x, z))
        for k, col in enumerate(((0.95, 0.30, 0.01), (0.98, 0.62, 0.03))):
            bm = bmesh.new()
            # even spacing along the curve
            acc, last, c = 0.0, pts[0], 0
            for i in range(1, len(pts)):
                a, b = pts[i - 1], pts[i]; seg = math.dist(a, b); m_ = max(1, int(seg / 0.004))
                for j in range(m_):
                    p = (a[0] + (b[0] - a[0]) * j / m_, a[1] + (b[1] - a[1]) * j / m_)
                    if math.dist(p, last) >= 0.021:
                        last = p; c += 1
                        if (c // 3) % 2 == k:
                            from mathutils import Matrix
                            bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.0165 + rnd.random() * 0.002, matrix=Matrix.Translation((p[0], -0.030, p[1])))
            for v in bm.verts:
                v.co += Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * 0.0022
            me = bpy.data.meshes.new(name + f".g{k}"); bm.to_mesh(me); bm.free(); me.materials.append(mat_simple(f"marigold{k}", col, rough=0.85))
            g = bpy.data.objects.new(name + f".g{k}", me); bpy.context.scene.collection.objects.link(g); g.parent = r
    return r


def year_calendar(parent, loc, years):
    """Tear-off calendar facing +Y. Returns {year: page object}; each page can fall."""
    r = root_at("ycal", loc, parent); r.rotation_euler = (0, 0, math.pi)
    b = S.box("ycal.bar", (0.35, 0.03, 0.03), mat_simple("ycal_bar", (0.05, 0.05, 0.06), rough=0.4), (0, -0.004, 0.222)); b.parent = r
    P = {}
    for i, y in enumerate(years):
        P[y] = quad(f"ycal.{y}", 0.33, 0.403, img_mat(f"m_y{y}", ui(f"y{y}"), rough=0.7), r, (0, -0.004 - 0.0006 * (len(years) - i), 0), (math.pi / 2, 0, 0))
    return P


def vault(origin):
    """Strong room full of cash pallets; round door in the front wall (y = 0). Returns dict."""
    ox, oy = origin; root = root_at("vault", (ox, oy, 0))
    steel = mat_simple("v_steel", (0.33, 0.35, 0.38), rough=0.38, metal=0.75); dark = mat_simple("v_dark", (0.12, 0.13, 0.15), rough=0.5, metal=0.5)
    wall = mat_simple("v_wall", (0.30, 0.32, 0.35), rough=0.7); brass = mat_simple("v_brass", (0.80, 0.58, 0.24), rough=0.25, metal=1.0)

    def B(n, size, m, l, p=root):
        o = S.box("v." + n, size, m, l); o.parent = p; return o
    W, L, H = 11.0, 26.0, 4.6
    B("floor", (W + 14, L + 16, 0.1), S.pbr("concrete_pavement", scale=0.5, tint=(0.75, 0.78, 0.85)), (0, L / 2 - 8, -0.05))
    B("ceil", (W, L, 0.1), dark, (0, L / 2, H + 0.05)); B("back", (W, 0.1, H), wall, (0, L, H / 2))
    for s in (-1, 1):
        B("side", (0.1, L, H), wall, (s * W / 2, L / 2, H / 2))
        B("fr", (6.8, 0.5, 6.0), wall, (s * (3.4 + 1.2), -0.25, 3.0))                    # opening 2.4 wide, 0.1..2.5 high
        for k in range(12):
            B("rib", (0.12, 0.16, H), steel, (s * (W / 2 - 0.1), 1.0 + k * 2.2, H / 2))
    B("top", (2.4, 0.5, 3.5), wall, (0, -0.25, 4.25))
    # round frame ring + door
    bpy.ops.mesh.primitive_torus_add(major_radius=1.78, minor_radius=0.13, major_segments=72, location=(0, 0, 0), rotation=(math.pi / 2, 0, 0))
    ring = bpy.context.object; ring.data.materials.append(steel); ring.parent = root; ring.location = (0, -0.52, 1.62); bpy.ops.object.shade_smooth()
    hinge = root_at("v.hinge", (1.85, -0.62, 1.62), root)
    D = root_at("v.door", (-1.85, 0, 0), hinge)
    cylinder("v.d1", 1.72, 0.32, [steel], D, loc=(0, -0.10, 0), rot=(math.pi / 2, 0, 0), segs=72)
    cylinder("v.d2", 1.42, 0.10, [dark], D, loc=(0, -0.30, 0), rot=(math.pi / 2, 0, 0), segs=72)
    for k in range(16):
        a = k * math.pi / 8; cylinder("v.bolt", 0.055, 0.06, [brass], D, loc=(1.57 * math.cos(a), -0.28, 1.57 * math.sin(a)), rot=(math.pi / 2, 0, 0), segs=20)
    wheel = root_at("v.wheel", (0, -0.50, 0), D)
    cylinder("v.hub", 0.11, 0.30, [brass], wheel, loc=(0, 0.04, 0), rot=(math.pi / 2, 0, 0), segs=32)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.52, minor_radius=0.035, major_segments=48, rotation=(math.pi / 2, 0, 0)); w = bpy.context.object
    w.data.materials.append(brass); w.parent = wheel; w.location = (0, 0, 0); bpy.ops.object.shade_smooth()
    for k in range(3):
        cylinder("v.spoke", 0.026, 1.04, [brass], wheel, loc=(0, 0, 0), rot=(0, k * math.pi / 3, 0), segs=16)
    # one pallet mesh, many linked copies
    cash = [cash_print('v_cashA', 0.236, 0.171, 0.0)] * 3; loose = cash_print('v_cashB', 0.236, 0.171, 0.5)
    band = mat_simple("paper_band", (0.55, 0.40, 0.22), rough=0.8); wood = mat_simple("v_pallet", (0.32, 0.20, 0.11), rough=0.9)
    rnd = random.Random(4); BT = S.Batch("palletmesh"); nx, ny, nz = 5, 6, 14; a, b, c = 0.23, 0.165, 0.085
    for x in (-0.5, 0, 0.5):
        BT.add((0.1, 1.05, 0.12), wood, (x, 0, 0.06))
    BT.add((1.22, 1.05, 0.025), wood, (0, 0, 0.13))
    for k in range(nz):
        for i in range(nx):
            for j in range(ny):
                if 0 < i < nx - 1 and 0 < j < ny - 1 and k < nz - 1:
                    continue
                p = ((i - (nx - 1) / 2) * (a + 0.006), (j - (ny - 1) / 2) * (b + 0.006), 0.145 + (k + 0.5) * (c + 0.002))
                BT.add((a, b, c), cash[rnd.randrange(3)], p); BT.add((0.036, b + 0.003, c + 0.003), band, p)
    first = BT.build(root); top = 0.145 + nz * (c + 0.002); spots = []
    for r_ in range(13):
        for x in (-4.1, -2.75, -1.4, 1.4, 2.75, 4.1):
            spots.append((x, 2.6 + r_ * 1.75))
    first.location = (*spots[0], 0)
    for s in spots[1:]:
        o = bpy.data.objects.new("pallet", first.data); bpy.context.scene.collection.objects.link(o); o.parent = root; o.location = (*s, 0)
        if s[1] > 6.0:
            o2 = bpy.data.objects.new("pallet", first.data); bpy.context.scene.collection.objects.link(o2); o2.parent = root; o2.location = (*s, top)      # stacked two high further in
    # loose bundles that land on the first pallet on the right of the aisle
    drop = []
    for k in range(6):
        g = S.Batch(f"vdrop{k}"); g.add((a, b, c), loose, (0, 0, 0)); g.add((0.036, b + 0.003, c + 0.003), band, (0, 0, 0)); o = g.build(root)
        slot = Vector((1.4 + ((k % 3) - 1) * (a + 0.006), 2.6 - 0.17 + (k // 3) * (b + 0.006), top + c / 2)); o.location = slot; drop.append((o, slot))
    tube = mat_simple("v_tube", (1, 1, 1), emit=(0.92, 0.96, 1.0), emit_strength=6.0)
    for k in range(6):
        B("tube", (0.22, 2.4, 0.03), tube, (0, 2.0 + k * 4.2, H - 0.02))
        light(f"v_l{k}", "AREA", (0, 2.0 + k * 4.2, H - 0.12), 260, size=2.6, col=(0.95, 0.97, 1.0), parent=root)
    k_ = light("v_out", "AREA", (-2.4, -6.0, 4.6), 420, size=2.5, col=(1.0, 0.93, 0.84), parent=root); S.aim(k_, (0, -0.5, 1.5))
    return {"root": root, "O": Vector((ox, oy, 0)), "hinge": hinge, "wheel": wheel, "drop": drop, "top": top}
