"""Recorta los productos de las fotos del estante con SAM (cajas y puntos en pixeles de la foto original de 3000x4000)."""
import sys, numpy as np, cv2, onnxruntime as ort
FOTOS, SALE, MOD = sys.argv[1:4]; SOLO = sys.argv[4:]
# nombre: (foto, caja, puntos dentro, puntos fuera, margen de contexto)
P = {
 'roja':      ('163232', (400, 30, 1090, 1665), [(700,900),(540,120),(760,1500)], [(1000,1000),(1200,1500),(900,1700)], 150),
 'blanca':    ('163232', (1895,1590,2615,3315), [(2250,2500),(2150,1900),(2050,1700),(2400,3150)], [(1800,2700),(2700,2500),(2120,1560)], 150),
 'amarilla':  ('163232', (1905,450,2345,1185), [(2110,900),(2200,640),(2080,1100)], [(1850,900),(2400,1000),(2100,1250)], 150),
 'cuchillos': ('163232', (0,2360,440,3999), [(200,2550),(180,3100),(290,3100),(180,3800),(310,3800),(60,3100)], [(520,3000),(500,3700),(500,2400)], 200),
 'pinzas':    ('163232', (1000,2060,1320,3680), [(1130,2700),(1200,2900),(1080,2200)], [(900,2700),(1400,2700)], 200),
 'cepillo':   ('163237', (1715,1480,1945,2700), [(1810,1650),(1830,2400),(1810,2000)], [(1660,2300),(2000,2300),(1690,1800),(1990,1700)], 200),
 'palillos':  ('163235', (150,985,650,2905), [(400,1700),(380,2500),(420,1080)], [(700,2000),(100,2000),(690,1500)], 200),
 'encendedor':('163235', (2420,860,2790,2480), [(2600,1200),(2560,2100),(2700,1500)], [(2380,1500),(2900,1500)], 200),
 'charola':   ('163241', (0,2850,2160,3950), [(900,3100),(900,3600),(200,3400)], [(900,2600),(2350,3500)], 200),

 'kermato':   ('163235', (1410,3480,2540,3999), [(1620,3560),(1960,3560),(1600,3720),(1960,3740),(1570,3930),(1980,3950),(2420,3960),(1980,3800),(2230,3820)], [(1300,3700),(1800,3420),(2650,3600),(2300,3420)], 250),
 'colador':   ('163235', (1300,1120,2280,3210), [(1800,2600),(1500,2500),(2100,2800)], [(1200,2400),(2400,2600)], 200),
}
enc = ort.InferenceSession(MOD + '/sam_vit_b_01ec64.encoder.onnx', providers=['CPUExecutionProvider'])
dec = ort.InferenceSession(MOD + '/sam_vit_b_01ec64.decoder.onnx', providers=['CPUExecutionProvider'])
for n, (f, c, si, no, m) in P.items():
    if SOLO and n not in SOLO: continue
    im = cv2.imread(f'{FOTOS}/{f}.jpg'); H, W = im.shape[:2]; x0, y0, x1, y1 = max(c[0]-m, 0), max(c[1]-m, 0), min(c[2]+m, W), min(c[3]+m, H)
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
    v = r * (al[..., None]/255.) + np.array([60, 220, 60]) * (1 - al[..., None]/255.); cv2.imwrite(f'{SALE}/{n}_prueba.jpg', v)
