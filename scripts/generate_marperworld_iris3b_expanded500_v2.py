#!/usr/bin/env python3
"""MarperWorld Iris-3B Turbo INT8: second, independent 500-prompt campaign."""
from __future__ import annotations
import argparse, importlib.util, json, time, base64
from pathlib import Path
from io import BytesIO
import requests
from PIL import Image, ImageOps, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"scripts/generate_marperworld_expanded500.py"
OUT=ROOT/"output/marperworld_iris3b_expanded500_v2"

def load_base():
    spec=importlib.util.spec_from_file_location("mw_axes",BASE)
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def make_prompts():
    b=load_base()
    # Fresh narrative axes: not the first campaign's action/prop/camera combinations.
    EVENTS=[
      "una negociación diplomática se rompe cuando una reliquia comienza a emitir luz desde dentro de una caja sellada",
      "una patrulla encuentra un vagón detenido con todas las puertas abiertas y huellas que terminan en el techo",
      "dos facciones rivales deben sostener juntas una estructura que se desploma sobre un barrio habitado",
      "un juicio público se celebra mientras una inundación sube escalón a escalón por la plaza",
      "una ceremonia de duelo queda interrumpida por una señal luminosa procedente de una torre clausurada",
      "un grupo atraviesa una zona de cuarentena transportando un archivo que nadie admite haber escrito",
      "un personaje regresa a un lugar familiar y descubre que sus habitantes han cambiado los nombres de todas las calles",
      "un convoy de refugiados cruza una nave industrial mientras una procesión avanza en dirección contraria",
      "una ladrona devuelve discretamente un objeto robado y observa quién se atreve a recogerlo",
      "una máquina de mantenimiento abre por accidente una cámara antigua bajo un edificio en uso",
      "un duelo se aplaza para evacuar a civiles atrapados entre dos líneas de fuego",
      "un coro sin director continúa cantando en una galería vacía mientras los demás huyen",
      "un equipo improvisado intenta apagar un incendio químico sin destruir el jardín que crece sobre el tejado",
      "una figura entrega su uniforme y sus insignias antes de cruzar una puerta vigilada",
      "un mercado entero guarda silencio al pasar una caravana que transporta ataúdes transparentes",
      "una mensajera debe elegir entre entregar una carta o advertir a quienes aparecen nombrados en ella",
      "un guardián descubre que alguien ha reparado durante la noche una estatua que él mismo destruyó",
      "una expedición encuentra una escalera descendente construida en el interior de una columna hueca",
      "un grupo de trabajadores detiene una máquina para escuchar golpes procedentes de sus cimientos",
      "dos desconocidos protegen una pequeña llama mientras el viento atraviesa un puente suspendido",
    ]
    CASTS=[
      "tres personajes adultos con siluetas claramente distintas: una figura alta con armadura, una técnica compacta y un anciano desarmado",
      "dos rivales adultos separados por un objeto frágil, con lenguaje corporal opuesto y miradas legibles",
      "un personaje principal acompañado por cuatro habitantes del lugar realizando tareas cotidianas en segundo plano",
      "un pequeño grupo heterogéneo de viajeros, cada uno con equipo, edad, postura y vestuario diferenciados",
      "una figura adulta solitaria observada desde balcones por varias siluetas secundarias no idénticas",
      "dos hermanas adultas con vestuario contrastado, una vinculada a la institución y otra a la calle",
      "una cuadrilla de operarios adultos coordinando una tarea física alrededor de maquinaria enorme",
      "una persona herida escoltada por dos guardianes que discrepan sobre el destino",
      "un juez, una testigo y un escriba reunidos en una mesa demasiado pequeña para la sala",
      "una capitana veterana y una aprendiz adulta que intenta ocultar su miedo sin infantilizar su expresión",
    ]
    ARCH=[
      "la arquitectura debe mostrar al menos tres niveles conectados por escaleras, puentes, balcones o galerías",
      "la escena sucede en un espacio de transición: umbral, esclusa, vestíbulo, puente cubierto o pasaje entre distritos",
      "el lugar combina una estructura religiosa monumental con añadidos industriales posteriores, visibles y funcionales",
      "la localización debe parecer habitada: ropa tendida, reparaciones, puestos, señales, herramientas y rastros de actividad",
      "la arquitectura domina la composición sin convertir a los personajes en manchas ilegibles",
      "muestra una sección transversal de la ciudad con interiores iluminados y pasarelas exteriores superpuestas",
      "el escenario debe contener un elemento vertical reconocible: campanario, chimenea, torre de archivo o columna hueca",
      "usa una plaza irregular rodeada por fachadas góticas deformadas por reparaciones, ampliaciones y derrumbes",
      "representa una infraestructura hidráulica monumental atravesando edificios antiguos y viviendas improvisadas",
      "la localización debe tener una geometría memorable, evitando el pasillo centrado y la puerta con halo",
    ]
    BEATS=[
      "el gesto central debe expresar duda moral, no heroísmo triunfal",
      "la acción debe leerse en una fracción de segundo y conservar consecuencias visibles en el entorno",
      "el personaje principal no posa: está ocupado, interrumpido o reaccionando a algo fuera de cuadro",
      "el objeto narrativo debe cambiar la relación entre los personajes, no funcionar como simple accesorio",
      "deja una contradicción visual entre la ceremonia oficial y la vida precaria de quienes la rodean",
      "el momento debe transmitir una decisión irreversible sin explicar su resultado",
      "la escena debe sugerir una historia personal mediante un detalle pequeño y emocionalmente concreto",
      "construye tensión mediante distancias, miradas, manos y líneas de movimiento, no mediante explosiones gratuitas",
      "combina solemnidad institucional con un detalle doméstico inesperado",
      "la imagen debe dejar una pregunta abierta y evitar representar una respuesta definitiva sobre Marper",
    ]
    LIGHTS=[
      "fuentes de luz separadas y localizables: lámparas carmesí, reflejos de cobre y luz fría desde una ventana alta",
      "verde de belladonna emitido por recipientes, raíces y tubos de cultivo, con reflejos sobre piel y piedra húmeda",
      "blanco espectral de lentes de vigilancia, azul hielo en metal y sombras azul acero",
      "ultravioleta de vitrales astrales, fucsia en humo y oro viejo únicamente en superficies gastadas",
      "ámbar de hornos y soldadura, con rebote naranja sobre herramientas, rostros y vapor",
      "cian bajo el agua, turquesa sobre piedra sumergida y oscuridad azul en los niveles profundos",
      "amarillo de lámparas de refugio, rosa pálido en telas y azul petróleo en las sombras",
      "marfil de velas bajas, violeta grisáceo en nichos y rojo apagado en tejidos funerarios",
      "fucsia teatral y azul cobalto reflejados en espejos, con amarillo ácido en pequeñas señales",
      "cian de tormenta y verde pálido de faroles, con óxido rojo visible en las superficies mojadas",
    ]
    DETAILS=[
      "cables textiles grapados a piedra, pequeñas placas de mantenimiento y cristales sustituidos a mano",
      "vitrales rotos reparados con metal, nichos reutilizados y poleas que siguen funcionando",
      "tuberías con válvulas numeradas a mano, condensación y bandejas para recoger filtraciones",
      "altares convertidos en mostradores, bancos reparados y cortinas hechas con uniformes viejos",
      "raíces atravesando mosaicos, recipientes de cultivo, etiquetas de vidrio y herramientas de poda",
      "redes secándose sobre barandillas, boyas hechas con lámparas y marcas de nivel del agua",
      "huesos tallados reutilizados como bisagras, placas de nombres raspadas y polvo en los relieves",
      "puestos de comida bajo contrafuertes, toldos remendados y pequeños generadores protegidos de la lluvia",
      "lentes astrales, contrapesos, ruedas dentadas y cartas celestes cosidas sobre tela",
      "puertas blindadas con símbolos borrados, barricadas hechas con bancos y ventanas tapiadas desde dentro",
    ]
    NEG="Evitar anatomía rota, dedos fusionados, manos adicionales, ojos desalineados, rostros derretidos, extremidades duplicadas, perspectiva imposible, personajes clonados, cuerpos infantiles, chibi, moe, ojos gigantes, CGI, 3D, fotorrealismo, concept art occidental hiperrealista, fantasía medieval genérica, steampunk limpio, pasillos centrados repetidos, retrato estático, fondo vacío, neón como filtro global, texto, letras, logotipos, interfaz, marco de carta."
    out=[]
    for fi,f in enumerate(b.FACTIONS):
      for si,s in enumerate(b.SCENES):
       for vi in range(5):
        n=len(out)+1
        role=b.ROLES[(n*7+fi*3+si)%len(b.ROLES)]
        event=EVENTS[(n*9+si*3+vi)%len(EVENTS)]
        cast=CASTS[(n*3+fi+vi)%len(CASTS)]
        arch=ARCH[(n*7+si*2+fi)%len(ARCH)]
        beat=BEATS[(n*3+vi*2+fi)%len(BEATS)]
        light=LIGHTS[(fi+si+vi*3)%len(LIGHTS)]
        detail=DETAILS[(n*7+fi+si)%len(DETAILS)]
        weather=b.WEATHER[(n*3+si+vi)%len(b.WEATHER)]
        materials=b.MATERIALS[(n*5+fi+vi)%len(b.MATERIALS)]
        silhouette=b.SHAPE[(n*3+si+fi)%len(b.SHAPE)]
        p=(
          f"MARPERWORLD / ILUSTRACIÓN NARRATIVA {n:03d}. Crea una escena original completa, no una variación de retrato. "
          f"Facción: {f[1]}. Su identidad se expresa por prácticas, vestuario, materiales y arquitectura: {f[3]}. "
          f"Paleta de facción dominante: {f[2]}; transmite {f[4]} sin convertir toda la imagen en un monocromo. "
          f"Localización: {s[1]}. Integra estos rasgos espaciales: {s[2]}. {arch}. "
          f"Personaje focal: {role}; silueta y ropa: {silhouette}. Reparto y relaciones: {cast}. "
          f"Situación narrativa precisa: {event}. {beat}. "
          f"Iluminación física: {light}. La luz debe proceder de fuentes visibles y afectar de forma coherente a piel, telas, metal, piedra, agua y humo. "
          f"Clima y atmósfera: {weather}. Detalle ambiental específico: {detail}. "
          f"Materiales: {materials}; muestra desgaste real, reparaciones, humedad, hollín, arañazos y uso prolongado. "
          "Composición cinematográfica vertical 2:3 con lectura en tres planos: primer plano con una pista material, plano medio con la acción humana, fondo con arquitectura monumental y vida urbana. "
          "No centrar automáticamente al personaje. Usa diagonales, profundidad, desniveles, elementos parcialmente ocultos y relaciones espaciales claras. "
          "La anatomía debe ser sólida y deliberada: cráneo, cuello, hombros, codos, muñecas, caderas, rodillas y manos con articulaciones coherentes; cinco dedos cuando sean visibles, sin dedos pegados ni miembros extra. "
          "Rostros adultos de anime seinen japonés, rasgos expresivos, ojos proporcionados, mandíbula y nariz dibujadas, expresiones contenidas y distintas entre personajes. "
          "Lenguaje gráfico 2D dibujado a mano: lineart/entintado legible con variación de grosor, sombras cel-shading de varios niveles, pintura digital controlada en fondos, textura de pincel, detalles gráficos nítidos y siluetas separables. "
          "No imitar una captura de videojuego ni una ilustración 3D. Debe parecer un fotograma clave de una serie anime seinen oscura de gran presupuesto, con fondos góticos pictóricos y personajes claramente dibujados. "
          "Gótico monumental y vivido: arbotantes, bóvedas nervadas, rosetones, contrafuertes, criptas, osarios, campanarios, pasarelas, talleres y viviendas integradas en ruinas sagradas. "
          "Cyberpunk orgánico y decadencia sagrada: tecnología remendada, prótesis funcionales, neón incrustado en objetos y edificios, rituales institucionales y vida cotidiana bajo estructuras colosales. "
          "Belleza siniestra, melancolía, tensión moral, escala épica y detalles íntimos. Marper no aparece, no habla, no tiene avatar, símbolo ni representación confirmada; su ausencia forma parte del misterio. "
          f"NEGATIVE / CONTROL DE CALIDAD: {NEG} "
          "Sin texto ni tipografía. Imagen vertical 2:3 pensada para recorte a carta, cabeza, manos y objeto narrativo dentro de la zona segura central."
        )
        out.append({"id":f"MW-IRIS2-{n:03d}","title":f"{f[1]} / {s[1]} / variación {vi+1}","faction":f[1],"scene":s[1],
          "seed":202612090+n,"prompt":p,"negative_prompt":NEG,
          "axes":{"event":event,"cast":cast,"architecture":arch,"narrative_beat":beat,"lighting":light,"environment_detail":detail,
                  "weather":weather,"materials":materials,"silhouette":silhouette}})
    assert len(out)==500 and len({x["prompt"] for x in out})==500
    assert min(len(x["prompt"]) for x in out)>1500
    return out

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--start",type=int,required=True); ap.add_argument("--count",type=int,default=50)
    ap.add_argument("--api",default="http://127.0.0.1:8000"); ap.add_argument("--steps",type=int,default=4)
    a=ap.parse_args(); bank=make_prompts(); items=bank[a.start:a.start+a.count]
    if len(items)!=a.count: raise SystemExit("Invalid batch slice")
    folder=OUT/f"batch_{a.start:03d}_{a.start+a.count:03d}"; folder.mkdir(parents=True,exist_ok=True)
    (OUT/"prompts_500.json").parent.mkdir(parents=True,exist_ok=True)
    (OUT/"prompts_500.json").write_text(json.dumps(bank,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    report={"status":"running","model":"rupeshs/iris-3b-int8-ov","runtime":"FastSD CPU / OpenVINO INT8","start":a.start,
      "expected":len(items),"resolution_generated":"1024x1024","resolution_saved":"683x1024","steps":a.steps,"assets":[],"errors":[]}
    started=time.time()
    for item in items:
      tick=time.time()
      payload={"openvino_lcm_model_id":"rupeshs/iris-3b-int8-ov","use_openvino":True,"use_lcm_lora":False,
        "prompt":item["prompt"],"negative_prompt":item["negative_prompt"],"image_height":1024,"image_width":1024,
        "inference_steps":a.steps,"guidance_scale":1.0,"number_of_images":1,"seed":item["seed"],"use_seed":True,
        "use_tiny_auto_encoder":False,"use_safety_checker":False,"diffusion_task":"text_to_image","rebuild_pipeline":False}
      try:
        r=requests.post(a.api+"/api/generate",json=payload,timeout=3600); r.raise_for_status(); body=r.json()
        if body.get("error"): raise RuntimeError(str(body["error"]))
        imgs=body.get("images") or []
        if not imgs: raise RuntimeError("API returned no images")
        raw=base64.b64decode(imgs[0])
        with Image.open(BytesIO(raw)) as im:
          im=im.convert("RGB"); left=(im.width-683)//2
          im=im.crop((left,0,left+683,1024)); fn=item["id"]+".jpg"; im.save(folder/fn,"JPEG",quality=95,optimize=True)
        report["assets"].append({"id":item["id"],"title":item["title"],"faction":item["faction"],"scene":item["scene"],
          "seed":item["seed"],"prompt":item["prompt"],"axes":item["axes"],"file":fn,"width":683,"height":1024,
          "seconds":round(time.time()-tick,2),"bytes":(folder/fn).stat().st_size})
        print("OK",item["id"],"seconds",round(time.time()-tick,1),flush=True)
      except Exception as e:
        report["errors"].append({"id":item["id"],"error":repr(e)}); print("FAILED",item["id"],repr(e),flush=True)
      report["completed"]=len(report["assets"]); report["failed"]=len(report["errors"]); report["elapsed_seconds"]=round(time.time()-started,1)
      (folder/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    report["status"]="success" if len(report["assets"])==len(items) else ("partial" if report["assets"] else "failed")
    report["total_seconds"]=round(time.time()-started,1)
    (folder/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if report["assets"]:
      cols=5; cw,ch=137,205; rows=(len(report["assets"])+cols-1)//cols
      sheet=Image.new("RGB",(cols*cw,rows*(ch+22)),(12,10,18)); draw=ImageDraw.Draw(sheet)
      for i,row in enumerate(report["assets"]):
        with Image.open(folder/row["file"]) as im: thumb=ImageOps.fit(im.convert("RGB"),(cw,ch))
        x=(i%cols)*cw; y=(i//cols)*(ch+22); sheet.paste(thumb,(x,y)); draw.text((x+3,y+ch+3),row["id"],fill=(240,230,245))
      sheet.save(folder/"contact_sheet.jpg",quality=90)
    (folder/"README.md").write_text(f"# MarperWorld Iris second campaign\nStatus: {report['status']}\nGenerated: {len(report['assets'])}/{len(items)}\nPrompts are unreviewed candidates.\n",encoding="utf-8")
    return 0 if report["status"]=="success" else 1

if __name__=="__main__": raise SystemExit(main())
