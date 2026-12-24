"""Programme les slideshows du jour via Upload-Post.
  python3 publication/publier.py            programme les posts du jour
  python3 publication/publier.py --essai    montre ce qui partirait, sans rien envoyer
  python3 publication/publier.py --prive    envoie UN post visible par vous seul (test de connexion)
  python3 publication/publier.py --suivi    relit l'état des derniers envois
Clé : variable UPLOAD_POST_API_KEY. Réglages : publication/config.json. Une heure = un post par jour."""
import datetime as dt,json,os,sys
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
R=Path(__file__).resolve().parent.parent
API=os.environ.get('UPLOAD_POST_URL','https://api.upload-post.com/api')
JOURNAL=R/'publication/journal.json'
def lire(p,d): return json.loads(p.read_text()) if p.exists() else d
def ecrire(j): JOURNAL.write_text(json.dumps(j,ensure_ascii=False,indent=1)+'\n')
def entetes(**k):
    c=os.environ.get('UPLOAD_POST_API_KEY')
    if not c: sys.exit('UPLOAD_POST_API_KEY manquante')
    return {'Authorization':'Apikey '+c,**k}
def pretes(j):
    """Slideshows rendus, jamais publiés, dans l'ordre de publication/ordre.json puis des numéros. "bloque": true dans le contenu met un post de côté."""
    faits={x['id'] for x in j if not x.get('prive')};out=[];rang={x:i for i,x in enumerate(lire(R/'publication/ordre.json',[]))}
    for f in sorted((R/'contenus').glob('*.json'),key=lambda f:(rang.get(f.stem,999),f.stem)):
        c=json.loads(f.read_text());im=sorted((R/'sorties'/f.stem).glob('*.jpg'))
        if f.stem in faits or c.get('bloque'): continue
        if len(im)!=len(c['slides']): print(f'⚠ {f.stem} : images absentes ou périmées, ignoré');continue
        out.append((f.stem,c,im))
    return out
def envoyer(id,c,im,cfg,quand=None,prive=False):
    titre=c['slides'][0]['titre'].replace('*','').replace('\n',' ')[:90]
    texte=c['legende']+'\n\n'+' '.join('#'+h for h in c['hashtags'])
    d=[('user',cfg['profil']),('title',titre),('description',texte),('tiktok_description',texte),('instagram_title',texte),
       ('async_upload','true'),('privacy_level','SELF_ONLY' if prive else cfg['visibilite']),('photo_cover_index','0'),
       ('auto_add_music',str(cfg['musique_auto']).lower()),
       ('tiktok_is_ai_generated','true'),   # personnages générés par IA : TikTok demande de le signaler
       ('brand_organic_toggle','true')]     # promotion de sa propre marque : idem
    d+=[('platform[]',p) for p in (['tiktok'] if prive else cfg['plateformes'])]
    if quand: d+=[('scheduled_date',quand.replace(tzinfo=None).isoformat()),('timezone',cfg['fuseau'])]
    # même clé pour le même post : un envoi relancé ne crée pas de doublon
    r=requests.post(API+'/upload_photos',data=d,files=[('photos[]',(p.name,p.read_bytes(),'image/jpeg')) for p in im],
                    headers=entetes(**{'Idempotency-Key':f"{id}-{'prive' if prive else 'public'}"}),timeout=180)
    try: b=r.json()
    except ValueError: b={'message':r.text[:300]}
    if not r.ok or b.get('success') is False: raise RuntimeError(f"{id} refusé ({r.status_code}) : {b.get('message') or b.get('error') or b}")
    return b
def main():
    cfg,j=lire(R/'publication/config.json',{}),lire(JOURNAL,[]);a=sys.argv[1:]
    if '--suivi' in a:
        for x in j[-10:]:
            if x.get('request_id'): print(x['id'],requests.get(API+'/uploadposts/status',params={'request_id':x['request_id']},headers=entetes(),timeout=60).text[:400])
        return
    file=pretes(j);tz=ZoneInfo(cfg['fuseau']);now=dt.datetime.now(tz)
    if '--prive' in a:
        if not file: sys.exit('Aucun slideshow prêt')
        id,c,im=file[0];b=envoyer(id,c,im,cfg,prive=True);print('Test privé envoyé :',id,b);j.append(dict(id=id,prive=True,le=now.isoformat(timespec='minutes'),request_id=b.get('request_id')));ecrire(j);return
    err=0
    for h in cfg['heures']:
        q=now.replace(hour=int(h[:2]),minute=int(h[3:]),second=0,microsecond=0);cle=q.isoformat(timespec='minutes')
        if q<now+dt.timedelta(minutes=5): print(h,': heure passée, sauté');continue
        if any(x.get('pour')==cle for x in j): print(h,': déjà programmé');continue
        if not file: print(h,': plus aucun slideshow en stock');err=1;break
        id,c,im=file.pop(0)
        if '--essai' in a: print(f'{h} -> {id} ({len(im)} slides) sur {", ".join(cfg["plateformes"])}');continue
        try: b=envoyer(id,c,im,cfg,q)
        except (RuntimeError,requests.RequestException) as e: print('✗',e);err=1;continue
        j.append(dict(id=id,pour=cle,le=now.isoformat(timespec='minutes'),request_id=b.get('request_id'),job_id=b.get('job_id')));ecrire(j);print('✓',h,id)
    jours=len(file)/max(1,len(cfg['heures']));print(f'Stock restant : {len(file)} slideshow(s), {jours:.0f} jour(s)')
    if jours<cfg['alerte_stock_jours']: print('::warning::Stock bas : il faut créer de nouveaux slideshows')
    sys.exit(err)
if __name__=='__main__': main()
