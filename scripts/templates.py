"""Rebuilt DDXPlus sentence templates (original release_evidences_new.csv was unavailable).
Lines marked '*' reuse wording visible in the published figures or the public demo.
Format: evidence | positive sentence (or prefix, for valued evidence) | negative sentence"""
RAW = """
E_91*|I have a fever.
E_55*|I feel pain in my|I do not feel pain anywhere.
E_53*|I feel pain.
E_57*|The pain radiates to|The pain does not radiate to anywhere.
E_54*|The pain is|I cannot characterize the pain.
E_59*|On a scale of 0-10, the pace at which the pain appear is
E_56*|On a scale of 0-10, the pain intensity is
E_58*|On a scale of 0-10, the pain's location precision is
E_159|I lost consciousness.
E_133|The affected region is located on my|The affected region is not located anywhere specific.
E_129|I have lesions, redness or problems on my skin that I believe are related to my condition.
E_130|The color of the rash is|The rash has no particular color.
E_134|On a scale of 0-10, the intensity of the pain caused by the rash is
E_132|On a scale of 0-10, the swelling of the rash is
E_136|On a scale of 0-10, the severity of the itching is
E_135|The lesion is larger than 1cm.|The lesion is not larger than 1cm.
E_131|My lesions peel off.|My lesions do not peel off.
E_154|My skin is much paler than usual.
E_155*|I feel palpitations.
E_210|I have recently thrown up blood or something resembling coffee beans.
E_140|I have recently had stools that were black like coal.
E_51|I have had diarrhea or an increase in stool frequency.
E_75|I feel like I am choking or suffocating.
E_89|I constantly feel fatigued or have non-restful sleep.
E_114|I am more irritable or my mood has been very unstable recently.
E_82*|I feel lightheaded, dizzy, and about to faint.
E_148|I feel nauseous or feel like vomiting.
E_94|I have had chills or shivers.
E_220|I have pain that increases when I breathe in deeply.
E_161|I have recently had a loss of appetite or get full more quickly than usual.
E_179|I have noticed light red blood or blood clots in my stool.
E_162|I have had an involuntary weight loss over the last 3 months.
E_173|I have a burning sensation that starts in my stomach and goes up into my throat, with a bitter taste in my mouth.
E_33|I have pain that improves when I lean forward.
E_218|My symptoms increase with physical exertion but are alleviated with rest.
E_93|I have numbness, loss of sensation or tingling in my feet.
E_66*|I am experiencing shortness of breath or difficulty breathing in a significant way.
E_163|I have had vaginal discharge.
E_30|I feel my abdomen is bloated or distended.
E_127|I feel that my eyes produce excessive tears.
E_181*|I have nasal congestion.
E_88|I feel so tired that I am unable to do my usual activities or am stuck in bed all day long.
E_43|I have lost consciousness with violent and sustained muscle contractions or had an absence episode.
E_156|I have had weakness or paralysis on one side of my face.
E_144|I have diffuse muscle pain.
E_216|I have pain that increases with movement.
E_201*|I have a cough.
E_217|My symptoms are worse when lying down and alleviated while sitting up.
E_215|My symptoms get worse after eating.
E_64|I feel out of breath with minimal physical effort.
E_96|I have gained weight recently.
E_16*|I feel anxious.
E_50*|I have had significantly increased sweating.
E_97*|I have a sore throat.
E_9|I have swollen or painful lymph nodes.
E_76|I feel slightly dizzy or lightheaded.
E_102|I am consulting because I have high blood pressure.
E_65*|I have a feeling of discomfort/blockage when swallowing.
E_74|I have noticed a diffuse redness in one or both eyes.
E_205|I suddenly have difficulty opening my mouth or have jaw pain when opening it.
E_63*|I have difficulty articulating words/speaking.
E_128|I have felt like I was suffocating for a very short time and was unable to breathe or speak.
E_190|I have noticed that I produce more saliva than usual.
E_39|I have felt confused or disorientated lately.
E_212*|I have noticed a change in the tone of my voice.
E_206|I have painful mouth ulcers or sores.
E_52|I have double vision.
E_203|I have intense coughing fits.
E_38*|I have pain or weakness in my jaw.
E_172|I have a hard time opening or raising one or both eyelids.
E_84*|I feel weakness in both arms and/or both legs.
E_90|My muscle weakness increases with fatigue and/or stress.
E_211|I have vomited several times or have made several efforts to vomit.
E_166|I vomited after coughing.
E_112|I wheeze while inhaling or my breathing is noisy after coughing spells.
E_178|I have noticed unusual bleeding or bruising.
E_152|I have swelling in my|I do not have swelling anywhere.
E_151|I have swelling in one or more areas of my body.
E_45|I have been coughing up blood.
E_194|I have noticed a high pitched sound when breathing in.
E_83|I have noticed weakness in my facial muscles and/or eyes.
E_157|I have recently had numbness, loss of sensation or tingling in both arms and legs and around my mouth.
E_176|I have or have had weakness/paralysis in one or more of my limbs or in my face.
E_42|I have been in contact with or ate something that I am allergic to.
E_214|I have noticed a wheezing sound when I exhale.
E_150|I have been able to pass stools or gas since my symptoms increased.
E_32|I have a decrease in appetite.
E_221|My symptoms or pain increase with coughing, lifting a weight or forcing a bowel movement.
E_202|I have a whooping cough.
E_219|My symptoms are more prominent at night.
E_196|I have had surgery within the last month.
E_170|I have severe itching in one or both eyes.
E_77*|My cough produces colored or more abundant sputum than usual.
E_13|My symptoms have worsened over the last 2 weeks and progressively less effort is required to cause them.
E_14|I have chest pain even at rest.
E_169|My nose or the back of my throat is itchy.
E_177|I have or have had numbness, loss of sensitivity or tingling somewhere on my body.
E_175|I have noticed new fatigue, vague discomfort, diffuse muscle aches or a change in my general well-being.
E_174|I have been unintentionally losing weight or have lost my appetite.
E_145|I have very abundant or very long menstruation periods.
E_92|My cheeks suddenly turned red.
E_192|Muscle spasms or soreness in my neck keep me from turning my head to one side.
E_188|I have pale stools and dark urine.
E_164|I feel my heart is beating very irregularly or in a disorganized pattern.
E_193|I have annoying muscle spasms in my face, neck or another part of my body.
E_168|I have trouble keeping my tongue in my mouth.
E_180|I am unable to control the direction of my eyes.
E_67|I have bouts of choking or shortness of breath that wake me up at night.
E_78|I drink alcohol excessively or have an addiction to alcohol.
E_146|I am taking new oral anticoagulants (NOACs).
E_171|I feel detached from my own body or my surroundings.
E_111|I feel like I am dying or was afraid that I was about to die.
E_182*|I have greenish or yellowish nasal discharge.
E_103|I have lost my sense of smell.
E_23|I sometimes temporarily stop breathing while I am asleep.
E_105|I have had a heart attack or have angina.
E_108|I have a problem with poor circulation.
E_104|I have high blood pressure or take medications to treat high blood pressure.
E_79*|I smoke cigarettes.
E_71|I have high cholesterol or take medications to treat high cholesterol.
E_41|I have been in contact with a person with similar symptoms in the past 2 weeks.
E_100|I currently take hormones.
E_69|I have diabetes.
E_167|I am pregnant or think I am pregnant.
E_115|I have had unprotected sex with more than one partner in the last 6 months.
E_70|I am significantly overweight compared to people of the same height as me.
E_10|I am taking or have recently taken anti-inflammatory drugs (NSAIDs).
E_165|Some of my family members have had a pneumothorax.
E_8|I currently undergo dialysis.
E_25*|My family members have been diagnosed with cluster headaches.
E_184*|I take medication that dilates my blood vessels.
E_185|I have had a head trauma.
E_99|I or a member of my family have had migraines.
E_107|I have had a stroke.
E_226|I am more likely to develop common allergies than the general population.
E_62*|I regularly take stimulant drugs.
E_49*|I work in a daycare.
E_95|I have Parkinson's disease.
E_204*|In the last 4 weeks, I have traveled to|I have not traveled anywhere in the last 4 weeks.
E_37|I have metastatic cancer.
E_153|I am being treated for osteoporosis.
E_124*|I have had to use a bronchodilator in the past.
E_98|I have a hiatal hernia.
E_116*|I have had a cold in the last 2 weeks.
E_48*|I live with 4 or more people.
E_2|I am infected with the human immunodeficiency virus (HIV).
E_227|I am immunosuppressed.
E_61|I am currently using intravenous drugs.
E_47|I suffer from Crohn's disease or ulcerative colitis (UC).
E_27|I have had a sexually transmitted infection.
E_143|I exercise regularly, 4 times per week or more.
E_191|I am a former smoker.
E_208|My BMI is less than 18.5, or I am underweight.
E_126|I have liver cirrhosis.
E_189|I have had sexual intercourse with an HIV-positive partner in the past 12 months.
E_7|I have a poor diet.
E_24|I have been diagnosed with anemia before.
E_26*|I have some family members who have been diagnosed with anemia.
E_113|I have chronic kidney failure.
E_160|I was born prematurely or suffered a complication at birth.
E_28*|Some members of my family have been diagnosed with myasthenia gravis.
E_20|I have rheumatoid arthritis.
E_80|I have been diagnosed with depression.
E_40|I have been in contact with someone who has had pertussis (whooping cough).
E_0|I have recently had a viral infection.
E_1|I am being treated or have recently been treated with an oral antibiotic for an ear infection.
E_34|I have an active cancer.
E_209|My vaccinations are up to date.
E_139|I have a known heart defect.
E_19|I have been diagnosed with hyperthyroidism.
E_31|I have severe Chronic Obstructive Pulmonary Disease (COPD).
E_22|I have a known issue with one of my heart valves.
E_60*|I consume energy drinks regularly.
E_35*|I regularly drink coffee or tea.
E_213|I have recently taken decongestants or other substances that may have stimulant effects.
E_12|I have a known severe food allergy.
E_44|I take corticosteroids.
E_4|I or a member of my family have had croup.
E_81|I suffer from chronic anxiety.
E_109|I have had deep vein thrombosis (DVT).
E_110|I have been unable to move or get up for more than 3 consecutive days within the last 4 weeks.
E_17|I am of Asian descent.
E_18|I have cystic fibrosis.
E_118*|I have had pneumonia.
E_123|I have a chronic obstructive pulmonary disease (COPD).
E_207|I live in a big city.
E_86|I have close family members who suffer from allergies, hay fever or eczema.
E_87|I have family members who have asthma.
E_141|I had my first menstrual period before the age of 12.
E_11|I have breastfed one of my children for more than 9 months.
E_186|I have been diagnosed with obstructive sleep apnea (OSA).
E_106|I have heart failure.
E_158|I was diagnosed with an endocrine disease or a hormone dysfunction.
E_187|I ate dark-fleshed fish or Swiss cheese before the reaction occurred.
E_6|I have chronic pancreatitis.
E_125|I have been diagnosed with gastroesophageal reflux.
E_21|I have had a spontaneous pneumothorax.
E_222*|I am exposed to secondhand cigarette smoke on a daily basis.
E_15|I have started or taken an antipsychotic medication within the last 7 days.
E_147|I was recently treated in hospital for nausea, agitation, intoxication or aggressive behavior and received medication by intravenous or intramuscular route.
E_137|I have had surgery to remove lymph nodes.
E_149|I take calcium channel blockers.
E_197|I have a known kidney problem resulting in an inability to retain proteins.
E_3|I have had a pericarditis.
E_29|Some members of my immediate family have a psychiatric illness.
E_225|I have close family members who had a cardiovascular disease before the age of 50.
E_73|In the last month, I have been in contact with someone infected with the Ebola virus.
E_138|I suffer from fibromyalgia.
E_101|I have been hospitalized for an asthma attack in the past year.
E_46|I have had 2 or more asthma attacks in the past year.
E_119|I have been diagnosed with chronic sinusitis.
E_72|I have had one or several flare ups of chronic obstructive pulmonary disease (COPD) in the past year.
E_198|I work in agriculture.
E_200|I work in the mining sector.
E_199|I work in construction.
E_121*|I have a deviated nasal septum.
E_120*|I have polyps in my nose.
E_142|My mother suffers from asthma.
E_195|I live in the suburbs.
E_183|I live in a rural area.
E_224|I have family members who have had lung cancer.
E_223|Some members of my family have been diagnosed with pancreatic cancer.
E_5|I have had fluid in my lungs.
"""
POS, NEG, ORIGINAL = {}, {}, set()
for line in RAW.strip().splitlines():
    p = line.split("|"); k = p[0].rstrip("*")
    assert k not in POS, k
    POS[k] = p[1]; NEG[k] = p[2] if len(p) > 2 else None
    if p[0].endswith("*"): ORIGINAL.add(k)

# English values in the release that are mistranslated ("palace" is shown as "palate" in the demo)
VALUE_FIX = {"palace": "palate", "Caraibes": "the Caribbean"}

# Medical Term Diversification. Hypochondrium is given verbatim in the paper; all others are
# rebuilt and STILL NEED CHECKING BY THE DOCTOR (as the original list was).
SYN = {
 "iliac wing": ["ala of the ilium", "wing of the hip bone"], "groin": ["inguinal region"],
 "axilla": ["armpit", "axillary region"], "tonsil": ["palatine tonsil"], "anus": ["anal region"],
 "back of the neck": ["nape of the neck", "posterior neck"], "back of head": ["occipital region", "rear of the head"],
 "biceps": ["biceps muscle", "front of the upper arm"], "thyroid cartilage": ["Adam's apple", "front of the throat"],
 "clitoris": ["external female genitalia"], "coccyx": ["tailbone"], "cervical spine": ["neck part of the spine", "cervical vertebral column"],
 "thoracic spine": ["mid back", "thoracic vertebral column"], "lumbar spine": ["lower back", "lumbar vertebral column"],
 "commissure": ["corner of the mouth"], "iliac crest": ["top edge of the hip bone"], "finger (index)": ["index finger"],
 "finger (middle)": ["middle finger"], "finger (ring finger)": ["ring finger"], "finger (little finger)": ["little finger", "pinky finger"],
 "top of the head": ["vertex of the head", "crown of the head"], "epigastric": ["upper abdomen", "epigastrium", "antecardium"],
 "dorsal aspect of the hand": ["back of the hand"], "dorsal aspect of the foot": ["top of the foot"],
 "dorsal aspect of the wrist": ["back of the wrist"], "sole": ["bottom of the foot", "plantar region"],
 "palmar face of the wrist": ["inner wrist"], "lateral side of the foot": ["outer side of the foot"],
 "buttock": ["gluteal region"], "flank": ["side of the abdomen"], "palmar side of the forearm": ["inner forearm"],
 "iliac fossa": ["lower abdomen", "iliac region"], "popliteal fossa": ["back of the knee"], "glans": ["tip of the penis"],
 "labia majora": ["outer lips of the vulva"], "labia minora": ["inner lips of the vulva"], "big toe": ["great toe", "hallux"],
 "ischio jambier": ["hamstring", "back of the thigh"], "internal cheek": ["inside of the cheek", "buccal mucosa"],
 "side of the neck": ["lateral neck"], "side of the chest": ["lateral chest"], "renal fossa": ["kidney area", "renal region"],
 "bottom lip": ["lower lip"], "uvula": ["soft tissue at the back of the throat"], "jaw": ["mandible", "jaw region"],
 "lower chest": ["lower thorax"], "upper chest": ["upper thorax"], "occiput": ["back of the skull", "occipital region"],
 "scapula": ["shoulder blade"], "palace": ["roof of the mouth"], "posterior chest wall": ["upper back", "back of the chest"],
 "belly": ["abdomen", "stomach area"], "pharynx": ["throat"], "posterior aspect of the ankle": ["back of the ankle"],
 "scrotum": ["scrotal region"], "under the jaw": ["submandibular region"], "under the tongue": ["sublingual region"],
 "pubis": ["pubic region"], "calf": ["back of the lower leg"], "tibia": ["shin", "shin bone"], "temple": ["temporal region", "side of the head"],
 "trapezius": ["upper back and neck muscle"], "trachea": ["windpipe"], "triceps": ["back of the upper arm"], "vermilion": ["edge of the lip"],
 "vulval vestibule": ["vaginal opening"], "vaginal wall": ["wall of the vagina"], "breast": ["mammary region"],
 "hypochondrium": ["hypochondriac region", "side of upper abdominal quadrant", "side of the upper abdomen", "hypochondrium"],
}
def alternatives(term):
    """Related terms; left/right codes are always written out in words, as in the paper."""
    import re
    m = re.match(r"^(.*)\((R|L)\)$", term)
    if not m:
        return SYN.get(term, [VALUE_FIX.get(term, term)])
    base, side = m.group(1).strip(), {"R": "right", "L": "left"}[m.group(2)]
    if base == "hypochondrium":
        return [f"{side} {s}" for s in SYN[base]]
    toe = re.match(r"^(little )?toe \((\d)\)$", base)
    if toe: return [f"{side} toe number {int(toe.group(2)) + 1}"]
    plain = re.sub(r"^finger \((.*?)(?: finger)?\)$", r"\1 finger", base)
    opts = [f"{side} {plain}"] + [f"{side} {s}" for s in SYN.get(base, []) if s != plain]
    return opts
