"""Model the Episode 1 kitchen dressing in the existing animated set (Blender 4.5)."""
import calendar
import math
import random
from math import cos, sin, pi, tau
from pathlib import Path

import bpy
from mathutils import Euler, Vector

ROOT = "Dapur • Detail"
# sRGB swatches for painted wood, glazed ceramics, fabric and printed paper.
COLORS = {
    "birch": "DEA96A", "oak": "BD7947", "bark": "75462F", "grain": "8A552F",
    "rattan": "E9B771", "reed": "C18B4C", "toast": "A9713D", "coffee": "4A2C23",
    "milk": "FFF1D0", "paper": "FFF8E6", "sand": "EAD4A8", "linen": "F6E2BC",
    "clay": "C7643D", "rust": "983F28", "apricot": "ED9B57", "peach": "FFC485",
    "brick": "AB5036", "chili": "C4311D", "brass": "DA9C3E", "honey": "FFD265",
    "olive": "77814C", "sage": "839567", "fir": "3C5541", "bay": "536D4B",
    "leaf": "A4AE64", "ink": "41362D", "lichen": "C3C99B", "dew": "F5F4D8",
    "glaze": "E7E4BD", "night": "384C45", "roof": "AC5939", "sun": "FFE4A0",
    "house": "915532", "wick": "FFE5A5", "stripe": "E6AA71", "earth": "955737", "umber": "5D3C2D",
}


def paint(key):
    name = "Dapur / " + key
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    c = [v / 255 for v in bytes.fromhex(COLORS[key])]
    rgba = (*[x / 12.92 if x <= .04045 else ((x + .055) / 1.055)**2.4 for x in c], 1)
    m.diffuse_color = rgba
    shader = m.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = rgba
    shader.inputs["Roughness"].default_value = .35 if key in ("brass", "glaze") else .84
    if key in ("roof","house","sun"):
        sky = m.node_tree.nodes.new("ShaderNodeEmission")
        sky.inputs["Color"].default_value = rgba
        sky.inputs["Strength"].default_value = 1.75 if key == "sun" else .84
        m.node_tree.links.new(sky.outputs[0], m.node_tree.nodes["Material Output"].inputs["Surface"])
    if key == "wick":
        shader.inputs["Emission Color"].default_value = rgba
        shader.inputs["Emission Strength"].default_value = 2.8
    return m


def collection(parent, name):
    c = bpy.data.collections.new(name)
    parent.children.link(c)
    return c


class Prop:
    """Batch the facets of one editable prop, with a local origin for placement."""
    def __init__(self, group, name, at=(0, 0, 0)):
        self.group, self.name, self.at = group, name, at
        self.verts, self.faces, self.slots, self.colors = [], [], [], {}

    def mesh(self, verts, faces, color):
        offset = len(self.verts)
        self.verts.extend(verts)
        slot = self.colors.setdefault(color, len(self.colors))
        for face in faces:
            self.faces.append(tuple(i + offset for i in face))
            self.slots.append(slot)

    def finish(self, parent=None, bevel=0):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.verts, [], self.faces)
        for key in self.colors:
            mesh.materials.append(paint(key))
        mesh.polygons.foreach_set("material_index", self.slots)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        self.group.objects.link(obj)
        obj.parent = parent
        obj.location = self.at
        if bevel:
            edge = obj.modifiers.new("Tepi", 'BEVEL')
            edge.width = bevel
            edge.segments = 1
        return obj

    def box(self, center, size, color, rot=None):
        x, y, z = (w / 2 for w in size)
        verts = [(a, b, d) for d in (-z, z) for a, b in ((-x,-y),(x,-y),(x,y),(-x,y))]
        if rot:
            matrix = Euler(rot).to_matrix()
            verts = [matrix @ Vector(v) for v in verts]
        self.mesh([Vector(center) + Vector(v) for v in verts],
                  [(3,2,1,0), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)], color)

    def rod(self, a, b, r, color, top=None, n=10):
        a, b = Vector(a), Vector(b)
        direction = (b - a).normalized()
        u = direction.orthogonal().normalized()
        v = direction.cross(u)
        radii = [r, r if top is None else top]
        points = [p + radius * (u * cos(tau*i/n) + v * sin(tau*i/n))
                  for p, radius in zip((a, b), radii) for i in range(n)]
        faces = [tuple(reversed(range(n))), tuple(range(n, 2*n))]
        faces += [(i, (i+1)%n, (i+1)%n+n, i+n) for i in range(n)]
        self.mesh(points, faces, color)

    def pot(self, x, y, profile, color, n=14):
        # Continuous turned profile, including the rolled lip and hollow interior.
        verts = [(x + r * cos(tau*i/n), y + r * sin(tau*i/n), z)
                 for z, r in profile for i in range(n)]
        faces = [(j+i, j+(i+1)%n, j+n+(i+1)%n, j+n+i)
                 for j in range(0, len(verts)-n, n) for i in range(n)]
        self.mesh(verts, faces, color)

    def line(self, pts, r, color, n=6):
        for a, b in zip(pts, pts[1:]):
            self.rod(a, b, r, color, n=n)

    def flat(self, pts, y, color):
        # Points in the plane of the back wall, facing the camera.
        self.mesh([(x, y, z) for x, z in pts], [range(len(pts))], color)

    def disc(self, x, y, z, radius, color, n=24):
        self.flat([(x + radius*cos(tau*i/n), z + radius*sin(tau*i/n)) for i in range(n)], y, color)

    def spark(self, x, y, z, r, color):
        self.flat([(x+cos(pi*i/4)*r*(.31 if i%2 else 1), z+sin(pi*i/4)*r*(.31 if i%2 else 1))
                   for i in range(8)], y, color)


def lettering(group, text, x, y, z, height, color, font, width=None):
    data = bpy.data.curves.new(text, "FONT")
    data.body, data.align_x, data.align_y = text, 'CENTER', 'CENTER'
    data.resolution_u = 4
    if font:
        data.font = font
    obj = bpy.data.objects.new("Cetak • " + text, data)
    group.objects.link(obj)
    data.materials.append(paint(color))
    obj.location, obj.rotation_euler = (x, y, z), (pi/2, 0, 0)
    # Scale to actual ink bounds. Store the outlines so no font is needed at playback.
    mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.curves.remove(data)
    obj = bpy.data.objects.new("Cetak • " + text, mesh)
    group.objects.link(obj)
    lo, hi = (Vector([fn(v.co[i] for v in mesh.vertices) for i in range(3)]) for fn in (min,max))
    scale = min(height/(hi.y-lo.y), width/(hi.x-lo.x) if width else 10)
    for v in mesh.vertices:
        v.co = (v.co - (lo + hi)/2) * scale
    obj.location, obj.rotation_euler = (x, y, z), (pi/2, 0, 0)


def calendar_art(root, scene):
    group = collection(root, "01 • Kalender Februari")
    for obj in scene.objects:
        if obj.name.startswith(("cal_cell_", "cal_title_")) or obj.name in {
                "cal_header", "cal_header_star", "cal_hanger", "cal_red_circle"}:
            obj.hide_render = obj.hide_viewport = True

    # The date and sticker centres are locked to Nara's existing finger animation.
    board = Prop(group, "Kalender • Kertas dan kawat")
    board.box((.12, 1.729, 1.535), (.977, .04, 1.56), "bark")
    board.box((.12, 1.705, 1.535), (.958, .018, 1.544), "sand")
    board.box((.12, 1.692, 1.535), (.949, .012, 1.533), "paper")
    board.box((.12, 1.681, 2.294), (1, .04, .043), "oak")
    board.line([(-.165, 1.70, 2.305), (.12, 1.724, 2.483), (.405, 1.70, 2.305)], .006, "toast")
    board.rod((.12,1.75,2.49), (.12,1.70,2.49), .019, "brass")
    for i in range(15):
        x = -.30 + i*.06
        board.disc(x, 1.671, 2.25, .009, "ink", 9)
        board.line([(x,1.673,2.247),(x,1.65,2.274),(x,1.657,2.325),(x,1.71,2.33)], .0048, "coffee")
    board.finish(bevel=.001)

    art = Prop(group, "Kalender • Senja di kampung")
    art.box((.12,1.683,2.029), (.947,.003,.487), "night")
    art.disc(-.20,1.678,2.105,.087,"honey")
    art.disc(-.172,1.676,2.128,.078,"night")
    for x, z, r in [(-.061,2.126,.018),(-.24,1.962,.008),(.095,2.198,.013),
                    (.287,2.097,.011),(.445,2.18,.021),(.52,2.092,.008),(-.312,2.182,.01)]:
        art.spark(x,1.674,z,r,"milk")
    for j, (col, height, amp) in enumerate([("sage",1.962,.047), ("apricot",1.911,.038), ("clay",1.865,.033)]):
        hills = [(-.353 + .946*i/18, height + amp*sin(.57*i+2*j)+.02*cos(1.12*i+j)) for i in range(19)]
        art.flat([(-.353,1.789),(.593,1.789)] + hills[::-1],1.672 - j*.0015,col)
    for x, h, r in [(-.015,1.99,.045),(.165,2.052,.105),(.345,1.99,.045)]:
        art.box((x,1.665,(h+1.8)/2), (r*1.78,.002,h-1.8), "fir")
        art.flat([(x-r,h),(x+r,h),(x+r*.94,h+r*.38),(x+r*.66,h+r*.71),
                  (x,h+r*1.18),(x-r*.66,h+r*.71),(x-r*.94,h+r*.38)],1.662,"linen")
        art.box((x,1.66,h), (2.15*r,.002,.012), "brass")
        art.rod((x,1.659,h+r*1.07),(x,1.659,h+r*1.43),.003,"brass")
        for dx in (-.55,0,.55):
            art.box((x+dx*r,1.661,h-.45*r),(.21*r,.002,.42*r),"honey")
            art.disc(x+dx*r,1.659,h-.24*r,.105*r,"honey",10)
    for x, h in [(-.095,2.06),(.423,2.115)]:
        art.box((x,1.666,(1.81+h)/2), (.031,.002,h-1.81),"fir")
        art.box((x,1.663,h-.026), (.05,.002,.015),"linen")
        art.flat([(x-.028,h),(x+.028,h),(x,h+.061)],1.662,"honey")
    art.flat([(-.353,1.784),(.593,1.784),(.593,1.867),(.387,1.833),(.23,1.85),
              (.052,1.824),(-.204,1.891),(-.353,1.856)],1.656,"bay")
    art.box((.12,1.654,1.783), (.947,.002,.012),"brass")
    art.finish()

    grid = Prop(group, "Kalender • Tanggal")
    grid.box((.12,1.682,1.562),(.893,.003,.068),"bay")
    for x in (-.249,.489):
        grid.box((x,1.683,1.688),(.122,.002,.006),"brass")
        grid.spark(x,1.681,1.688,.018,"brass")
    for i in range(8):
        grid.box((-.30 + .12*i,1.682,1.157),(.002,.002,.718),"sand")
    for z in (1.515,1.358,1.204,1.06,.927,.797):
        grid.box((.12,1.682,z),(.84,.002,.0025),"sand")
    grid.finish()
    fonts = []
    for filename in ("NotoSans-Bold.ttf", "NotoSerif-Bold.ttf"):
        path = Path("/usr/share/fonts/noto") / filename
        fonts.append(bpy.data.fonts.load(str(path)) if path.is_file() else None)
    sans, serif = fonts
    lettering(group,"Februari 2027",.12,1.679,1.69,.083,"fir",serif,.557)
    for col, day in enumerate(("MIN","SEN","SEL","RAB","KAM","JUM","SAB")):
        lettering(group,day,-.24+col*.12,1.677,1.562,.03,"honey" if not col else "paper",sans,.091)
    weeks = calendar.Calendar(calendar.SUNDAY).monthdayscalendar(2027, 2)
    for row, week in enumerate(weeks):
        for col, day in enumerate(week):
            if day:
                z = (1.435,1.28,1.132,.994,.862)[row]
                lettering(group,str(day),-.24+col*.12,1.679,z,.066 if day==8 else .053,
                          "brick" if not col else "ink",sans,.094)
    for font in fonts:
        if font:
            bpy.data.fonts.remove(font, do_unlink=True)

    star = scene.objects["star_sticker"]
    star.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .08
    trim = Prop(group, "Stiker • tepi emas")
    trim.flat([(v.co.x*1.15,v.co.z*1.15) for v in star.data.vertices[:10]],-.014,"earth")
    trim.finish(parent=star)

    # A red felt-tip line follows the already animated fingertip around the 8th.
    curve = bpy.data.curves.new("Lingkaran Nara", "CURVE")
    curve.dimensions = '3D'
    curve.bevel_depth, curve.bevel_resolution, curve.use_fill_caps = .007, 1, True
    circle = curve.splines.new("POLY")
    circle.points.add(64)
    for i, point in enumerate(circle.points):
        a = tau*i/64
        r = .071 + .0015*sin(3*a) - .001*cos(5*a)
        point.co = (-.12+r*cos(a),1.668,1.28-r*sin(a),1)
    curve.materials.append(paint("chili"))
    group.objects.link(bpy.data.objects.new("Spidol • 8 Februari", curve))
    fps = scene.render.fps
    for i in range(int(.55*fps), math.ceil(3.7*fps)+1):
        u = max(0, min(1, (i/fps - .55)/3.15))
        curve.bevel_factor_end = u*u*(3-2*u)
        curve.keyframe_insert("bevel_factor_end", frame=1+i)


def light_kitchen(scene):
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = -.10
    scene.eevee.use_raytracing = True
    scene.eevee.use_fast_gi = True
    scene.eevee.fast_gi_method = "AMBIENT_OCCLUSION_ONLY"
    scene.eevee.fast_gi_distance = .35
    scene.eevee.fast_gi_quality = .5
    scene.eevee.fast_gi_ray_count = 3
    scene.eevee.fast_gi_step_count = 8
    scene.eevee.use_shadows = True
    scene.eevee.shadow_ray_count = 3
    scene.eevee.shadow_step_count = 6
    for name, target, width, energy in [
            ("sunset_key", (.06,.32,1.1), 1.12, 113),
            ("fill", (0,.86,1.16), 3.3, 126)]:
        light = scene.objects[name]
        light.rotation_euler = (Vector(target)-light.location).to_track_quat('-Z','Y').to_euler()
        light.data.size, light.data.energy = width, energy
    lamp = scene.objects["lamp_light"].data
    lamp.shadow_soft_size, lamp.energy = .32, 24


def woodwork(root, scene):
    group = collection(root, "02 • Dinding dan langit-langit")
    p = Prop(group, "Panel kayu dan lis")
    p.box((0,0,-.065),(4.5,3.5,.038),"umber")
    for i in range(25):
        x = (i-12)*.18
        p.box((x,1.717,.347),(.175,.02,.68),"bay" if i%4 else "fir")
        p.box((x-.081,1.704,.347),(.005,.007,.679),"sage")
    for z, d, h, col in [(.049,.079,.098,"bark"),(.102,.065,.013,"oak"),
                          (.661,.043,.042,"fir"),(.687,.071,.014,"birch"),
                          (.711,.072,.034,"bark"),(.74,.09,.022,"oak"),
                          (2.562,.05,.024,"birch"),(2.614,.103,.08,"bark")]:
        p.box((0,1.75-d/2,z),(4.5,d,h),col)
    for side in (-1,1):
        p.box((2.21*side,1.69,1.328),(.084,.12,2.656),"bark")
        p.box((2.221*side,0,2.62),(.065,3.5,.108),"bark")
        p.box((2.23*side,0,.055),(.04,3.5,.11),"bark")
    p.finish(bevel=.002)

    ceiling = Prop(group, "Balok dan papan plafon")
    ceiling.box((0,0,2.735),(4.5,3.5,.073),"grain")
    for i in range(14):
        ceiling.box((0,i*.25-1.625,2.683),(4.5,.244,.032),"linen" if i%3 else "sand")
    for i in (-1.8,-.9,.12,1.14,2.04):
        ceiling.box((i,0,2.625),(.098,3.5,.087),"oak")
    ceiling.finish(bevel=.003)

    p = Prop(group, "Ubin bunga • tepi meja")
    for i in range(30):
        x = .15*(i-14.5)
        if -.45 < x < .68:
            continue
        p.box((x,1.743,.827),(.147,.019,.146),"linen" if i%2 else "milk")
        p.disc(x,1.73,.827,.01,"toast",8)
        for j in range(4):
            a = j*pi/2
            pts = [(x+u*cos(a)-v*sin(a),.827+u*sin(a)+v*cos(a))
                   for u,v in [(.016,0),(.04,-.017),(.065,0),(.04,.017)]]
            p.flat(pts,1.731,"sage" if i%2 else "stripe")
    p.box((0,1.74,.908),(4.5,.019,.011),"sand")
    p.finish()
    p = Prop(group,"Bangku • palang dan pasak")
    for y in (1.17,1.39):
        p.box((.07,y,.155),(.32,.036,.043),"oak")
        p.box((.07,y,.292),(.32,.038,.046),"grain")
        for x in (-.09,.23):
            p.rod((x,y-.03,.155),(x,y-.034,.155),.009,"brass")
    for x in (-.09,.23):
        p.box((x,1.28,.119),(.041,.218,.033),"grain")
    p.finish(parent=scene.objects["stool_top"],bevel=.002)


def leaf(p, a, b, w, color, tilt=0):
    start, end = Vector(a), Vector(b)
    axis = end-start
    side = Vector((-axis.y,axis.x,0)).normalized()
    mid = start + axis*.46 + Vector((0,0,tilt))
    ridge = mid + Vector((0,-.32*w,.37*w))
    p.mesh([start,mid-side*w,end,mid+side*w,ridge],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],color)


def herb(group, name, at, size, trailing=False):
    p = Prop(group,name,at)
    p.pot(0,0,[(0,.061),(.012,.068),(.123,.096),(.125,.102),(.15,.102),
               (.151,.089),(.118,.087)],"clay")
    p.pot(0,0,[(.079,.086),(.087,.089),(.096,.09)],"sand")
    p.pot(0,0,[(.123,.103),(.132,.103)],"rust")
    p.rod((0,0,.126),(0,0,.142),.087,"coffee")
    for i in range(17):
        a = i*2.4
        r = .19 - .007*i
        top = (.93*r*cos(a),.68*r*sin(a),.184+i*.014+.034*cos(i*3))
        leaf(p,(0,0,.14),top,.026+.017*cos(a)**2,("bay","olive","leaf","sage")[i%4],.043)
    if trailing:
        for h,dx in [(.25,-.067),(.39,.025),(.175,.089)]:
            pts = [(0,0,.15),(dx,-.081,.181),(dx,-.152,.11)]
            for i in range(1,9):
                x,y,z = dx+.018*sin(i*.89),-.153, .11-h*i/8
                pts.append((x,y,z))
                leaf(p,(x,y,z),(x+.051*(-1)**i,y-.023,z-.054),.031,
                     ("olive","bay","leaf")[i%3])
            p.line(pts,.004,"bay")
    p.finish().scale = (size,)*3


def window(group, scene):
    for name in ("curtain_l","curtain_r","plant","plant_pot","curtain_rod"):
        scene.objects[name].hide_render = scene.objects[name].hide_viewport = True
    p = Prop(group,"Tirai • batang dan cincin")
    p.rod((-2.182,1.598,2.494),(-.803,1.598,2.494),.018,"bark")
    for x in (-2.177,-.803):
        p.rod((x-.022,1.598,2.494),(x+.022,1.598,2.494),.032,"brass")
        p.rod((x,1.6,2.494),(x,1.75,2.494),.011,"bark")
    p.finish()
    for side in (-1,1):
        p = Prop(group, "Tirai • linen")
        for i in range(6):
            x = -1.45+side*(.342+.059*i)
            p.line([(x,1.594-.041*cos(j*pi/5),2.48+.041*sin(j*pi/5)) for j in range(11)],
                   .005,"brass")
        # Each row controls width and gather around the sash.
        rows = [(2.461,.504,.353),(2.39,.509,.342),(2.375,.51,.341),
                (2.214,.536,.303),(1.866,.577,.239),(1.615,.606,.15),
                (1.575,.607,.101),(1.559,.608,.102),(1.523,.608,.111),
                (1.509,.61,.108),(1.447,.604,.156),(1.227,.575,.26),
                (1.19,.571,.27),(1.178,.57,.274),(1.14,.565,.287)]
        for j in range(len(rows)-1):
            for i in range(20):
                quad = []
                for k,u in ((j+1,i),(j+1,i+1),(j,i+1),(j,i)):
                    z, offset, width = rows[k]
                    x = -1.45+side*(offset+width*(u/20-.5))
                    y = 1.598 + (.024 if k<6 or k>9 else .014)*cos(u*pi/2)
                    quad.append((x,y,z+.014*sin(u*.83+k*.15)*(k/14)**4))
                color = {1:"stripe",6:"brass",7:"brick",8:"brass",11:"stripe",12:"clay"}.get(j,"linen")
                p.mesh(quad,[range(4) if side>0 else (3,2,1,0)],color)
        p.finish()
    # The sunset beyond the glass should not receive indoor shadows.
    for name, power in [("sky_top",1.62),("sky_mid",1.35),("sky_low",.87),("sun_disc",4.2)]:
        mat = scene.objects[name].data.materials[0]
        nodes = mat.node_tree.nodes
        sky = nodes.get("Emission") or nodes.new("ShaderNodeEmission")
        sky.inputs["Color"].default_value = nodes["Principled BSDF"].inputs["Base Color"].default_value
        sky.inputs["Strength"].default_value = power
        mat.node_tree.links.new(sky.outputs[0], nodes["Material Output"].inputs["Surface"])
    p = Prop(group,"Pemandangan • atap kampung")
    for x,z,w in [(-1.796,1.3,.16),(-1.495,1.21,.172),(-1.24,1.26,.17)]:
        p.flat([(x-w,1.108),(x+w,1.108),(x+w,z),(x,z+.116),(x-w,z)],1.721,"house")
        p.flat([(x-w,z),(x+w,z),(x+.069,z+.124),(x-.06,z+.124)],1.718,"roof")
        for i in (-1,0,1):
            p.box((x+.071*i,1.715,z-.067),(.036,.002,.06),"sun")
    for x,z,w in [(-1.311,1.913,.142),(-1.717,2.073,.15),(-1.126,2.135,.082)]:
        p.flat([(x-w,z),(x+w,z),(x+.65*w,z+.023),(x+.22*w,z+.025),(x,z+.054),
                (x-.29*w,z+.054),(x-.55*w,z+.021)],1.736,"sun")
    p.finish()
    herb(group,"Kemangi di jendela",(-1.126,1.664,1.05),.79)


def hanging_lamp(group, scene):
    scene.objects["lamp_shade"].hide_render = scene.objects["lamp_shade"].hide_viewport = True
    p = Prop(group,"Lampu gantung • rotan",(.12,-.45,2.245))
    p.pot(0,0,[(.211,.073),(.24,.042),(.268,.038),(.275,.015)],"bark")
    p.pot(0,0,[(.239,.045),(.252,.045)],"brass")
    def radius(t):
        return .254-.189*t+.045*sin(pi*t)
    def xyz(t,a):
        return (radius(t)*cos(a),radius(t)*sin(a),.228*t)
    for j in range(28):
        a = tau*j/28
        for sign in (-1,1):
            p.line([xyz(i/6,a+sign*.39*i/6) for i in range(7)], .0052,
                   "rattan" if sign==1 else "reed",5)
    for t, w in [(0,.014),(.091,.007),(.373,.005),(.426,.005),(.71,.008),(.94,.012)]:
        r = radius(t)
        p.pot(0,0,[(.228*t-w,r-.006),(.228*t-w,r+.008),(.228*t+w,r+.008),
                   (.228*t+w,r-.007),(.228*t-w,r-.006)],"toast" if t==0 else "rattan",28)
    p.finish()
    scene.objects["lamp_bulb"].data.materials[0] = paint("wick")


def wall_shelf(root, scene):
    group = collection(root,"03 • Jendela dan rak bumbu")
    window(group,scene)
    hanging_lamp(group,scene)
    p = Prop(group,"Jam dapur • penanda")
    for name in ("clock_hour","clock_min"):
        scene.objects[name].hide_render = scene.objects[name].hide_viewport = True
    # Late afternoon, just before sunset.
    for angle, length, width in [(5.75*tau/12,.085,.011),(tau*.75,.12,.008)]:
        p.rod((-.62,1.675,2.38),(-.62+length*sin(angle),1.675,2.38+length*cos(angle)),width,"ink")
    for i in range(12):
        a = tau*i/12
        p.box((-.62+.137*sin(a),1.684,2.38+.137*cos(a)),(.011,.005,.031 if i%3==0 else .018),
              "bark" if i%3 else "rust",(0,a,0))
    p.finish()

    p = Prop(group,"Tampah kecil",(-.59,1.719,1.906))
    p.line([(-.072,0,.12),(0,.012,.204),(.072,0,.12)],.006,"bark")
    p.rod((0,.018,0),(0,-.012,0),.155,"reed",n=24)
    for i in range(18):
        a = i*tau/18
        p.rod((0,-.015,0),(.146*cos(a),-.015,.146*sin(a)),.003,"toast")
    for i in range(1,11):
        r = i*.015
        p.line([(r*cos(j*tau/24),-.019-.0015*(-1)**(i+j),r*sin(j*tau/24))
                for j in range(25)],.008 if i==10 else .004,"rattan" if i%3 else "toast",5)
    p.finish()

    group = collection(group, "Rempah dan alat masak")
    p = Prop(group,"Rak rempah • kayu")
    p.box((1.022,1.621,1.939),(.752,.249,.046),"oak")
    p.box((1.022,1.496,1.946),(.752,.009,.014),"birch")
    for x in (.715,1.306):
        p.box((x,1.723,1.84),(.042,.05,.168),"bark")
        p.rod((x,1.717,1.766),(x,1.528,1.924),.018,"oak",n=6)
        p.rod((x,1.7,1.783),(x,1.691,1.783),.008,"brass")
    p.rod((.747,1.621,1.87),(1.275,1.621,1.87),.009,"brass")
    for x in (.759,1.263):
        p.rod((x,1.621,1.87),(x,1.621,1.917),.007,"bark")
    p.finish(bevel=.002)
    herb(group,"Sirih gading",(1.287,1.614,1.962),.98,True)
    for i,(x,h,col) in enumerate([(.751,.247,"glaze"),(.918,.187,"clay"),(1.072,.152,"sage")]):
        p = Prop(group,"Toples rempah",(x,1.607,1.962))
        p.pot(0,0,[(0,.059),(.014,.071),(h-.039,.071),(h-.016,.056),(h,.056)],col)
        p.rod((0,0,h-.01),(0,0,h+.014),.066,"grain",n=14)
        p.rod((0,0,h+.014),(0,0,h+.026),.019,"brass")
        for z in (.024,h-.052):
            p.pot(0,0,[(z,.072),(z+.008,.072)],"birch" if i==0 else "sand")
        p.disc(0,-.073,h*.48,.029,"milk")
        p.spark(0,-.074,h*.48,.019,"rust" if i!=1 else "sage")
        p.finish()
    for i,x in enumerate((.818,.936,1.078)):
        p = Prop(group,"Pengait • alat masak",(x,1.621,1.87))
        p.line([(0,.013,0),(0,0,.013),(0,-.014,.001),(0,-.014,-.031),
                (0,-.034,-.045),(0,-.05,-.027)],.004,"brass")
        if i<2:
            length = .185 + .036*i
            p.rod((0,-.031,-.029),(0,-.031,-length),.015,"birch",.009)
            p.disc(0,-.047,-.039,.004,"bark")
            if i==0:
                p.rod((0,-.031,-length+.018),(0,-.031,-length-.04),.015,"oak",.044)
                p.rod((0,-.031,-length-.04),(0,-.031,-length-.059),.044,"oak",.027)
            else:
                p.box((0,-.031,-length-.032),(.067,.021,.087),"birch")
                for dx in (-.015,0,.015):
                    p.box((dx,-.043,-length-.035),(.005,.003,.05),"bark")
        else:
            for j in range(8):
                for z1,z2,c in [(-.031,-.268,"linen"),(-.268,-.281,"rust"),(-.281,-.298,"linen"),
                                (-.298,-.324,"clay"),(-.324,-.365,"linen")]:
                    pts = [((k/8-.5)*(.035-z*.42),-.041+.014*cos(k*2),.79*z+.01*cos(k*1.4))
                           for k,z in [(j,z2),(j+1,z2),(j+1,z1),(j,z1)]]
                    p.mesh(pts,[(0,1,2,3)],c)
        p.finish()

    # Leave breathing room over Ayah’s cap in the promise shot.
    for obj in group.objects:
        obj.location.z += .225


def tablecloth(group):
    p = Prop(group,"Meja • serat jati")
    rng = random.Random(47)
    for j in range(1,5):
        p.box((.12,-.94+j*.196,.7754),(1.74,.003,.0006),"bark")
    for i in range(65):
        x,y = rng.uniform(-.604,.842),rng.uniform(-.924,.025)
        w = rng.uniform(.039,.134)
        p.mesh([(x-w,y,.776),(x,y-.003,.776),(x+w,y+.004,.776),(x,y+.002,.776)],
               [(0,1,2,3)],"earth" if i%4 else "grain")
    p.box((.12,-.941,.722),(1.73,.002,.01),"bark")
    p.finish()

    p = Prop(group,"Tenun • motif belah ketupat",(.12,-.45,.793))
    def diamond(x,y,w,h,z,c):
        p.mesh([(x-w,y,z),(x,y-h,z),(x+w,y,z),(x,y+h,z)],[(0,1,2,3)],c)
    for side in (-1,1):
        for y,w,c in [(.162,.008,"rust"),(.141,.023,"linen"),(.117,.005,"sand"),(.106,.008,"rust")]:
            p.box((0,y*side,0),(1.549,w,.001),c)
        for i in range(-18,19):
            diamond(.041*i,side*.141,.014,.008,.001,"clay")
        for x,w,col in [(.737,.011,"sand"),(.753,.017,"rust")]:
            p.box((side*x,0,.0015),(w,.335,.001),col)
        for j in range(20):
            y = .0168*(j-9.5)
            p.rod((.774*side,y,-.005),((.8+.006*sin(j))*side,y+.004*cos(j),-.014),
                  .005,"linen" if j%3 else "birch",.003,n=5)
    for i in range(-4,5):
        x = i*.166
        for w,h,z,c in [(.083,.089,.001,"brick"),(.066,.072,.002,"stripe"),
                        (.046,.054,.003,"rust"),(.024,.032,.004,"linen")]:
            diamond(x,0,w,h,z,c)
        for side in (-1,1):
            diamond(x,.071*side,.009,.011,.003,"linen")
            if i!=4:
                diamond(x+.083,side*.062,.025,.032,.001,"linen")
                diamond(x+.083,side*.062,.01,.016,.002,"clay")
    p.finish()


def tableware(root, scene):
    group = collection(root,"04 • Meja makan")
    tablecloth(group)
    for name in ("glass_0","glass_1","teapot","teapot_lid","dates_plate"):
        scene.objects[name].hide_render = scene.objects[name].hide_viewport = True
    p = Prop(group,"Piring kurma",(.47,-.57,.797))
    p.rod((0,0,0),(0,0,.017),.128,"glaze",n=16)
    p.pot(0,0,[(.002,.126),(.023,.16),(.04,.177),(.043,.172),(.028,.148),(.017,.125)],"milk",16)
    p.pot(0,0,[(.038,.178),(.043,.178),(.045,.171),(.04,.165)],"bay",16)
    p.finish()
    for i,x in enumerate((.37,.74)):
        p = Prop(group,"Cangkir teh",(x,-.17,.775))
        p.rod((0,0,0),(0,0,.009),.089,"toast",n=14)
        p.pot(0,0,[(.007,.083),(.011,.083),(.011,.073)],"rattan")
        c = ("glaze","sage")[i]
        p.pot(0,0,[(.009,.041),(.017,.042),(.028,.05),(.131,.057),(.135,.051),(.052,.045)],c)
        p.pot(0,0,[(.124,.058),(.134,.058),(.135,.05)],"bay" if not i else "linen")
        p.pot(0,0,[(.039,.052),(.046,.053)],"reed")
        p.rod((0,0,.095),(0,0,.112),.05,"coffee",n=14)
        p.line([(.05+.04*sin(j*pi/7),0,.08+.036*cos(j*pi/7)) for j in range(8)],.01,c,7)
        p.finish().rotation_euler.z = (-.16,.38)[i]

    p = Prop(group,"Teko tanah liat",(.807,-.704,.775))
    p.pot(0,0,[(0,.065),(.022,.085),(.065,.105),(.125,.1),(.169,.072),(.176,.074)],"clay")
    p.pot(0,0,[(.044,.097),(.052,.102)],"sand")
    p.pot(0,0,[(.129,.099),(.143,.09)],"rust")
    p.pot(0,0,[(.17,.079),(.181,.079),(.204,.025),(.204,.001)],"rust")
    p.rod((0,0,.203),(0,0,.23),.016,"grain",.023)
    p.rod((-.076,-.01,.071),(-.14,-.023,.119),.043,"clay",.023)
    p.rod((-.134,-.023,.108),(-.167,-.024,.178),.026,"clay",.02)
    p.rod((-.167,-.024,.178),(-.169,-.024,.182),.015,"umber")
    p.line([(.082+.079*sin(j*pi/9),0,.1+.061*cos(j*pi/9)) for j in range(10)],.014,"bark",8)
    p.finish().rotation_euler.z = .28

    p = Prop(group,"Mangkok jeruk",(-.488,-.465,.798))
    p.pot(0,0,[(0,.081),(.024,.105),(.068,.146),(.105,.16),(.105,.15),(.037,.104)],"bay")
    p.pot(0,0,[(.084,.153),(.093,.158)],"birch")
    p.pot(0,0,[(.103,.161),(.111,.161),(.111,.15),(.103,.149)],"milk")
    for i in range(6):
        a = i*tau/5
        x,y,z = (.097*cos(a),.097*sin(a),.106+.009*cos(a)) if i<5 else (-.005,-.002,.168)
        r = .055
        p.pot(x,y,[(z+r*sin(b)*.92,max(.001,r*cos(b))) for b in
                   (-pi/2,-1.04,-.48,0,.51,1.04,pi/2)],"apricot" if i%2 else "brass",10)
        p.rod((x,y,z+.047),(x-.008,y,z+.068),.005,"grain")
        leaf(p,(x,y,z+.059),(x+.075*cos(a),y+.076*sin(a),z+.08),.019,"sage",.008)
    p.finish()


def savings_jar(group, scene):
    group = collection(group, "06 • Celengan dan koin")
    # Keep the centre of the cylinder clear for the animated grip.
    p = Prop(group,"Celengan • garis emas")
    for z,r,h,c in ((.016,.121,.006,"brass"),(.04,.116,.009,"sand"),(.057,.116,.004,"birch"),
                    (.242,.116,.004,"birch"),(.256,.116,.009,"sand"),(.288,.121,.006,"brass")):
        p.pot(0,0,[(z,r),(z+h,r)],c,12)
    p.pot(0,0,[(.305,.105),(.306,.105),(.306,.097)],"reed",12)
    p.box((0,0,.306),(.125,.027,.002),"brass")
    for x,z,k in [(-.066,.18,.011),(-.05,.108,.006),(.053,.195,.006),(.069,.123,.011)]:
        p.spark(x,-.116+.3*abs(x),z,k,"milk")
    p.finish(parent=scene.objects["celengan_group"])
    p = Prop(group,"Koin • cetakan")
    p.pot(0,0,[(.006,.042),(.007,.042),(.007,.036)],"brass",12)
    p.mesh([(.028*cos(j*pi/4)*(.43 if j%2 else 1),.028*sin(j*pi/4)*(.43 if j%2 else 1),.007)
            for j in range(8)],[range(8)],"brass")
    p.finish(parent=scene.objects["coin"])


def pantry(root, scene):
    group = collection(root,"05 • Dapur dan lemari es")
    p = Prop(group,"Kompor • gagang panci dan ketel")
    for sign in (-1,1):
        p.line([(-1.96+sign*.145,1.3-.05,1.186),(-1.96+sign*.225,1.3-.05,1.186),
                (-1.96+sign*.225,1.3+.05,1.186),(-1.96+sign*.145,1.3+.05,1.186)],.014,"umber")
    p.line([(-1.96,.72+.087*cos(j*pi/10),1.105+.172*sin(j*pi/10)) for j in range(11)],
           .013,"bark")
    p.rod((-1.96,.72,1.15),(-1.96,.72,1.172),.077,"bay",.042)
    p.rod((-1.96,.72,1.17),(-1.96,.72,1.205),.023,"grain")
    p.rod((-1.905,.67,1.035),(-1.849,.585,1.146),.041,"glaze",.025)
    p.rod((-1.849,.585,1.146),(-1.847,.583,1.15),.02,"ink")
    for i in range(3):
        p.rod((-1.701,1.018+.146*i,.982),(-1.68,1.018+.146*i,.982),.018,"brass")
    p.finish()
    p = Prop(group,"Lemari • bingkai panel dan ubin")
    for i in range(3):
        y = -.15+i*.68
        for side in (-1,1):
            p.box((-1.65,y+side*.222,.48),(.015,.024,.527),"bay")
            p.box((-1.65,y,.48+side*.265),(.015,.468,.024),"bay")
        y = -.24+i*.26
        p.rod((-1.981,y,1.07),(-1.971,y,1.07),.036,"linen")
        p.rod((-1.975,y,1.07),(-1.969,y,1.07),.016,"grain",n=5)
        p.rod((-2.05,y,1.2),(-2.05,y,1.231),.021,"oak")
    for i in range(14):
        for j in range(4):
            y,z = -.55+i*.16+.08*(j%2),1.024+.13*j
            p.box((-2.244,y,z),(.015,.157,.127),"glaze" if (i+2*j)%5==0 else "linen")
    for y in (-.32,.45,1.188):
        p.rod((-2.238,y,1.54),(-1.962,y,1.77),.019,"oak",n=6)
    p.finish(bevel=.002)

    p = Prop(group,"Rak piring • keramik")
    for i in range(4):
        plate = scene.objects[f"plate_{i}"]
        y = -.233+i*.294
        plate.location.y = y
        center = Vector(plate.location) + plate.rotation_euler.to_matrix() @ Vector((0,0,.015))
        for r,c in [(.108,"sage"),(.098,"milk"),(.068,"sand"),(.061,"milk")]:
            pts = [center+plate.rotation_euler.to_matrix() @ Vector((r*cos(j*tau/11),r*sin(j*tau/11),0))
                   for j in range(11)]
            p.mesh(pts,[range(11)],c)
            center.x += .001
        p.box((-2.034,y,1.82),(.023,.073,.027),"grain")
    for i,c in enumerate(("brick","brass","bay")):
        scene.objects[f"mug_{i}"].hide_render = scene.objects[f"mug_{i}"].hide_viewport = True
        y = .847+i*.17
        p.pot(-2.074,y,[(1.805,.042),(1.915,.056),(1.915,.049),(1.812,.04)],c,10)
        p.pot(-2.074,y,[(1.899,.055),(1.909,.057)],"linen",10)
        p.line([(-2.031+.04*sin(j*pi/7),y+.02,1.858+.034*cos(j*pi/7)) for j in range(8)],.009,c)
    p.finish()

    p = Prop(group,"Kulkas • gagang dan engsel")
    for name in ("fridge_handle_top","fridge_handle_bot"):
        scene.objects[name].hide_render = scene.objects[name].hide_viewport = True
    for z,h in [(1.379,.268),(.974,.285)]:
        for side in (-1,1):
            p.rod((1.477,1.11,z+side*h/2),(1.477,1.034,z+side*h/2),.019,"brass")
        p.rod((1.477,1.049,z-h/2),(1.477,1.049,z+h/2),.02,"bark")
    for z in (.143,1.05,1.272,1.595):
        p.box((2.16,1.109,z),(.035,.022,.068),"bay")
    p.finish(bevel=.003)
    # A little crayon house beneath the existing magnet.
    p = Prop(group,"Gambar Nara")
    p.line([(1.812,1.069,.78),(1.858,1.069,.791),(1.97,1.069,.782),(2.025,1.069,.792)],.005,"sage")
    p.line([(1.856,1.068,.79),(1.856,1.068,.877),(1.95,1.068,.87),(1.951,1.068,.786)],.005,"earth")
    p.line([(1.839,1.068,.868),(1.9,1.068,.934),(1.968,1.068,.87)],.008,"clay")
    p.box((1.887,1.066,.814),(.026,.003,.053),"oak")
    p.box((1.926,1.066,.836),(.021,.003,.021),"sage")
    p.disc(1.992,1.067,.944,.021,"brass",10)
    p.rod((1.995,1.067,.78),(1.991,1.067,.874),.005,"bark")
    for x,z in [(1.977,.851),(2.006,.85),(1.989,.874)]:
        p.disc(x,1.065,z,.022,"sage",8)
    p.box((1.58,1.073,.697),(.164,.003,.016),"clay")
    p.disc(1.58,1.07,.746,.02,"bay",10)
    for i in range(4):
        p.box((1.592,1.073,.648-.038*i),(.124-.009*i,.002,.006),"toast")
        p.box((1.512,1.073,.648-.038*i),(.014,.002,.014),"sage")
    p.finish()
    p = Prop(group,"Bakul tutup",(1.842,1.412,1.7))
    p.rod((0,0,0),(0,0,.184),.164,"reed",.208,n=20)
    for i in range(20):
        a = tau*i/20
        p.rod((.165*cos(a),.165*sin(a),0),(.209*cos(a),.209*sin(a),.188),.007,"toast",n=5)
    for i in range(10):
        r,h = .167+i*.0045,.013+i*.0185
        p.pot(0,0,[(h,r+.002),(h+.01,r+.005)],"rattan" if i%3 else "oak",20)
    p.pot(0,0,[(.176,.212),(.205,.212),(.248,.133),(.266,.001)],"rattan",20)
    p.pot(0,0,[(.183,.214),(.201,.214)],"bark",20)
    p.line([(.054*cos(i*pi/8),0,.258+.052*sin(i*pi/8)) for i in range(9)],.011,"toast")
    p.finish()


def dress_kitchen(scene):
    old = scene.collection.children.get(ROOT)
    if old:
        bpy.data.batch_remove([*old.all_objects, *old.children_recursive, old])
        bpy.data.orphans_purge(do_recursive=True)
    root = collection(scene.collection, ROOT)
    calendar_art(root, scene)
    woodwork(root, scene)
    wall_shelf(root, scene)
    tableware(root, scene)
    savings_jar(root, scene)
    pantry(root, scene)
    light_kitchen(scene)
