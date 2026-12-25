"""Publication quotidienne d'une vidéo « format 2 » en Reel Instagram (API officielle, votre propre compte).
  python3 publication/insta.py envoyer             publie la vidéo du jour si l'heure est passée et si rien n'est parti aujourd'hui
  python3 publication/insta.py envoyer --forcer    la publie tout de suite (jamais deux le même jour, sauf date ajoutée à « instagram_en_plus » dans config.json)
  python3 publication/insta.py verifier            teste la connexion et le dépôt de la prochaine vidéo, sans rien publier
Ordre de passage : publication/ordre-insta.json (seules ces vidéos partent). Légende : « legende » et « hashtags » dans video/photos/<nom>.json.
Secret : INSTAGRAM_TOKEN, le jeton créé dans la page Meta de l'application. Deux sortes, reconnues toutes seules :
  « Instagram login » : valable 60 jours, renouvelé chaque semaine et gardé chiffré avec ce secret ;
  « Unified login » (commence par EAA) : durée choisie dans la configuration Meta, à régler sur « jamais »."""
import base64,datetime as dt,hashlib,json,os,sys,time
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
from cryptography.fernet import Fernet,InvalidToken
R=Path(__file__).resolve().parent.parent;P=R/'publication';JOURNAL=P/'journal-insta.json';COFFRE=P/'connexion-insta.enc'
API_IG=os.environ.get('INSTA_API','https://graph.instagram.com');API_FB=os.environ.get('INSTA_API_FB','https://graph.facebook.com');V=os.environ.get('INSTA_VERSION','v27.0');RUP=os.environ.get('INSTA_RUPLOAD','https://rupload.facebook.com')
BRUT=os.environ.get('INSTA_BRUT',f"https://raw.githubusercontent.com/{os.environ.get('GITHUB_REPOSITORY','local/x')}/main/video/finies/");PAUSE=float(os.environ.get('PAUSE',15))
SECRET=os.environ.get('INSTAGRAM_TOKEN','').strip();UNIFIE=SECRET.startswith('EAA');API=API_FB if UNIFIE else API_IG
lire=lambda p,d:json.loads(p.read_text()) if p.exists() else d
ecrire=lambda j:JOURNAL.write_text(json.dumps(j,ensure_ascii=False,indent=1)+'\n')
cfg=lire(P/'config.json',{});now=dt.datetime.now(ZoneInfo(cfg['fuseau']));JOUR=now.date().isoformat()
class Refus(Exception):pass
def appel(m,u,**k):
    """Ne laisse jamais passer l'adresse complète dans un message d'erreur : elle peut contenir le jeton."""
    try: r=requests.request(m,u,timeout=k.pop('timeout',60),**k)
    except requests.RequestException as e: raise ConnectionError(type(e).__name__) from None
    try: b=r.json()
    except ValueError: raise ConnectionError(f'réponse illisible ({r.status_code})') from None
    if r.status_code>=500: raise ConnectionError(f'panne Instagram ({r.status_code})')
    if r.status_code>=400 or 'error' in b: e=b.get('error',b.get('debug_info',{}));raise Refus(f"{e.get('code',r.status_code)} : {e.get('error_user_msg') or e.get('message','refus')}")
    return b
def jeton():
    if UNIFIE:
        try: fin=appel('GET',f'{API}/{V}/debug_token',params=dict(input_token=SECRET,access_token=SECRET))['data'].get('expires_at',0)
        except (Refus,ConnectionError,KeyError): return SECRET      # simple information : son absence ne bloque rien
        j=(fin-time.time())/86400;print('Connexion sans date de fin' if not fin else f'Connexion valable encore {j:.0f} jour(s)')
        if fin and j<10: print('::warning::La connexion Instagram expire bientôt : il faut créer un nouveau jeton')
        return SECRET
    f=Fernet(base64.urlsafe_b64encode(hashlib.sha256(b'atherys-insta:'+SECRET.encode()).digest()));auj=now.date();d=None
    if COFFRE.exists():
        try: d=json.loads(f.decrypt(COFFRE.read_bytes()))
        except InvalidToken: pass            # nouveau jeton collé dans GitHub : il remplace l'ancien
    d=d or dict(t=SECRET,le=JOUR);print('::add-mask::'+d['t'])
    if (auj-dt.date.fromisoformat(d['le'])).days>=7:   # valable 60 jours, renouvelé chaque semaine
        try: d=dict(t=appel('GET',API+'/refresh_access_token',params=dict(grant_type='ig_refresh_token',access_token=d['t']))['access_token'],le=JOUR);print('::add-mask::'+d['t']);print('Connexion renouvelée')
        except (Refus,ConnectionError) as e: print(f'::warning::Renouvellement de la connexion Instagram à revoir : {e}')
    COFFRE.write_bytes(f.encrypt(json.dumps(d).encode()));return d['t']
def compte(t):
    if UNIFIE:
        c=appel('GET',f'{API}/{V}/me/assigned_instagram_accounts',params=dict(fields='id,username',access_token=t)).get('data',[])
        if len(c)!=1: raise Refus(f'{len(c)} compte(s) Instagram relié(s) à ce jeton, il en faut exactement un')
        return c[0]['id'],c[0]
    b=appel('GET',f'{API}/{V}/me',params=dict(fields='user_id,username,account_type',access_token=t));return b['user_id'],b
def legende(n): c=lire(R/f'video/photos/{n}.json',{});return c['legende']+'\n\n'+' '.join('#'+h for h in c['hashtags'])
def stock(j):
    faits={x['id'] for x in j if x['etat']!='pret'}
    return [n for n in lire(P/'ordre-insta.json',[]) if n not in faits and (R/f'video/finies/{n}.mp4').exists() and lire(R/f'video/photos/{n}.json',{}).get('legende')]
def recents(t,i): return appel('GET',f'{API}/{V}/{i}/media',params=dict(fields='id,caption,permalink,timestamp',limit=30,access_token=t)).get('data',[])
def deja(t,i,l):
    c=lambda s:' '.join((s or '').split());return next((m for m in recents(t,i) if c(m.get('caption'))==c(l)),None)
def deposer(t,i,n,l):
    """Prépare le Reel sans le publier : envoi direct du fichier, sinon Instagram vient le chercher dans le dépôt public."""
    base=dict(media_type='REELS',caption=l,share_to_feed='true',is_ai_generated='true',thumb_offset=1500,access_token=t);f=R/f'video/finies/{n}.mp4';err=None
    for direct in(True,False):
        try:
            if direct:
                c=appel('POST',f'{API}/{V}/{i}/media',data=dict(base,upload_type='resumable'))['id']
                appel('POST',f'{RUP}/ig-api-upload/{V}/{c}',data=f.read_bytes(),headers={'Authorization':'OAuth '+t,'offset':'0','file_size':str(f.stat().st_size)},timeout=300)
            else: c=appel('POST',f'{API}/{V}/{i}/media',data=dict(base,video_url=f'{BRUT}{n}.mp4'))['id']
            for _ in range(40):
                s=appel('GET',f'{API}/{V}/{c}',params=dict(fields='status_code,status',access_token=t))
                if s['status_code']=='FINISHED': return c
                if s['status_code'] in('ERROR','EXPIRED'): raise Refus(s.get('status','vidéo refusée'))
                time.sleep(PAUSE)
            raise ConnectionError('préparation trop longue')
        except (Refus,ConnectionError,KeyError) as e: err=e;print(f"Dépôt {'direct' if direct else 'par adresse'} : {e}")
    raise err
def envoyer():
    j=lire(JOURNAL,[]);forcer='--forcer' in sys.argv
    if not SECRET: print('Instagram pas encore relié : rien ne part');return
    faits=[x for x in j if x['jour']==JOUR and x['etat']!='refuse'];x=next((x for x in j if x['jour']==JOUR and x['etat']=='refuse'),None)
    if len(faits)>=1+cfg.get('instagram_en_plus',{}).get(JOUR,0) or any(f['etat']!='publie' for f in faits): print('Déjà fait aujourd’hui :',', '.join(f"{f['id']} {f['etat']}" for f in faits));return
    if x and not forcer: print('Refusée aujourd’hui :',x['id'],'- relance à la main après correction');return
    if not forcer and now.strftime('%H:%M')<cfg['instagram_a']: print('Trop tôt');return
    if x: j.remove(x)
    file=stock(j)
    if not file: sys.exit('Plus aucune vidéo en stock pour Instagram')
    if len(file)-1<cfg['alerte_stock_jours']: print(f'::warning::Stock Instagram bas : {len(file)-1} vidéo(s) après celle-ci')
    n=file[0];l=legende(n);t=jeton();i,_=compte(t);m=deja(t,i,l)
    if m: j.append(dict(id=n,jour=JOUR,etat='publie',media_id=m['id'],lien=m.get('permalink')));ecrire(j);print('Déjà en ligne :',n);return
    x=dict(id=n,jour=JOUR,etat='refuse')
    try: c=deposer(t,i,n,l)
    except Refus as e: j.append(x);ecrire(j);sys.exit(f'::error::{n} refusée : {e}')
    except (ConnectionError,KeyError) as e: sys.exit(f'::error::{n} : {e}. Nouvel essai au prochain passage')   # rien n'est publié : on peut réessayer
    x['etat']='incertain';j.append(x);ecrire(j)      # noté avant la publication : si la réponse se perd, jamais de second envoi à l'aveugle
    try: x.update(etat='publie',media_id=appel('POST',f'{API}/{V}/{i}/media_publish',data=dict(creation_id=c,access_token=t))['id'])
    except Refus as e: x['etat']='refuse';ecrire(j);sys.exit(f'::error::{n} refusée : {e}')
    except (ConnectionError,KeyError):
        for _ in range(4):
            time.sleep(PAUSE)
            try: m=deja(t,i,l)
            except (Refus,ConnectionError): continue
            if m: x.update(etat='publie',media_id=m['id']);break
    ecrire(j)
    if x['etat']!='publie': sys.exit(f'::error::{n} : réponse perdue, à vérifier sur Instagram')
    try: x['lien']=appel('GET',f"{API}/{V}/{x['media_id']}",params=dict(fields='permalink',access_token=t)).get('permalink')
    except (Refus,ConnectionError): pass
    ecrire(j);print('✓ Publiée :',n,x.get('lien') or '')
def verifier():
    if not SECRET: sys.exit('Secret INSTAGRAM_TOKEN absent')
    t=jeton();i,_=compte(t);recents(t,i);print('✓ Compte relié');file=stock(lire(JOURNAL,[]));print('Prochaines :',', '.join(file[:7]) or 'aucune')
    if file: deposer(t,i,file[0],legende(file[0]));print('✓ Vidéo acceptée par Instagram, déclarée « contenu IA ». Rien n’est publié : ce dépôt s’efface tout seul en 24 h')
if __name__=='__main__':
    try: {'envoyer':envoyer,'verifier':verifier}[sys.argv[1]]()
    except (Refus,ConnectionError) as e: sys.exit(f'::error::Instagram : {e}')
