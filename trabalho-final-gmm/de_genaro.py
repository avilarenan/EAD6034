"""Construção da proxy SELIC ex post e validações para a reprodução em R."""
import json
from pathlib import Path
import shutil
import subprocess
import pandas as pd
import numpy as np

def reproduce(root: Path, out: Path, *, frozen=False):
    b = pd.read_csv(out/'dados_brasil.csv')
    src = root/'dados/fontes_br/selic_bcb_4390.json'
    s = pd.DataFrame(json.loads(src.read_text(encoding='utf-8')))
    dates = pd.to_datetime(s.data,format='%d/%m/%Y').dt.to_period('M')
    assert pd.PeriodIndex(dates).equals(pd.period_range('2000-01','2026-09',freq='M'))
    s['q'] = dates.dt.asfreq('Q')
    s['gross'] = 1+pd.to_numeric(s.valor)/100
    assert s.groupby('q').size().eq(3).all()
    b['gross_nominal_selic'] = b.quarter.map(s.groupby('q').gross.prod().rename(index=str))
    b['gross_real_selic'] = b.gross_nominal_selic/(b.ipca/b.ipca.shift())
    b['cons_lag2'] = b.gross_cons_growth.shift(2)
    b['cons_lag3'] = b.gross_cons_growth.shift(3)
    b.to_csv(out/'dados_brasil_selic.csv',index=False,float_format='%.12g')
    if not frozen:
        rscript = shutil.which('Rscript')
        if not rscript:
            raise RuntimeError('Instale R e o pacote gmm; ou use --sem-r para ler os resultados R congelados.')
        subprocess.run([rscript,'de_genaro.R',str(out)],cwd=root,check=True)
    us = pd.read_csv(out/'de_genaro_estimas.csv')
    br = pd.read_csv(out/'de_genaro_brasil.csv')
    pricing = pd.read_csv(out/'de_genaro_pricing.csv')
    assert len(us)==14 and us.optimizer_code.eq(0).all()
    assert len(br)==2 and br.optimizer_code.eq(0).all() and br.n.eq(100).all()
    assert len(pricing)==10 and np.isfinite(pricing.iloc[:,1:]).all().all()
    refs = pd.DataFrame([
        ('tabela1_original','twoStep',0.81,62.08,4.54,0.87),
        ('tabela1_original','iterative',0.83,57.40,5.76,0.76),
        ('tabela1_original','cue',0.70,96.19,5.14,0.82),
        ('tabela2_literal','twoStep',0.91,33.9,133,0.00),
        ('tabela2_consumo_defasado','iterative',0.98,-1.25,30.2,0.067),
        ('tabela2_consumo_defasado','cue',0.98,-1.23,30.2,0.067),
    ],columns=['variant','method','beta_published','gamma_published','j_published','p_published'])
    check=refs.merge(us,on=['variant','method'],validate='one_to_one')
    for name in ('beta','gamma','j'):
        check['delta_'+name]=check[name]-check[name+'_published']
    # Beta ~0.998 (not 0.98) is the known Table 2 discrepancy for iterated/CUE.
    assert len(check)==6 and check.delta_gamma.abs().lt(.025).all() and check.delta_j.abs().lt(.5).all()
    assert check.iloc[:4].delta_beta.abs().lt(.01).all()
    assert check.iloc[4:].beta.between(.997,.999).all()
    check.to_csv(out/'de_genaro_publicado.csv',index=False,float_format='%.12g')
    return us,br,pricing
