import fs from 'node:fs';import assert from 'node:assert/strict';import {CombatWorld} from './dist/valley-200/combat.mjs';import {xy,dist,bridgeLocal} from './dist/valley-200/gameplay.mjs';
const m=JSON.parse(fs.readFileSync('dist/valley-200/scene.json')),l=JSON.parse(fs.readFileSync(process.env.VALLEY_LAYOUT_CHECK??'dist/valley-200/layout.json')),w=new CombatWorld(m,l,{bots:false,combat:false});const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-4,`${a} != ${b}`),neg=p=>({x:-p.x,y:0,z:-p.z});
const towers={"Top":{"Light":[[3,-80,48],[2,-80,14],[1,-80,-20]],"Dark":[[3,48,-80],[2,14,-80],[1,-20,-80]]},"Mid":{"Light":[[3,-56,56],[2,-34,34],[1,-15,15]],"Dark":[[3,56,-56],[2,34,-34],[1,15,-15]]},"Bot":{"Light":[[3,-48,80],[2,-14,80],[1,20,80]],"Dark":[[3,80,-48],[2,80,-14],[1,80,20]]}};
for(const [lane,teams]of Object.entries(towers))for(const [team,rows]of Object.entries(teams))for(const [tier,x,z]of rows){const e=m.entities.find(e=>e.category==='tower'&&e.properties.team===team&&e.properties.lane===lane&&e.properties.tier===tier);assert.ok(e);near(e.position[0],x);near(-e.position[1],z);}
const campPoints=[[-64,24],[-62,-16],[-34,8],[-44,58],[-4,62],[26,58],[64,-24],[62,16],[34,-8],[44,-58],[4,-62],[-26,-58]];for(let i=0;i<12;i++){const c=l.camps.find(c=>c.id===i+1);assert.deepEqual(xy(c.position),{x:campPoints[i][0],y:0,z:campPoints[i][1]});}
assert.deepEqual(xy(l.bases.Light),{x:-80,y:0,z:80});assert.deepEqual(xy(l.bases.Dark),{x:80,y:0,z:-80});assert.deepEqual(xy(l.bosses.SolarColossus),{x:-82,y:0,z:-82});assert.deepEqual(xy(l.bosses.NightLeviathan),{x:82,y:0,z:82});for(const [kind,x,z]of [['SolarColossus',-82,-82],['NightLeviathan',82,82],['Watcher',-16,-16],['RiftRay',16,16]]){const e=m.entities.find(e=>e.properties.monster_kind===kind&&['boss','neutral'].includes(e.category));near(e.position[0],x);near(-e.position[1],z);}
const gatePoints=[[-23,42],[-71.7,20],[10,59.5],[23,-42],[71.7,-20],[-10,-59.5]];assert.equal(w.crystals.size,6);for(const [i,c]of l.crystals.entries())assert.deepEqual(xy(c.position),{x:gatePoints[i][0],y:0,z:gatePoints[i][1]});
const topBushes=l.bushes.filter(b=>b.role.startsWith('top_'));
assert.equal(topBushes.length,27);
const dawn=topBushes.filter(b=>b.role==='top_dawn_left');
assert.equal(dawn.length,4);
for(const b of dawn){
 const p=xy(b.position);
 assert.ok(topBushes.some(other=>other.role==='top_dawn_right'&&Math.abs(other.position.X-p.z)<1e-5&&Math.abs(-other.position.Y-p.x)<1e-5));
}
for(const bush of l.bushes.filter(b=>b.mirror_id)){const pair=l.bushes.find(b=>b.id===bush.mirror_id),p=xy(bush.position),q=xy(pair.position);near(p.x,-q.x);near(p.z,-q.z);assert.equal(bush.radius,1.2);}
assert.deepEqual(w.nav.bridges.map(b=>[b.x,b.z]),[[-26,-26],[26,26]]);assert.deepEqual(l.schema.blue_bridge_entries,[[-35,-17],[17,35]]);
const coords = p => [p.X, -p.Y || 0];
assert.deepEqual(Object.fromEntries(Object.entries(l.clearings).map(([k,p])=>[k,coords(p)])),{West:[-52,6],South:[-12,52],East:[52,-6],North:[12,-52]});
for(const [name,point] of Object.entries(l.clearings)){
 const e=m.entities.find(e=>e.category==='clearing'&&e.name==='Clearing '+name);
 near(e.position[0],point.X); near(e.position[1],point.Y);
}
assert.deepEqual(l.stone_bridges.map(b=>coords(b.position)),[[-68,-68],[0,0],[68,68]]);
assert.deepEqual(coords(l.river[0]),[-62,-62]);
assert.deepEqual(coords(l.river.at(-1)),[62,62]);
assert.ok(l.river.every(p=>p.X===-p.Y));
assert.equal(l.river_half_width,6);
function assertRotatedPath(a,b){
 assert.equal(a.length,b.length);
 for(let i=0;i<a.length;i++){near(a[i].X,-b[i].X);near(a[i].Y,-b[i].Y);}
}
for(const paths of [l.forest_paths,l.bush_access_paths,l.tower_passages.map(r=>r.points),l.mountain_routes.map(r=>r.points)]){
 const half=paths.length/2;
 for(let i=0;i<half;i++)assertRotatedPath(paths[i],paths[i+half]);
}
for(let i=0;i<2;i++){
 w.advanceTo(i?240:120);
 const b=w.nav.bridges[i],a={x:b.x-9,y:0,z:b.z+9},end={x:b.x+9,y:0,z:b.z-9};
 assert.ok(w.nav.segmentClear(a,end),'Open bridge must connect both forest ramps');
}
w.reset();
console.log('PASS exact independent coordinate tables: 18 towers, 12 camps, bases/arenas, four objective spawns, six gates and 27 Top Lane grass pockets and retained forest grass');
assert.equal(w.nav.mask.length,817*817);for(let i=0;i<w.nav.mask.length;i++){assert.equal(w.nav.riverMask[i],w.nav.riverMask[w.nav.riverMask.length-1-i],'River mask is asymmetric');}
for(const p of [...w.nav.camps,...w.nav.clearings,...w.nav.fountains]){const a=w.nav.find(w.player.spawn,p),b=w.nav.find(neg(w.player.spawn),neg(p));assert.ok(a&&b,'Missing mirrored route');}
for(const b of l.bushes){
 const p=xy(b.position);
 assert.ok(w.nav.find(w.player.spawn,p),'Unreachable bush '+b.id);
 if(b.role.startsWith('top_')){
  assert.ok(w.nav.walkable(p));
  w.player.position=p;
  w.updateVisibility();
  assert.ok(w.stealth.concealed(w.player));
  w.player.position=w.player.spawn;
 }
}
for(const r of l.boss_approaches)assert.ok(w.nav.find(w.player.spawn,xy(r.points.at(-1))))
assert.equal(l.boss_approaches.length,4);assert.equal(l.tower_passages.length,18);for(const r of l.tower_passages)assert.ok(w.nav.find(xy(r.points[0]),xy(r.points.at(-1))),'Unreachable tower side passage');
for(let i=-102;i<=102;i++)for(const p of [{x:100.01,z:i},{x:-100.01,z:i},{x:i,z:100.01},{x:i,z:-100.01}])assert.equal(w.nav.walkable({...p,y:0}),false,'Perimeter leak');assert.equal(l.colliders.filter(c=>c.perimeter).length,4);
console.log('PASS symmetric river mask and A* routes from both bases, reachable bushes/camps/arenas, 18 side paths and closed square perimeter');
const length=(start,path)=>path.reduce((sum,p,i)=>sum+dist(i?path[i-1]:start,p),0);
for(const c of l.crystals){w.reset();const e=m.entities.find(e=>e.category==='crystal_gate'&&e.properties.gate_index===c.id),p=xy(c.position),a=w.nav.nearest(xy(c.short_path[0]),4),b=w.nav.nearest(xy(c.short_path.at(-1)),4);assert.equal(w.nav.walkable(p),false);const closed=w.nav.find(a,b);w.damageGate(e.id,24);assert.equal(w.nav.walkable(p),true);const opened=w.nav.find(a,b);assert.ok(opened,'Destroyed gate leaves passage blocked');assert.ok(!closed||length(a,opened)<length(a,closed)-1,'Crystal does not shorten a route '+c.id);}
console.log('PASS all six crystal shortcuts actually shorten navigation after destruction');
// Static route bypasses and formation offsets must rotate Top to Bot and Mid to itself.
w.reset();for(const lane of ['Top','Mid','Bot'])for(const kind of ['Guard','Caster','Siege'])for(const index of [0,1,2]){const opposite={Top:'Bot',Bot:'Top',Mid:'Mid'}[lane],a=w.spawnMinion('Light',lane,kind,index),b=w.spawnMinion('Dark',opposite,kind,index);for(const t of [.03,.15,.35,.5,.7,.92]){a.progress=w.routes.get(lane).length*t;b.progress=w.routes.get(opposite).length*t;const pa=w.unitPosition(a),pb=w.unitPosition(b);near(pa.x,-pb.x);near(pa.z,-pb.z);}}
console.log('PASS rotational minion formation and structure bypasses on every lane');
console.log('SYMMETRY 200.11 CHECKS PASSED');
