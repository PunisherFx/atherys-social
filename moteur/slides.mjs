// node moteur/slides.mjs [id…]  : contenus/<id>.json -> sorties/<id>/01.jpg…  (1080 × 1350, JPEG)
import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';import {execFileSync} from 'node:child_process';import {createRequire} from 'node:module';import {fileURLToPath} from 'node:url';
const {chromium}=createRequire(import.meta.url)('playwright');
const R=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const uri=f=>`data:${{webp:'image/webp',png:'image/png',ttf:'font/ttf',woff2:'font/woff2'}[f.split('.').pop()]};base64,${fs.readFileSync(path.join(R,f)).toString('base64')}`;
// Couleurs tirées des tokens de l'app. vif = muscle ciblé et surlignage ; doux = muscle secondaire.
const TEINTES={aube:['#6f9bff','#c4d6ff'],corail:['#f97161','#fdd0c9'],violet:['#a98bf5','#dcd0fd'],vert:['#3fc47c','#bfecd2'],citron:['#d3dc3c','#eff2b4']};
const FONDS={clair:['#ffffff','#0c0e13','#5b616d'],brume:['#eef2fb','#0c0e13','#555c6b'],sable:['#f6f3ee','#14120f','#69635a'],nuit:['#0d0f15','#f7f8fb','#a4aab8']};
const LAB={pecs:'pecs',epaules:'épaules',dos:'dos',biceps:'biceps',triceps:'triceps',quadriceps:'quadriceps',ischios:'ischios',fessiers:'fessiers',mollets:'mollets',abdos:'abdos'};
const esc=s=>String(s??'').replace(/&/g,'&amp;').replace(/</g,'&lt;');
const txt=s=>esc(s).replace(/\*([^*]+)\*/g,'<em>$1</em>').replace(/ ([?!:;»])/g,'\u00a0$1').replace(/« /g,'«\u00a0').replace(/(\d) (kg|g|h|%|kcal|°C|exos?|secondes?|séries?|séances?|semaines?|répétitions?|jours?)(?![\p{L}])/gu,'$1\u00a0$2').replace(/[\p{L}]+(?:-[\p{L}]+)+/gu,'<nobr>$&</nobr>').replace(/\n/g,'<br>');
const demandes=[];
function image(v,c,W,H){ // v : {exo|sil, femme, cam, cadre} -> balise img ; rendu mis en cache par contenu
  if(v.photo)return `<img class="photo" src="${uri('assets/photos/'+v.photo)}">`;
  const [vif,doux]=TEINTES[v.teinte||c.teinte],d={...v,femme:v.femme??(c.genre==='femme'?true:c.genre==='homme'?false:undefined),vif,doux,W,H,sombre:c.fond==='nuit'};
  if(d.femme===undefined)delete d.femme;
  const n=(v.exo||'corps-'+v.sil.join('-'))+'-'+crypto.createHash('md5').update(JSON.stringify(d)).digest('hex').slice(0,8);
  if(!fs.existsSync(path.join(R,'assets/exos',n+'.png'))&&!demandes.some(x=>x.fichier===n))demandes.push({...d,fichier:n});
  return `<img class="mq ${v.cadre?'fondu':''}" data-f="assets/exos/${n}.png">`;
}
const mini=(m,c,cam)=>image({sil:m,cam},c,200,300);
const perso=n=>`<img class="perso" src="${uri('assets/persos/net/'+n+'.webp')}">`;
const T={
 accroche:s=>`<div class="tete centre"><h1>${txt(s.titre)}</h1><p class="sous">${txt(s.sous)}</p></div><div class="heros">${perso(s.perso)}</div>`,
 choix2:s=>`<div class="bandeau"><div><span class="puce">${esc(s.puce||'choisis 1')}</span><h2>${txt(s.titre)}</h2></div><strong class="reps">${txt(s.series)}</strong></div><div class="paire">${s.exos.map(e=>`<div><h3>${txt(e.nom)}</h3><p>${txt(e.note)}</p>${perso(e.perso)}</div>`).join('')}</div>`,
 douleur:s=>`<div class="tete"><h1>${txt(s.titre)}</h1><p class="sous fort">${txt(s.texte)}</p></div><div class="heros bas">${perso(s.perso)}</div>`,
 couverture:(s,c)=>`<div class="tete ${s.align||''}"><h1>${txt(s.titre)}</h1>${s.sous?`<p class="sous">${txt(s.sous)}</p>`:''}</div>${s.photo?`<img class="plein" src="${uri('assets/photos/'+s.photo)}">`:`<div class="scene n${s.visuels.length}">${s.visuels.map(v=>image(v,c,s.visuels.length>1?500:1000,880)).join('')}</div>`}`,
 choix:(s,c)=>`<div class="bandeau"><div><span class="puce">${esc(s.puce||'choisis 1')}</span><h2>${txt(s.titre)}</h2><p class="series">${txt(s.series)}</p></div><div class="mini">${mini(s.muscles,c,s.cam)}</div></div>
  <div class="duo">${s.exos.map(e=>`<div><h3>${txt(e.nom)}</h3>${e.note?`<p>${txt(e.note)}</p>`:''}${image({exo:e.exo,femme:e.femme,cam:e.cam},c,540,720)}</div>`).join('')}</div>`,
 exo:(s,c)=>`<div class="bandeau"><div>${s.puce?`<span class="puce">${esc(s.puce)}</span>`:''}<h2>${txt(s.titre)}</h2>${s.series?`<p class="series">${txt(s.series)}</p>`:''}</div></div><p class="corpsTexte">${txt(s.texte)}</p><div class="grand">${image({exo:s.exo,sil:s.sil,femme:s.femme,cam:s.cam,cadre:s.cadre,teinte:s.teinte},c,1000,780)}</div>`,
 liste:(s,c)=>`<div class="bandeau"><div>${s.puce?`<span class="puce">${esc(s.puce)}</span>`:''}<h2>${txt(s.titre)}</h2>${s.sous?`<p class="series">${txt(s.sous)}</p>`:''}</div></div><div class="liste ${s.note?'':'air'}">${s.lignes.map(l=>`<div><b>${txt(l[0])}</b><span>${txt(l[1])}${l[2]?`<i>${txt(l[2])}</i>`:''}</span></div>`).join('')}</div>${s.note?`<p class="note">${txt(s.note)}</p>`:''}`,
 tier:(s,c)=>`<div class="bandeau"><div><h2>${txt(s.titre)}</h2></div></div><div class="tier">${s.rangs.map(([l,xs],i)=>`<div class="r${i}"><b>${l}</b><div>${xs.map(x=>`<figure>${perso(x[0])}<figcaption>${txt(x[1])}</figcaption></figure>`).join('')}</div></div>`).join('')}</div>`,
 app:(s,c)=>`<div class="tete centre app"><h1>${txt(s.titre)}</h1><p class="sous">${txt(s.sous)}</p></div>
  <div class="tels ${s.ecrans.length>1?'deux':''}">${s.ecrans.map(e=>`<div class="tel"><div class="ilot"></div><span class="heure">9:41</span><img src="${uri('assets/ecrans/'+e+'.webp')}"></div>`).join('')}</div>
  ${s.zoom?`<div class="zoom"><b>${txt(s.zoom[0])}</b><span>${txt(s.zoom[1])}</span></div>`:''}
  <div class="carte"><img src="${uri('assets/icone.png')}"><div><b>Atherys</b><span>3 jours d’essai · iPhone</span></div><strong>Essaie gratuitement</strong></div>`,
};
const css=c=>{const [v]=TEINTES[c.teinte],[bg,ink,mid]=FONDS[c.fond],nuit=c.fond==='nuit',surv=c.teinte==='violet'&&!nuit?'#8f6cf0':v;return `
@font-face{font-family:Mona;src:url(${uri('assets/polices/MonaSansExpanded-ExtraBold.ttf')})}
@font-face{font-family:Geist;font-weight:100 900;src:url(${uri('assets/polices/geist.woff2')})}
*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;overflow:hidden;background:${bg};color:${ink};font-family:Geist;position:relative;${nuit?`background:radial-gradient(900px 700px at 50% 62%,${v}2e,transparent 70%),${bg}`:''}}
h1,h2,h3{font-family:Mona;font-weight:800;letter-spacing:-.035em;text-wrap:balance}
h1{font-size:82px;line-height:1.08}h2{font-size:58px;line-height:1.1}h3{font-size:33px;line-height:1.15;letter-spacing:-.03em}
em{font-style:normal;color:${nuit?'#0d0f15':ink};background:linear-gradient(180deg,transparent 12%,${v} 12%,${v} 92%,transparent 92%);padding:0 .12em;margin:0 -.04em;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.tete{position:absolute;left:70px;right:70px;top:120px;z-index:2}.tete.centre{text-align:center}
.sous{font-size:38px;color:${mid};margin-top:24px;font-weight:450;letter-spacing:-.01em;text-wrap:balance;line-height:1.3}
.scene{position:absolute;left:0;right:0;bottom:36px;height:880px;display:flex;justify-content:center}.scene img{height:880px}
.mq{-webkit-mask:linear-gradient(90deg,transparent,#000 4%,#000 96%,transparent),linear-gradient(#000,#000);-webkit-mask-composite:source-in;display:block}
.fondu{-webkit-mask:linear-gradient(90deg,transparent,#000 5%,#000 95%,transparent),linear-gradient(transparent,#000 12%,#000 80%,transparent 99%);-webkit-mask-composite:source-in}
.plein{position:absolute;left:0;right:0;bottom:0;width:1080px;height:860px;object-fit:cover;-webkit-mask:linear-gradient(180deg,transparent,#000 16%)}
.bandeau{position:absolute;top:104px;left:70px;right:70px;display:flex;justify-content:space-between;gap:30px;align-items:flex-start}
.puce{display:inline-block;background:${v};color:#0c0e13;font-weight:650;font-size:29px;border-radius:99px;padding:9px 24px 10px;margin-bottom:22px}
.series{font-size:38px;color:${mid};margin-top:16px;font-weight:480;line-height:1.3}
.mini{margin-top:26px;flex:none}.mini img{height:270px}
.duo{position:absolute;top:420px;left:0;right:0;display:flex}.duo>div{width:540px;text-align:center;padding:0;position:relative}.duo>div+div:before{content:'';position:absolute;left:-2px;top:20px;height:800px;width:4px;border-radius:4px;background:${v}}
.duo h3{padding:0 34px;min-height:80px;display:flex;align-items:center;justify-content:center}.duo p{font-size:29px;color:${mid};padding:6px 40px 0;line-height:1.3;min-height:84px;text-wrap:balance}.duo img{width:540px}
.corpsTexte{position:absolute;left:70px;right:90px;top:340px;font-size:38px;line-height:1.38;color:${nuit?'#d5d9e3':'#2b303a'};font-weight:430;text-wrap:pretty}
.grand{position:absolute;bottom:30px;left:40px}
.liste{position:absolute;top:390px;left:70px;right:70px}.liste>div{display:flex;align-items:center;gap:36px;padding:27px 0;border-top:3px solid ${nuit?'#ffffff1f':'#0c0e1314'}}.liste b{font-family:Mona;font-size:44px;letter-spacing:-.03em;width:300px;flex:none;color:${nuit?v:ink}}.liste span,.liste i,.note{text-wrap:balance}.liste span{font-size:37px;line-height:1.28;font-weight:500;max-width:560px}.air>div{padding:43px 0}.air b{font-size:47px}.air span{font-size:40px}.air i{font-size:32px}.liste i{display:block;font-style:normal;color:${mid};font-size:29px;font-weight:430;margin-top:4px}
.note{position:absolute;left:70px;width:830px;bottom:74px;font-size:29px;line-height:1.4;color:${mid}}
.tier{position:absolute;top:270px;left:50px;right:50px;display:grid;gap:16px}.tier>div{display:flex;height:236px;border-radius:26px;overflow:hidden;background:${nuit?'#ffffff12':'#f1f3f8'}}.tier b{width:150px;flex:none;font-family:Mona;font-size:84px;display:grid;place-items:center;color:#0c0e13}.tier .r0 b{background:#ff8274}.tier .r1 b{background:#ffbe6b}.tier .r2 b{background:#f2e06a}.tier .r3 b{background:#a9dfa3}.tier>div>div{display:flex;gap:6px;padding-left:10px}.tier figure{width:270px;text-align:center}.tier figure img{height:172px;max-width:250px;object-fit:contain;margin:12px auto 4px}.tier figcaption{font-size:26px;font-weight:600;letter-spacing:-.01em}
.p-liste h2{font-size:76px}.p-liste .bandeau{top:110px}.p-liste .series{font-size:36px}.p-liste .liste{top:400px;bottom:210px;display:flex;flex-direction:column}.p-liste .liste.air{bottom:110px}.p-liste .liste>div{flex:1;padding:0}.p-liste .liste b{font-size:52px;width:350px}.p-liste .liste span{font-size:42px;max-width:590px}.p-liste .liste i{font-size:34px}.p-liste .note{font-size:32px;bottom:70px;width:900px}
.tier figure{width:auto!important;display:flex;align-items:center;gap:12px;text-align:left!important;padding-right:14px}.tier figure img{height:212px!important;width:190px!important;margin:0!important}.tier figcaption{font-size:32px!important;width:170px;line-height:1.15}
.perso{mix-blend-mode:multiply;display:block}
.heros{position:absolute;left:0;right:0;bottom:44px;display:flex;justify-content:center}.heros img{height:900px;max-width:1030px;object-fit:contain}.heros.bas img{height:690px}.sous.fort{color:#2b303a;font-size:40px;line-height:1.38;text-wrap:pretty}
.reps{font-family:Mona;font-size:44px;letter-spacing:-.03em;padding-top:76px;white-space:nowrap}
.paire{position:absolute;top:360px;left:0;right:0;display:flex}.paire>div{width:540px;text-align:center;position:relative}.paire>div+div:before{content:'';position:absolute;left:-2px;top:6px;height:880px;width:4px;border-radius:4px;background:${v}}.paire h3{font-size:38px;white-space:nowrap}.paire p{font-size:36px;font-weight:500;color:${ink};line-height:1.28;padding:16px 44px 0;min-height:160px;text-wrap:balance}.paire img{width:500px;height:650px;object-fit:contain;margin:14px auto 0}
.zoom{position:absolute;left:150px;top:752px;background:${v};color:#0c0e13;border-radius:34px;padding:14px 30px 18px;box-shadow:0 26px 60px #0a123359;rotate:-2deg}.zoom b{font-family:Mona;font-size:56px;letter-spacing:-.04em;display:block;line-height:1.1}.zoom span{font-size:28px;font-weight:550}
.app{top:84px!important}.app h1{font-size:74px}.app .sous{margin-top:16px;font-size:36px}
.tels{position:absolute;top:392px;left:0;right:0;display:flex;justify-content:center;gap:34px}.tel{width:560px;border:13px solid #050608;border-radius:84px;overflow:hidden;position:relative;background:#0b0c10;box-shadow:0 40px 90px #0a123338,0 0 0 2px ${nuit?'#ffffff30':'#0000'}}.tel>img{width:100%;display:block}.deux .tel{width:452px;border-radius:70px;border-width:11px}
.ilot{position:absolute;top:18px;left:50%;translate:-50% 0;width:29%;height:36px;border-radius:30px;background:#000;z-index:2}.heure{position:absolute;top:20px;left:12%;z-index:2;color:#fff;font-weight:600;font-size:24px}
.carte{position:absolute;left:120px;right:120px;bottom:58px;background:#fff;color:#0c0e13;border-radius:38px;padding:22px 28px 22px 22px;display:flex;align-items:center;gap:22px;box-shadow:0 22px 60px #0a123350}.carte img{width:104px;border-radius:25px}.carte div{flex:1}.carte b{font-family:Mona;font-size:38px;letter-spacing:-.03em;display:block}.carte span{font-size:24px;color:#5b616d;white-space:nowrap}.carte strong{background:${surv};color:#0c0e13;font-size:29px;font-weight:650;border-radius:99px;padding:18px 30px}
`};
const ids=process.argv.slice(2).length?process.argv.slice(2):fs.readdirSync(path.join(R,'contenus')).filter(f=>f.endsWith('.json')).map(f=>f.slice(0,-5)).sort();
const pages=[];
for(const id of ids){const c=JSON.parse(fs.readFileSync(path.join(R,'contenus',id+'.json')));
  if(c.slides.length>10)throw Error(id+' : 10 slides maximum (limite Instagram)');
  if(c.slides.at(-1).type!=='app')throw Error(id+' : la dernière slide doit montrer l’app');
  c.slides.forEach((s,i)=>pages.push({id,n:i+1,html:`<!doctype html><meta charset=utf-8><style>${css(c)}</style><body class="p-${s.type}">${T[s.type](s,c)}`}));}
if(demandes.length){ // rendus 3D manquants, répartis sur 2 processus
  console.log(demandes.length+' rendus 3D à calculer');const f=path.join(R,'assets/exos/.lot.json');fs.mkdirSync(path.dirname(f),{recursive:true});fs.writeFileSync(f,JSON.stringify(demandes));
  execFileSync('python3',[path.join(R,'mannequin/exos.py'),'--lot',f],{stdio:'inherit'});}
for(const id of ids){const d=path.join(R,'sorties',id);fs.mkdirSync(d,{recursive:true});for(const f of fs.readdirSync(d))if(/^\d\d\.jpg$/.test(f))fs.unlinkSync(path.join(d,f));} // pas de vieille slide oubliée
const b=await chromium.launch();const file=[...pages];let debords=0;
await Promise.all([1,2,3,4].map(async()=>{const p=await b.newPage({viewport:{width:1080,height:1350}});let g;
  while(g=file.shift()){const d=path.join(R,'sorties',g.id);
    await p.setContent(g.html.replace(/data-f="([^"]+)"/g,(_,f)=>`src="${uri(f)}"`),{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);
    // contrôle : aucun texte hors cadre, ni titre qui passe sur le texte ou le visuel
    const pb=await p.evaluate(()=>{const o=[],r=e=>e.getBoundingClientRect();for(const e of document.querySelectorAll('h1,h2,h3,p,b,span,figcaption,strong')){const g=document.createRange();g.selectNodeContents(e);const a=g.getBoundingClientRect();if(a.right>1062||a.left<18||a.bottom>1335)o.push('hors cadre : '+e.textContent.slice(0,40));}
      const q=s=>document.querySelector(s);const ch=(a,b,n)=>{if(a&&b&&r(a).bottom>r(b).top+1)o.push('chevauchement '+n);};ch(q('.bandeau>div'),q('.corpsTexte'),'titre/texte');ch(q('.bandeau>div'),q('.liste'),'titre/liste');ch(q('.bandeau>div'),q('.duo'),'titre/exos');ch(q('.bandeau>div'),q('.tier'),'titre/tier');ch(q('.tete'),q('.tels'),'titre/écran');ch(q('.tete'),q('.heros'),'titre/personnage');ch(q('.bandeau>div'),q('.paire'),'titre/exos');ch(q('.liste'),q('.note'),'liste/note');ch(q('.corpsTexte'),q('.grand'),'texte/visuel');return o;});
    if(pb.length){debords+=pb.length;console.log(`⚠ ${g.id} ${g.n} : ${pb.join(' | ')}`);}
    await p.screenshot({path:path.join(d,String(g.n).padStart(2,'0')+'.jpg'),type:'jpeg',quality:93});}}));
await b.close();
for(const id of ids){const c=JSON.parse(fs.readFileSync(path.join(R,'contenus',id+'.json')));fs.writeFileSync(path.join(R,'sorties',id,'legende.txt'),c.legende+'\n\n'+c.hashtags.map(h=>'#'+h).join(' ')+'\n');}
console.log(`${pages.length} slides, ${ids.length} slideshows, ${debords} alerte(s)`);
