#!/usr/bin/env python3
from __future__ import annotations
import argparse,json,time,traceback,platform
from pathlib import Path
import torch
from PIL import Image,ImageOps
from diffusers import SanaSprintPipeline

FACTIONS=[
("INQUISICION","Inquisición Satánica","carmesí, escarlata, rojo sangre, naranja incandescente y negro carbón; luz en vitrales, hierro ritual y reflejos húmedos","jueces encapuchados, verdugos ceremoniales, escribas, soldados penitentes y relicarios de hueso"),
("BELLADONA","Órdenes de la Belladona","verde tóxico, lima ácido, esmeralda venenosa y negro vegetal; bioluminiscencia en esporas, savia y vidrio alquímico","jardineros monásticos, herbolarias, cirujanos delirantes, guardianes enmascarados y pacientes"),
("LUCIDEZ","Custodios de la Lucidez","blanco espectral, azul hielo, plata fría y azul acero; luz en espejos, archivos y geometría","archiveros ciegos, astrónomos, cartógrafos, custodios de máscaras espejadas y peregrinos"),
("CUPULA","Cúpula de los Soñadores","ultravioleta, púrpura profundo, fucsia eléctrico y oro viejo; resplandor en arquitectura imposible y polvo suspendido","oráculos velados, nobles rituales, monjes silenciosos, figuras con coronas vacías y testigos"),
("CHATARRA","Cónclaves de la Chatarra","cobre brillante, ámbar industrial, óxido naranja y carbón; neón en bobinas, soldaduras, tuberías y prótesis","mecánicos-sacerdotes, chatarreros, ingenieras, porteadores y soldados con prótesis"),
("AHOGADOS","Los Ahogados","turquesa luminoso, cian petróleo, verde marino y azul abisal; luz en agua, algas y vidrio erosionado","barqueros enmascarados, buzos rituales, pescadores, monjas ahogadas y guardianes anfibios"),
("EXILIO","Exiliados de las Murallas","amarillo azufre, rosa pálido, azul petróleo y negro ceniza; luz escasa en telas y fogatas","refugiados, mercaderes errantes, músicos ciegos, madres, desertores y peregrinos"),
("OSSARIO","Hermandades del Osario","marfil óseo, violeta grisáceo, rojo apagado y negro sepulcral; luz en relicarios y polvo de hueso","sepultureros, cantores funerarios, guardianes de criptas, penitentes y recolectores de nombres"),
("FERIA","Ferias de las Máscaras","fucsia, amarillo ácido, azul cobalto y negro tinta; luces teatrales en telas y espejos rotos","actores, titiriteros, tahúres, músicos, acróbatas y espectadores enmascarados"),
("FRONTERA","Territorios de Frontera","verde pálido, rojo oxidado, cian de tormenta y ceniza; luces de facciones enfrentadas","patrullas rivales, contrabandistas, exploradores, desertores y aldeanos atrapados")]
SCENES=[
("CATEDRAL","nave catedralicia quebrada","un tribunal bajo un rosetón roto, bancos convertidos en barricadas y campanas suspendidas"),
("JARDIN","jardín monástico contaminado","raíces que atraviesan criptas, estanques de savia luminosa, invernaderos rotos y pasarelas cubiertas de líquenes"),
("ARCHIVO","archivo vertical imposible","estanterías que suben por un pozo sin techo, puentes estrechos, libros encadenados y ascensores de jaula"),
("PUERTO","puerto de canales y diques","barcazas funerarias, grúas de hueso, almacenes inundados y faros dentro de torres inclinadas"),
("FABRICA","fábrica litúrgica abandonada","prensas monumentales, cintas de reliquias, hornos apagados y tuberías sobre frescos religiosos"),
("OSSARIO","osario excavado bajo la ciudad","nichos interminables, puentes entre columnas de hueso, campanas pequeñas y puertas selladas con cera"),
("MERCADO","mercado nocturno de reliquias","puestos bajo arbotantes, vendedores de recuerdos, animales extraños y compradores de objetos imposibles"),
("FORTALEZA","fortaleza sobre acantilados","murallas escalonadas, ascensores de contrapeso, almenas rotas, puentes colgantes y viviendas en roca"),
("INUNDACION","barrio inundado","azoteas conectadas por pasarelas, interiores visibles bajo el agua, barcas y señales reflejadas"),
("OBSERVATORIO","observatorio de maquinaria astral","cúpulas abiertas, lentes gigantes, relojes detenidos, escaleras helicoidales y mapas celestes")]
BEATS=[
"una niña sostiene un juguete de madera frente a una puerta recién aparecida en un muro antiguo",
"un trabajador descubre que una estatua respira mientras los demás continúan con sus tareas",
"dos facciones celebran ceremonias incompatibles en lados opuestos del mismo puente",
"una figura herida entrega una llave a un desconocido mientras una procesión cruza el fondo",
"un anciano limpia un retrato cuyo rostro cambia con cada relámpago"]
COMPS=[
"perspectiva profunda, siluetas legibles, primer plano narrativo, interacción en plano medio y fondo monumental",
"diagonal ascendente, escala colosal, habitantes diminutos y arquitectura que domina el encuadre",
"encuadre a través de un arco roto, varias capas de profundidad y punto focal humano reconocible",
"puentes, balcones y niveles superpuestos con acción distribuida y lectura visual clara",
"punto de vista bajo, arquitectura amenazante, personajes en silueta y detalles íntimos en primer plano"]
MATERIALS=["basalto mojado, hierro ennegrecido, cobre oxidado, vidrio emplomado y telas pesadas","piedra caliza erosionada, porcelana agrietada, raíces húmedas, latón viejo y cristal lechoso","mármol sucio, acero remachado, pergamino, cuero gastado y agua estancada","ladrillo ennegrecido, hueso tallado, cobre martillado, vidrio coloreado y ceniza","pizarra, hierro forjado, mosaicos rotos, madera hinchada y metal corroído"]
def make_prompts():
    out=[]
    for fi,f in enumerate(FACTIONS):
      for si,s in enumerate(SCENES):
       for vi,beat in enumerate(BEATS):
        n=len(out)+1; rival="introduce una pequeña intrusión cromática rival localizada en un objeto narrativo" if (fi+si+vi)%4==0 else ("reserva un cálido ámbar residual para una ventana doméstica o una vela" if (fi+si+vi)%4==1 else ("deja que la luz secundaria del entorno contamine solo los bordes de la paleta dominante" if (fi+si+vi)%4==2 else "usa sombras casi negras para separar fuentes luminosas con función narrativa"))
        p=(f"Ilustración narrativa original de MarperWorld, facción {f[1]}. Ubicación: {s[1]}; {s[2]}. Acción central: {beat}. "
           f"La facción se reconoce por vestuario, arquitectura, objetos rituales y conducta, nunca por texto: {f[3]}. "
           f"Paleta dominante obligatoria: {f[2]}. El escenario conserva su propia atmósfera; {rival}. "
           f"Composición vertical 2:3, 512x768, {COMPS[vi]}. Materialidad: {MATERIALS[(fi+si+vi)%5]}. "
           "Anime japonés seinen oscuro de alta gama, ilustración 2D dibujada a mano; personajes con diseño de manga seinen, rostros adultos expresivos, ojos estilizados proporcionados, siluetas elegantes y reconocibles, anatomía estilizada y dinámica, manos cuidadas, cabello por mechones definidos, vestuario y armaduras ornamentales. Lineart visible y deliberado, entintado fino con variación de grosor, contornos selectivos, sombras cel-shading de varios niveles combinadas con pintura digital y texturas de pincel. Fondos pictóricos extremadamente detallados, perspectiva cinematográfica, composición de key visual anime, iluminación dramática y profundidad atmosférica. Gothic cyberpunk solemne, barroco brutalista, decadencia sagrada, belleza siniestra. "
           "El neón debe integrarse físicamente en arquitectura, cuerpos, agua, humo, vidrio, tela y maquinaria; nunca como filtro global. Narrativa ambigua, contradicciones sin explicación. Marper nunca aparece ni se representa. "
           "Evitar por completo: realismo fotográfico, aspecto de concept art occidental hiperrealista, render 3D, CGI, plástico, estética de videojuego genérico, pintura sin lineart, anatomía realista occidental, chibi, moe infantil, ojos gigantes, proporciones infantiles, fantasía genérica, castillo genérico, steampunk limpio, sujeto aislado, fondo vacío, texto legible, letras, interfaz o marco de carta.")
        out.append({"id":f"MW-COLOR-{n:03d}","title":f"{f[1]} — {s[1]} — variación {vi+1}","faction_code":f[0],"faction":f[1],"scene_code":s[0],"scene":s[1],"seed":202612070+n,"aspect_ratio":"2:3","width":512,"height":768,"prompt":p})
    return out

def main():
 ap=argparse.ArgumentParser(); ap.add_argument("--batch",type=int,required=True); ap.add_argument("--batch-size",type=int,default=50); ap.add_argument("--width",type=int,default=512); ap.add_argument("--height",type=int,default=768); ap.add_argument("--steps",type=int,default=2); ap.add_argument("--threads",type=int,default=4); a=ap.parse_args()
 all_items=make_prompts()
 if len(all_items)!=500: raise SystemExit(f"Expected 500 prompts, got {len(all_items)}")
 Path("output/marperworld_color500").mkdir(parents=True,exist_ok=True)
 Path("output/marperworld_color500/prompts_500.json").write_text(json.dumps(all_items,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 start=a.batch*a.batch_size; items=all_items[start:start+a.batch_size]
 if not items: raise SystemExit("Empty batch")
 out=Path(f"output/marperworld_color500/batch_{a.batch:02d}"); out.mkdir(parents=True,exist_ok=True)
 torch.set_num_threads(a.threads); torch.set_num_interop_threads(1)
 report={"status":"starting","model_id":"Efficient-Large-Model/Sana_Sprint_1.6B_1024px_diffusers","device":"cpu","dtype":"bfloat16","batch":a.batch,"expected":len(items),"width":a.width,"height":a.height,"steps":a.steps,"torch":torch.__version__,"python":platform.python_version(),"threads":a.threads,"assets":[]}
 t0=time.time()
 try:
  pipe=SanaSprintPipeline.from_pretrained("Efficient-Large-Model/Sana_Sprint_1.6B_1024px_diffusers",torch_dtype=torch.bfloat16,use_safetensors=True,low_cpu_mem_usage=True); pipe.to("cpu"); pipe.set_progress_bar_config(disable=False)
  for item in items:
   tick=time.time(); gen=torch.Generator(device="cpu").manual_seed(item["seed"])
   with torch.inference_mode():
    result=pipe(prompt=item["prompt"],height=a.height,width=a.width,num_inference_steps=a.steps,guidance_scale=4.5,max_sequence_length=300,generator=gen)
   im=result.images[0].convert("RGB"); fn=f"{item['id']}.jpg"; im.save(out/fn,quality=94,optimize=True)
   report["assets"].append({"id":item["id"],"title":item["title"],"faction":item["faction"],"scene":item["scene"],"seed":item["seed"],"file":fn,"width":im.width,"height":im.height,"seconds":round(time.time()-tick,2),"prompt":item["prompt"]})
   (out/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8"); print(f"SAVED {item['id']}",flush=True)
  report["status"]="success" if len(report["assets"])==len(items) else "incomplete"
 except Exception as e:
  report["status"]="failed"; report["error"]=repr(e); report["traceback"]=traceback.format_exc(); print(report["traceback"],flush=True)
 finally:
  report["total_seconds"]=round(time.time()-t0,2); (out/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
  if report["assets"]:
   thumbs=[]
   for x in report["assets"]: thumbs.append(ImageOps.contain(Image.open(out/x["file"]).convert("RGB"),(192,288)))
   cols=5; sheet=Image.new("RGB",(cols*192,((len(thumbs)+cols-1)//cols)*288),(12,12,16))
   for i,im in enumerate(thumbs): sheet.paste(im,((i%cols)*192,(i//cols)*288))
   sheet.save(out/"contact_sheet.jpg",quality=90)
  (out/"README.md").write_text(f"# Color500 batch {a.batch}\nStatus: {report['status']}\nImages: {len(report['assets'])}/{len(items)}\nRuntime: {report['total_seconds']}s\n",encoding="utf-8")
 return 0 if report["status"]=="success" else 1
if __name__=="__main__": raise SystemExit(main())
