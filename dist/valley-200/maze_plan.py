"""Canonical MOBA forest topology and shared geometric surface contract (X/Z world)."""
from __future__ import annotations
import math
TRAIL_WIDTH=3.0
GATE_WIDTH=3.0
MOUNTAIN_WIDTH=3.8
APPROACH_WIDTH=4.0
DOOR_HALF_WIDTH=2.15
BUSH_RADIUS=1.2
BATTLE_RADIUS=6.8
CAMP_RADII={1:5.1,2:5.2,3:5.2,4:5.1,5:4.0,6:5.0}
RIVER_END = 62
DYNAMIC_BRIDGE = 26
STONE_BRIDGE = 68
BRIDGE_ENTRIES_BLUE = [(-35, -17), (17, 35)]
BRIDGE_RAMP_TIPS_BLUE = [(-32.5, -19.5), (19.5, 32.5)]
TOWERS_BLUE = {
 'Top': [(3, -80, 48), (2, -80, 14), (1, -80, -20)],
 'Mid': [(3, -56, 56), (2, -34, 34), (1, -15, 15)],
 'Bot': [(3, -48, 80), (2, -14, 80), (1, 20, 80)],
}
ROOMS_BLUE = [
 {'key':'West','kind':'clearing','center':[-52,6],'radius':BATTLE_RADIUS,'doors':[-115,124,6]},
 {'key':'South','kind':'clearing','center':[-12,52],'radius':BATTLE_RADIUS,'doors':[-77,55,169,-144]},
 {'key':'Camp1','kind':'camp','camp':1,'center':[-64,24],'radius':CAMP_RADII[1],'doors':[95,-160,-56]},
 {'key':'Camp2','kind':'camp','camp':2,'center':[-62,-16],'radius':CAMP_RADII[2],'doors':[-164,65,-16]},
 {'key':'Camp3','kind':'camp','camp':3,'center':[-34,8],'radius':CAMP_RADII[3],'doors':[186,26,-94]},
 {'key':'Camp4','kind':'camp','camp':4,'center':[-44,58],'radius':CAMP_RADII[4],'doors':[103,-10]},
 {'key':'Camp5','kind':'camp','camp':5,'center':[-4,62],'radius':CAMP_RADII[5],'doors':[-130,123,-5]},
 {'key':'Camp6','kind':'camp','camp':6,'center':[26,58],'radius':CAMP_RADII[6],'doors':[176,104,-113]},
]
ROOMS = {room['key']: room for room in ROOMS_BLUE}

def neg(p):
 return (-p[0], -p[1])

def point(room, door, offset=0):
 spec = ROOMS[room]
 angle = math.radians(spec['doors'][door])
 radius = spec['radius'] + offset
 x, z = spec['center']
 return (x + math.cos(angle)*radius, z + math.sin(angle)*radius)

def leg(room, door):
 return [point(room, door, offset) for offset in (-1.4, 0, 2.5)]

def room_link(a, ai, b, bi, via=()):
 gap = math.dist(ROOMS[a]['center'], ROOMS[b]['center']) - ROOMS[a]['radius'] - ROOMS[b]['radius']
 if not via and gap < 6:
  return [point(a,ai,-1.4),point(a,ai),point(b,bi),point(b,bi,-1.4)]
 return leg(a,ai) + list(via) + list(reversed(leg(b,bi)))

def to_room(start, via, room, door):
 return [start, *via, *reversed(leg(room, door))]

def lane_edge(lane, tier, flank=1):
 _, x, z = next(row for row in TOWERS_BLUE[lane] if row[0] == tier)
 dx, dz = {'Top': (4.5, 0), 'Bot': (0, -4.5), 'Mid': (3.2, 3.2)}[lane]
 return (x + flank*dx, z + flank*dz)

# One half of the route graph. Scene meshes, clearance and movement all use it.
PASSAGES_BLUE = [
 ('Top',3,to_room(lane_edge('Top',3),[(-70,45),(-66,37),(-65,33)],'Camp1',0)),
 ('Top',2,[lane_edge('Top',2),(-72,12),(-68,11),(-64,8),(-60,3),(-57,-2),(-56.5,-5.8)]),
 ('Top',1,to_room(lane_edge('Top',1),[(-73.6,-19.8)],'Camp2',0)),
 ('Bot',3,to_room(lane_edge('Bot',3),[(-47.5,72),(-46,68)],'Camp4',0)),
 ('Bot',2,to_room(lane_edge('Bot',2),[(-11.2,73.2),(-9.3,69.4)],'Camp5',1)),
 ('Bot',1,to_room(lane_edge('Bot',1),[(21.5,72),(23.8,67)],'Camp6',1)),
 ('Mid',3,to_room(lane_edge('Mid',3,-1),[(-60.1,48),(-62.6,41),(-65,33)],'Camp1',0)),
 ('Mid',2,[lane_edge('Mid',2,-1),(-42,27),(-48,24),(-54,21),(-59,16.7)]),
 ('Mid',1,to_room(lane_edge('Mid',1,-1),[(-21,13),(-25,12)],'Camp3',1)),
]
FOREST_BLUE = [
 room_link('Camp1',2,'West',1,[(-59,16.7)]),
 room_link('Camp2',1,'West',0,[(-56.5,-5.8)]),
 room_link('West',2,'Camp3',0),
 leg('Camp2',2) + [(-49,-22),(-43,-22),(-39,-20),BRIDGE_ENTRIES_BLUE[0], BRIDGE_RAMP_TIPS_BLUE[0]],
 leg('Camp3',2) + [(-37,-4),(-39,-10),(-38,-15),BRIDGE_ENTRIES_BLUE[0]],
 to_room(lane_edge('Mid',1),[(-8,23),(-6,32),(-8,39)],'South',0),
 room_link('Camp4',1,'South',2,[(-32,56),(-25,55)]),
 room_link('South',1,'Camp5',0),
 room_link('Camp5',2,'Camp6',0,[(5,61),(10,59.5),(16,59)]),
 leg('Camp6',2) + [(22,47),(22,42),(19,39),BRIDGE_ENTRIES_BLUE[1], BRIDGE_RAMP_TIPS_BLUE[1]],
 [point('South',0,2.5),(-5,43),(1,44),(7,44),(13,42),(19,39)],
]
SOUTH_GATE_PATH = to_room(lane_edge('Mid',2),[(-27,38.5),(-23,42),(-21,45)],'South',3)
MAGMA_GATE_PATH = to_room(lane_edge('Top',2),[(-73.6,16),(-71.7,20)],'Camp1',1)
GATE_PATHS_BLUE = [SOUTH_GATE_PATH, MAGMA_GATE_PATH, FOREST_BLUE[8]]
# The gate orientation uses the immediate corridor tangent, keeping both flanks
# outside the navigable neck.
BLUE_GATES = [SOUTH_GATE_PATH[2], MAGMA_GATE_PATH[2], FOREST_BLUE[8][4]]
GATE_TARGETS_BLUE = [SOUTH_GATE_PATH[3], MAGMA_GATE_PATH[3], FOREST_BLUE[8][5]]

BUSH_BLUE = [
 ((-23,12.5),-15,'mid',1.65,BUSH_RADIUS),
 ((-10,24),70,'mid',1.55,BUSH_RADIUS),
 ((-37.7,-19),32,'river',1.45,BUSH_RADIUS),
 ((18.3,37.2),60,'river',1.45,BUSH_RADIUS),
]
for key in ('West','South'):
 for j,angle in enumerate(ROOMS[key]['doors']):
  BUSH_BLUE.append((point(key,j,-.15),angle,'clearing_'+key.lower(),1.25,BUSH_RADIUS))
BUSH_BLUE += [
 (point('Camp1',0,2),95,'magma',1.2,BUSH_RADIUS),
 (point('Camp4',0,2),103,'azure',1.2,BUSH_RADIUS),
 (point('Camp5',1,2),123,'centipedes',1.2,BUSH_RADIUS),
 ((-87.5,50),15,'side_turn',1.5,BUSH_RADIUS),
 ((-48,87.5),75,'side_turn',1.5,BUSH_RADIUS),
 ((-87.5,15.5),15,'side_turn',1.4,BUSH_RADIUS),
 ((-87.5,-20),15,'side_turn',1.4,BUSH_RADIUS),
 ((-26,39),50,'crystal_neck',1.2,BUSH_RADIUS),
 (point('Camp6',2,2),-113,'crab',1.2,BUSH_RADIUS),
 ((-10,5),45,'mid_shore',1.35,BUSH_RADIUS),
 ((-5,10),45,'mid_shore',1.35,BUSH_RADIUS),
]
BUSH_ACCESS_BLUE = [
 [(-8,23),(-10,24)],
 [(-39,-20),(-37.7,-19)],
 [(19,39),(18.3,37.2)],
 [(-16,14),(-13,9),(-10,5)],
 [(-9,19),(-6,14),(-5,10)],
 [(-27,38.5),(-26,39)],
 [(-86.7,50.5),(-87.5,50)],
 [(-50.2,86.7),(-48,87.5)],
 [(-86.7,16.5),(-87.5,15.5)],
 [(-86.7,-17.5),(-87.5,-20)],
]

# Only these separator islands receive trees. Each accepted island holds 3–5
# trees; all remaining unwalkable ground is a readable mossy rock/ruin mass.
GROVE_ANCHORS=[(-14.7,32),(-5.3,32),
 (-61,44),(-60,31),(-56,4),(-44,-3),(-29,-5),(-45,-25),(-24,31),(-34,65),(3,42),(7,68),(34,55),(1,29),
 (-71,49),(-68,-7),(-61,-34),(-53,-25),(-42,-13),(-34,-13),(-23,-8),(-15,3),
 (-55,26),(-35,27),(-25,36),(-4,31),(4,39),(8,47),(34,41),(40,62),(-24,64),(-58,62),(-67,64),(-35,40),
 (-87,56),(-87,24),(-87,-8),(-87,-38),(-51,87),(-19,87),(13,87),(43,87),
 (-70,0),(-41,36),(-21,57),(21,65),(-54,18),(-34,-23),(-7,24),(-16,-1),
 (-73,58),(-69,68),(4,73),(46,73),(-73,-44),(-44,-35),(-17,-4),(-2,13),(-54,69),(-30,18),(-36,48),(-72,18)]

def grove_clusters(plan):
 """Deterministic compact plantings; positions never occupy a reserved floor."""
 occupied=[];clusters=[]
 for anchor in GROVE_ANCHORS:
  candidates=[]
  for iz in range(-4,5):
   for ix in range(-4,5):
    p=(anchor[0]+ix*.95,anchor[1]+iz*.95)
    if math.dist(p,anchor)>4.4 or p[0]-p[1]>=-10.5 or max(map(abs,p))>93:continue
    if plan.clearance(p)<1.40:continue
    candidates.append(p)
  candidates.sort(key=lambda p:(math.dist(p,anchor),p))
  group=[];desired=5
  for p in candidates:
   if any(math.dist(p,q)<3.65 for q in occupied) or any(math.dist(p,q)<2.0 for q in group):continue
   group.append(p)
   if len(group)>=desired:break
  if len(group)<3:continue
  if len(occupied)+len(group)>248:break
  clusters.append({'center':anchor,'points':group});occupied+=group
 return clusters

# Walls run up to the three permanent bridge decks; the two dynamic bridges
# have wide openings aligned with their actual deck and bank approaches.
SHORE_INTERVALS=[(-RIVER_END,-30),(-22,-4),(4,22),(30,RIVER_END)]
SHORE_OFFSET=8.0
SHORE_THICKNESS=1.0


def mirrored_rooms():
 out=[]
 for r in ROOMS_BLUE:
  q={**r,'center':list(neg(r['center'])),'doors':[a+180 for a in r['doors']],'key':{'West':'East','South':'North'}.get(r['key'],r['key']+'Red')}
  if 'camp' in r:q['camp']=r['camp']+6
  out.append(q)
 return out

def capsule(a,b,r,tag):return {'kind':'capsule','a':list(a),'b':list(b),'r':r,'tag':tag}
def disc(p,r,tag):return {'kind':'disc','p':list(p),'r':r,'tag':tag}
def rectangle(p,hx,hz,angle,tag):return {'kind':'rect','p':list(p),'hx':hx,'hz':hz,'angle':angle,'tag':tag}

def bounds(s,expand=0):
 if s['kind']=='capsule':
  a,b=s['a'],s['b'];r=s['r']+expand;return (min(a[0],b[0])-r,min(a[1],b[1])-r,max(a[0],b[0])+r,max(a[1],b[1])+r)
 if s['kind']=='disc':
  x,z=s['p'];r=s['r']+expand;return x-r,z-r,x+r,z+r
 x,z=s['p'];r=math.hypot(s['hx'],s['hz'])+expand;return x-r,z-r,x+r,z+r

def distance(p,s):
 x,z=p
 if s['kind']=='capsule':
  ax,az=s['a'];bx,bz=s['b'];dx=bx-ax;dz=bz-az;t=max(0,min(1,((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz or 1)))
  return math.hypot(x-ax-dx*t,z-az-dz*t)-s['r']
 if s['kind']=='disc':return math.dist(p,s['p'])-s['r']
 c=math.cos(s['angle']);ss=math.sin(s['angle']);dx=x-s['p'][0];dz=z-s['p'][1];a=abs(dx*c+dz*ss)-s['hx'];b=abs(-dx*ss+dz*c)-s['hz']
 return math.hypot(max(0,a),max(0,b))+min(max(a,b),0)

class SurfacePlan:
 def __init__(self,specs):
  self.specs=specs;self.cells={};self.tile=6
  for s in specs:
   x0,z0,x1,z1=bounds(s,3)
   for z in range(math.floor(z0/6),math.floor(z1/6)+1):
    for x in range(math.floor(x0/6),math.floor(x1/6)+1):self.cells.setdefault((x,z),[]).append(s)
 def clearance(self,p):return min((distance(p,s) for s in self.cells.get((math.floor(p[0]/6),math.floor(p[1]/6)),[])),default=100)
 def field(self,minimum=-98,maximum=98,step=1):
  import numpy as np
  axis=np.arange(minimum,maximum+step*.5,step);field=np.full((len(axis),len(axis)),50,dtype=np.float32)
  for s in self.specs:
   x0,z0,x1,z1=bounds(s,3);ix0=max(0,math.ceil((x0-minimum)/step));ix1=min(len(axis),math.floor((x1-minimum)/step)+1);iz0=max(0,math.ceil((z0-minimum)/step));iz1=min(len(axis),math.floor((z1-minimum)/step)+1)
   if ix0>=ix1 or iz0>=iz1:continue
   x=axis[ix0:ix1][None,:];z=axis[iz0:iz1][:,None];d=array_distance(x,z,s)
   part=field[iz0:iz1,ix0:ix1];np.minimum(part,d,out=part)
  return axis,field

def array_distance(x,z,s):
 import numpy as np
 if s['kind']=='capsule':
  ax,az=s['a'];bx,bz=s['b'];dx=bx-ax;dz=bz-az;t=np.clip(((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz or 1),0,1)
  return np.hypot(x-ax-dx*t,z-az-dz*t)-s['r']
 if s['kind']=='disc':return np.hypot(x-s['p'][0],z-s['p'][1])-s['r']
 c=math.cos(s['angle']);ss=math.sin(s['angle']);dx=x-s['p'][0];dz=z-s['p'][1];a=np.abs(dx*c+dz*ss)-s['hx'];b=np.abs(-dx*ss+dz*c)-s['hz']
 return np.hypot(np.maximum(0,a),np.maximum(0,b))+np.minimum(np.maximum(a,b),0)

def runs(mask):
 import numpy as np
 a=mask.ravel().astype(np.int8);edges=np.flatnonzero(np.diff(np.r_[0,a,0]));return [[int(x),int(y-x)] for x,y in zip(edges[::2],edges[1::2])]

def bake_navigation(data):
 import numpy as np
 minimum=-102;step=.25;count=817;axis=np.arange(count)*step+minimum;r=.63
 mask=np.zeros((count,count),dtype=bool)
 for s in data['surface_specs']:
  x0,z0,x1,z1=bounds(s);i=max(0,math.ceil((x0-minimum)/step));j=min(count,math.floor((x1-minimum)/step)+1);k=max(0,math.ceil((z0-minimum)/step));l=min(count,math.floor((z1-minimum)/step)+1)
  if i>=j or k>=l:continue
  x=axis[i:j][None,:];z=axis[k:l][:,None];mask[k:l,i:j] |= array_distance(x,z,s)<=-r+1e-8
 # Structures and trunks are true obstacles, not arbitrary empty grass exclusions.
 obstacles=[]
 for t in data['towers']:obstacles.append((t['position']['X'],-t['position']['Y'],2.65))
 for p in data['bases'].values():obstacles.append((p['X'],-p['Y'],3.1))
 for p in data['trees']:obstacles.append((p['X'],-p['Y'],.45))
 for cx,cz,radius in obstacles:
  rr=radius+r;i=max(0,math.floor((cx-rr-minimum)/step));j=min(count,math.ceil((cx+rr-minimum)/step)+1);k=max(0,math.floor((cz-rr-minimum)/step));l=min(count,math.ceil((cz+rr-minimum)/step)+1)
  if i<j and k<l:mask[k:l,i:j]&=np.hypot(axis[i:j][None,:]-cx,axis[k:l][:,None]-cz)>=rr
 for row in data['colliders']:
  poly=[(p[0],-p[1]) for p in row['polygon']];x0=min(p[0] for p in poly)-r;x1=max(p[0] for p in poly)+r;z0=min(p[1] for p in poly)-r;z1=max(p[1] for p in poly)+r
  i=max(0,math.floor((x0-minimum)/step));j=min(count,math.ceil((x1-minimum)/step)+1);k=max(0,math.floor((z0-minimum)/step));l=min(count,math.ceil((z1-minimum)/step)+1)
  if i>=j or k>=l:continue
  x=axis[i:j][None,:];z=axis[k:l][:,None];hit=np.zeros((l-k,j-i),dtype=bool);inside=hit.copy()
  for a,b in zip(poly,poly[1:]+poly[:1]):
   hit|=array_distance(x,z,capsule(a,b,0,'edge'))<=r
   if abs(b[1]-a[1])>1e-10:inside^=((a[1]>z)!=(b[1]>z))&(x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0])
  mask[k:l,i:j]&=~(hit|inside)
 x=axis[None,:];z=axis[:,None];mask&=(np.abs(x)<=99.37)&(np.abs(z)<=99.37)
 river=(np.abs(x-z)/math.sqrt(2)<data['river_half_width']+.6)&(np.abs(x+z)<=2*RIVER_END)
 for p in data['bosses'].values():river&=np.hypot(x-p['X'],z+p['Y'])>14.6
 if not data.get('top_vegetation'):
  assert np.array_equal(mask,mask[::-1,::-1]),'Baked navigation lost 180-degree symmetry'
 return {'min':minimum,'step':step,'count':count,'radius':r,'static_runs':runs(mask),'river_runs':runs(river),'walkable_cells':int(mask.sum())}

# X/Z placements for the west and north edges of Top Lane. The Dawn
# entrance plantings repeat across the arena's local X=Z axis.
_TOP_DAWN_BUSHES = [
 ((-89,-64),75,1.10,1.45), ((-87.4,-68),64,1.10,1.45),
 ((-72,-51),65,1.10,1.45), ((-72,-59),35,1.10,1.45),
]
TOP_BUSHES = [
 ('blue_t3_outer',(-87.1,52),90,1.5,1.45),
 ('blue_t2_outer',(-87.3,14),90,2.65,1.35),
 ('blue_t2_t1_outer',(-87.3,-3),90,2.6,1.35),
 ('wolves_outer',(-88,-16),90,1.25,1.4),
 ('wolves_outer',(-88,-26),90,1.35,1.4),
 ('blue_t3_inner',(-73,43),75,1.25,1.4),
 ('magma_inner',(-73,27),70,1.5,1.4),
 ('river_wall',(-69,-54),45,1.15,1.4),
 ('river_wall',(-65,-51),45,1.15,1.4),
 ('red_t1_outer',(-46,-88),0,1.4,1.45),
 ('red_t1_outer',(-32,-88),0,1.4,1.45),
 ('red_t1_t2_parapet',(-11,-88.1),0,2.45,1.35),
 ('red_t1_t2_parapet',(1,-88.1),0,2.45,1.35),
 ('red_t2_outer',(28,-87.6),0,1.55,1.45),
 ('red_t3_outer',(63,-87.5),0,1.4,1.45),
 ('red_t1_inner',(-26,-73),0,1.45,1.4),
 ('red_t2_inner',(7,-73),0,1.5,1.4),
 ('red_t2_inner',(17,-73),0,1.5,1.4),
 ('azure_inner',(39,-73),0,1.65,1.45),
] + [('dawn_left',p,a,h,r) for p,a,h,r in _TOP_DAWN_BUSHES] + [
 ('dawn_right',(z,x),90-a,h,r) for (x,z),a,h,r in _TOP_DAWN_BUSHES
]
_TOP_DAWN_FIRS = [(-90.5,-61),(-93,-67),(-70,-49),(-67.5,-47)]
TOP_FIR_GROUPS = [
 ('blue_t3_outer',[(-87.2,54.8),(-88.7,57)]),
 ('wolves_outer',[(-88,-19),(-88.5,-22),(-89.1,-30.5)]),
 ('dawn_left',_TOP_DAWN_FIRS),
 ('dawn_right',[(z,x) for x,z in _TOP_DAWN_FIRS]),
 ('red_t1_outer',[(-43,-88.3),(-40,-89),(-37,-88.1)]),
 ('red_t1_t2_parapet',[(-7.5,-87.2),(-4.2,-88.3)]),
 ('red_t2_outer',[(31,-87.4),(34,-88.3),(37,-87.4)]),
 ('red_t3_outer',[(57,-88),(59.5,-87)]),
 ('azure_inner',[(35,-70),(43,-69)]),
]
