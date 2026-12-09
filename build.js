// privado/alunos.json -> site/dados.json (cada aluno cifrado com a própria matrícula; sem nomes em claro)
const c=require('crypto'),fs=require('fs');
const SAL='estojo-consulta-2026';
const alunos=JSON.parse(fs.readFileSync(__dirname+'/privado/alunos.json','utf8'));
const out={};
for(const [mat,a] of Object.entries(alunos)){
  const id=c.createHash('sha256').update(SAL+':id:'+mat).digest('hex').slice(0,24);
  const key=c.pbkdf2Sync(mat,SAL,120000,32,'sha256'),iv=c.randomBytes(12);
  const ci=c.createCipheriv('aes-256-gcm',key,iv);
  const ct=Buffer.concat([ci.update(JSON.stringify(a),'utf8'),ci.final(),ci.getAuthTag()]);
  out[id]=iv.toString('base64')+'.'+ct.toString('base64');
}
fs.writeFileSync(__dirname+'/docs/dados.json',JSON.stringify(out));
console.log(Object.keys(out).length,'alunos cifrados');
