import pandas as pd,numpy as np
from scipy.stats import t
x=pd.read_csv('analysis/paired.csv')
x=x[(x.group=='core')&(x.contrast=='A-W')]
y=pd.read_csv('analysis/runs.csv')
x=x.merge(y[(y.arm=='A')&(y.group=='core')][['rule','timing','i','first','offset']],on=['rule','timing','i'])
cols=['first_fresh20','first_fresh40','first_fresh80','first_fresh100','first_rmse_mpu','first_det80']
for key in ['first','offset']:
    tab=x.groupby(['rule','timing',key])[cols].mean()
    tab.to_csv('analysis/by_'+key+'.csv');print(tab.round(3).to_string())
for key,r in x.groupby(['rule','timing']):
    v=r.first_fresh40.values
    leave=(v.sum()-v)/19
    print(key,'leave-one-seed mean range',leave.min(),leave.max())
print('boundary records',y.boundary_corrections.sum())
