#!/usr/bin/env python3
"""MarperWorld 500 — expanded combinatorial prompt engine for Sana Sprint 1.6B."""
from __future__ import annotations
import argparse, json, time, traceback, platform
from pathlib import Path
import torch
from PIL import Image, ImageOps
from diffusers import SanaSprintPipeline

FACTIONS = [
("INQUISICION","Inquisición Satánica","carmesí, escarlata, rojo sangre, naranja incandescente y carbón","jueces rituales, verdugos ceremoniales, escribas penitentes, soldados de procesión","autoridad, sacrificio, culpa institucional"),
("BELLADONA","Órdenes de la Belladona","verde tóxico, lima ácido, esmeralda venenosa y negro vegetal","herbolarias monásticas, cirujanos delirantes, jardineros, guardianes de invernadero","delirio, deseo, corrupción botánica"),
("LUCIDEZ","Custodios de la Lucidez","blanco espectral, azul hielo, plata fría y azul acero","archiveros, astrónomos, cartógrafos, custodios de máscaras espejadas","memoria, vigilancia, control"),
("CUPULA","Cúpula de los Soñadores","ultravioleta, púrpura profundo, fucsia eléctrico y oro viejo","oráculos velados, nobles rituales, monjes silenciosos, testigos de sueño","majestad, sueño, conocimiento prohibido"),
("CHATARRA","Cónclaves de la Chatarra","cobre brillante, ámbar industrial, óxido naranja y carbón","mecánicos-sacerdotes, ingenieras, chatarreros, porteadores con prótesis","supervivencia, deuda, reparación"),
("AHOGADOS","Los Ahogados","turquesa luminoso, cian petróleo, verde marino y azul abisal","barqueros enmascarados, buzos rituales, pescadores, guardianes anfibios","olvido, profundidad, duelo"),
("EXILIO","Exiliados de las Murallas","amarillo azufre, rosa pálido, azul petróleo y ceniza","refugiados, mercaderes errantes, músicos ciegos, desertores, madres viajeras","desplazamiento, escasez, resistencia"),
("OSSARIO","Hermandades del Osario","marfil óseo, violeta grisáceo, rojo apagado y negro sepulcral","sepultureros, cantores funerarios, guardianes de criptas, recolectores de nombres","muerte, memoria, custodia"),
("FERIA","Ferias de las Máscaras","fucsia, amarillo ácido, azul cobalto y negro tinta","actores, titiriteros, tahúres, músicos, acróbatas y fabricantes de máscaras","espectáculo, engaño, identidad"),
("FRONTERA","Territorios de Frontera","verde pálido, rojo oxidado, cian de tormenta y ceniza","patrullas rivales, contrabandistas, exploradores, desertores y aldeanos","conflicto, mezcla, frontera moral"),
]
SCENES = [
("CATEDRAL","nave catedralicia quebrada","rosetones rotos, tribunas altas, bancos convertidos en barricadas, campanas suspendidas y capillas laterales"),
("JARDIN","jardín monástico contaminado","raíces que rompen criptas, estanques de savia, invernaderos rotos, hongos bioluminiscentes y pasarelas de hierro"),
("ARCHIVO","archivo vertical imposible","pozo sin techo, estanterías interminables, puentes estrechos, libros encadenados y ascensores de jaula"),
("PUERTO","puerto de canales y diques","barcazas funerarias, grúas de hueso, almacenes inundados, faros inclinados y redes colgadas"),
("FABRICA","fábrica litúrgica abandonada","prensas monumentales, cintas de reliquias, hornos, tuberías sobre frescos y poleas industriales"),
("OSSARIO","osario excavado bajo la ciudad","nichos interminables, puentes entre columnas de hueso, campanas pequeñas, fosas y puertas selladas con cera"),
("MERCADO","mercado nocturno de reliquias","puestos bajo arbotantes, vendedores de recuerdos, animales extraños, lonas empapadas y vitrinas de objetos imposibles"),
("FORTALEZA","fortaleza escalonada sobre acantilados","murallas erosionadas, ascensores de contrapeso, almenas rotas, puentes colgantes y viviendas excavadas en roca"),
("INUNDACION","barrio antiguo inundado","azoteas conectadas por pasarelas, interiores visibles bajo el agua, barcas, cables sumergidos y señales reflejadas"),
("OBSERVATORIO","observatorio de maquinaria astral","cúpulas abiertas, lentes gigantes, relojes detenidos, escaleras helicoidales y mapas celestes mecánicos"),
]
ROLES = [
"una capitana veterana con prótesis de cobre y abrigo ceremonial remendado",
"un joven escriba adulto de rostro agotado, dedos manchados de tinta y máscara colgando del cinturón",
"una herbolaria anciana con trenzas grises, instrumental de vidrio y guantes teñidos de savia",
"un duelista penitente de armadura asimétrica y rostro surcado por cicatrices rituales",
"una cartógrafa ciega acompañada por un pequeño autómata de latón",
"un barquero corpulento con máscara de porcelana agrietada y capa empapada",
"una mecánica-sacerdotisa de brazos vendados, herramientas articuladas y mirada desafiante",
"un cantor funerario alto y delgado con campanillas cosidas al manto",
"una actriz enmascarada de porte elegante, maquillaje corrido y abanico metálico",
"un explorador fronterizo con capa de lona, botas embarradas y trofeos de viaje",
"una médica de campaña adulta con maletín de reliquias y uniforme improvisado",
"un niño no protagonista no aparece: sustituir por una mensajera adulta de baja estatura, rápida y desconfiada",
"un monje anciano de espalda encorvada que protege un relicario vacío",
"una guardiana anfibia con escamas discretas, arnés de buceo y ojos cansados",
"un noble arruinado con corona desmontada, ropas lujosas deterioradas y manos temblorosas",
"dos hermanas adultas de facciones parecidas, una con hábito ceremonial y otra con ropa de contrabandista",
"un soldado desertor con estandarte enrollado y armadura desparejada",
"una ingeniera de pelo rapado, tatuajes geométricos y una prótesis mecánica expuesta",
"un peregrino anciano que lleva un juguete de madera atado a la mochila",
"un juez ritual de rostro parcialmente cubierto por una placa de vidrio coloreado",
]
ACTIONS = [
"negocia en secreto un intercambio de reliquias mientras vigila una procesión que se aproxima",
"levanta una compuerta oxidada para liberar a personas atrapadas en el nivel inferior",
"descubre que el agua refleja una habitación que no existe sobre sus cabezas",
"entrega una llave ennegrecida a una desconocida sin revelar de dónde la obtuvo",
"se enfrenta a un antiguo aliado al otro lado de una pasarela que se está derrumbando",
"examina una estatua recién agrietada cuyo interior está lleno de flores vivas",
"dirige una evacuación silenciosa mientras caen cenizas luminosas desde el techo",
"repara una máquina ritual usando piezas incompatibles y una herramienta improvisada",
"escucha una confesión junto a una ventana mientras una multitud celebra al fondo",
"observa cómo dos ceremonias rivales comparten accidentalmente el mismo espacio",
"rescata un archivo mojado antes de que la tinta desaparezca en el agua",
"abre un relicario vacío y encuentra únicamente una fotografía quemada por los bordes",
"marca una ruta de huida sobre un mapa extendido en una mesa de autopsia",
"cubre con su propio manto una lámpara que atrae criaturas desde la oscuridad",
"atraviesa un puente cargando a un compañero herido mientras se apagan las señales",
"interrumpe una subasta al reconocer un objeto de su pasado",
"se arrodilla para escuchar un mecanismo que late detrás de un muro",
"desenmascara a un impostor sin que la multitud advierta el gesto",
"contempla una procesión desde un tejado, dividido entre intervenir o permanecer oculto",
"coloca una pequeña ofrenda en un umbral y se marcha antes de que alguien la vea",
]
LIGHTS = [
"contraluz carmesí de vitrales, reflejos de braseros y sombras negras muy profundas",
"bioluminiscencia verde bajo hojas mojadas, luz ácida filtrada por vidrio alquímico",
"luz fría de espejos, haces blancos volumétricos y destellos azul acero en metal pulido",
"resplandor ultravioleta desde el suelo, oro viejo en los bordes y fucsia suspendido en polvo",
"ámbar de hornos lejanos, chispas de soldadura y reflejos cobrizos sobre superficies aceitosas",
"luz cian refractada bajo el agua, destellos turquesa y oscuridad azul abisal",
"luz amarilla de fogatas protegidas por lonas, contraluz rosa pálido y niebla gris",
"luz marfil de velas funerarias, violeta grisáceo en la penumbra y rojo apagado en telas",
"focos teatrales fucsia y cobalto, reflejos amarillos en espejos rotos y sombras de telón",
"relámpagos cian de tormenta, faroles verdes distantes y brillos rojizos sobre piedra mojada",
"amanecer gris perla con una única franja de neón lateral",
"luz cenital dura atravesando polvo, con rebotes de color procedentes de charcos y cristales",
]
WEATHER = [
"lluvia fina que dibuja líneas sobre capas, piedra y metal",
"niebla baja que separa los niveles arquitectónicos sin borrar sus detalles",
"ceniza suspendida que atrapa pequeños puntos de luz",
"viento fuerte que deforma telas, estandartes y humo",
"humedad densa, superficies brillantes y gotas acumuladas en los bordes",
"nieve sucia mezclada con hollín en cornisas y hombros",
"vapor industrial que sale de rejillas y tuberías rotas",
"polvo seco que cae desde bóvedas y se acumula sobre objetos olvidados",
"llovizna bajo un cielo despejado, con reflejos fragmentados",
"atmósfera quieta e incómoda, sin partículas decorativas innecesarias",
]
PROPS = [
"una campana manual sin badajo, un mapa cosido y un frasco de vidrio opaco",
"un juguete de madera gastado, una cinta infantil descolorida y una llave antigua",
"un espejo de mano agrietado, una máscara sin ojos y un manojo de cartas selladas",
"un bisturí ceremonial, vendas manchadas y una caja de instrumental oxidado",
"un pequeño farol de aceite, un rosario de piezas mecánicas y una brújula rota",
"una corona desmontada, un guante de cuero y una placa de identificación raspada",
"una jaula vacía, una pluma metálica y una bolsa de semillas negras",
"un libro encadenado, un sello de cera y una fotografía parcialmente quemada",
"un arpón corto, una boya luminosa y una cuerda llena de nudos",
"un títere sin rostro, una ficha de juego y un espejo plegable",
"un estandarte enrollado, una insignia rota y una cantimplora abollada",
"un relicario de hueso, un cuenco de agua y una vela consumida",
]
CAMERAS = [
"plano general vertical con una figura pequeña y una arquitectura abrumadora, pero con silueta humana legible",
"plano medio bajo, rostro expresivo en primer término y líneas arquitectónicas que conducen al fondo",
"plano tres cuartos dinámico, gesto de acción congelado y diagonales que atraviesan la composición",
"vista elevada desde una galería, varios niveles de actividad y una ruta visual clara",
"encuadre a través de un arco roto, primer plano narrativo desenfocado y profundidad en tres planos",
"contrapicado cinematográfico, personaje en silueta parcial y estructura monumental recortada contra luz",
"plano lateral íntimo con paisaje urbano profundo visible detrás del personaje",
"composición triangular con dos personajes enfrentados y un objeto narrativo entre ambos",
"vista desde detrás del hombro, manos y objeto en foco, escenario revelado progresivamente",
"plano panorámico oblicuo con puentes, balcones y pequeñas historias simultáneas",
]
MATERIALS = [
"basalto mojado, hierro ennegrecido, cobre oxidado, vidrio emplomado y terciopelo gastado",
"piedra caliza erosionada, porcelana agrietada, raíces húmedas, latón viejo y cristal lechoso",
"mármol sucio, acero remachado, pergamino, cuero usado y agua estancada",
"ladrillo ennegrecido, hueso tallado, cobre martillado, vidrio coloreado y ceniza",
"pizarra, hierro forjado, mosaicos rotos, madera hinchada y metal corroído",
"cerámica esmaltada, seda pesada, cadenas negras, plata deslustrada y cristal empañado",
"cemento agrietado, cables textiles, goma envejecida, acero azulado y pintura descascarada",
"madera de barco, sal incrustada, bronce verdoso, redes húmedas y piedra erosionada",
"papel amarillento, cuero cosido, cristal tallado, hierro fino y polvo acumulado",
"lona remendada, cuero embarrado, piedra volcánica, hueso pulido y latón sin brillo",
]
SHAPE = [
"capas de ropa asimétricas, cuello alto y silueta larga",
"armadura ceremonial segmentada, hombreras distintas y faldones pesados",
"uniforme funcional intervenido con símbolos cosidos y herramientas visibles",
"manto translúcido sobre ropa de trabajo, con bordes quemados",
"arnés técnico, correas cruzadas y piezas mecánicas integradas en el vestuario",
"vestido estructurado con placas rígidas y mangas amplias",
"capa corta de viaje, botas altas y accesorios de supervivencia",
"túnica funeraria con bordados geométricos y piezas de hueso",
"ropa teatral en capas, máscara desmontable y telas de alto contraste",
"gabán largo con protecciones improvisadas y costuras reparadas",
]

def pick(seq, i, mul, add=0):
    return seq[(i * mul + add) % len(seq)]

def make_prompts():
    out=[]
    for fi,f in enumerate(FACTIONS):
      for si,s in enumerate(SCENES):
       for vi in range(5):
        n=len(out)+1
        # Coprime strides distribute secondary dimensions across the complete 500-item grid.
        role=pick(ROLES,n,7,fi*3+si)
        action=pick(ACTIONS,n,11,vi*3+si)
        light=pick(LIGHTS,n,5,fi+si*2)
        weather=pick(WEATHER,n,7,si+vi)
        prop=pick(PROPS,n,5,fi*2+vi)
        camera=pick(CAMERAS,n,3,si+fi)
        material=pick(MATERIALS,n,7,fi+vi)
        shape=pick(SHAPE,n,3,fi*2+si)
        accent = [
          "introduce un único acento cromático de una facción rival en un objeto pequeño con significado narrativo",
          "mantén la paleta de la facción dominante y deja que el entorno contamine solo reflejos y bordes",
          "separa las fuentes de luz por planos; evita mezclar todos los colores en una neblina uniforme",
          "reserva una pequeña luz cálida doméstica como contrapunto emocional a la escena",
          "usa sombras casi negras para que cada fuente luminosa tenga una función visual precisa",
        ][(fi*2+si+vi)%5]
        p=(
          f"Ilustración narrativa original para MarperWorld. Escena {n:03d} de una colección de arte de fantasía gótica cyberpunk; "
          f"facción: {f[1]}, reconocible por su lenguaje visual, arquitectura, vestuario y costumbres, no por letras ni emblemas escritos. "
          f"Localización: {s[1]}; representa con claridad {s[2]}. "
          f"Personaje principal: {role}; su indumentaria combina {shape}. "
          f"Acción y conflicto del instante: {action}. La escena debe sugerir qué ocurrió antes y qué podría ocurrir después, sin explicarlo todo. "
          f"Paleta dominante obligatoria: {f[2]}; expresa {f[5]} mediante el color y los objetos. "
          f"Iluminación específica: {light}. Condiciones atmosféricas: {weather}. {accent}. "
          f"Objeto narrativo visible: {prop}; debe estar integrado en la acción y no colocado como decoración gratuita. "
          f"Composición: {camera}. Materialidad y desgaste: {material}. "
          "Diseña una jerarquía clara: rostro, gesto o interacción primero; objeto narrativo después; arquitectura y mundo en tercer plano. "
          "El escenario debe ocupar una parte sustancial de la imagen y contener microhistorias ambientales: señales deterioradas, cables, nichos, pasarelas, puestos, maquinaria, ventanas habitadas, restos de ceremonias y huellas de uso. "
          "Neón físicamente integrado en vitrales, tubos, prótesis, agua, humo, costuras, instrumentos o maquinaria; nunca un filtro global ni simples contornos luminosos. "
          "Estética anime japonés seinen oscuro dibujado en 2D: rostros adultos expresivos, ojos estilizados proporcionados, anatomía elegante y dinámica, manos bien construidas, siluetas memorables, cabello dibujado por mechones y vestuario ornamental con lógica funcional. "
          "Lineart visible y deliberado, entintado fino con variación de grosor, contornos selectivos, sombras cel-shading de varios niveles combinadas con pintura digital, textura de pincel y detalle gráfico. "
          "Fondos pictóricos densos y arquitectónicos, perspectiva cinematográfica, iluminación dramática, profundidad atmosférica y acabado de key visual anime de alta gama. "
          "Gothic cyberpunk solemne, barroco brutalista, decadencia sagrada, belleza siniestra, melancolía y tensión moral. "
          "No representar a Marper, ni como figura, rostro, silueta, dios, monstruo, símbolo explícito o presencia confirmada; el misterio debe permanecer fuera de campo. "
          "Retrato vertical 2:3, 512x768, imagen completa sin marco, sin texto, sin tipografía, sin interfaz. "
          "Evitar: fotorrealismo, concept art occidental hiperrealista, CGI, 3D, plástico, estética genérica de videojuego, pintura sin lineart, anatomía occidental realista, chibi, moe infantil, ojos gigantes, proporciones infantiles, fantasía medieval genérica, castillos genéricos, steampunk limpio, personajes clonados, capuchas repetidas, sujeto aislado, fondo vacío, neón como filtro, collage, letras o marco de carta."
        )
        out.append({"id":f"MW-EXP-{n:03d}","title":f"{f[1]} — {s[1]} — escena {vi+1}","faction_code":f[0],"faction":f[1],"scene_code":s[0],"scene":s[1],"variant":vi+1,"seed":202612080+n,"aspect_ratio":"2:3","width":512,"height":768,"prompt":p,
          "axes":{"character":role,"action":action,"lighting":light,"weather":weather,"prop":prop,"camera":camera,"materials":material,"silhouette":shape}})
    return out

def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("--batch",type=int,required=True); ap.add_argument("--batch-size",type=int,default=50)
 ap.add_argument("--width",type=int,default=512); ap.add_argument("--height",type=int,default=768)
 ap.add_argument("--steps",type=int,default=2); ap.add_argument("--threads",type=int,default=4)
 a=ap.parse_args()
 items=make_prompts()
 if len(items)!=500: raise SystemExit(f"Expected 500 prompts, got {len(items)}")
 root=Path("output/marperworld_expanded500"); root.mkdir(parents=True,exist_ok=True)
 (root/"prompts_500.json").write_text(json.dumps(items,ensure_ascii=False,indent=2)+"\\n",encoding="utf-8")
 start=a.batch*a.batch_size; batch=items[start:start+a.batch_size]
 if not batch: raise SystemExit("Empty batch")
 out=root/f"batch_{a.batch:02d}"; out.mkdir(parents=True,exist_ok=True)
 torch.set_num_threads(a.threads); torch.set_num_interop_threads(1)
 report={"status":"starting","model_id":"Efficient-Large-Model/Sana_Sprint_1.6B_1024px_diffusers","device":"cpu","dtype":"bfloat16","batch":a.batch,"expected":len(batch),"width":a.width,"height":a.height,"steps":a.steps,"torch":torch.__version__,"python":platform.python_version(),"threads":a.threads,"assets":[]}
 t0=time.time()
 try:
  pipe=SanaSprintPipeline.from_pretrained("Efficient-Large-Model/Sana_Sprint_1.6B_1024px_diffusers",torch_dtype=torch.bfloat16,use_safetensors=True,low_cpu_mem_usage=True)
  pipe.to("cpu"); pipe.set_progress_bar_config(disable=False)
  for item in batch:
   tick=time.time(); gen=torch.Generator(device="cpu").manual_seed(item["seed"])
   with torch.inference_mode():
    result=pipe(prompt=item["prompt"],height=a.height,width=a.width,num_inference_steps=a.steps,guidance_scale=4.5,max_sequence_length=300,generator=gen)
   im=result.images[0].convert("RGB"); fn=f"{item['id']}.jpg"; im.save(out/fn,quality=94,optimize=True)
   report["assets"].append({"id":item["id"],"title":item["title"],"faction":item["faction"],"scene":item["scene"],"seed":item["seed"],"file":fn,"width":im.width,"height":im.height,"seconds":round(time.time()-tick,2),"prompt":item["prompt"],"axes":item["axes"]})
   (out/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\\n",encoding="utf-8")
   print(f"SAVED {item['id']}",flush=True)
  report["status"]="success" if len(report["assets"])==len(batch) else "incomplete"
 except Exception as e:
  report["status"]="failed"; report["error"]=repr(e); report["traceback"]=traceback.format_exc(); print(report["traceback"],flush=True)
 finally:
  report["total_seconds"]=round(time.time()-t0,2); (out/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\\n",encoding="utf-8")
  if report["assets"]:
   thumbs=[ImageOps.contain(Image.open(out/x["file"]).convert("RGB"),(192,288)) for x in report["assets"]]
   cols=5; sheet=Image.new("RGB",(cols*192,((len(thumbs)+cols-1)//cols)*288),(12,12,16))
   for i,im in enumerate(thumbs): sheet.paste(im,((i%cols)*192,(i//cols)*288))
   sheet.save(out/"contact_sheet.jpg",quality=90)
  (out/"README.md").write_text(f"# MarperWorld expanded500 batch {a.batch}\\nStatus: {report['status']}\\nImages: {len(report['assets'])}/{len(batch)}\\nRuntime: {report['total_seconds']}s\\n",encoding="utf-8")
 return 0 if report["status"]=="success" else 1

if __name__=="__main__": raise SystemExit(main())
