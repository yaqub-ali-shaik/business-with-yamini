"""EMI reel v3: a Hyderabad mobile phone shop in the street's hero bay (same footprint as props_pp.kirana)."""
import bpy, math, os, random
import scene as S
from auto import mat_simple, rounded_box
from props import img_mat, quad, UI
from props_pp import UVBatch


def mobile_shop(H, seed=5):
    rnd = random.Random(seed)
    x, w, yf = H["x"], H["w"], H["yf"]
    in_ = lambda d: yf + d
    root = bpy.data.objects.new("mshop", None); bpy.context.scene.collection.objects.link(root)
    BT = S.Batch("mshop_build")
    floor = mat_simple("mfloor", (0.85, 0.85, 0.83), rough=0.18, coat=0.4)
    wallp = S.pbr("white_plaster_rough_02", scale=0.8, paint=S.srgb((0.96, 0.96, 0.95)), paint_mix=0.8)
    slat = mat_simple("slat", (0.92, 0.92, 0.92), rough=0.4)
    sw = w - 0.7
    FZ = 0.30
    BT.add((sw, 3.2, FZ - 0.16), floor, (x, in_(1.6), 0.16 + (FZ - 0.16) / 2))
    BT.add((sw, 0.12, 3.0), wallp, (x, in_(3.15), 1.6))
    for s in (-1, 1):
        BT.add((0.12, 3.2, 3.0), wallp, (x + s * (sw / 2), in_(1.6), 1.6))
    BT.add((sw, 3.2, 0.1), mat_simple("mceil", (0.95, 0.95, 0.95), rough=0.6), (x, in_(1.6), 3.08))
    tube = mat_simple("mtube", (1, 1, 1), emit=(1, 0.99, 0.97), emit_strength=12.0)
    for k in (0.7, 1.6, 2.5):
        BT.add((1.4, 0.05, 0.04), tube, (x, in_(k), 3.0))
    for e, (lx, ly) in enumerate(((x - 0.8, 1.2), (x + 0.8, 1.2), (x, 2.4))):
        L = bpy.data.lights.new(f"mlight{e}", "AREA"); L.energy = 110; L.size = 1.5; L.color = (1, 0.97, 0.93)
        lo = bpy.data.objects.new(f"mlight{e}", L); bpy.context.scene.collection.objects.link(lo); lo.location = (lx, in_(ly), 2.92)
    boxes = UVBatch("mboxes", img_mat("emi3_boxes", os.path.join(UI, "emi3_boxes.png"), rough=0.35))
    # back wall: slatwall, box shelves either side, a backlit brand panel in the middle
    BT.add((sw - 0.2, 0.03, 2.4), slat, (x, in_(3.08), FZ + 1.4))
    panel_w = 1.1
    quad("brandpanel", panel_w, 2.0, img_mat("nova_wall_m", os.path.join(UI, "nova_wall.png"), rough=0.2, emit=1.4), root,
         (x, in_(3.05), FZ + 1.45), (math.pi / 2, 0, math.pi))
    wood = mat_simple("mshelf", (0.95, 0.95, 0.95), rough=0.3, coat=0.3)
    for r in range(5):
        z = FZ + 0.5 + r * 0.45
        for s in (-1, 1):
            x0 = x + s * (panel_w / 2 + 0.1); x1 = x + s * (sw / 2 - 0.15)
            a, b = min(x0, x1), max(x0, x1)
            BT.add((b - a, 0.3, 0.025), wood, ((a + b) / 2, in_(2.92), z))
            gx = a + 0.03
            while gx < b - 0.12:
                bw = rnd.choice([0.09, 0.1, 0.11]); bh = rnd.uniform(0.15, 0.19)
                for k in range(rnd.choice([1, 2, 3])):
                    boxes.add((bw, 0.045, bh), (gx + bw / 2, in_(2.86 - k * 0.05), z + 0.013 + bh / 2), rnd.randrange(64))
                gx += bw + rnd.uniform(0.02, 0.05)
    # right wall: more box shelves; left wall: the EMI poster
    for r in range(5):
        z = FZ + 0.5 + r * 0.45
        BT.add((0.3, 2.0, 0.025), wood, (x + sw / 2 - 0.2, in_(1.9), z))
        gy = 1.0
        while gy < 2.8:
            bw = rnd.choice([0.09, 0.1, 0.11]); bh = rnd.uniform(0.15, 0.19)
            boxes.add((0.045, bw, bh), (x + sw / 2 - 0.2, in_(gy + bw / 2), z + 0.013 + bh / 2), rnd.randrange(64))
            gy += bw + rnd.uniform(0.02, 0.05)
    quad("emiposter", 0.9, 1.3, img_mat("emi3_poster", os.path.join(UI, "emi3_poster.png"), rough=0.35, emit=0.25), root,
         (x - sw / 2 + 0.07, in_(1.5), FZ + 1.55), (math.pi / 2, 0, math.pi / 2))
    # glass display counter (front at depth 0.15), white laminate frame, phones lying inside
    cx0, cx1 = x - sw / 2 + 0.35, x + sw / 2 - 0.55
    ccx = (cx0 + cx1) / 2; cl = cx1 - cx0
    lam = mat_simple("mlam", (0.93, 0.93, 0.92), rough=0.25, coat=0.4)
    glass = mat_simple("mglass", (0.9, 0.95, 0.96), rough=0.02, transmission=1.0, alpha=0.15)
    velvet = mat_simple("mvelvet", (0.05, 0.05, 0.06), rough=0.9)
    BT.add((cl, 0.6, 0.12), lam, (ccx, in_(0.45), FZ + 0.06))
    BT.add((cl, 0.55, 0.02), velvet, (ccx, in_(0.45), FZ + 0.13))
    BT.add((cl, 0.55, 0.02), velvet, (ccx, in_(0.45), FZ + 0.48))
    BT.add((cl, 0.02, 0.68), glass, (ccx, in_(0.16), FZ + 0.46))
    BT.add((cl, 0.6, 0.02), glass, (ccx, in_(0.45), FZ + 0.80))
    for s in (-1, 1):
        BT.add((0.03, 0.6, 0.7), lam, (ccx + s * cl / 2, in_(0.45), FZ + 0.45))
    BT.add((cl, 0.03, 0.04), lam, (ccx, in_(0.16), FZ + 0.80))
    LED = mat_simple("mled", (1, 1, 1), emit=(1, 0.98, 0.95), emit_strength=6.0)
    BT.add((cl - 0.1, 0.02, 0.01), LED, (ccx, in_(0.2), FZ + 0.78))
    BT.add((cl - 0.1, 0.02, 0.01), LED, (ccx, in_(0.2), FZ + 0.44))
    scr = UVBatch("mphones", img_mat("emi3_screens", os.path.join(UI, "emi3_screens.png"), rough=0.1, emit=0.6))
    for shelf_z in (FZ + 0.15, FZ + 0.50):
        px = cx0 + 0.12
        while px < cx1 - 0.1:
            scr.add((0.072, 0.15, 0.008), (px, in_(0.4), shelf_z + 0.03), rnd.randrange(64), ry=0.0, rz=0.0)
            px += rnd.uniform(0.16, 0.2)
    TOPZ = FZ + 0.81
    BT.build(root); boxes.build(root); scr.build(root)
    pts = {"counter_top": TOPZ, "keeper": (ccx + 0.1, in_(1.05), FZ), "customer": (ccx, yf - 0.48, 0.16), "FZ": FZ, "in": in_,
           "cx0": cx0, "cx1": cx1, "ccx": ccx, "root": root}
    return pts


def counter_props(P):
    """phone box, POS terminal, printed bill, credit card, cash notes on the counter top. Returns dict of objects."""
    from props import notes
    root = P["root"]; TOPZ = P["counter_top"]; in_ = P["in"]; ccx = P["ccx"]
    out = {}
    # phone box (lid with the phone picture on top)
    box = bpy.data.objects.new("pbox", None); bpy.context.scene.collection.objects.link(box)
    rounded_box("pbox.body", (0.095, 0.175, 0.055), 0.004, [mat_simple("pbox_black", (0.02, 0.02, 0.025), rough=0.35, coat=0.4)], box,
                loc=(0, 0, 0.0275))
    quad("pbox.top", 0.093, 0.172, img_mat("pbox_top", os.path.join(UI, "emi_product.png"), rough=0.3, emit=0.15), box, (0, 0, 0.0556), (0, 0, 0))
    box.location = (ccx + 0.24, in_(0.5), TOPZ); box.rotation_euler = (0, 0, math.radians(-12))
    out["box"] = box
    # POS terminal
    pos = bpy.data.objects.new("pos", None); bpy.context.scene.collection.objects.link(pos)
    body = mat_simple("pos_body", (0.06, 0.06, 0.07), rough=0.4, coat=0.3)
    rounded_box("pos.body", (0.085, 0.19, 0.045), 0.012, [body], pos, loc=(0, 0, 0.0225))
    quad("pos.screen", 0.066, 0.05, img_mat("emi3_pos", os.path.join(UI, "emi3_pos.png"), rough=0.1, emit=1.2), pos, (0, 0.05, 0.0456), (0, 0, 0))
    keys = mat_simple("pos_keys", (0.75, 0.75, 0.78), rough=0.4)
    for r in range(4):
        for c in range(3):
            rounded_box(f"pos.k{r}{c}", (0.016, 0.011, 0.004), 0.002, [keys], pos, loc=(-0.02 + c * 0.02, 0.005 - r * 0.016, 0.046))
    rounded_box("pos.slot", (0.06, 0.006, 0.01), 0.002, [mat_simple("pos_slot", (0.0, 0.0, 0.0), rough=0.9)], pos, loc=(0, -0.093, 0.03))
    pos.location = (ccx - 0.3, in_(0.5), TOPZ); pos.rotation_euler = (0, 0, math.radians(180 + 15))
    out["pos"] = pos
    # credit card: slides into the POS slot (slot faces the customer)
    card = bpy.data.objects.new("card", None); bpy.context.scene.collection.objects.link(card)
    rounded_box("card.body", (0.054, 0.0856, 0.0008), 0.003, [mat_simple("card_edge", (0.8, 0.8, 0.85), rough=0.3, metal=0.5)], card)
    quad("card.face", 0.054, 0.0856, img_mat("card_face", os.path.join(UI, "emi_cardface.png"), rough=0.3), card, (0, 0, 0.00045), (0, 0, math.pi / 2))
    card.parent = pos
    out["card"] = card
    # printed bill
    bm = img_mat("emi3_invoice", os.path.join(UI, "emi3_invoice.png"), rough=0.6)
    bm.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.1
    _mix = bm.node_tree.nodes.new("ShaderNodeMix"); _mix.data_type = "RGBA"; _mix.inputs["Factor"].default_value = 1.0
    _mix.blend_type = "MULTIPLY"; _mix.inputs["B"].default_value = (0.62, 0.62, 0.6, 1)
    _b = bm.node_tree.nodes["Principled BSDF"]; _src = _b.inputs["Base Color"].links[0].from_socket
    bm.node_tree.links.new(_src, _mix.inputs["A"]); bm.node_tree.links.new(_mix.outputs["Result"], _b.inputs["Base Color"])
    bill = quad("bill", 0.08, 0.2, bm, root,
                (ccx + 0.0, in_(0.45), TOPZ + 0.001), (0, 0, math.radians(8)))
    out["bill"] = bill
    # cash notes (for the pay-in-full customer)
    nr, _ = notes("cash", count=8, fan=10.0)
    nr.location = (ccx + 0.46, in_(0.32), TOPZ + 0.001); nr.rotation_euler = (0, 0, math.radians(75))
    out["cash"] = nr
    return out
