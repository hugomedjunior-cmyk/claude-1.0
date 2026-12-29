"""Recorta los productos de las fotos del estante con SAM (una caja y puntos por producto)."""
import sys, numpy as np, cv2, onnxruntime as ort
FOTOS, SALE, MOD = sys.argv[1:4]; SOLO = sys.argv[4:]
# nombre: (foto, caja, puntos dentro, puntos fuera, margen de contexto)
K = 1.106   # las cajas y puntos estan medidos sobre la foto a 1500x2000; el archivo mide 1659x2212
# nombre: (foto, caja, puntos dentro, puntos fuera, margen de contexto)
P = {
 'costena':  ('elote', (510, 122, 992, 798), [(750,300),(750,600),(640,700),(750,165),(900,700),(560,240)], [(450,500),(1080,700),(750,860),(1000,200)], 90),
 'delmonte': ('elote', (12, 155, 518, 1030), [(230,400),(230,650),(230,900),(250,190),(450,300),(440,900)], [(600,500),(250,1090),(560,900),(380,90)], 60),
 'maggi':    ('maggi', (475, 170, 952, 1732), [(740,320),(740,650),(700,1100),(700,1400),(700,1690),(560,1300),(860,1600)], [(500,330),(420,1400),(1000,1400),(600,1800),(560,560)], 100),
 'act':      ('act', (175, 612, 1385, 1372), [(480,860),(1070,740),(740,1100),(1200,1200),(300,1100),(300,660)], [(80,900),(150,1250),(700,560),(1430,1000),(700,1420)], 110),
 'tortilla': ('tortilla', (0, 125, 1500, 1985), [(700,600),(500,1100),(900,1500),(1100,900),(300,400),(1430,1400),(250,250)], [(900,200),(1400,350),(60,80),(1450,1900),(60,1960)], 0),
 'coca':     ('coca', (522, 272, 930, 1612), [(710,300),(720,450),(730,750),(730,1000),(750,1300),(700,1550),(600,900),(880,900)], [(450,950),(480,1150),(960,1000),(700,230),(980,600),(540,1300)], 110),
 'papel':    ('casa', (492, 160, 818, 458), [(700,320),(560,260),(620,420),(780,300)], [(650,80),(420,300),(840,470),(650,480)], 80),
 'fibras':   ('casa', (22, 1398, 380, 1782), [(200,1440),(200,1540),(180,1640),(180,1730)], [(420,1500),(200,1360),(10,1500),(400,1800)], 70),
 'panos':    ('casa', (980, 1355, 1475, 1665), [(1250,1450),(1040,1500),(1350,1590),(1400,1400)], [(1200,1330),(940,1600),(1250,1720)], 70),
 'ganchos':  ('casa', (410, 1412, 712, 1798), [(550,1500),(620,1580),(560,1700),(480,1740)], [(740,1600),(390,1500),(560,1380),(740,1780)], 70),
}
P = {n: (f, tuple(v*K for v in c), [(x*K, y*K) for x, y in s], [(x*K, y*K) for x, y in no], int(m*K)) for n, (f, c, s, no, m) in P.items()}
u8 = lambda f: np.clip(f, 0, 255).astype(np.uint8)
enc = ort.InferenceSession(MOD + '/sam_vit_b_01ec64.encoder.onnx', providers=['CPUExecutionProvider'])
dec = ort.InferenceSession(MOD + '/sam_vit_b_01ec64.decoder.onnx', providers=['CPUExecutionProvider'])
for n, (f, c, si, no, m) in P.items():
    if SOLO and n not in SOLO: continue
    im = cv2.imread(f'{FOTOS}/{f}.jpg'); H, W = im.shape[:2]; x0, y0, x1, y1 = map(int, (max(c[0]-m, 0), max(c[1]-m, 0), min(c[2]+m, W), min(c[3]+m, H)))
    r = im[y0:y1, x0:x1]; h, w = r.shape[:2]; gira = h > w   # el modelo espera 1024x684 acostado
    pts = np.array([(c[0],c[1]),(c[2],c[3])] + si + no, np.float32) - [x0, y0]; lab = np.array([2,3] + [1]*len(si) + [0]*len(no), np.float32)
    q = cv2.rotate(r, cv2.ROTATE_90_CLOCKWISE) if gira else r
    if gira: pts = np.stack([h - 1 - pts[:, 1], pts[:, 0]], 1); pts[0, 0], pts[1, 0] = min(pts[0, 0], pts[1, 0]), max(pts[0, 0], pts[1, 0])
    k = min(1024 / q.shape[1], 684 / q.shape[0]); nw, nh = round(q.shape[1]*k), round(q.shape[0]*k)
    x = np.zeros((684, 1024, 3), np.float32); x[:nh, :nw] = cv2.cvtColor(cv2.resize(q, (nw, nh), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)
    emb = enc.run(None, {'input_image': x})[0]; previo, tiene = np.zeros((1,1,256,256), np.float32), np.zeros(1, np.float32)
    for _ in range(3):
        ms, iou, low = dec.run(None, dict(image_embeddings=emb, point_coords=(pts * k)[None].astype(np.float32), point_labels=lab[None], mask_input=previo, has_mask_input=tiene, orig_im_size=np.array([684, 1024], np.float32)))
        j = int(np.argmax(iou[0])); previo, tiene = low[:, j:j+1], np.ones(1, np.float32)
    g = cv2.resize(ms[0, j][:nh, :nw], (q.shape[1], q.shape[0]), interpolation=cv2.INTER_CUBIC)
    if gira: g = cv2.rotate(g, cv2.ROTATE_90_COUNTERCLOCKWISE)
    ms = g[None, None]; j0, j = j, 0
    a = (ms[0, j] > 0).astype(np.uint8); nn, lb, st, _ = cv2.connectedComponentsWithStats(a); a = (lb == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    cs, _ = cv2.findContours(a, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); a[:] = 0; cv2.drawContours(a, cs, -1, 1, -1)
    G = np.zeros((H, W), np.uint8); G[y0:y1, x0:x1] = a * 255; cv2.imwrite(f'{SALE}/{n}_masc.png', G)
    al = cv2.GaussianBlur(cv2.erode(a.astype(np.uint8)*255, np.ones((3,3), np.uint8)), (0,0), 1.4); print(n, 'iou', round(float(iou[0, j0]), 3), 'area', int(a.sum()))
    v = r * (al[..., None]/255.) + np.array([60, 220, 60]) * (1 - al[..., None]/255.); cv2.imwrite(f'{SALE}/{n}_prueba.jpg', u8(v))
