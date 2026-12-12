"""Export GEDCOM filtré pour Geneanet, à partir de arbre.ged (non modifié).
Règles :
- exclus : toute personne RESN ; toute personne née (ou estimée née) en 1926 ou après (seuil réglable) ;
  toute personne sans aucune date ni estimation possible si elle touche une personne exclue.
- notes : gardées seulement pour les personnes nées avant 1900 ; pour 1900-1925, dates, lieux,
  métiers et références d'actes seulement ; notes « En attente de vérification (Geneanet) » toujours gardées.
- RESI/ADDR (adresses) retirés pour les personnes nées en 1850 ou après.
- images (OBJE) retirées ; sources réduites à TITL/AUTH/PUBL ; sources non citées supprimées ;
  sources dont le titre cite une année depuis 1920 (actes récents) retirées.
- la lignée directe de la racine (personnes récentes) est gardée, réduite au nom, au sexe et aux liens, en RESN privacy.

Usage : python export/export_geneanet.py [dossier]
Lit <dossier>/arbre.ged (non modifié), écrit <dossier>/export/arbre_geneanet_filtre.ged et
<dossier>/export/RAPPORT_export.md (à relire avant tout partage). Seuils et mots privés : config.json, clé « export ».
"""
import re,io,sys,os
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import configuration
_D,_CFG=configuration.charger()
P=str(_D).replace('\\','/')+'/'
E=_CFG['export']
SEUIL,NOTES,ADRESSES=E['seuil_naissance'],E['seuil_notes'],E['seuil_adresses']
RACINE=_CFG['racine']
RECENT=re.compile(r'\b(19[2-9]\d|20[0-2]\d)\b|'+''.join(re.escape(m)+'|' for m in E['mots_prives'] if m)+'vivant|vivante')
t=io.open(P+'arbre.ged',encoding='utf-8').read()
recs=re.findall(r'^0 [^\n]*\n(?:[1-9] [^\n]*\n)*',t,re.M)
I={};F={};S={};head=None
for r in recs:
    m=re.match(r'0 @(\w+)@ (INDI|FAM|SOUR)',r)
    if m: {'INDI':I,'FAM':F,'SOUR':S}[m.group(2)][m.group(1)]=r
    elif r.startswith('0 HEAD'): head=r
def yr(block,tag):
    m=re.search(r'^1 %s\n(?:[2-9] [^\n]*\n)*?2 DATE [^\n]*?(\d{4})'%tag,block,re.M)
    return int(m.group(1)) if m else None
BADS={s for s,r in S.items() if re.search(r'1 TITL [^\n]*\b(19[2-9]\d|20[0-2]\d)\b',r)}
fam_par={f:(re.findall(r'1 (?:HUSB|WIFE) @(\w+)@',r),re.findall(r'1 CHIL @(\w+)@',r)) for f,r in F.items()}
est={}
for i,r in I.items():
    b=yr(r,'BIRT') or yr(r,'BAPM') or yr(r,'CHR')
    if b is None and yr(r,'DEAT'): b=yr(r,'DEAT')-60
    est[i]=b
for _ in range(6):  # propagation par les proches
    for f,(par,ch) in fam_par.items():
        m=re.search(r'1 MARR\n(?:[2-9] [^\n]*\n)*?2 DATE [^\n]*?(\d{4})',F[f])
        my=int(m.group(1)) if m else None
        cy=[est[c] for c in ch if est.get(c)]
        for p in par:
            if est.get(p) is None:
                if my: est[p]=my-25
                elif cy: est[p]=min(cy)-30
        py=[est[p] for p in par if est.get(p)]
        for c in ch:
            if est.get(c) is None:
                if my: est[c]=my+2
                elif py: est[c]=max(py)+25
excl=set()
for i,r in I.items():
    if '1 RESN' in r: excl.add(i)
    elif est[i] is None or est[i]>=SEUIL: excl.add(i)
    elif est[i]>=1900 and not re.search(r'^1 (DEAT|BURI)',r,re.M): excl.add(i)
# lignée directe de la souche (racine) : gardée, mais réduite au nom, au sexe et aux liens ; marquée privée
LINE=set(); pile=[RACINE]
while pile:
    x=pile.pop()
    if x in excl: LINE.add(x)
    m=re.search(r'FAMC @(\w+)@',I[x])
    if m: pile+=[p for p in fam_par[m.group(1)][0]]
excl-=LINE
keep=[i for i in I if i not in excl]
def clean_indi(i,r):
    if i in LINE:
        out=['0 @%s@ INDI'%i,'1 RESN privacy']
        nn=0
        for l in r.splitlines():
            if l.startswith('1 NAME'): nn+=1
            if l.startswith('1 SEX') or (nn==1 and re.match(r'1 NAME|2 (GIVN|SURN)',l)): out.append(l)
            m=re.match(r'1 (FAMS|FAMC) @(\w+)@',l)
            if m and m.group(2) in keepF: out.append(l)
        return '\n'.join(out)+'\n'
    b=est[i]; out=[]; skip=None
    for line in r.splitlines():
        lv=int(line[0])
        if skip is not None:
            if lv>skip: continue
            skip=None
        tag=line.split(' ')[1] if lv>0 else ''
        if tag=='OBJE': skip=lv; continue
        if tag=='NOTE' and 'En attente de vérification (Geneanet)' not in line and (b>=NOTES or RECENT.search(line)): skip=lv; continue
        if tag=='SOUR' and re.search(r'@(\w+)@',line) and re.search(r'@(\w+)@',line).group(1) in BADS: skip=lv; continue
        if tag in ('RESI','ADDR') and b>=ADRESSES: skip=lv; continue
        if tag in ('FAMS','FAMC'):
            f=re.search(r'@(\w+)@',line).group(1)
            if f not in keepF: continue
        out.append(line)
    return '\n'.join(out)+'\n'
keepF={}
for f,(par,ch) in fam_par.items():
    p=[x for x in par if x not in excl]; c=[x for x in ch if x not in excl]
    if len(p)+len(c)>=2: keepF[f]=1
def clean_fam(f,r):
    if any(x in LINE for x in sum(fam_par[f],[])):
        return '\n'.join(l for l in r.splitlines() if l.startswith('0 ') or (re.match(r'1 (HUSB|WIFE|CHIL) @(\w+)@',l) and re.search(r'@(\w+)@',l).group(1) not in excl))+'\n'
    old=min([est[x] for x in sum(fam_par[f],[]) if est.get(x)] or [0])
    out=[];skip=None
    for line in r.splitlines():
        lv=int(line[0])
        if skip is not None:
            if lv>skip: continue
            skip=None
        tag=line.split(' ')[1] if lv>0 else ''
        if tag=='OBJE': skip=lv; continue
        if tag=='NOTE' and 'En attente' not in line and (old>=NOTES-30 or RECENT.search(line)): skip=lv; continue
        if tag=='SOUR' and re.search(r'@(\w+)@',line) and re.search(r'@(\w+)@',line).group(1) in BADS: skip=lv; continue
        if tag in ('HUSB','WIFE','CHIL') and re.search(r'@(\w+)@',line).group(1) in excl: continue
        out.append(line)
    return '\n'.join(out)+'\n'
body=''.join(clean_indi(i,I[i]) for i in keep)+''.join(clean_fam(f,F[f]) for f in F if f in keepF)
used=set(re.findall(r'SOUR @(S\d+)@',body))
srcs=''
for s,r in S.items():
    if s in used:
        srcs+='\n'.join(l for l in r.splitlines() if re.match(r'0 |1 (TITL|AUTH|PUBL)',l))+'\n'
hd='0 HEAD\n1 SOUR ARBRE-GENEALOGIQUE\n1 GEDC\n2 VERS 5.5.1\n2 FORM LINEAGE-LINKED\n1 CHAR UTF-8\n1 LANG French\n1 NOTE Export filtré pour Geneanet : personnes nées depuis %d et personnes protégées retirées ; notes personnelles et images retirées. Les mentions « En attente de vérification (Geneanet) » signalent des informations non confirmées par un acte.\n'%SEUIL
os.makedirs(P+'export',exist_ok=True)
out=P+'export/arbre_geneanet_filtre.ged'
io.open(out,'w',encoding='utf-8').write(hd+body+srcs+'0 TRLR\n')
# rapport
ex=sorted(excl,key=lambda x:int(x[1:]))
rep=['# Export Geneanet filtré','',f'- Personnes : {len(I)} dans l\'arbre, {len(keep)} exportées, {len(excl)} retirées.',f'- Familles exportées : {len(keepF)} sur {len(F)}.',f'- Sources exportées : {len(used)} sur {len(S)} (titre, auteur, cote seulement).',f'- Images retirées ; notes retirées pour les personnes nées depuis {NOTES} et toute note citant une année depuis 1920 ou une personne vivante ; actes postérieurs à 1920 retirés ; adresses retirées après {ADRESSES} ; personnes nées depuis 1900 sans décès connu retirées.','','## Personnes exportées nées 1900-1925 (à relire)']
for i in keep:
    if est[i]>=1900: rep.append('- %s %s (≈%s)'%(i,re.search(r'NAME ([^\n]*)',I[i]).group(1),est[i]))
rep+=['','## Personnes retirées sans date propre (estimées par les proches)']
for i in ex:
    if not (yr(I[i],'BIRT') or yr(I[i],'BAPM')): rep.append('- %s %s (≈%s)'%(i,re.search(r'NAME ([^\n]*)',I[i]).group(1),est[i]))
io.open(P+'export/RAPPORT_export.md','w',encoding='utf-8').write('\n'.join(rep)+'\n')
print(len(I),len(keep),len(excl),len(keepF),len(used))

