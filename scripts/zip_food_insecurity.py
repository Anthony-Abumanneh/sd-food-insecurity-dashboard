"""Per-ZIP HLB food insecurity, San Diego 2024.
Usage: python3 -I zip_food_insecurity.py <synpop_csv> <crosswalk_csv> <out_json>"""
import sys, json, numpy as np, pandas as pd
src, xw, out = sys.argv[1:4]
NF=['childcare_cost_month','housing_cost_month','transp_cost_month','broadband_cost_month','healthcare_cost_month','other_cost_month']
d=pd.read_csv(src,dtype={'geoid':str},usecols=['geoid','hh_size','hh_income','food_cost_month','taxes_on_actual_income_year']+NF)
resid=(d.hh_income-d.taxes_on_actual_income_year)/12-d[NF].sum(axis=1)
F=d.food_cost_month; d['fcr']=resid/F
d['short']=F-np.minimum(F,np.maximum(0,resid))
pf=d.hh_income/(15060+5380*(d.hh_size-1))*100
fi=d.fcr<1; sev=d.fcr<-2; n=d.hh_size
cols={'hh':1.0,'people':n,'fi_hh':fi.astype(float),'fi':n*fi,'severe':n*sev,'fi_lt150':n*(fi&(pf<150)),'fi_150_200':n*(fi&(pf>=150)&(pf<200)),
      'fi_200_300':n*(fi&(pf>=200)&(pf<300)),'fi_300_400':n*(fi&(pf>=300)&(pf<400)),'fi_400p':n*(fi&(pf>=400)),
      'pop_lt200':n*(pf<200),'fi_lt200':n*(fi&(pf<200)),'short':d.short}
for k,v in cols.items(): d[k]=v
t=d.groupby('geoid')[list(cols)].sum().reset_index()
x=pd.read_csv(xw,dtype={'tract':str,'zcta':str})[['tract','zcta','final_household_population_weight']]
m=t.merge(x,left_on='geoid',right_on='tract')
for c in cols: m[c]=m[c]*m.final_household_population_weight
z=m.groupby('zcta')[list(cols)].sum().reset_index().rename(columns={'zcta':'zip'})
z=z[~z.zip.isin(['92562','92672'])]
z['meals'] = z.short/3.84
# county income-band household rates (unweighted synthetic households)
bands=[('Below 100%',0,100),('100–150%',100,150),('150–200%',150,200),('200–300%',200,300),('300–400%',300,400),('400–500%',400,500),('500%+',500,1e12)]
cb=[dict(band=b,households=int(((pf>=lo)&(pf<hi)).sum()),fi_rate=round(float(fi[(pf>=lo)&(pf<hi)].mean()),4),severe_rate=round(float(sev[(pf>=lo)&(pf<hi)].mean()),4)) for b,lo,hi in bands]
fcr_hist=[dict(bin=l,people=int(n[(d.fcr>=lo)&(d.fcr<hi)].sum())) for l,lo,hi in [('< −2',-1e9,-2),('−2 to 0',-2,0),('0 to 1',0,1),('1 to 2',1,2),('2 to 4',2,4),('4+',4,1e9)]]
json.dump(dict(zips=z.round(1).to_dict('records'),bands=cb,fcr_hist=fcr_hist),open(out,'w'),separators=(',',':'))
print(len(z), {k:round(z[k].sum()) for k in ['hh','people','fi_hh','fi','severe','fi_lt200','pop_lt200','meals']})
print(cb); print(fcr_hist)
