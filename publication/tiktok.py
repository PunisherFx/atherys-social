"""Envoi quotidien en brouillon TikTok, sans intermédiaire (API officielle, post_mode MEDIA_UPLOAD).
  python3 publication/tiktok.py preparer [--forcer|--page]   choisit les slideshows dont l'heure est passée et fabrique site/
                                                      --forcer : le prochain tout de suite ; --page : refait la page sans rien choisir
  python3 publication/tiktok.py envoyer               dépose les brouillons du jour, une fois site/ en ligne
  python3 publication/tiktok.py connecter             échange le code affiché par la page /retour/ contre une connexion durable
Secrets : TIKTOK_CLIENT_KEY, TIKTOK_CLIENT_SECRET. Sans eux, seule la page du jour est mise à jour."""
import base64,datetime as dt,hashlib,html,json,os,shutil,sys,time
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
from cryptography.fernet import Fernet,InvalidToken
from publier import R,JOURNAL,lire,ecrire,pretes
API=os.environ.get('TIKTOK_API','https://open.tiktokapis.com/v2')
CLE,SECRET=(os.environ.get(k,'').strip() for k in('TIKTOK_CLIENT_KEY','TIKTOK_CLIENT_SECRET'))   # strip : un retour à la ligne se glisse vite dans un copier-coller
_p,_,_d=os.environ.get('GITHUB_REPOSITORY','local/atherys-social').partition('/')
SITE=os.environ.get('SITE_URL',f'https://{_p.lower()}.github.io/{_d}/')
JETON=R/'publication/connexion.enc'
cfg=lire(R/'publication/config.json',{});now=dt.datetime.now(ZoneInfo(cfg['fuseau']));JOUR=now.date().isoformat()

# --- connexion : le jeton change à chaque usage ; il est chiffré avec le secret de l'application avant d'être gardé dans le dépôt
def coffre(): return Fernet(base64.urlsafe_b64encode(hashlib.sha256(b'atherys-jeton:'+SECRET.encode()).digest()))
def jeton(**k):
    r=requests.post(API+'/oauth/token/',data=dict(client_key=CLE,client_secret=SECRET,**k),timeout=60);b=r.json()
    if not b.get('access_token'): sys.exit(f"Connexion TikTok refusée : {b.get('error')} {b.get('error_description','')}")
    if 'video.upload' not in b.get('scope',''): sys.exit('Autorisation incomplète : il manque « envoyer des brouillons » (video.upload)')
    JETON.write_bytes(coffre().encrypt(b['refresh_token'].encode()));return b['access_token']
def connecter():
    code=os.environ.get('TIKTOK_CODE') or lire(Path(os.environ.get('GITHUB_EVENT_PATH','/absent')),{}).get('inputs',{}).get('code','')
    if not (CLE and SECRET and code): sys.exit('Il faut les deux secrets TikTok et le code de la page /retour/')
    jeton(grant_type='authorization_code',code=code.strip(),redirect_uri=SITE+'retour/');print('✓ Compte TikTok relié')

# --- site : images publiques (TikTok vient les y chercher) et page du jour pour l'iPhone
CSS="""*{box-sizing:border-box}body{margin:0;font:17px/1.45 -apple-system,system-ui,sans-serif;background:#f4f6fb;color:#0c0e13}main{max-width:560px;margin:auto;padding:28px 18px 60px}h1{font-size:27px;letter-spacing:-.03em;margin:0 0 4px}p{color:#555c6b;margin:0 0 18px}section{background:#fff;border-radius:24px;padding:18px;margin-top:18px}.r{display:flex;gap:10px;overflow-x:auto;margin:0 -18px 16px;padding:0 18px;scroll-snap-type:x mandatory}.r img{height:300px;border-radius:14px;border:1px solid #e4e8f1;scroll-snap-align:center}button,.b{display:block;width:100%;border:0;border-radius:99px;padding:15px;font:600 17px/1.2 inherit;font-family:inherit;margin-top:10px;background:#e9edf7;color:#0c0e13;text-align:center;text-decoration:none}.v{background:#6f9bff}pre{white-space:pre-wrap;font:inherit;font-size:15px;background:#f4f6fb;border-radius:14px;padding:14px;margin:0}code{word-break:break-all}"""
def page(titre,corps,js=''): return f'<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>{titre}</title><style>{CSS}</style><main>{corps}</main><script>{js}</script></html>'
def contenu(id):
    c=json.loads((R/'contenus'/f'{id}.json').read_text());t=c['slides'][0]['titre'].replace('*','').replace('\n',' ')
    return t[:90],c['legende']+'\n\n'+' '.join('#'+h for h in c['hashtags']),sorted((R/'sorties'/id).glob('*.jpg'))
def ecrire_site(jours):
    S=R/'site';shutil.rmtree(S,ignore_errors=True);(S/'img').mkdir(parents=True);corps=''
    for x in jours:
        t,l,im=contenu(x['id']);d=S/'img'/x['id'];d.mkdir()
        for p in im: shutil.copy(p,d)
        corps+=f'<section data-id="{x["id"]}"><div class="r">'+''.join(f'<img src="img/{x["id"]}/{p.name}" alt="Slide {i}">' for i,p in enumerate(im,1))+f'</div><button class="v">Enregistrer les images</button><button class="l">Copier la légende</button><a class="b" href="tiktok://">Ouvrir TikTok</a><br><pre>{html.escape(l)}</pre></section>'
    js="""for(const s of document.querySelectorAll('section')){const u=[...s.querySelectorAll('img')].map(i=>i.src),v=s.querySelector('.v'),l=s.querySelector('.l');
const f=Promise.all(u.map(async(x,i)=>new File([await(await fetch(x)).blob()],s.dataset.id+'-'+(i+1)+'.jpg',{type:'image/jpeg'})));let ok;f.then(x=>ok=x,()=>{});
v.onclick=async()=>{if(!ok){v.textContent='Images en chargement, réessaie';return}if(!navigator.canShare?.({files:ok})){v.textContent='Appuie longuement sur chaque image';return}try{await navigator.share({files:ok})}catch(e){}};
l.onclick=async()=>{await navigator.clipboard.writeText(s.querySelector('pre').textContent);l.textContent='Légende copiée ✓'}}"""
    aide='Le brouillon t’attend dans les notifications TikTok. S’il n’y est pas, publie depuis cette page.' if JETON.exists() else 'Enregistre les images, copie la légende, puis crée le post dans TikTok avec un son.'
    (S/'index.html').write_text(page('Slideshows du jour',f'<h1>Slideshows du jour</h1><p>{aide} Dans TikTok, active « contenu promotionnel » (ta marque) et « contenu généré par IA ».</p>{corps}',js))
    for f in (R/'publication/verif').glob('*.*'):
        if f.name!='.gitkeep': shutil.copy(f,S)   # fichiers de vérification fournis par TikTok
    if CLE:
        (S/'connexion').mkdir();(S/'retour').mkdir()
        (S/'connexion/index.html').write_text(page('Relier TikTok','<h1>Relier TikTok</h1><p>Autorise l’envoi de brouillons sur ton compte.</p><button class="v">Continuer avec TikTok</button>',f"document.querySelector('button').onclick=()=>{{const e=crypto.randomUUID();localStorage.etat=e;location.href='https://www.tiktok.com/v2/auth/authorize/?'+new URLSearchParams({{client_key:{json.dumps(CLE)},response_type:'code',scope:'video.upload',redirect_uri:{json.dumps(SITE+'retour/')},state:e}})}}"))
        (S/'retour/index.html').write_text(page('Compte autorisé','<h1 id="t">Compte autorisé</h1><p id="p">Copie ce code et colle-le tout de suite dans GitHub : il expire vite.</p><section><code></code><button class="v">Copier le code</button></section>',"const q=new URLSearchParams(location.search),c=q.get('code'),b=document.querySelector('button');if(!c||!localStorage.etat||q.get('state')!==localStorage.etat){t.textContent='Connexion non aboutie';p.textContent=q.get('error_description')||'Recommence depuis la page connexion, dans le même navigateur.';document.querySelector('section').remove()}else{document.querySelector('code').textContent=c;b.onclick=async()=>{await navigator.clipboard.writeText(c);b.textContent='Copié ✓'}}"))
def preparer():
    j=lire(JOURNAL,[]);avant=len(j);j=[x for x in j if not(x.get('jour','9')<JOUR and x['etat']=='pret')]   # jamais parti : il revient en stock
    auj=[x for x in j if x.get('jour')==JOUR];forcer='--forcer' in sys.argv;H=cfg['envoi_a']
    if forcer:   # relance demandée à la main : un refus net de TikTok peut être retenté, jamais un envoi incertain
        for x in auj:
            if x['etat']=='refuse': x['etat']='pret'
    n=0 if '--page' in sys.argv else sum(h<=now.strftime('%H:%M') for h in H)-len(auj)   # un créneau sauté par GitHub est rattrapé au passage suivant
    if forcer and len(auj)<len(H) and not any(x['etat']=='pret' for x in auj): n=max(n,1)
    if n>0:
        file=pretes(j);neuf=[dict(id=id,jour=JOUR,etat='pret') for id,_,_ in file[:n]];j+=neuf;reste=(len(file)-len(neuf))/len(H)
        print('Choisis :',', '.join(x['id'] for x in neuf) or 'aucun');print(f'Stock : {reste:.1f} jour(s)')
        if reste<cfg['alerte_stock_jours']: print('::warning::Stock bas : il faut créer de nouveaux slideshows')
        if not neuf: sys.exit('Plus aucun slideshow en stock')
    if n>0 or forcer or len(j)!=avant: ecrire(j)
    dates=[x['jour'] for x in j if x.get('jour')];ecrire_site([x for x in j if x.get('jour')==max(dates,default='')])

# --- envoi
def appel(acc,chemin,corps):
    b=requests.post(API+chemin,json=corps,headers={'Authorization':'Bearer '+acc},timeout=60).json();e=b.get('error',{})
    if e.get('code')!='ok': raise RuntimeError(f"{e.get('code')} : {e.get('message')}")
    return b['data']
def envoyer():
    j=lire(JOURNAL,[]);file=[x for x in j if x.get('jour')==JOUR and x['etat']=='pret']
    if not file: print('Rien à envoyer');return
    if not (CLE and SECRET and JETON.exists()): print('TikTok pas encore relié : page du jour seulement →',SITE);return
    try: vieux=coffre().decrypt(JETON.read_bytes()).decode()
    except InvalidToken: sys.exit('Le secret TikTok a changé : relie le compte à nouveau')
    acc=jeton(grant_type='refresh_token',refresh_token=vieux);err=0
    for x in file:
        t,l,im=contenu(x['id']);urls=[f"{SITE}img/{x['id']}/{p.name}" for p in im]
        try:
            for _ in range(20):   # la mise en ligne peut prendre une minute
                if all(requests.head(u,timeout=20).status_code==200 for u in urls): break
                time.sleep(float(os.environ.get('PAUSE',6)))
            else: raise RuntimeError('images pas en ligne')
            x['etat']='incertain';ecrire(j)   # noté avant l'appel : jamais de second envoi automatique si la réponse se perd
            try: x['publish_id']=appel(acc,'/post/publish/content/init/',dict(media_type='PHOTO',post_mode='MEDIA_UPLOAD',is_aigc=True,post_info=dict(title=t,description=l),source_info=dict(source='PULL_FROM_URL',photo_cover_index=0,photo_images=urls)))['publish_id']
            except RuntimeError as e: x['etat']='pret' if 'too_many_pending' in str(e) else 'refuse';raise   # trop de brouillons en attente : il repartira
            for _ in range(20):
                s=appel(acc,'/post/publish/status/fetch/',dict(publish_id=x['publish_id']))
                if s['status']=='FAILED': x['etat']='refuse';raise RuntimeError(s.get('fail_reason'))
                if s['status'] in('SEND_TO_USER_INBOX','PUBLISH_COMPLETE'): x['etat']='brouillon';break
                time.sleep(float(os.environ.get('PAUSE',6)))
            print('✓' if x['etat']=='brouillon' else '… toujours en traitement :',x['id'])
        except (RuntimeError,requests.RequestException,KeyError,ValueError) as e: err=1;print(f"::error::{x['id']} : {e}. À publier depuis {SITE}")
        ecrire(j)
    sys.exit(err)
if __name__=='__main__': {'preparer':preparer,'envoyer':envoyer,'connecter':connecter}[sys.argv[1]]()
