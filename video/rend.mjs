import http from 'node:http';import fs from 'node:fs';import {createRequire} from 'node:module';import {spawn} from 'node:child_process';
import path from 'node:path';import {fileURLToPath} from 'node:url';const {chromium}=createRequire(import.meta.url)('playwright');const D=path.dirname(fileURLToPath(import.meta.url)),R=path.resolve(D,'../assets'),IM=D+'/images/squat/';
const s=http.createServer((q,r)=>{const u=q.url,f=u=='/'?D+'/montage.html':u.startsWith('/im/')?IM+u.slice(4):u=='/serie.webp'?R+'/ecrans/serie-squat.webp':u.startsWith('/pol/')?R+'/polices/'+u.slice(5):u=='/icone.png'?R+'/icone.png':'';if(!f||!fs.existsSync(f)){r.statusCode=404;return r.end()}r.setHeader('content-type',f.endsWith('html')?'text/html':'application/octet-stream');fs.createReadStream(f).pipe(r)}).listen(0);
const b=await chromium.launch(),url='http://localhost:'+s.address().port,noms=fs.readdirSync(IM).filter(f=>f.endsWith('.webp')).map(f=>f.slice(0,-5));
const page=async()=>{const p=await b.newPage();p.on('pageerror',e=>console.log('ERREUR',e.message));await p.goto(url);await p.evaluate(n=>charge(n),noms);return p};
const im=async(p,f,q='image/jpeg')=>Buffer.from((await p.evaluate(([f,q])=>{dessine(f);return c.toDataURL(q,.95)},[f,q])).split(',')[1],'base64');
const a=process.argv.slice(2);
if(a[0]=='vues'){const p=await page();console.log(await p.evaluate(()=>[DUREE,NB]));for(const t of a.slice(1))fs.writeFileSync(`${D}/w_${t}.jpg`,await im(p,Math.round(t*30)))}
else{fs.mkdirSync(D+'/fr',{recursive:true});const p0=await page(),n=await p0.evaluate(()=>NB),P=[p0,await page(),await page()];let k=0;await Promise.all(P.map(async p=>{let f;while((f=k++)<n)fs.writeFileSync(`${D}/fr/${String(f).padStart(4,'0')}.jpg`,await im(p,f))}));console.log(n,'images')}
await b.close();s.close();
