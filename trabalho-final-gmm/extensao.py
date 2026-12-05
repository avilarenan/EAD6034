"""Estudo trimestral e exercícios de robustez; dados congelados, sem rede."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.stats import chi2
from statsmodels.tsa.stattools import adfuller
from statsmodels.stats.diagnostic import acorr_ljungbox
from estimate import fit

def sidra(path):
    r = pd.DataFrame(json.loads(path.read_text(encoding="utf8"))[1:])
    return pd.Series(pd.to_numeric(r.V).values, index=r.D3C)

def build_brazil(root):
    src = root / 'dados/fontes_br'
    q = pd.period_range('2000Q1','2026Q3', freq='Q')
    c = sidra(src/'cons.json')
    p = sidra(src/'ipca_ibge.json')
    d = pd.read_csv(src/'ibovespa_fim_trimestre.csv', parse_dates=['data'])
    assert d.fonte.eq('B3 CSV').all() and not d.data.dt.to_period('Q').duplicated().any()
    d.index = d.data.dt.to_period('Q')
    pop = pd.read_csv(src/'populacao_ibge_2024.csv')
    # Mid-quarter consumption divided by population interpolated from July 1.
    centers = q.start_time + (q.end_time.normalize()-q.start_time)/2
    popdates = pd.to_datetime(pop.ano.astype(str)+'-07-01').astype('int64')
    pcount = np.interp(centers.astype('int64'), popdates, pop.populacao)
    df = pd.DataFrame(dict(quarter=q.astype(str), date=q.end_time.normalize(),
            ibov_date=d.data.reindex(q).to_numpy(), ibov=d.fechamento.reindex(q).to_numpy(),
            ipca=p.reindex(q.asfreq('M').strftime('%Y%m')).to_numpy(),
            consumption=c.reindex([f'{x.year}{x.quarter:02d}' for x in q]).to_numpy(),
            population=pcount))
    # Avoid extrapolating the January/April 2000 population anchor.
    df = df.loc[df.quarter.ge('2000Q3')].reset_index(drop=True)
    assert not df.isna().any().any() and (df.ibov_date<=df.date).all()
    assert (df[['ibov','ipca','consumption','population']]>0).all().all()
    df['cons_per_capita'] = df.consumption / df.population
    df['gross_cons_growth'] = df.cons_per_capita / df.cons_per_capita.shift()
    df['gross_real_return'] = (df.ibov/df.ibov.shift())/(df.ipca/df.ipca.shift())
    return df

def rd(d, first, last, trim, hac, **kwargs):
    a = fit(d, lag=last, trim=trim, first_lag=first, hac_lags=hac, **kwargs)
    e = a['beta']*d.gross_real_return.iloc[trim:]*d.gross_cons_growth.iloc[trim:]**a['alpha']-1
    assert len(e)==a['n']
    k = min(4,len(e)//5)
    lb = acorr_ljungbox(e, lags=[k],return_df=True)
    a.update(first_lag=first,hac_lags=hac,risk_aversion=-a['alpha'],
             first_quarter=str(d.date.iloc[trim].to_period('Q')),
             last_quarter=str(d.date.iloc[-1].to_period('Q')),
             lb_lag=k,lb_p=float(lb.lb_pvalue.iloc[-1]))
    return a

def brazil(root,out):
    levels=build_brazil(root)
    levels.to_csv(out/'dados_brasil.csv',index=False,float_format='%.12g')
    d=levels.dropna().reset_index(drop=True)
    common=dict(iterated=False,centered=True)
    specs=[
      ('principal_2a3_HAC2',2,3,4,2,d),
      ('mesma_amostra_sem_HAC',2,3,4,0,d),
      ('mesma_amostra_2a4_HAC2',2,4,4,2,d),
      ('lag1_comparacao_nao_PIT',1,2,4,2,d),
      ('princip_ate_2019',2,3,4,2,d[d.date<'2020-01-01'].reset_index(drop=True)),
      ('princip_pos_2008',2,3,4,2,d[d.date>='2009-01-01'].reset_index(drop=True)),
    ]
    rows=[]
    for label,first,last,trim,hac,data in specs:
        a=rd(data,first,last,trim,hac,**common)
        rows.append(dict(spec=label,**a))
    ds=pd.DataFrame(rows)
    ds.to_csv(out/'extensao_brasil.csv',index=False,float_format='%.9g')
    di=[]
    for name,col in [('log consumo real per capita','cons_per_capita'),('log Ibovespa real',None),
                     ('crescimento log consumo','gross_cons_growth'),('retorno log real','gross_real_return')]:
        x=np.log((levels.ibov/levels.ipca) if col is None else levels[col].dropna())
        stat,p,lag,n,*_=adfuller(x,maxlag=4,regression='c',autolag='AIC')
        di.append(dict(series=name,ADF=stat,p_value=p,lag=lag,n=n))
    pd.DataFrame(di).to_csv(out/'diagnosticos_brasil.csv',index=False,float_format='%.9g')
    return ds,pd.DataFrame(di)

def cross(root,out):
    nd=pd.read_csv(root/'dados/hansen_singleton_1982_data.csv',parse_dates=['date'])
    nds=pd.read_csv(root/'dados/gallant_nds_vwr.csv',parse_dates=['date'])
    assert nd.date.equals(nds.date)
    combos=[('iterado centrado',2,True,True),('iterado centrado comum',6,True,True),
            ('iterado não centrado',2,True,False),('duas etapas não centrado',2,False,False),
            ('duas etapas centrado',2,False,True)]
    rows=[]
    for cn,c in [('ND',nd),('NDS',nds)]:
        for rn,r in [('QuantEcon',nd),('Gallant',nds)]:
            for name,trim,it,cent in combos:
                z=c.assign(gross_real_return=r.gross_real_return)
                rows.append(dict(consumo=cn,retorno=rn,spec=name,**fit(z,2,trim,it,cent)))
    ds=pd.DataFrame(rows);ds.to_csv(out/'retornos_cruzados.csv',index=False,float_format='%.9g')
    return ds

def monte_carlo(out,reps=200):
    rng=np.random.default_rng(6034);rows=[]
    for run in range(reps):
        n=107
        u=rng.normal(size=n); shock=rng.uniform(-.12,.12,n)
        x=np.exp(.008+.025*u); past=np.r_[0,u[:-1]]
        for scenario,rho in [('válido',0.),('violado',.05)]:
            # The lag-one shift violates the predetermined moment in expectation.
            error=shock+rho*np.tanh(past)
            r=(1+error)/(.99*x**(-2.))
            data=pd.DataFrame(dict(date=pd.period_range('1970Q1',periods=n,freq='Q').end_time,
                                   gross_real_return=r,gross_cons_growth=x))
            try:
                a=fit(data,3,3,False,True,first_lag=1,hac_lags=0)
                rows.append(dict(rep=run,cenario=scenario,status='ok',**a))
            except ArithmeticError as e:
                rows.append(dict(rep=run,cenario=scenario,status=str(e)))
    ds=pd.DataFrame(rows);ds.to_csv(out/'monte_carlo_replicas.csv',index=False,float_format='%.9g')
    summary=[]
    for name,g in ds.groupby('cenario',sort=False):
        ok=g[g.status.eq('ok')]
        rate=(ok.p_value<.05).mean()
        summary.append(dict(cenario=name,reps=len(g),validas=len(ok),rejeicao_5=rate,
                            mc_se=np.sqrt(rate*(1-rate)/len(ok)),media_alpha=ok.alpha.mean(),mean_beta=ok.beta.mean()))
    z=pd.DataFrame(summary);z.to_csv(out/'monte_carlo.csv',index=False,float_format='%.9g')
    return z
