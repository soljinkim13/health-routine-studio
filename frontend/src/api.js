async function request(path,body){
  const response=await fetch('/api/'+path,body===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  const payload=await response.json();
  if(!response.ok)throw new Error(typeof payload.detail==='string'?payload.detail:'입력 또는 서버 상태를 확인해 주세요.');
  return payload;
}
export const service={
  getHealth:()=>request('health'),getCatalog:()=>request('catalog'),
  resolveConditions:query=>request('conditions',{query}),search:criteria=>request('search',criteria),
  translateInstructions:exerciseId=>request('translate',{exerciseId}),
  answer:(exerciseIds,question,history=[],mode='ai')=>request('answer',{exerciseIds,question,history,mode}),
  parseRoutine:(rawText,equipments)=>request('parse',{rawText,equipments}),
  recommend:params=>request('recommend',params),
  getAlternatives:(row,rows,equipments,muscles=[])=>request('alternatives',{row,rows,equipments,muscles}),
  applySwap:(row,rows,equipments,candidateId,muscles=[])=>request('swap',{row,rows,equipments,candidateId,muscles}),
  summarize:rows=>request('summary',{rows}),
};
export function addUniqueRows(current,incoming){
  const seen=new Set(current.map(r=>r.exerciseId));const result=[...current];
  for(const row of incoming){if(seen.has(row.exerciseId))continue;seen.add(row.exerciseId);result.push({...row,rowId:crypto.randomUUID(),sets:row.sets??3,reps:row.reps??10});}
  return result;
}
export const normalizeName=value=>value.toLocaleLowerCase().replace(/[\s_-]+/g,'');
