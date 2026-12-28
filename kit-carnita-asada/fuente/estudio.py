"""Luz, cámara y ajustes de render compartidos."""
import math
import bpy
from mathutils import Vector
from piezas import lin


def ajustes(w=1080, h=1920, muestras=32, pct=100):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = muestras; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.denoising_prefilter = 'FAST'; s.cycles.denoising_quality = 'FAST'
    s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .04; s.cycles.max_bounces = 4; s.cycles.transmission_bounces = 6; s.cycles.glossy_bounces = 2; s.cycles.diffuse_bounces = 1
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False; s.cycles.sample_clamp_indirect = 4; s.cycles.blur_glossy = .5
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, pct; s.render.film_transparent = True; s.cycles.film_transparent_glass = False
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.compression = 10; s.render.use_persistent_data = False
    try: s.view_settings.view_transform = 'Khronos PBR Neutral'
    except TypeError: s.view_settings.view_transform = 'Standard'
    s.view_settings.look = 'None'; s.view_settings.exposure = 0


def mundo(fuerza=.75):
    w = bpy.data.worlds.get('estudio')
    if not w:
        w = bpy.data.worlds.new('estudio'); w.use_nodes = True; t = w.node_tree; N, L = t.nodes.new, t.links.new; bg = next(n for n in t.nodes if n.type == 'BACKGROUND')
        co, sep, ra = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB'); L(co.outputs['Generated'], sep.inputs[0]); mp = N('ShaderNodeMapRange'); mp.inputs[1].default_value = -1; L(sep.outputs['Z'], mp.inputs[0]); L(mp.outputs[0], ra.inputs[0])
        e = ra.color_ramp.elements; e[0].position, e[0].color = 0, lin('#B9A58E') + (1,); e[1].position, e[1].color = 1, (1, 1, 1, 1); x = e.new(.48); x.color = lin('#D8C9B4') + (1,); x = e.new(.56); x.color = lin('#8C8378') + (1,); x = e.new(.80); x.color = lin('#EFE7DB') + (1,)
        L(ra.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = fuerza
    bpy.context.scene.world = w; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[1].default_value = fuerza


def softbox(loc, mira, tam, energia, color=(1, 1, 1)):
    l = bpy.data.lights.new('softbox', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = tam; l.energy = energia; l.color = color
    o = bpy.data.objects.new('softbox', l); o.location = loc; o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o


def luces(c=(0, 0, 1), e=1.):
    x, y, z = c
    softbox((x - 4, y - 3.5, z + 4.5), c, (3, 3), 250 * e, (1, .97, .92)); softbox((x + 4.6, y - 1.5, z + 1.8), c, (1.0, 5), 150 * e, (1, .98, .95)); softbox((x + 1.5, y + 4.5, z + 4), c, (4, 2), 190 * e, (1, .93, .84))


def piso(z=0., tam=60):
    """Piso crema que rebota luz pero no sale en cámara: la sombra se pinta al componer."""
    from piezas import mat
    bpy.ops.mesh.primitive_plane_add(size=tam, location=(0, 0, z)); o = bpy.context.object; o.visible_camera = False; o.data.materials.append(mat('piso', '#E9DFD0', .9)); return o


def camara(mira, dist, elev=12, azim=0, lente=70, dz=0.):
    e, a = math.radians(elev), math.radians(azim); m = Vector(mira); p = m + Vector((dist * math.cos(e) * math.sin(a), -dist * math.cos(e) * math.cos(a), dist * math.sin(e)))
    c = bpy.data.cameras.new('cam'); c.lens = lente; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; o = bpy.data.objects.new('cam', c); o.location = p; o.rotation_euler = (m - p).to_track_quat('-Z', 'Y').to_euler(); c.shift_y = dz
    bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o; return o


def foto(ruta):
    import io, contextlib
    s = bpy.context.scene; s.render.filepath = str(ruta); bpy.ops.render.render(write_still=True)
