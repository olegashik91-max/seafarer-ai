import fs from 'node:fs';
import assert from 'node:assert/strict';
const html=fs.readFileSync('index.html','utf8');
const start=html.indexOf('// EXAM_BANK_VALIDATORS_BEGIN'),end=html.indexOf('// EXAM_BANK_VALIDATORS_END');
assert.ok(start>=0&&end>start);
const validators=new Function(html.slice(start,end)+'\nreturn {validExamManifest,validExamPack,validExamTopics}')();
const read=name=>JSON.parse(fs.readFileSync('exam-bank/'+name,'utf8'));
const manifest=read('manifest.json');
assert.ok(validators.validExamManifest(manifest),'Invalid manifest');
const ids=new Set(),stems=new Set();
let count=0;
for(const p of manifest.packs){
 const pack=read(p.file);
 assert.ok(validators.validExamPack(pack,p),'Invalid pack: '+p.file);
 for(const q of pack.questions){
  assert.ok(!ids.has(q.id),'Duplicate ID: '+q.id);
  ids.add(q.id);
  for(const [i,language] of ['ru','en'].entries()){
   const stem=language+':'+q.q[i].trim().toLowerCase().replace(/\s+/g,' ');
   assert.ok(!stems.has(stem),'Duplicate question: '+q.id);
   stems.add(stem);
  }
  count++;
 }
}
assert.ok(count<=manifest.target-56);
console.log('Exam bank: '+count+' modular questions; '+(count+56)+' including built-in questions; target '+manifest.target);
