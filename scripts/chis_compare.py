"""Compare HLB food insecurity with AskCHIS NE low-income food insecurity (adults 18+, 2023-24) by San Diego ZIP."""
import json, numpy as np, pandas as pd
from scipy.stats import pearsonr, spearmanr
NF=['childcare_cost_month','housing_cost_month','transp_cost_month','broadband_cost_month','healthcare_cost_month','other_cost_month']
d=pd.read_csv('/mnt/user-data/uploads/san_diego_ca_hlb_full_synpop_2024_20260811.csv',dtype={'geoid':str},usecols=['geoid','hh_size','no_adult','hh_income','food_cost_month','taxes_on_actual_income_year']+NF)
fcr=((d.hh_income-d.taxes_on_actual_income_year)/12-d[NF].sum(axis=1))/d.food_cost_month
pf=d.hh_income/(15060+5380*(d.hh_size-1))*100
A=d.no_adult; fi=fcr<1; lo=pf<200
cols={'adults':A,'adults_lt200':A*lo,'fi_adults':A*fi,'fi_adults_lt200':A*(fi&lo)}
for k,v in cols.items(): d[k]=v
t=d.groupby('geoid')[list(cols)].sum().reset_index()
x=pd.read_csv('data/sd_county_tract_zcta_household_population_crosswalk_2020.csv',dtype={'tract':str,'zcta':str})[['tract','zcta','final_household_population_weight']]
m=t.merge(x,left_on='geoid',right_on='tract')
for c in cols: m[c]*=m.final_household_population_weight
h=m.groupby('zcta')[list(cols)].sum().reset_index().rename(columns={'zcta':'zip'})
c=pd.read_csv('chis/askchis_sd_lowinc_fi_2023_24.csv',dtype={'zip':str})[['zip','Estimate','Ci Lb95','Ci Ub95','Population','Prevalence']]
c.columns=['zip','chis_rate','chis_lb','chis_ub','chis_adults','chis_fi_adults']
dj=json.load(open('dash/data.json')); Z=pd.DataFrame(dj['zips'])[['zip','city','people','fi','sdhc_rate','sdhc_ni']]
j=Z.merge(h,on='zip').merge(c,on='zip',how='left')
v=j[j.chis_rate.notna()].copy()
v['hlb_rate_all']=v.fi_adults/v.adults; v['hlb_rate_lt200']=v.fi_adults_lt200/v.adults; v['lowinc_share']=v.adults_lt200/v.adults
R=lambda a,b:(round(pearsonr(a,b)[0],2),round(spearmanr(a,b)[0],2))
out={'n_zips':len(v),
 'level':{'chis_fi_adults':int(v.chis_fi_adults.sum()),'hlb_fi_adults_lt200':int(v.fi_adults_lt200.sum()),'hlb_fi_adults_all':int(v.fi_adults.sum()),
          'chis_adults':int(v.chis_adults.sum()),'hlb_adults':int(v.adults.sum()),
          'chis_rate_county':round(v.chis_fi_adults.sum()/v.chis_adults.sum(),4),'hlb_rate_lt200_county':round(v.fi_adults_lt200.sum()/v.adults.sum(),4),'hlb_rate_all_county':round(v.fi_adults.sum()/v.adults.sum(),4),
          'implied_chis_rate_among_lowinc':round(v.chis_fi_adults.sum()/v.adults_lt200.sum(),4)},
 'pattern_rates':{'hlb_all_vs_chis':R(v.hlb_rate_all,v.chis_rate),'hlb_lt200_vs_chis':R(v.hlb_rate_lt200,v.chis_rate),'sdhc_vs_chis':R(v.sdhc_rate.fillna(v.sdhc_rate.mean()),v.chis_rate) if v.sdhc_rate.notna().all() else None},
 'pattern_counts':{'hlb_all_vs_chis':R(v.fi_adults,v.chis_fi_adults),'hlb_lt200_vs_chis':R(v.fi_adults_lt200,v.chis_fi_adults)}}
vs=v[v.sdhc_rate.notna()]
out['pattern_rates']['sdhc_vs_chis']=R(vs.sdhc_rate,vs.chis_rate); out['pattern_counts']['sdhc_vs_chis']=R(vs.sdhc_ni,vs.chis_fi_adults); out['n_sdhc']=len(vs)
v['ratio']=v.fi_adults_lt200/v.chis_fi_adults
v['excess_rate_pts']=(v.hlb_rate_all-v.chis_rate)*100
print(json.dumps(out,indent=1))
print(v.sort_values('excess_rate_pts',ascending=False)[['zip','city','chis_rate','hlb_rate_lt200','hlb_rate_all','excess_rate_pts']].head(8).round(3).to_string())
print(v.sort_values('excess_rate_pts')[['zip','city','chis_rate','hlb_rate_lt200','hlb_rate_all','excess_rate_pts']].head(5).round(3).to_string())
print('ratio median',round(v.ratio.median(),2),'IQR',v.ratio.quantile([.25,.75]).round(2).tolist())
v.to_csv('chis/hlb_vs_askchis_by_zip.csv',index=False); json.dump(out,open('chis/summary.json','w'))
