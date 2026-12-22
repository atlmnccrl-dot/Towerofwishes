# ink.py: Blender lights a model, then this turns the light into pixel art: every material has a hand-
# picked ramp of colours, light picks the step, metal catches bands, edges are inked, and the back
# light draws a thin bright line along the figure's upper contour.
import math, os, sys, tempfile
import numpy as np
from PIL import Image
import bpy

def hx(s): s = s.lstrip('#'); return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
def ramp(*c): return np.array([hx(x) for x in c], float)
# dark to light, with the hue turning toward violet in the shade and toward the light in the lit part
RAMPS = dict(
    skin=ramp('#3a1a30', '#6e3038', '#a5533f', '#d18458', '#efb27e', '#ffd9ac'),
    skindeep=ramp('#22122a', '#43202f', '#6d3a38', '#965a45', '#bd7d58', '#e2a87a'),
    skinlilac=ramp('#241a3c', '#3f2f5e', '#5f4b84', '#8570a8', '#ad9acb', '#dccff0'),
    black=ramp('#07060f', '#0e0c1b', '#181528', '#262139', '#39324f', '#575073'),
    hairblack=ramp('#080713', '#110f22', '#1c1a35', '#2b2b52', '#424a7c', '#7488b8'),
    hairwhite=ramp('#2f2a52', '#575083', '#8a83b4', '#b9b6da', '#e2e2f4', '#ffffff'),
    hairviolet=ramp('#120a28', '#22123f', '#3a2164', '#58368c', '#8258b8', '#b993e6'),
    hairgrey=ramp('#1b1824', '#322e3c', '#524d5a', '#7a7580', '#a9a5ab', '#dcd9da'),
    hairbrown=ramp('#170b14', '#2b151c', '#472524', '#6b3b2c', '#965d3d', '#c98f5e'),
    night=ramp('#090816', '#131125', '#1f1c38', '#2f2b50', '#46426e', '#6d6a99'),
    navy=ramp('#0a0c22', '#121839', '#1c2857', '#2a3f7d', '#4061a8', '#6d95d6'),
    violet=ramp('#120a26', '#211240', '#36205f', '#523387', '#7850b3', '#a883dc'),
    crimson=ramp('#1f0618', '#420a26', '#761231', '#ad1c3c', '#de3850', '#ff7a70'),
    wine=ramp('#17071a', '#2d0d26', '#4b1531', '#6e2140', '#963754', '#c25f72'),
    teal=ramp('#06121f', '#0a2333', '#0f3b4c', '#1b5d6b', '#35878d', '#6ebfb6'),
    bone=ramp('#2b2240', '#51446a', '#84749a', '#b8a9bd', '#e2d7d8', '#fffaf0'),
    leather=ramp('#130a14', '#24121b', '#3d2022', '#5e352b', '#865139', '#b87f55'),
    tan=ramp('#23131f', '#432530', '#6b4038', '#956247', '#c08d63', '#e8c08e'),
    steel=ramp('#12142b', '#252b4a', '#465273', '#7889a6', '#b3c4d6', '#f4fbff'),
    blade=ramp('#2b3358', '#5a6a94', '#93a8c8', '#c6d8ea', '#ecf6ff', '#ffffff'),
    iron=ramp('#0d0e1e', '#1b1d34', '#30344f', '#4c5271', '#737c99', '#b0bbcf'),
    blackiron=ramp('#08070f', '#11101d', '#1d1b2e', '#2e2b45', '#4b4868', '#827f9f'),
    gold=ramp('#2a1020', '#582522', '#93501f', '#cf8a29', '#f6c651', '#fff3b0'),
    bronze=ramp('#1e0f1c', '#3b1f24', '#66392b', '#95603a', '#c4914f', '#edcb87'),
    furwhite=ramp('#2a2446', '#4a4270', '#7670a0', '#a7a3cc', '#d5d4ee', '#ffffff'),
    furbrown=ramp('#170c16', '#2d191f', '#4c2e2a', '#74503d', '#a17a59', '#d1ab81'),
    wood=ramp('#160b14', '#2c161a', '#4a2820', '#6f4129', '#9a6339', '#c99256'),
    eyewhite=ramp('#8d86ad', '#b8b2cf', '#d8d5e6', '#efeff7', '#ffffff', '#ffffff'),
    eyedark=ramp('#0a0614', '#0a0614', '#120b20', '#1a1230', '#1a1230', '#241a3c'),
    lip=ramp('#3a1a30', '#5c2434', '#85383c', '#a5533f', '#b8644c', '#c67658'),
    skinbrown=ramp('#26121f', '#4a2429', '#74402f', '#9d6040', '#c4845a', '#e8b487'),
    skindead=ramp('#141a26', '#24343c', '#3d5454', '#5d7a72', '#87a596', '#bcd4bf'),
    olive=ramp('#0f0f14', '#1e1f1e', '#343628', '#525238', '#77734d', '#a69f6d'),
    green=ramp('#081014', '#0f2021', '#1b382f', '#2f573f', '#4e7f55', '#84ae76'),
    sea=ramp('#0a1620', '#122c34', '#1f4a4c', '#356f68', '#5b9a88', '#98cbb1'),
    rust=ramp('#180b14', '#331720', '#5a2923', '#8a4527', '#b96a35', '#e09c5c'),
    ash=ramp('#121019', '#24212e', '#3d3948', '#5e5966', '#898390', '#c0bac2'),
    mail=ramp('#10101c', '#1f2032', '#363a50', '#565d76', '#8089a1', '#bcc6d6'),
    fur=ramp('#120e12', '#262020', '#433a33', '#665a4a', '#8f8066', '#bfae8c'),
    void=ramp('#030208', '#030208', '#05030c', '#080512', '#0c0818', '#120c22'),
)
# lights that shine by themselves: outer to core
GLOWS = dict(gred=ramp('#a81c40', '#dc3050', '#ff5a6a', '#ffb0a8', '#fff2ea'), gcyan=ramp('#0e4a78', '#1c8fc4', '#48d4f4', '#a8f6ff', '#f2ffff'),
             ggreen=ramp('#176a4a', '#2aa56c', '#5fe39a', '#b4ffc8', '#f0fff2'),
             ggold=ramp('#c4601a', '#ec9a28', '#ffc440', '#ffe890', '#fffbe0'), gviolet=ramp('#3a1c80', '#6d3cd0', '#a070ff', '#d4b8ff', '#f8f0ff'),
             gwhite=ramp('#5a689a', '#93a8d0', '#c4d8f0', '#e8f4ff', '#ffffff'))
for _k, _v in GLOWS.items():
    for _i in range(5): RAMPS['%s%d' % (_k, _i)] = np.repeat(_v[_i:_i + 1], 6, 0)
METAL = {'steel', 'iron', 'blackiron', 'gold', 'bronze', 'blade', 'rust', 'ash', 'mail'}
HAIR = {'hairviolet', 'hairgrey', 'hairblack', 'hairwhite', 'hairbrown'}
SKIN = {'skinbrown', 'skindead', 'skin', 'skindeep', 'skinlilac'}
FINE = {'eyewhite': 2.2, 'eyedark': 2.6, 'gold': 1.5, 'steel': 1.3, 'blade': 2.0, 'lip': 1.4}          # small things that must survive the shrinking
BIAS = {'eyedark': 0, 'eyewhite': 0.25}
MATS = list(RAMPS)
MID = {m: i + 1 for i, m in enumerate(MATS)}
def is_glow(m): return m[:-1] in GLOWS

KEY = np.array([0.50, -0.62, 0.72]); KEY /= np.linalg.norm(KEY)
RIM = np.array([-0.62, 0.50, 0.62]); RIM /= np.linalg.norm(RIM)

_ready = {}
def setup(spp):
    if _ready: return
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'
    c = sc.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = False; c.use_denoising = False; c.max_bounces = 2; c.diffuse_bounces = 1
    c.pixel_filter_type = 'BOX'; c.filter_width = 0.01; sc.render.film_transparent = True
    threads = int(os.environ.get('ATELIER_THREADS', '0'))
    if threads: sc.render.threads_mode = 'FIXED'; sc.render.threads = threads
    sc.render.use_persistent_data = False
    vl = sc.view_layers[0]
    for p in ('use_pass_z', 'use_pass_normal', 'use_pass_object_index', 'use_pass_material_index'): setattr(vl, p, True)
    for g in ('key', 'rim', 'sky'): vl.lightgroups.add(name=g)
    def sun(name, d, e, ang):
        L = bpy.data.lights.new(name, 'SUN'); L.energy = e; L.angle = math.radians(ang); o = bpy.data.objects.new(name, L); sc.collection.objects.link(o)
        from mathutils import Vector
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(d).to_track_quat('Z', 'Y'); o.lightgroup = name
    sun('key', KEY, math.pi, 7); sun('rim', RIM, math.pi, 3)
    w = bpy.data.worlds.new('w'); sc.world = w; w.lightgroup = 'sky'; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1) if 'Background' in w.node_tree.nodes else None
    w.light_settings.distance = 60
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
    mats = {}
    for m in MATS:
        b = bpy.data.materials.new(m); b.pass_index = MID[m]; b.use_nodes = True; nt = b.node_tree; nt.nodes.clear()
        d = nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (0.8, 0.8, 0.8, 1); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(d.outputs[0], o.inputs[0]); mats[m] = b
    im = sc.render.image_settings
    if hasattr(im, 'media_type'): im.media_type = 'MULTI_LAYER_IMAGE'
    im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'
    _ready.update(sc=sc, cam=co, mats=mats)

ELEV = 9.0                                     # the camera looks a little down
def project(p, k, ox, gy):
    e = math.radians(ELEV); return (ox + p[0] * k, gy - (p[2] * math.cos(e) + p[1] * math.sin(e)) * k)

def light(model, W, H, ox, gy, k, ss=3, spp=4):
    """renders the passes: W x H art pixels, the ground point at (ox, gy), k art pixels to a unit"""
    import OpenEXR
    setup(spp); sc = _ready['sc']; objs = []
    pid = 0; groups = {}
    for p in model.parts:
        if not p.get('same'):
            pid += 1
        gid = pid
        if p['group'] is not None: gid = groups.setdefault(p['group'], pid)
        me = bpy.data.meshes.new('m'); me.from_pydata(p['v'].tolist(), [], [list(f) for f in p['f']])
        ms = p['mat'] if isinstance(p['mat'], list) else [p['mat']] * len(p['f'])
        uniq = list(dict.fromkeys(ms)); 
        for m in uniq: me.materials.append(_ready['mats'][m])
        me.polygons.foreach_set('material_index', [uniq.index(m) for m in ms]); me.polygons.foreach_set('use_smooth', [True] * len(ms))
        o = bpy.data.objects.new('o', me); o.pass_index = gid
        if not p['shadow'] or is_glow(ms[0]): o.visible_shadow = False; o.visible_diffuse = False
        sc.collection.objects.link(o); objs.append((o, me))
    sc.render.resolution_x = W * ss; sc.render.resolution_y = H * ss; sc.render.resolution_percentage = 100
    cam = _ready['cam']; cam.data.ortho_scale = max(W, H) / k; cam.data.clip_end = 5000
    e = math.radians(ELEV); D = 1500
    cx = (W / 2 - ox) / k; up = (gy - H / 2) / k                       # the picture's middle, in units
    c = np.array([cx, 0, 0]) + np.array([0, math.sin(e), math.cos(e)]) * up + np.array([0, -math.cos(e), math.sin(e)]) * D
    cam.location = c; cam.rotation_euler = (math.pi / 2 - e, 0, 0)
    f = tempfile.mktemp(suffix='.exr'); sc.render.filepath = f
    so = os.dup(1); dn = os.open(os.devnull, os.O_WRONLY); os.dup2(dn, 1)
    try: bpy.ops.render.render(write_still=True)
    finally: os.dup2(so, 1); os.close(dn); os.close(so)
    for o, me in objs: bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    if not os.path.exists(f) and os.path.exists(f + '.exr'): f += '.exr'
    P = {}
    with OpenEXR.File(f, separate_channels=True) as x:
        for part in x.parts:
            for n, ch in part.channels.items(): P[n.replace('ViewLayer.', '')] = np.asarray(ch.pixels, np.float32)
    os.remove(f); return P

def pick(P, *names):
    for n in names:
        for k in P:
            if k.lower() == n.lower(): return P[k]
    raise KeyError('%s not in %s' % (names, sorted(P)))

BAYER = np.array([[0, 2], [3, 1]]) / 4 - 0.375
def ink(P, W, H, ss, rimcol='#ff9db0', rimcol2='#ffe3d0', outline=True, contrast=1.0, rimk=1.0, lines=True):
    oid = np.rint(pick(P, 'Object Index.X', 'IndexOB.X')).astype(int); mid = np.rint(pick(P, 'Material Index.X', 'IndexMA.X')).astype(int)
    z = pick(P, 'Depth.Z', 'Depth.V', 'Z.V'); N = np.stack([pick(P, 'Normal.' + c) for c in 'XYZ'], -1)
    g = lambda n: pick(P, 'Combined_%s.R' % n)
    key, rim, sky = g('key') / 0.8, g('rim') / 0.8, g('sky') / 0.8
    HH, WW = W and H * ss, W * ss
    blk = lambda a: a.reshape(H, ss, W, ss, *a.shape[2:]).swapaxes(1, 2).reshape(H, W, ss * ss, *a.shape[2:])
    m, o, z, N, key, rim, sky = map(blk, (mid, oid, z, N, key, rim, sky))
    n = ss * ss; solid = m > 0; glow = np.isin(m, [MID[x] for x in MATS if is_glow(x)])
    cov = solid.sum(-1); alpha = cov >= n * 0.42
    # thin bright things keep their place with less cover
    fine = np.isin(m, [MID[x] for x in ('steel', 'gold', 'blade')]) | glow; alpha |= fine.sum(-1) >= n * 0.3
    # one material and one part for each pixel: the most common, small features weighing more
    wt = np.ones(len(MATS) + 1); wt[0] = 0
    for k_, v_ in FINE.items(): wt[MID[k_]] = v_
    score = np.zeros((H, W, len(MATS) + 1), np.float32)
    ii = np.arange(H)[:, None, None]; jj = np.arange(W)[None, :, None]; np.add.at(score, (np.broadcast_to(ii, m.shape), np.broadcast_to(jj, m.shape), m), wt[m])
    M = score.argmax(-1); sel = (m == M[..., None]) & solid; cnt = np.maximum(sel.sum(-1), 1)
    avg = lambda a: (a * sel).sum(-1) / cnt
    k_, r_, s_ = avg(key), avg(rim), avg(sky); nn = np.stack([avg(N[..., i]) for i in range(3)], -1); nn /= np.maximum(np.linalg.norm(nn, axis=-1, keepdims=True), 1e-6)
    zz = np.where(sel, z, 1e9).min(-1); zz[~alpha] = 1e9
    oo = np.where(sel, o, 0).max(-1); oo[~alpha] = 0
    view = np.array([0, -math.cos(math.radians(ELEV)), math.sin(math.radians(ELEV))])
    v = 0.06 + 0.62 * k_.clip(0, 1.1) + 0.42 * s_.clip(0, 1) ** 1.35 * (0.55 + 0.45 * nn[..., 2].clip(-1, 1) * 0.5 + 0.22)
    out = np.zeros((H, W, 4), np.uint8); idx = np.zeros((H, W), int)
    h = KEY + view; h = h / np.linalg.norm(h); spec = (nn @ h).clip(0, 1)
    for name in np.unique(M[alpha]):
        if name == 0: continue
        nm = MATS[name - 1]; q = alpha & (M == name)
        x = v[q].copy()
        if nm in METAL:                          # polished: dark belly, bright band, hot spot
            refl = nn[q][:, 2] * 0.55 + nn[q][:, 0] * 0.3; x = 0.10 + x * 0.62 + 0.26 * np.sin(refl * 5.2 + 0.4) * (0.35 + 0.65 * k_[q].clip(0, 1)) + 0.75 * spec[q] ** 22 * k_[q].clip(0, 1)
        elif nm in HAIR: x = x * 0.80 + 0.55 * spec[q] ** 14 * k_[q].clip(0, 1)
        elif nm in SKIN: x = x * 0.92 + 0.10
        elif nm in ('leather',): x = x * 0.92 + 0.30 * spec[q] ** 18 * k_[q].clip(0, 1)
        x = (x - 0.5) * contrast + 0.5 + BIAS.get(nm, 0)
        idx[q] = np.clip(np.floor(x * 6.0), 0, 5)
    # a lone pixel of another step is noise, not shading: it takes its neighbours' step
    for _ in range(2):
        nb = np.stack([np.roll(idx, d, (0, 1)) for d in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1))]); ok = np.stack([np.roll(M, d, (0, 1)) == M for d in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1))])
        same = ((nb == idx) & ok).sum(0); med = np.median(np.where(ok, nb, idx), 0).round().astype(int); q = alpha & (same <= 2) & (ok.sum(0) >= 5); idx = np.where(q, med, idx)
    # ink: where a part passes in front of another, the one behind darkens
    isg = np.zeros((H, W), bool)
    for x_ in GLOWS:
        for i in range(5): isg |= alpha & (M == MID['%s%d' % (x_, i)])
    if lines:
        dark = np.zeros((H, W), int)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            z2 = np.roll(zz, (-dy, -dx), (0, 1)); o2 = np.roll(oo, (-dy, -dx), (0, 1)); g2 = np.roll(isg, (-dy, -dx), (0, 1))
            behind = alpha & (o2 > 0) & ~g2 & (o2 != oo) & (zz > z2 + 0.6)
            deep = behind & (zz > z2 + 3.5); dark = np.maximum(dark, behind * 1 + deep * 1)
            same = alpha & (o2 == oo) & (zz > z2 + 4); dark = np.maximum(dark, same * 1)
        idx = np.where(dark > 0, np.maximum(idx - dark, 0), idx)
    # the contour: lit from behind above, ink below
    empty = ~alpha; e = lambda dy, dx: np.roll(empty, (-dy, -dx), (0, 1))
    edge = alpha & (e(0, 1) | e(0, -1) | e(1, 0) | e(-1, 0))
    for name in np.unique(M[alpha]):
        if name == 0: continue
        q = alpha & (M == name); out[q, :3] = RAMPS[MATS[name - 1]][idx[q]]
    rr = r_ * rimk
    sharp = alpha & ~isg & (rr > 0.42) & (edge | (rr > 0.95) & (nn[..., 1] > -0.12))
    rc, rc2 = np.array(hx(rimcol), float), np.array(hx(rimcol2), float); base = out[..., :3].astype(float); lum = base.mean(-1, keepdims=True) / 255
    out[sharp, :3] = (base * 0.38 + rc * 0.62 * (0.75 + 0.45 * lum)).clip(0, 255)[sharp]
    hot = sharp & (rr > 0.85) & edge & (e(-1, 0)); out[hot, :3] = (base * 0.25 + rc2 * 0.75).clip(0, 255)[hot]
    under = edge & ~sharp & ~isg; out[under, :3] = (out[under, :3] * 0.62).astype(np.uint8)
    out[alpha, 3] = 255
    im = out
    if outline:                                    # one dark pixel round the figure, not round its lights
        a = alpha & ~isg; near = (np.roll(a, 1, 0) | np.roll(a, -1, 0) | np.roll(a, 1, 1) | np.roll(a, -1, 1)) & ~alpha
        near[0] = near[-1] = False; near[:, 0] = near[:, -1] = False
        im[near] = (10, 7, 20, 255)
    return Image.fromarray(im, 'RGBA')
