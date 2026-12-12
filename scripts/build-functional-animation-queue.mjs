import {functionalExercises as exercises} from '../src/catalog/functionalCatalog.js';

const existing3D=new Set([
  'back_squat','bear_crawl','bicep_curl','bicycle_crunch','burpee','clean_and_jerk','crunch','front_raise','jog',
  'jump_push_up','jumping_jack','kettlebell_swing','lunge_video','overhead_squat','pistol_squat','plank','push_up',
  'run','seated_meditation','situp','snatch','squat','squat_video','sumo_high_pull','walk'
]);

const equipmentProp=e=>{
  const x=String(e||'').toLowerCase();
  if(x.includes('dumbbell'))return 'dumbbells';
  if(x.includes('kettlebell'))return 'kettlebell';
  if(x.includes('barbell'))return 'barbell';
  if(x.includes('band'))return 'resistance-band';
  if(x.includes('cable'))return 'cable-handle';
  if(x.includes('rope'))return 'battle-rope';
  if(x.includes('bench')||x.includes('step'))return 'bench-step';
  if(x.includes('trx'))return 'trx';
  if(x.includes('bosu'))return 'bosu';
  return 'none';
};

const queue=exercises.map((x,index)=>({
  order:index+1,
  id:x.id,
  openGymId:x.openGymId||null,
  name:x.name,
  gr:x.gr,
  movement:x.movement||null,
  equipment:x.equipment||'Bodyweight',
  prop:equipmentProp(x.equipment),
  legacy3D:Boolean(x.openGymId&&existing3D.has(x.openGymId)),
  character: ({'local:squat':'female','local:push_up':'male','local:reverse_lunge':'female','local:plank':'female','local:kettlebell_swing':'male','local:trx_row':'male','local:step_up':'female'}[x.id] || (index%2?'female':'male')),
  background:'athletico-fixed-v1',
  status:'pending-production',
  output:`public/animations/functional/${String(x.id).replace(':','-')}.webp`
}));

const existing=queue.filter(x=>x.legacy3D);
const pending=queue.filter(x=>x.status==='pending-production');
console.log(JSON.stringify({total:queue.length,existing3D:existing.length,needsMotion:pending.length,queue},null,2));
if(new Set(queue.map(x=>x.id)).size!==queue.length)throw new Error('Duplicate exercise IDs');
