"""Major roads (Natural Earth 10m) clipped to San Diego County ZIP outline.
Usage: python3 -I roads.py <ne_roads.geojson> <sd_zips.json> <out.json>"""
import sys,json
from shapely.geometry import shape,mapping,box
from shapely.ops import unary_union,linemerge
src,zips,out=sys.argv[1:4]
county=unary_union([shape(f['geometry']).buffer(0) for f in json.load(open(zips))['features']]).buffer(0.01)
g=json.load(open(src)); bb=county.bounds
groups={}
for f in g['features']:
    p=f['properties']
    if p.get('sov_a3')!='USA' or not f['geometry']: continue
    s=shape(f['geometry'])
    if not s.intersects(box(*bb)): continue
    c=s.intersection(county)
    if c.is_empty or c.length<0.005: continue
    lvl=p.get('level'); name=p.get('name')
    key=(('I-' if lvl=='Interstate' else 'SR-' if lvl=='State' else 'US-')+name) if name and name!='None' else 'road'
    groups.setdefault((key,'interstate' if lvl=='Interstate' else 'highway'),[]).append(c)
feats=[]
def rnd(c): return [rnd(i) for i in c] if isinstance(c[0],(list,tuple)) else [round(c[0],4),round(c[1],4)]
for (name,kind),parts in groups.items():
    m=linemerge(unary_union(parts)) if len(parts)>1 else parts[0]
    m=m.simplify(0.0008)
    lab=None
    if name!='road':
        longest=max(getattr(m,'geoms',[m]),key=lambda x:x.length); pt=longest.interpolate(0.5,normalized=True); lab=[round(pt.x,4),round(pt.y,4)]
    feats.append({'type':'Feature','properties':{'name':name,'kind':kind,'lab':lab},'geometry':{'type':mapping(m)['type'],'coordinates':rnd(mapping(m)['coordinates'])}})
json.dump({'type':'FeatureCollection','features':feats},open(out,'w'),separators=(',',':'))
print(sorted(f['properties']['name'] for f in feats))
