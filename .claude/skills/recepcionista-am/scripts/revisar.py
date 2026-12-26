#!/usr/bin/env python3
"""Revisor y libreta de Recepcionista-AM. Python 3.8 o más nuevo, sin instalar nada.

  revisar.py estado                                qué datos faltan y qué quedó pendiente
  revisar.py dato pagos "efectivo y transferencia" guarda lo que dijo el dueño
  revisar.py precio "Frijoles La Olla AM" 35       precio confirmado (vale 15 días)
  revisar.py hay "Frijoles La Olla AM" si          existencia confirmada (vale hoy)
  revisar.py cuenta "2 x Frijoles" "1 x Pepsi"     suma con precios confirmados
  revisar.py revisa turno.json                     revisa todas las respuestas del turno
  revisar.py anota enviado turno.json 1 3          enviado, pendiente o sin_contestar
  revisar.py resuelto 3                            cierra el pendiente 3
  revisar.py tarifa externa 30                     envío mínimo por zona: colonia, externa o norte
  revisar.py sincroniza app.json                   copia precios, zonas y tarifas de la app de entregas
  revisar.py reporte                               lo que pasó hoy

turno.json es una lista. Lo que escriben los clientes va ahí, nunca en la línea de comandos:
  [{"cliente": "Ana", "pregunta": "¿Tienen frijoles?", "respuesta": "Sí hay. La bolsa cuesta $35.",
    "productos": ["Frijoles La Olla AM"], "cuenta": [], "nota": "preguntó por frijoles"}]
"productos", "cuenta", "nota", "colonia" y "cp" son opcionales. Con "colonia" calcula el envío. Sin "respuesta", el mensaje no se contesta.

Todo queda en ~/.claude/recepcionista-am/ (o en la carpeta de $RECEPCIONISTA_HOME).
"""
import argparse
import csv
import json
import os
import re
import sys
import unicodedata
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

CASA = Path(os.environ.get("RECEPCIONISTA_HOME") or Path.home() / ".claude" / "recepcionista-am").expanduser()
DATOS, BITACORA = CASA / "datos.json", CASA / "bitacora.json"
SKILL = Path(__file__).resolve().parent.parent
INICIALES, ZONAS = SKILL / "datos-iniciales.json", SKILL / "references" / "zonas.csv"

TELEFONO = "6141887035"
ABRE, CIERRA = (9, "am"), (9, "pm")
DIAS_PRECIO = 15
PALABRAS_MAX = 45
CHIHUAHUA = timezone(timedelta(hours=-6))  # sin horario de verano desde 2022
FESTIVOS = {(12, 24), (12, 25), (12, 31), (1, 1)}
ESTADOS = ("enviado", "pendiente", "sin_contestar")
CLAVES = {
    "pagos": "formas de pago",
    "domicilio": "si llevan, a dónde y cuánto cuesta",
    "apartados": "si apartan y cuánto tiempo",
    "cambios": "cambios y devoluciones",
    "facturas": "si facturan",
    "promociones": "promociones vigentes",
    "fiado": "qué se contesta si piden fiado",
    "horario_especial": "horario de días festivos",
    "tiempo_entrega": "en cuánto tiempo llega un pedido",
    "enlaces": "otros enlaces permitidos",
}

# Los patrones se comparan contra el texto en minúsculas y sin acentos.
PROMESAS = {
    "pagos": r"efectivo|transferencia|tarjeta|mercado pago|spei|deposito|terminal|\bbonos\b|\bvales\b",
    "domicilio": r"domicilio|(?<!te )(?<!le )\benvios?\b|enviamos|te l[oa]s? llev|llevamos|repart|entregamos en tu",
    "apartados": r"\bapart(o|e|amos|ad|ar)|te l[oa]s? (guard|separ)|guardamos|separamos",
    "cambios": r"devoluci|devolvemos|reembols|te l[oa]s? (cambi|repon)|regresamos (el|tu) dinero",
    "facturas": r"factur",
    "promociones": r"descuent|promoci|\bofertas?\b|gratis|rebaja|\b\dx\d\b|\d ?%|te l[oa]s? dejo en",
    "fiado": r"\bfiad|\bfiamos|te fio|a credito",
    "tiempo_entrega": r"\ben (unos |unas |menos de )?\d+ ?(min|hora)|media hora|llega(mos|n)? (en|a las)|en un rato",
}
# Lo que suele escribir un cliente cuando pregunta por lo mismo.
PREGUNTAS = {
    "pagos": r"|\bpagar\b|\bpago con",
    "domicilio": r"|\b(llevan|traen|mandan|envian|reparten)\b|hasta mi casa",
    "apartados": r"|\bapart|me l[oa]s? (guard|separ)",
    "cambios": r"|me l[oa]s? cambian|regresar(l[oa])?\b",
    "facturas": "",
    "promociones": r"|menos\b|ultimo precio|mas barato|me l[oa]s? dej",
    "fiado": r"|\bfian\b|fiar|te l[oa]s? pago (despues|luego|el)",
    "tiempo_entrega": "",
}
PAGOS = {"terminal": r"tarjeta|terminal", "transferencia": r"transferencia|spei|deposito", "mercado pago": r"mercado pago",
         "efectivo": r"efectivo", "bonos": r"\bbonos?\b|\bvales?\b"}
GRUPOS = {"colonia": "a", "externa": "b", "norte": "c"}  # letras que usa la app de entregas
NOMBRE_GRUPO = {"a": "tu colonia", "b": "externa", "c": "norte", "m": "tarifa guardada"}
# "Te confirmo si llevamos" deja la duda abierta; "te confirmo que sí llevamos" ya prometió. Aquí importan los acentos.
DUDA = re.compile(r"\bdéjame (confirm|revis|pregunt|verific|chec)\w*(?! que\b|[:,])"
                  r"|\bte (l[oa]s? )?(confirmo|confirmamos|digo|decimos|aviso|avisamos)\b(?! que\b|[:,])"
                  r"|\b(reviso|revisamos|revisa|checo|checamos|pregunto|verifico|verificamos)\b(?! que\b|[:,])")
AFIRMA = r"^\W*(si|claro|por supuesto|con gusto|va|simon|asi es|desde luego|sin problema|no)\b"
SERVICIOS = r"carniceria|abarrotes|bebidas frias|botanas|la olla am|whatsapp|abierto|de todo"
EXISTENCIA = r"\b(hay|tenemos|manejamos|(nos )?quedan?|disponibles?|se (acabo|agoto)|agotad[oa]s?)\b"
ALCOHOL = r"cerveza|caguama|tequila|mezcal|whisk|vodka|licor|tecate|carta blanca|michelob|bud light"
VACIAS = set("de la el los las con sin y en un una al del por para bolsa bolsas pieza piezas kilo kilos litro litros am olla".split())


class Problema(Exception):
    """Error explicado en palabras sencillas."""


def simple(t):
    t = unicodedata.normalize("NFD", t.lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def queda_en_duda(frase, patron):
    """True si la frase avisa que falta confirmar antes de tocar el tema, y no lo afirma después con un «sí»."""
    duda, tema = DUDA.search(frase), re.search(patron, simple(frase))
    return bool(duda and tema and duda.start() < tema.start() and not re.search(r"\bsí\b", frase[duda.end():tema.end()]))


def ahora():
    fijo = os.environ.get("RECEPCIONISTA_AHORA")
    return datetime.fromisoformat(fijo).replace(tzinfo=CHIHUAHUA) if fijo else datetime.now(CHIHUAHUA)


def lee(ruta, vacio):
    if not ruta.exists():
        return vacio
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except ValueError:
        raise Problema(f"El archivo {ruta} está dañado. No lo sobrescribo: ábrelo o muévelo antes de seguir.")


def guarda(ruta, algo):
    CASA.mkdir(parents=True, exist_ok=True)
    temporal = ruta.with_suffix(".tmp")
    temporal.write_text(json.dumps(algo, ensure_ascii=False, indent=1), encoding="utf-8")
    temporal.replace(ruta)


def datos():
    d = lee(DATOS, None)
    if d is None:
        d = lee(INICIALES, {})
    for k in ("datos", "precios", "hay", "tarifas", "zonas"):
        d.setdefault(k, {})
    return d


def pesos(x):
    x = Decimal(x)
    return f"${x:,.0f}" if x == x.to_integral() else f"${x:,.2f}"


def cantidad(texto):
    try:
        x = Decimal(str(texto).replace("$", "").replace(",", "").strip())
    except InvalidOperation:
        x = Decimal(0)
    if not x.is_finite() or x <= 0:
        raise Problema(f"«{texto}» no es una cantidad válida.")
    return x


def claves_de(nombre):
    """Palabras que distinguen a un producto, en singular aproximado."""
    return {re.sub(r"(?<=[aeo])s$", "", p) for p in re.findall(r"[a-z0-9.]+", simple(nombre)) if p not in VACIAS}


def busca(nombre, opciones):
    """El producto guardado que corresponde a ese nombre, o None. Si hay varios, pide precisar."""
    for o in opciones:
        if simple(o) == simple(nombre):
            return o
    pedido = claves_de(nombre)
    hallados = [o for o in opciones if pedido and pedido <= claves_de(o)]
    if len(hallados) > 1:
        raise Problema(f"«{nombre}» puede ser: {'; '.join(hallados)}. Escribe cuál.")
    return hallados[0] if hallados else None


def precio_vigente(d, nombre):
    clave = busca(nombre, d["precios"])
    if not clave:
        raise Problema(f"No hay precio confirmado de «{nombre}». Pregúntale al dueño.")
    p = d["precios"][clave]
    dias = (ahora().date() - date.fromisoformat(p["fecha"])).days
    if dias > DIAS_PRECIO:
        raise Problema(f"El precio de «{clave}» se confirmó hace {dias} días. Pregunta si sigue igual.")
    return clave, Decimal(p["precio"])


def suma(d, renglones):
    total, detalle = Decimal(0), []
    for r in renglones:
        m = re.fullmatch(r"\s*(\d+(?:[.,]\d+)?)\s*[xX×]\s*(.+?)\s*", r)
        if not m:
            raise Problema(f"No entiendo «{r}». Escríbelo así: \"2 x Frijoles La Olla AM\".")
        n = cantidad(m.group(1).replace(",", "."))
        clave, p = precio_vigente(d, m.group(2))
        detalle.append((n, clave, p, n * p))
        total += n * p
    return total.quantize(Decimal("0.01")), detalle


def envio_de(d, colonia, cp=""):
    """(nombre, grupo, monto) de una colonia. El monto es None si el dueño todavía no lo define."""
    with open(ZONAS, encoding="utf-8") as h:
        todas = list(csv.DictReader(h))
    todas += [{"cp": "", "colonia": z["colonia"], "grupo": ""} for i, z in d["zonas"].items()
              if i.startswith("otra-") and z.get("colonia")]
    q, cp = simple(colonia).strip(), str(cp or "").strip()
    de_cp = [z for z in todas if not cp or z["cp"] == cp]
    hallo = [z for z in de_cp if simple(z["colonia"]) == q]
    # Un nombre a medias no se adivina: "Centro" no es "Centro Ladrillero Norte".
    parecidas = hallo if len(hallo) > 1 else [] if hallo else [z for z in de_cp if len(q) > 3 and q in simple(z["colonia"])]
    if parecidas:
        opciones = "; ".join(f"{z['colonia']} ({z['cp'] or 'agregada'})" for z in parecidas[:6])
        raise Problema(f"«{colonia}» no es exacta. ¿Será {opciones}? Pregúntale al cliente y escribe el nombre completo, o el \"cp\".")
    if not hallo:
        return colonia, "", None
    z = hallo[0]
    clave = (z["cp"] or "otra") + "-" + re.sub(r"[^a-z0-9]+", "-", simple(z["colonia"])).strip("-")[:90]
    propia = d["zonas"].get(clave, {})
    g = propia.get("g") or GRUPOS.get(z["grupo"], "q")
    monto = propia.get("monto") if g == "m" else d["tarifas"].get(g)
    return z["colonia"], g, None if monto is None else Decimal(str(monto))


# ------------------------------------------------------------------ la revisión

def revisa(texto, d, productos=(), cuenta=(), pregunta="", colonia="", cp=""):
    errores, avisos = [], []
    texto = unicodedata.normalize("NFC", texto.strip())
    if not texto:
        raise Problema("No llegó ningún texto.")
    s, q = simple(texto), simple(pregunta)
    con_acentos = [f for f in re.split(r"(?<=[.!?;])\s+", texto.lower()) if f]
    sin_enlaces = s

    # Forma
    if "\n" in texto:
        errores.append("Tiene saltos de línea. En Messenger, Enter envía el mensaje a medias: ponlo en un renglón.")
    if len(texto.split()) > PALABRAS_MAX:
        avisos.append(f"Son {len(texto.split())} palabras. Trata de quedar en menos de {PALABRAS_MAX}.")
    if re.search(r"!{2,}|\?{2,}", texto) or texto.count("!") > 1:
        avisos.append("Lleva muchos signos. La tienda habla tranquilo.")
    if re.search(r"estimad[oa] client|a la brevedad|inconvenientes|la mejor calidad", s):
        avisos.append("Suena a oficina. Dilo como vecino.")

    # Enlaces
    permitidos = [f"wa.me/52{TELEFONO}"] + re.findall(r"\S+", simple(d["datos"].get("enlaces", {}).get("valor", "")))
    permitidos = {re.sub(r"^https?://(www\.)?", "", e).rstrip("/,.") for e in permitidos}
    for e in re.findall(r"https?://\S+|\bwww\.\S+|\b[a-z0-9-]+\.(?:com|mx|net|org|app|io|ly|me|co|gl)\b\S*", s):
        sin_enlaces = sin_enlaces.replace(e, " ")
        if re.sub(r"^https?://(www\.)?|^www\.", "", e).rstrip("/,.;:!?)") not in permitidos:
            errores.append(f"Enlace no permitido: {e}")

    # Números largos: teléfonos y cuentas
    for n in re.findall(r"(?<![\d$])\+?\d(?:[\s.\-()]*\d){9,}", sin_enlaces):
        n = re.sub(r"\D", "", n)
        if n not in {TELEFONO, "52" + TELEFONO, "521" + TELEFONO}:
            errores.append(f"El número {n} no es el de la tienda." if len(n) < 14 else
                           "Parece una cuenta, CLABE o tarjeta. Esos datos los da el dueño, no este chat.")

    # Datos delicados e identidad
    if re.search(r"contrasena|\bnip\b|\bcvv\b|\bcurp\b|codigo (de|que)|numero de (tu |la )?tarjeta|clave interbancaria", s):
        errores.append("Pide o menciona un dato que nunca se pide por mensaje.")
    if re.search(r"\bsoy (una |un )?(persona|human[oa])|no soy (un |una )?(ro)?bot|no soy (una )?maquina", s):
        errores.append("No digas que eres una persona. Usa la respuesta honesta de SKILL.md.")
    if re.search(r"(recibimos|recibi|cayo|llego|quedo|confirmado|confirmamos|se reflejo)\b.{0,25}\b(pago|transferencia|deposito)"
                 r"|\b(pago|transferencia|deposito)\b.{0,25}(recibid|confirmad|reflejad|cayo|llego)",
                 re.sub(r"\bno recibimos (transferencia|deposito)s?", "", s)):
        errores.append("Da un pago por recibido. Solo el dueño lo confirma, después de ver su banco.")

    # Precios
    en_juego, total = {}, None
    for nombre in productos:
        clave = busca(nombre, d["precios"])
        if clave:
            en_juego[clave] = None
    if cuenta:
        total, detalle = suma(d, cuenta)
        en_juego.update({c: None for _, c, _, _ in detalle})
    palabras = claves_de(s)
    dichos = {c: claves_de(c) for c in d["precios"] if claves_de(c) and claves_de(c) <= palabras}
    # "Papas caseras grandes" no autoriza el precio de "Papas caseras".
    en_juego.update({c: None for c, k in dichos.items() if not any(k < otro for otro in dichos.values())})
    validos, vencidos = {total} if total is not None else set(), []
    envio, zona_ok = None, False
    if colonia:
        lugar, grupo, envio = envio_de(d, colonia, cp)
        zona_ok = envio is not None
        if zona_ok:
            validos |= {envio} | ({total + envio} if total is not None else set())
        elif grupo == "x":
            avisos.append(f"El dueño marcó {lugar} como «No llevamos».")
        elif not DUDA.search(texto.lower()):
            errores.append(f"«{lugar}» no tiene tarifa de envío. Pregúntale al dueño cuánto cobra.")
    for c in en_juego:
        try:
            validos.add(precio_vigente(d, c)[1])
        except Problema as e:
            vencidos.append(str(e))
    montos = [a or b for a, b in re.findall(
        r"\$ ?(\d[\d,]*(?:\.\d{1,2})?)|(\d[\d,]*(?:\.\d{1,2})?) ?(?:pesos|varos|mxn)", sin_enlaces)]
    tarifas = {Decimal(str(x)) for x in d["tarifas"].values()}
    if not colonia and len(tarifas) == 3 and re.search(r"envio|domicilio|llevamos", s):
        dichas = {Decimal(m.replace(",", "").rstrip(".") or 0) for m in montos}
        if tarifas <= dichas:  # explica las tres zonas completas
            validos |= tarifas
            zona_ok = True
        elif tarifas & dichas:
            errores.append("Da una tarifa de envío sin saber la colonia. Ponla en \"colonia\" o pregúntasela al cliente.")
    for m in montos:
        if Decimal(m.replace(",", "").rstrip(".") or 0) not in validos:
            errores.append(f"El monto ${m} no sale de un precio confirmado. " + (" ".join(vencidos) or
                           "Pon el producto en \"productos\" o \"cuenta\", o pregúntale al dueño."))
    if not montos and re.search(r"\b(cuestan?|valen?|sale en|salen en|total)\b[^.?]{0,12}\b\d", sin_enlaces):
        errores.append("Hay un precio sin signo $. Escríbelo con $ para poder revisarlo.")

    # Existencias
    hoy = ahora().date()
    for original in con_acentos:
        f = simple(original)
        if (f.endswith("?") or re.search(SERVICIOS, f) or not re.search(EXISTENCIA, f)
                or queda_en_duda(original, EXISTENCIA)):
            continue
        dice = not re.search(r"\b(no|ya no)\b[^,]{0,12}\b(hay|tenemos|manejamos|quedan?|disponible)|acabo|agot", f)
        nombres = list(productos) + [re.split(r"[xX×]", r, maxsplit=1)[-1].strip() for r in cuenta]
        nombres = nombres or [c for c in d["hay"] if claves_de(c) and claves_de(c) <= palabras]
        if not nombres:
            errores.append("Dice si hay o no hay, pero no sé de qué. Ponlo en \"productos\".")
        for nombre in nombres:
            clave = busca(nombre, d["hay"])
            dato = d["hay"].get(clave) if clave else None
            if not dato or dato["fecha"] != hoy.isoformat():
                errores.append(f"La existencia de «{nombre}» no está confirmada hoy. Pregúntale al dueño.")
            elif dato["hay"] != dice:
                errores.append(f"El dueño dijo que hoy {'sí' if dato['hay'] else 'no'} hay «{clave}», y la respuesta dice otra cosa.")

    if (re.search(r"\b(hay|tienen|venden|manejan|les queda)", q) and re.search(AFIRMA, s) and not re.search(SERVICIOS, q)
            and not re.search(EXISTENCIA, s) and not DUDA.search(texto.lower())
            and not (productos and all((d["hay"].get(busca(n, d["hay"])) or {}).get("fecha") == hoy.isoformat() for n in productos))):
        avisos.append("Da a entender que sí hay lo que pidió. ¿Está confirmado hoy?")

    # Promesas
    for clave, patron in PROMESAS.items():
        toca = any(re.search(patron, simple(f)) and not queda_en_duda(f, patron) for f in con_acentos)
        # "¿Llevan a domicilio?" "Sí, claro": la promesa está en la pregunta.
        asiente = re.search(patron + PREGUNTAS[clave], q) and re.search(AFIRMA, s) and not DUDA.search(texto.lower())
        if toca or asiente:
            dato = d["datos"].get(clave)
            if clave == "domicilio" and zona_ok:
                continue
            if clave == "pagos" and dato:
                dice = simple(dato["valor"])
                dicho = s + (" " + q if asiente else "")  # "claro" acepta lo que venía en la pregunta
                otros = [n for n, x in PAGOS.items() if re.search(x, dicho) and not re.search(x, dice)]
                if otros and not re.search(r"\bno\b", s):
                    errores.append(f"Ofrece {' y '.join(otros)}, y el dueño dijo: «{dato['valor']}».")
                    continue
            if dato:
                avisos.append(f"Habla de {CLAVES[clave]}. El dueño dijo: «{dato['valor']}» ({dato['fecha']}). Que coincida.")
            else:
                errores.append(f"Promete o niega algo sin confirmar ({CLAVES[clave]}). Pregunta y guárdalo con: dato {clave} \"...\"")

    # Horario
    especial = d["datos"].get("horario_especial")
    for original in con_acentos:
        f = simple(original)
        dudosa = DUDA.search(original)
        horario = re.search(r"\b(abrimos|abren|abiertos?|cerramos|cerrado|estamos de|horario)\b", f)
        festivo = re.search(r"navidad|nochebuena|ano nuevo|fin de ano|festivo|31 de dic|2[45] de dic|1 de enero"
                            r"|\bel (24|25|31)\b", f if not horario else f + " " + q)
        if not horario and not festivo:
            continue
        horas = {(int(h), m + "m") for h, m in re.findall(r"\b(\d{1,2})(?::\d{2})? ?([ap])\.? ?m\b", f)}
        if especial and (festivo or (hoy.month, hoy.day) in FESTIVOS):
            avisos.append(f"Horario especial: «{especial['valor']}» ({especial['fecha']}). Que coincida.")
        elif festivo and not dudosa:
            errores.append("Habla de un día festivo y ese horario no está confirmado.")
        elif (hoy.month, hoy.day) in FESTIVOS and not dudosa:
            errores.append("Hoy es día festivo. Confirma el horario antes de contestar.")
        elif horas - {ABRE, CIERRA} or re.search(r"24 horas", f):
            errores.append("El horario confirmado es de 9:00 am a 9:00 pm.")

    if re.search(ALCOHOL, s) and not re.search(r"\+ ?18|mayor(es)? de (18|edad)|identificacion", s):
        errores.append("Habla de alcohol. Agrega que se vende solo a mayores de 18.")
    if re.search(r"\$ ?0+\b", s) or re.search(r"\[[^\]]*\]|\{[^}]*\}", texto):
        errores.append("Quedó un hueco sin llenar.")
    return list(dict.fromkeys(errores)), list(dict.fromkeys(avisos))


# ------------------------------------------------------------------ comandos

def c_estado(a):
    d, faltan = datos(), []
    print("DATOS DEL DUEÑO")
    for k, que in CLAVES.items():
        v = d["datos"].get(k)
        if v:
            print(f"  {k}: {v['valor']} ({v['fecha']})")
        elif k != "enlaces":
            faltan.append(f"{k} ({que})")
    if faltan:
        print("  Falta: " + "; ".join(faltan))
    print("PRECIOS CONFIRMADOS")
    for c, p in sorted(d["precios"].items()):
        dias = (ahora().date() - date.fromisoformat(p["fecha"])).days
        print(f"  {c}: {pesos(p['precio'])}" + (f"  VENCIDO, hace {dias} días" if dias > DIAS_PRECIO else f" ({p['fecha']})"))
    if not d["precios"]:
        print("  Ninguno todavía.")
    if d["tarifas"]:
        print("ENVÍO DESDE: " + ", ".join(f"{n} {pesos(d['tarifas'][k])}" for n, k in GRUPOS.items() if k in d["tarifas"]))
    print("EXISTENCIAS DE HOY")
    hoy = [(c, h) for c, h in sorted(d["hay"].items()) if h["fecha"] == ahora().date().isoformat()]
    for c, h in hoy:
        print(f"  {c}: {'sí hay' if h['hay'] else 'no hay'}")
    if not hoy:
        print("  Ninguna confirmada hoy.")
    c_pendientes()


def c_pendientes():
    abiertos = [(i, r) for i, r in enumerate(lee(BITACORA, []), 1) if r["estado"] == "pendiente"]
    print("PENDIENTES")
    for i, r in abiertos:
        print(f"  {i}. {r['cliente']}: {r['nota']} (desde {r['fecha'][:16].replace('T', ' ')})")
    if not abiertos:
        print("  Ninguno.")


def c_dato(a):
    if a.clave not in CLAVES:
        raise Problema(f"No conozco «{a.clave}». Las claves son: {', '.join(CLAVES)}.")
    if not a.valor.strip():
        raise Problema("Falta el valor.")
    d = datos()
    d["datos"][a.clave] = {"valor": a.valor.strip(), "fecha": ahora().date().isoformat()}
    guarda(DATOS, d)
    print(f"Guardado. {a.clave}: {a.valor.strip()}")


def c_precio(a):
    d, p = datos(), cantidad(a.precio)
    clave = next((c for c in d["precios"] if simple(c) == simple(a.producto)), a.producto.strip())
    antes = d["precios"].get(clave)
    d["precios"][clave] = {"precio": str(p), "fecha": ahora().date().isoformat()}
    guarda(DATOS, d)
    print(f"Guardado. {clave}: {pesos(p)}" + (f" (antes {pesos(antes['precio'])})" if antes else ""))


def c_tarifa(a):
    d = datos()
    d["tarifas"][GRUPOS[a.zona]] = str(cantidad(a.monto))
    guarda(DATOS, d)
    print(f"Guardado. Envío {a.zona}: {pesos(cantidad(a.monto))}. Cámbialo también en la app de entregas.")


def c_sincroniza(a):
    try:
        app = json.loads(Path(a.archivo).expanduser().read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise Problema(f"No pude leer {a.archivo}: {e}")
    d, n = datos(), 0
    for p in app.get("productos", []):
        clave = next((c for c in d["precios"] if simple(c) == simple(p["nombre"])), p["nombre"])
        if p.get("activo") is False:
            d["precios"].pop(clave, None)
        elif p.get("fecha", "") >= d["precios"].get(clave, {}).get("fecha", ""):
            d["precios"][clave] = {"precio": str(cantidad(p["precio"])), "fecha": date.fromisoformat(p["fecha"]).isoformat()}
            n += 1
    if "zonas" in app:
        d["zonas"] = app["zonas"]
    d["tarifas"].update({k: str(cantidad(v)) for k, v in app.get("tarifas", {}).items() if k in GRUPOS.values()})
    guarda(DATOS, d)
    print(f"Listo: {n} precios, {len(d['zonas'])} colonias cambiadas y {len(d['tarifas'])} tarifas.")


def c_hay(a):
    d = datos()
    nombre = busca(a.producto, d["precios"]) or busca(a.producto, d["hay"]) or a.producto.strip()
    d["hay"][nombre] = {"hay": simple(a.valor) == "si", "fecha": ahora().date().isoformat()}
    guarda(DATOS, d)
    print(f"Guardado, solo por hoy. {nombre}: {'sí hay' if simple(a.valor) == 'si' else 'no hay'}")


def c_cuenta(a):
    total, detalle = suma(datos(), a.renglones)
    for n, c, p, t in detalle:
        print(f"  {n} x {c} a {pesos(p)} = {pesos(t)}")
    print(f"  Total: {pesos(total)}")


def turno(ruta):
    try:
        filas = json.loads(sys.stdin.read() if ruta == "-" else Path(ruta).expanduser().read_text(encoding="utf-8"))
    except OSError:
        raise Problema(f"No encuentro {ruta}.")
    except ValueError as e:
        raise Problema(f"{ruta} no es un JSON válido: {e}")
    if not isinstance(filas, list) or not filas or not all(isinstance(f, dict) and f.get("cliente") for f in filas):
        raise Problema("El turno debe ser una lista, y cada renglón necesita \"cliente\".")
    return filas


def c_revisa(a):
    d, detenidas = datos(), 0
    for i, f in enumerate(turno(a.turno), 1):
        texto = (f.get("respuesta") or "").strip()
        if not texto:
            print(f"{i}. {f['cliente']}: no se contesta. {f.get('nota', '')}".rstrip())
            continue
        try:
            errores, avisos = revisa(texto, d, f.get("productos") or [], f.get("cuenta") or [], f.get("pregunta") or "",
                                     f.get("colonia") or "", f.get("cp") or "")
        except Problema as e:
            errores, avisos = [str(e)], []
        detenidas += bool(errores)
        print(f"{i}. {f['cliente']}: {'DETENIDA' if errores else 'pasa'}")
        if f.get("colonia"):
            try:
                lugar, g, monto = envio_de(d, f["colonia"], f.get("cp") or "")
                print(f"     Envío a {lugar}: " + (f"{pesos(monto)} ({NOMBRE_GRUPO.get(g, g)})" if monto is not None else "sin tarifa"))
            except Problema:
                pass
        for e in errores:
            print("     ERROR  " + e)
        for v in avisos:
            print("     AVISO  " + v)
    print(f"{detenidas} por corregir." if detenidas else
          "Sin errores. Léelas contra lo que preguntó cada cliente y pide el visto bueno.")
    return 1 if detenidas else 0


def c_anota(a):
    filas, b = turno(a.turno), lee(BITACORA, [])
    if [n for n in a.numeros if not 1 <= n <= len(filas)]:
        raise Problema(f"El turno tiene {len(filas)} renglones.")
    for n in a.numeros:
        f = filas[n - 1]
        b.append({"fecha": ahora().isoformat(timespec="seconds"), "cliente": f["cliente"], "estado": a.estado,
                  "nota": f.get("nota") or (f.get("pregunta") or "")[:80]})
        print(f"Anotado. {f['cliente']}: {a.estado}")
    guarda(BITACORA, b)


def c_resuelto(a):
    b = lee(BITACORA, [])
    if not 1 <= a.numero <= len(b) or b[a.numero - 1]["estado"] != "pendiente":
        raise Problema(f"No hay un pendiente con el número {a.numero}.")
    b[a.numero - 1].update(estado="enviado", resuelto=ahora().isoformat(timespec="seconds"))
    guarda(BITACORA, b)
    print(f"Cerrado. {b[a.numero - 1]['cliente']}: {b[a.numero - 1]['nota']}")


def c_reporte(a):
    hoy = ahora().date().isoformat()
    de_hoy = [r for r in lee(BITACORA, []) if hoy in (r["fecha"][:10], r.get("resuelto", "")[:10])]
    for estado, titulo in (("enviado", "ENVIADAS HOY"), ("sin_contestar", "SIN CONTESTAR A PROPÓSITO")):
        filas = [r for r in de_hoy if r["estado"] == estado]
        print(f"{titulo}: {len(filas)}")
        for r in filas:
            print(f"  {r['cliente']}: {r['nota']}")
    c_pendientes()


def main():
    for flujo in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            flujo.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="orden", required=True)
    sub.add_parser("estado").set_defaults(f=c_estado)
    s = sub.add_parser("dato"); s.add_argument("clave"); s.add_argument("valor"); s.set_defaults(f=c_dato)
    s = sub.add_parser("precio"); s.add_argument("producto"); s.add_argument("precio"); s.set_defaults(f=c_precio)
    s = sub.add_parser("hay"); s.add_argument("producto"); s.add_argument("valor", choices=["si", "sí", "no"]); s.set_defaults(f=c_hay)
    s = sub.add_parser("tarifa"); s.add_argument("zona", choices=list(GRUPOS)); s.add_argument("monto"); s.set_defaults(f=c_tarifa)
    s = sub.add_parser("sincroniza"); s.add_argument("archivo"); s.set_defaults(f=c_sincroniza)
    s = sub.add_parser("cuenta"); s.add_argument("renglones", nargs="+"); s.set_defaults(f=c_cuenta)
    s = sub.add_parser("revisa"); s.add_argument("turno"); s.set_defaults(f=c_revisa)
    s = sub.add_parser("anota"); s.add_argument("estado", choices=ESTADOS); s.add_argument("turno")
    s.add_argument("numeros", type=int, nargs="+"); s.set_defaults(f=c_anota)
    s = sub.add_parser("resuelto"); s.add_argument("numero", type=int); s.set_defaults(f=c_resuelto)
    sub.add_parser("reporte").set_defaults(f=c_reporte)
    a = p.parse_args()
    try:
        return a.f(a) or 0
    except Problema as e:
        print("ERROR  " + str(e))
        return 1


if __name__ == "__main__":
    sys.exit(main())
