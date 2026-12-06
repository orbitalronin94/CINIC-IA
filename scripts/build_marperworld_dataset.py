#!/usr/bin/env python3
"""Build the first human-curated MarperWorld dataset from the audited image inventory.

The curation decisions are deliberately conservative. Legacy prompt-tournament
images and external game references are not silently promoted to positives.
"""
from pathlib import Path
from collections import Counter, defaultdict
import hashlib, json, csv

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"training/marperworld_v1"
INVENTORY=BASE/"image_inventory.jsonl"
OUT=BASE

ROOT_POS={
"AbadíadeSilicio.jpeg","AguilaDePrometeo.jpeg","ArenaEgipcia.jpeg","ArenaGriega.jpeg",
"ArenaJaponesa.jpeg","ArenaNórdica.jpeg","Celda.jpeg","Consola.jpeg","Convento.jpeg",
"EscribaCiego.jpeg","FenrirCorrupto.jpeg","FenrirPuro.jpeg","IzanagieIzanamiCorruptos.jpeg",
"MaatPura.jpeg","Monje.jpeg","OsirisCorrupto.jpeg","OsirisPuro.jpeg","PrometeoCorrupto.jpeg",
"PrometeoPuro.jpeg","Scriptorium.jpeg","SombraQueTeHaceMirarAtrás.jpeg","Soñador.jpeg","ThorCorrupto.jpeg",
"CampanaDelJuicio.jpeg","ArchivoDeLosPendientes.jpeg","DiezmoDeLasAlmas.jpeg",
"ElJugueteDeMadera.jpeg","CapillaDeSantaMeloria.jpeg","ConcilioDeLosEnmascarados.jpeg",
"1796372403017.jpg","1796372419378.jpg","1796372465213.jpg",
"1796372474784.jpg","1796372480906.jpg","1796372486476.jpg"}
# Individually reviewed MARPERWORLD-ART-AUDIT-02 positives. Keep these decisions
# explicit in the builder so inventory refreshes cannot silently drop them.
ROOT_POS |= {
"ElCaballeroAnteLaVidrieraVioleta.jpeg","LaCatedralDeLosColoresRot.jpeg",
"LaCiudadBajoElCampanarioNeon.jpeg","LaMaquinaDeLasCampanas.jpeg",
"LaNecropolisBajoLaLunaAzul.jpeg","LaCampanaQueDesgarraElCielo.jpeg",
"ElColosoDeLaAvenida.jpeg","LaProcesionDeLosNinosSinSombra.jpeg",
"ElReyDeLasEspinasUltravioleta.jpeg","ElVerdugoDeLosSantos.jpeg",
"LaNoviaDelCorazonMecanico.jpeg","LaBestiaDeLaCatedralHundida.jpeg",
"ElNinoBajoElSolNegro.jpeg","ElConsejoDeLosUltimosMonjes.jpeg",
"ElDiezmoDelPozo.jpeg","ElInterrogatorioDeLaGlosa.jpeg",
"LasLlavesDeLaPenitente.jpeg","ElRefugioDeLosHuerfanos.jpeg"}
ROOT_NEG={
" EnemigoSombraPequeña.jpeg","AmaterasuPura.jpeg","GargolaDelCampanario.jpeg",
"HadesyPerséfoneCorruptos.jpeg","HadesyPerséfonePuros.jpeg","NiñaDeLaVela.jpeg",
"OrfeoCorrupto.jpeg","ThorPuro.jpeg","TsukuyomiPuro.jpeg"}
ROOT_REVIEW={"IsisPura.jpeg","OrfeoPuro.jpeg","TsukuyomiCorrupto.jpeg",
"1796372583614.jpg","1796372587956.jpg"}
SANA_ENV={
"scene_01_four_testimonies.png","scene_03_corrupted_saints.png",
"01_hub_scriptorium.png","02_hub_cloister.png","03_hub_scroll_cell.png",
"04_hub_console.png","05_hub_silicon_abbey.png","06_arena_greek.png",
"07_arena_norse.png","08_arena_egyptian.png","09_arena_japanese.png",
"10_special_final_mirror.png"}
SANA_REVIEW={"02_monk_glossator.png","07_lyre_pair.png","08_maat_balance.png",
"09_amaterasu_solar_disc.png","11_special_marper_dream.png"}
SANA_OBJECTS={"04_token_triptych.png","05_pomegranate_pair.png","06_mjolnir_pair.png",
"10_maat_feather.png","12_final_mirror.png","13_teal_ink_bottle.png",
"14_belladonna_flower.png","15_ergot_and_blank_scroll.png"}
SANA_NEG={
"01_dreamer.png","01_dreamer_stylus.png","02_monk_hologram_scroll.png",
"03_monk_token_rosary.png","03_prometheus_corrupt.png","04_prometheus_pure.png",
"04_token_triptych.png","05_orpheus_corrupt.png","05_pomegranate_pair.png",
"06_orpheus_pure.png","06_mjolnir_pair.png","07_thor_corrupt.png","08_thor_pure.png",
"10_fenrir_pure.png","09_fenrir_corrupt.png","10_maat_feather.png",
"11_hades_persephone_corrupt.png","12_hades_persephone_pure.png","11_isis_ankh.png",
"13_osiris_corrupt.png","14_osiris_pure.png","15_isis_pure.png","16_maat_pure.png",
"17_tsukuyomi_corrupt.png","18_tsukuyomi_pure.png","19_amaterasu_pure.png",
"20_izanagi_izanami_corrupt.png","21_marper_fragment.png","12_final_mirror.png",
"13_teal_ink_bottle.png","14_belladonna_flower.png","15_ergot_and_blank_scroll.png"}
INCOMING_SPRITES={
"el_escriba_ciego.jpeg":("character","strong_positive","Playable/NPC character concept; retain original and prepare transparent sprite derivative."),
"caballera_de_la_herejia.jpeg":("character","conditional_positive","Strong character concept; verify weapon readability and lower-edge crop."),
"peregrino_de_las_cenizas.jpeg":("character","strong_positive","Strong character concept; verify cloak margins and shadow separation."),
"medica_del_silencio.jpeg":("character","strong_positive","Strong character concept; verify staff silhouette and shadow separation."),
"monje_del_glosario.jpeg":("character","strong_positive","Strong character concept; simplify fine details only in derived game-size versions."),
"viuda_del_campanario.jpeg":("character","conditional_positive","Strong concept; review face-style consistency and silhouette at game scale."),
"astronomo_hereje.jpeg":("character","conditional_positive","Strong NPC concept; review equipment clutter and lower margin."),
"heredera_de_la_mascara.jpeg":("character","conditional_positive","Strong concept; normalize scale and verify mask/hand separation."),
"gargola_del_campanario.jpeg":("creature","concept_positive_regenerate_framing","Excellent creature concept; current action crop is not a full-body production sprite."),
"fenrir_corrupto.jpeg":("creature","strong_positive","Strong creature concept; verify paws, tail and safe margins."),
"devorador_de_escrituras.jpeg":("creature","positive_candidate","Lore-aligned creature concept; verify silhouette and small-scale readability."),
"ciervo_de_las_cenizas.jpeg":("creature","positive_candidate","Lore-aligned creature concept; verify silhouette and small-scale readability."),
"mariposa_de_vidrio.jpeg":("creature","positive_candidate","Lore-aligned creature concept; verify wing edges and small-scale readability."),
"gemelo_de_tinta.jpeg":("creature","positive_candidate","Lore-aligned creature concept; verify silhouette and small-scale readability."),
"santo_hueco.jpeg":("enemy","positive_candidate","Lore-aligned enemy concept; verify silhouette and small-scale readability."),
"novicia_sin_rostro.jpeg":("enemy","positive_candidate","Lore-aligned enemy concept; verify silhouette and small-scale readability."),
"portador_de_la_campana.jpeg":("enemy","positive_candidate","Lore-aligned enemy concept; verify silhouette and small-scale readability."),
"caballero_de_la_fe_rota.jpeg":("enemy","positive_candidate","Lore-aligned enemy concept; verify silhouette and small-scale readability."),
"monja_de_las_agujas.jpeg":("enemy","positive_candidate","Lore-aligned enemy concept; verify silhouette and small-scale readability."),
"soldado_de_la_abadia.jpeg":("enemy","positive_candidate","Lore-aligned enemy concept; verify silhouette and small-scale readability."),
"prometeo_corrupto.jpeg":("mythic_special","positive_candidate","Mythic encounter concept; confirm exact canon role before final training."),
"maat_balanzaviviente.jpeg":("mythic_special","positive_candidate","Mythic encounter concept; align with Maat's judging role."),
"orfeo_ultimo_musico.jpeg":("mythic_special","positive_candidate","Mythic encounter concept; confirm exact canon role before final training."),
"marper_fragmento_del_sueno.jpeg":("mythic_special","lore_reference_only","Marper must remain an ambiguous hypothesis, not a visible character/avatar; exclude from positive character training.")
}
REASONS={
"root_positive":"Visually reviewed legacy artwork; selected as a useful MarperWorld style/game-asset reference.",
"root_negative":"Visually reviewed; rejected for this style dataset due to chibi/kawaii proportions, framing or inconsistent rendering (not a judgement on the lore subject).",
"root_review":"Visually reviewed; promising but needs comparison/cleanup before positive training.",
"sana_env":"Visually reviewed contact sheets; strong environment/architecture concept with useful Marper palette, lighting and spatial language. Candidate positive, not yet a sprite/tile.",
"sana_new_canon":"Human-approved Sana Sprint 1.6B canon scene; positive style/environment training candidate after deduplication and deterministic split.",
"sana_neg":"Visually reviewed contact sheets; chibi/mascot character treatment or wrong asset presentation for the mature MarperWorld direction. Keep as reject/evaluation material only.",
"sana_review":"Visually reviewed contact sheets; useful subject/material idea but uncertain canon, silhouette or game-asset readiness. Hold out.",
"legacy":"Legacy seed tournament. Contact-sheet review shows substantial style/domain mismatch (monochrome generic anime, chibi variants, presentation sheets and character imagery in inconsistent folders). Preserve as reference only; not a positive training set.",
"external":"External/reference image. Excluded from model training pending explicit licence and intended-use verification.",
"derived":"Generated contact sheet, not a source training image."
}
def priority(row):
 p=row["path"]
 if p.startswith("art/") and p.endswith(".jpeg"): return 0
 if row["source_group"]=="sana_sprint_1_6b": return 1
 if row["source_group"]=="legacy_seed_tournament": return 2
 return 3

def main():
 rows=[json.loads(x) for x in INVENTORY.open(encoding="utf-8") if x.strip()]
 # Select a deterministic canonical file for exact byte-identical copies.
 byhash=defaultdict(list)
 for r in rows:
  if r.get("sha256"): byhash[r["sha256"]].append(r)
 canonical={}
 for h,group in byhash.items():
  canonical[h]=sorted(group,key=lambda x:(priority(x),x["path"]))[0]["path"]
 out=[]; counts=Counter(); train=[]; neg=[]; review=[]; excluded=[]; sana_style_buckets=defaultdict(list)
 for r in rows:
  p=r["path"]; name=Path(p).name; grp=r["source_group"]
  label="excluded_reference_only"; reason=REASONS["external"]; split="excluded"
  visual="contact_sheet_reviewed" if grp in {"legacy_root_art","sana_sprint_1_6b","legacy_seed_tournament"} else "not_visual_training_asset"
  if grp=="legacy_root_art":
   if name in ROOT_POS: label="positive_selected"; reason=REASONS["root_positive"]; split="train_candidate"; visual="manual_visual_review"
   elif name in ROOT_NEG: label="negative_selected"; reason=REASONS["root_negative"]; split="negative_only"; visual="manual_visual_review"
   elif name in ROOT_REVIEW: label="review_candidate"; reason=REASONS["root_review"]; split="holdout"; visual="manual_visual_review"
   else: label="review_candidate"; reason="Root art not explicitly classified; hold out."; split="holdout"
  elif grp=="sana_sprint_1_6b":
   if name in SANA_ENV: label="positive_selected"; reason=REASONS["sana_env"]; split="train_candidate"; visual="manual_contact_sheet_review"
   elif name in SANA_NEG: label="negative_candidate"; reason=REASONS["sana_neg"]; split="negative_only"; visual="manual_contact_sheet_review"
   elif name in SANA_REVIEW: label="review_candidate"; reason=REASONS["sana_review"]; split="holdout"; visual="manual_contact_sheet_review"
   else: label="review_candidate"; reason="Sana output not yet assigned to a confident class; hold out."; split="holdout"
  elif grp=="marper_v1_rejected_identity":
   label="negative_selected"; reason="User explicitly rejected the complete 151-image V1 shortlist for failing to resemble the original MarperWorld character designs. Use as hard-negative identity-fidelity/evaluation material only; not as ordinary diffusion positives."; split="negative_only"; visual="user_rejected_identity_mismatch"
  elif grp=="marper_v2_generated":
   label="review_candidate"; reason="Text-only V2 generation; not yet individually reviewed. Preserve provenance and hold out until reviewed."; split="holdout"; visual="pending_manual_review"
  elif grp=="incoming_mature_sprite":
   role,quality,note=INCOMING_SPRITES.get(name,("unknown","review_required","No per-asset decision; hold out."))
   # User originals are immutable canonical visual references, not automatic
   # training positives. Only explicitly approved derivatives may train.
   label="canonical_reference_only"; reason=note; split="excluded"; visual="manual_visual_review_user_reference"
  elif grp=="sana_tarot_major_arcana":
   label="positive_selected"; reason="All 22 Major Arcana illustrations explicitly approved by the user after visual review. Use as positive MarperWorld environment/style references only; do not teach card borders, titles or typography."; split="train_candidate"; visual="user_approved_all_22_tarot_illustrations"
  elif grp=="iris3b_generated":
   label="review_candidate"; reason="Iris-3B Turbo generated environmental candidates. Contact-sheet review shows strong gothic neon architecture but high scene repetition; retain all for review, with a provisional 25-image shortlist prioritized for full-resolution inspection. Not approved as training positives."; split="holdout"; visual="contact_sheet_reviewed_priority_shortlist_pending_full_review"
  elif grp=="legacy_seed_tournament":
   if r.get("category")=="character":
    label="negative_candidate"; reason="Legacy character tournament prompts explicitly requested chibi-seinen proportions. Preserve these 420 outputs as prompt-derived hard-negative candidates for review, not confirmed rejects and never positive training examples."; split="holdout"; visual="prompt_derived_candidate_not_confirmed"
   else:
    label="reference_only_style_mismatch"; reason=REASONS["legacy"]; split="excluded"; visual="contact_sheet_batch_review"
  elif grp=="derived_contact_sheet":
   label="derived_not_training"; reason=REASONS["derived"]; split="excluded"
  elif grp=="external_game_asset" or grp=="other_repository_image":
   label="external_reference"; reason=REASONS["external"]; split="excluded"
  is_dup=bool(r.get("sha256") and canonical.get(r["sha256"])!=p)
  if is_dup:
   split="duplicate_excluded"
  item={k:r.get(k) for k in ("asset_id","path","source_group","category","width","height","format","has_alpha","sha256")}
  item.update(curation_label=label,reason=reason,review_status=visual,split=split,
              exact_duplicate_of=canonical.get(r.get("sha256")) if is_dup else None)
  if grp=="sana_sprint_1_6b":
   if name in SANA_ENV: style_bucket="fit_environment_reference"
   elif name in SANA_OBJECTS: style_bucket="object_auxiliary_reference"
   elif name in SANA_REVIEW: style_bucket="individual_review_holdout"
   elif name in SANA_NEG: style_bucket="character_style_mismatch"
   else: style_bucket="unclassified_holdout"
   item["style_dataset"]=style_bucket
   if not is_dup: sana_style_buckets[style_bucket].append(item)
  if grp=="incoming_mature_sprite":
   role,quality,note=INCOMING_SPRITES.get(name,("unknown","review_required","No per-asset decision; hold out."))
   item.update(asset_role=role,quality_tier=quality,production_readiness="concept_art_requires_sprite_cleanup",
               lore_reference_only=(quality=="lore_reference_only"))
  out.append(item); counts[(label,split)]+=1
  if split=="train_candidate" and not is_dup: train.append(item)
  elif split=="negative_only" and not is_dup: neg.append(item)
  elif split=="holdout" and not is_dup: review.append(item)
  else: excluded.append(item)
 def write(name,items):
  (OUT/name).write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in items),encoding="utf-8")
 write("curation_manifest.jsonl",out); write("train_candidates.jsonl",train)
 write("negative_and_rejects.jsonl",neg); write("review_queue.jsonl",review)
 write("excluded_and_duplicates.jsonl",excluded)
 # Sana style partitions are separate, path-based datasets. No image bytes are copied,
 # and exact duplicates are excluded. Environment positives are NOT character positives.
 for bucket,items in sorted(sana_style_buckets.items()):
  write("sana_style_"+bucket+".jsonl",items)
 # Build identity preference drafts only where a user source reference and a rejected
 # V1 output share the same catalogue identity. They remain drafts, never auto-trained.
 review_path=ROOT/"cards/review_manifest.json"
 v1_path=ROOT/"cards/v1_selected_manifest.csv"
 preference_pairs=[]
 review_data={}
 if review_path.exists() and v1_path.exists():
  review_data=json.loads(review_path.read_text(encoding="utf-8"))
  with v1_path.open(encoding="utf-8",newline="") as f:
   v1_rows={row["card_id"]:row for row in csv.DictReader(f)}
  for source in review_data.get("candidates",[]):
   cid=source.get("card_id")
   selected=v1_rows.get(cid,{})
   preferred=source.get("source")
   rejected=selected.get("v1_selected_jpeg")
   if cid and preferred and rejected and (ROOT/preferred).is_file() and (ROOT/rejected).is_file():
    preference_pairs.append({
     "pair_id":f"identity_v1_{cid}",
     "category":source.get("category","character"),
     "prompt_id":f"marper_card_{cid}",
     "preferred":preferred,
     "rejected":rejected,
     "human_rationale":"Draft identity-fidelity comparison. The user explicitly rejected the V1 shortlist because these generated depictions did not resemble the original character designs. The original source is the identity reference; the V1 image is the rejected output. This is a draft comparison, not a claim that the source is a finished card illustration.",
     "reviewer":"user_feedback",
     "status":"draft",
     "metadata":{"preferred_model":"user_original_reference","rejected_model":"Sana Sprint 1.6B text-only V1 tournament","seed":None,"guidance_scale":None,"steps":None,"resolution":None,"comparison_type":"identity_reference_vs_rejected_generation","card_id":cid,"individual_pair_review":"pending"}
    })
 (OUT/"identity_preference_pairs_v1.jsonl").write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in preference_pairs),encoding="utf-8")
 # Keep user-authored character references in their own identity-positive split.
 # They are not finished card art and are not mixed with style/environment targets.
 identity_refs=[]
 if review_path.exists():
  for source in review_data.get("candidates",[]):
   if source.get("source") and (ROOT/source["source"]).is_file():
    identity_refs.append({
     "asset_id":f"identity_{source['card_id']}",
     "card_id":source["card_id"],"name":source["name"],
     "path":source["source"],"category":source.get("category","character"),
     "caption":f"MarperWorld canonical character identity reference: {source['name']}. Preserve the exact recognizable source design, silhouette, face, anatomy, clothing, materials and signature props. This is a character identity reference, not a finished environmental card illustration.",
     "source":"user_original_design","status":"identity_positive_reference_requires_background_preprocessing",
     "visual_notes":source.get("visual_notes","")
    })
 (OUT/"identity_positive_references.jsonl").write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in identity_refs),encoding="utf-8")
 expected_mapped=review_data.get("totals",{}).get("mapped_to_catalog",len(review_data.get("candidates",[])))
 if len(identity_refs)!=expected_mapped or len(preference_pairs)!=expected_mapped:
  ref_ids={x.get("card_id") for x in identity_refs}
  pair_ids={x.get("metadata",{}).get("card_id") for x in preference_pairs}
  expected_ids={x.get("card_id") for x in review_data.get("candidates",[])}
  raise RuntimeError(f"Identity dataset incomplete: expected={expected_mapped}, refs={len(identity_refs)}, pairs={len(preference_pairs)}, missing_refs={sorted(expected_ids-ref_ids)}, missing_pairs={sorted(expected_ids-pair_ids)}")
 summary={
 "dataset_id":"MARPERWORLD-CURATED-DATASET-V2",
 "status":"identity_aware_full_inventory_with_hard_negatives_and_draft_preference_pairs",
 "inventory_records":len(rows),"unique_sha256_assets":len(canonical),
 "exact_duplicate_extra_files":sum(1 for x in out if x["split"]=="duplicate_excluded"),
 "counts_by_label_split":[{"label":k[0],"split":k[1],"count":v} for k,v in sorted(counts.items())],
 "training_candidate_files":len(train),"negative_reject_files":len(neg),"v1_identity_reject_files":sum(1 for x in neg if x["source_group"]=="marper_v1_rejected_identity"),"holdout_review_files":len(review),"identity_preference_draft_pairs":len(preference_pairs),"identity_positive_reference_files":len(identity_refs),
 "sana_style_dataset_counts":{k:len(v) for k,v in sorted(sana_style_buckets.items())},
 "training_policy":"Positive candidates, canonical references, hard negatives, preference drafts and holdouts are separate. The 151 user-rejected V1 images are hard negatives/evaluation-only and never positive diffusion examples. 420 legacy chibi-prompt character outputs are unconfirmed negative candidates and remain in the review queue. 23 original user sprites are immutable identity references and separate identity-positive candidates. Text-only V2 outputs remain holdouts until individually reviewed. Negative examples are never mixed into ordinary positive diffusion training. Exact duplicates are excluded.",
 "limitations":"The identity pairs are draft comparisons derived from explicit user-level rejection of the V1 shortlist; each pair still needs individual review before preference training. Incoming sprites need alpha/background cleanup, normalized canvas and pivot, 96/128 px readability tests, near-duplicate review, accurate captions and final approval. Small-data fine-tuning must be a low-step pilot with a fixed holdout and identity prompts; this manifest alone does not authorize or start weight updates."
 }
 (OUT/"curated_dataset_summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps(summary,ensure_ascii=False))
if __name__=="__main__": main()
