"""Tract-level HLB food insecurity + simplified tract shapes.
Usage: python3 -I tract_data.py <synpop_csv> <crosswalk_csv> <zip_data_json> <ca_tract_geojson> <out_tracts_json> <out_shapes_json>"""
import sys, json, numpy as np, pandas as pd
from shapely.geometry import shape, mapping
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
src, xw, zd, gj, out_d, out_g = sys.argv[1:7]
NF=['childcare_cost_month','housing_cost_month','transp_cost_month','broadband_cost_month','healthcare_cost_month','other_cost_month']
d=pd.read_csv(src,dtype={'geoid':str},usecols=['geoid','hh_size','hh_income','food_cost_month','taxes_on_actual_income_year']+NF)
resid=(d.hh_income-d.taxes_on_actual_income_year)/12-d[NF].sum(axis=1)
fcr=resid/d.food_cost_month
pf=d.hh_income/(15060+5380*(d.hh_size-1))*100
fi=fcr<1; sev=fcr<-2; n=d.hh_size
cols={'hh':pd.Series(1.0,index=d.index),'people':n,'fi_hh':fi.astype(float),'fi':n*fi,'severe':n*sev,'fi_lt150':n*(fi&(pf<150)),'fi_150_200':n*(fi&(pf>=150)&(pf<200)),
      'fi_200_300':n*(fi&(pf>=200)&(pf<300)),'fi_300_400':n*(fi&(pf>=300)&(pf<400)),'fi_400p':n*(fi&(pf>=400))}
for k,v in cols.items(): d[k]=v
t=d.groupby('geoid')[list(cols)].sum().reset_index()
# city name: ZIP with the largest share of the tract's households
x=pd.read_csv(xw,dtype={'tract':str,'zcta':str})[['tract','zcta','final_household_population_weight']]
city={z['zip']:z.get('city') for z in json.load(open(zd))['zips']}
top=x.sort_values('final_household_population_weight',ascending=False).drop_duplicates('tract').set_index('tract').zcta
t['city']=t.geoid.map(lambda g: city.get(top.get(g)) if top.get(g) else None)
g=json.load(open(gj))
feats=[f for f in g['features'] if f['properties']['GEOID'].startswith('06073')]
name={f['properties']['GEOID']:f['properties']['NAME'] for f in feats}
t['name']=t.geoid.map(name)
recs=[]
for r in t.itertuples(index=False):
    rec={'zip':r.geoid,'name':r.name,'city':r.city}
    for c in cols: rec[c]=round(float(getattr(r,c)),1)
    recs.append(rec)
json.dump({'zips':recs},open(out_d,'w'),separators=(',',':'))
out=[]
for f in feats:
    gm=shape(f['geometry']).simplify(0.0006,preserve_topology=True)
    if gm.is_empty: continue
    if gm.geom_type=='Polygon': gm=orient(gm,sign=-1)
    else:
        from shapely.geometry import MultiPolygon
        gm=MultiPolygon([orient(p,sign=-1) for p in gm.geoms])
    m=mapping(gm)
    def rnd(c):
        return [rnd(i) for i in c] if isinstance(c[0],(list,tuple)) else [round(c[0],4),round(c[1],4)]
    out.append({'type':'Feature','properties':{'zip':f['properties']['GEOID']},'geometry':{'type':m['type'],'coordinates':rnd(m['coordinates'])}})
json.dump({'type':'FeatureCollection','features':out},open(out_g,'w'),separators=(',',':'))
print(len(recs),'tracts with data;',len(out),'shapes;', {k:round(t[k].sum()) for k in ['people','fi','severe']}, 'no city:',int(t.city.isna().sum()),'no name:',int(t.name.isna().sum()))
