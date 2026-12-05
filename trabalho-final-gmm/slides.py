"""Slides reprodutíveis a partir das tabelas finais (ReportLab, sem TeX)."""
from pathlib import Path
import reportlab
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.pdfgen import canvas

FONT_DIR=Path(reportlab.__file__).resolve().parent/'fonts'
pdfmetrics.registerFont(TTFont('Vera',str(FONT_DIR/'Vera.ttf')))
pdfmetrics.registerFont(TTFont('VeraBold',str(FONT_DIR/'VeraBd.ttf')))
pdfmetrics.registerFontFamily('Vera', normal='Vera', bold='VeraBold')
INK='#142839'; ACCENT='#176B66'; MUTE='#4A606A'; LIGHT='#EEF5F3'
def pt(x,k=3):return f"{x:.{k}f}".replace('.',',')
def pct(x):return pt(x*100,1)+'%'
def build_slides(us,br,di,cr,mc,ga,ga_br,out):
    w,h=960,540
    c=canvas.Canvas(str(out),pagesize=(w,h),invariant=1)
    c.setTitle("GMM do consumo: reprodução e extensão brasileira")
    c.setAuthor("Renan de Luca Avila")
    pages=0
    def p(s,x,y,size=22,color=INK,width=810,bold=False):
        style=ParagraphStyle('p', fontName='VeraBold' if bold else 'Vera',
                             fontSize=size,leading=size*1.27,textColor=colors.HexColor(color))
        para=Paragraph(s,style);_,dy=para.wrap(width,500);para.drawOn(c,x,y-dy)
        assert y-dy>55,(s,y,dy)
        return y-dy
    def page(k,title):
        nonlocal pages
        pages+=1
        c.setFillColor(colors.HexColor('#FCFEFD'));c.rect(0,0,w,h,fill=1,stroke=0)
        c.setFillColor(colors.HexColor(ACCENT));c.rect(0,h-7,w,7,fill=1,stroke=0)
        p(k.upper(),50,503,12,ACCENT,bold=True)
        return p(title,50,472,33,bold=True)-24
    def end():
        c.setStrokeColor(colors.HexColor('#CDDCD8'));c.line(50,49,910,49)
        c.setFillColor(colors.HexColor(MUTE));c.setFont('Vera',12)
        c.drawString(50,27,'EAD6034  /  Renan de Luca Avila');c.drawRightString(910,27,str(pages));c.showPage()
    def lines(items,y,size=20):
        for label,body in items:
            y=p(f'<b>{label}</b> {body}',55,y,size,width=846)-16
        return y
    def table(rows,y,widths,fs=16):
        t=Table(rows,colWidths=widths,rowHeights=[37]+[33]*(len(rows)-1))
        t.setStyle(TableStyle([
          ('BACKGROUND',(0,0),(-1,0),colors.HexColor(ACCENT)),('TEXTCOLOR',(0,0),(-1,0),colors.white),
          ('FONTNAME',(0,0),(-1,0),'VeraBold'),('TEXTCOLOR',(0,1),(-1,-1),colors.HexColor(INK)),
          ('FONTNAME',(0,1),(-1,-1),'Vera'),('FONTSIZE',(0,0),(-1,-1),fs),
          ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor(LIGHT),colors.white]),
          ('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),12),
          ('LINEBELOW',(0,-1),(-1,-1),.5,colors.HexColor('#CDDCD8'))]))
        _,dy=t.wrap(850,400);t.drawOn(c,55,y-dy);assert y-dy>65;return y-dy-22
    q=br.iloc[0];u=us.query("panel=='ND' and lag==2").iloc[0]
    a=cr.query("consumo=='ND' and retorno=='Gallant'").iloc[0]
    y=page('1 / Pergunta','O consumo ajuda a explicar os retornos?')
    y=lines([('Questão.', 'O erro de apreçamento do modelo de consumo é previsível com os dados que o investidor já conhecia?'),
             ('Método.', 'Hansen (1982) fornece o GMM e o teste das restrições. Reproduzo a aplicação de Hansen e Singleton (1982), com os números corrigidos na errata de 1984.'),
             ('Roteiro.', 'Reconstrução histórica nos EUA, robustez nos EUA, auditoria de De Genaro e Astorino (2022), extensão ao Brasil e Monte Carlo.')],y,23)
    end()
    y=page('2 / Modelo','O que o GMM faz com cada observação')
    y=p('u(t) = beta × retorno real bruto(t) × crescimento bruto do consumo(t)<super>alpha</super> − 1',55,y,23,ACCENT,bold=True,width=850)-19
    y=lines([('Restrição econômica.', 'Na equação de Euler com preferências CRRA, choques de apreçamento não devem ser previsíveis com a informação disponível antes do retorno. Aversão ao risco = −alpha.'),
             ('Na prática.', 'Multiplico o erro de cada período por 1 e pelas variáveis defasadas. Faço uma média no tempo para cada produto. O GMM escolhe alpha e beta para aproximar esse vetor de zero.'),
             ('Teste J.', 'Com três momentos e dois parâmetros, sobra uma restrição testável. Não rejeitar o teste não confirma o modelo.')],y,20)
    end()
    y=page('3 / Dados','Mesma equação, duas aplicações')
    y=lines([('Estados Unidos.', '1959–1978, frequência mensal. Gallant: NYSE e consumo de não duráveis e serviços. QuantEcon: carteira ampla e consumo de não duráveis reconstruído.'),
             ('Brasil.', 'Consumo das famílias do IBGE com ajuste sazonal por habitante e Ibovespa de retorno total deflacionado pelo IPCA. Fechamento do último pregão e IPCA do último mês do trimestre.'),
             ('Disponibilidade.', 'Uso instrumentos com dois e três trimestres de defasagem para dar margem à divulgação dos dados. A safra é retrospectiva: não afirmo que cada valor revisado era conhecido à época.')],y,21)
    end()
    y=page('4 / Reprodução','O teste J coincide no painel histórico')
    rows=[['Defasagens','Histórico: J nosso / errata','Reconstruído: J nosso / errata']]
    for lag in [1,2,4,6]:
        g=us.query("panel=='NDS' and lag==@lag").iloc[0];r=us.query("panel=='ND' and lag==@lag").iloc[0]
        rows.append([str(lag),f'{pt(g.j)} / {pt(g.j_original)}',f'{pt(r.j)} / {pt(r.j_original)}'])
    y=table(rows,y,[145,330,365],18)
    p('São oito linhas da Tabela I, todas com carteira ponderada por valor. Não é a tabela completa e não inclui a estimação conjunta da Tabela III.',55,y,20)
    end()
    y=page('5 / Robustez nos EUA','A decisão a 10% depende da série de retorno')
    y=table([['Consumo fixo: não duráveis','J','p-valor'],
             ['Retorno real QuantEcon',pt(u.j),pt(u.p_value)],
             ['Retorno real Gallant',pt(a.j),pt(a.p_value)],
             ['Referência corrigida de 1984',pt(u.j_original),pt(u.p_value_original)]],y,[490,162,188],18)
    y=lines([('Resultado.', 'Nas cinco variantes, a troca muda a decisão a 10%. A 5%, nenhuma rejeita.'),
             ('Limite.', 'Mudam retorno realizado e seus instrumentos. Carteira, deflator e safra estão misturados nessa troca.')],y,19)
    end()
    y=page('6 / Reprodução complementar','Quando o código não roda o modelo do artigo')
    get=lambda v,m: ga[(ga.variant==v)&(ga.method==m)].iloc[0]
    cases=[
        ('Constante (Tabela 1), duas etapas','tabela1_original','twoStep'),
        ('Tabela 2, script publicado','tabela2_literal','twoStep'),
        ('Consumo defasado, duas etapas corrigido','tabela2_consumo_defasado','twoStep'),
        ('Consumo defasado, iterado','tabela2_consumo_defasado','iterative'),
    ]
    rows=[['De Genaro e Astorino (2022)','Momentos','Aversão','p do J']]
    for label,v,m in cases:
        x=get(v,m);rows.append([label,str(x.moments),pt(x.gamma,2),'< 0,001' if x.p_value<.001 else pt(x.p_value)])
    y=table(rows,y,[482,110,120,128],16)
    y=lines([('O problema.', 'Em duas etapas, o código original usa o excesso de retorno da carteira 10 como instrumento contemporâneo e a remove como ativo. O texto usa consumo defasado e mantém as dez carteiras.')],y,19)
    end()
    y=page('7 / Extensão brasileira','Não rejeitar não torna a aversão ao risco precisa')
    labels=['2–3 lags, HAC(2)','Mesma amostra, sem HAC','2–4 lags, HAC(2)','Amostra até 2019','Amostra pós-2008']
    rows=[['Especificação','N','−alpha (EP)','J','p-valor']]
    for name,row in zip(labels,br.iloc[[0,1,2,4,5]].itertuples()):
        rows.append([name,str(row.n),f'{pt(row.risk_aversion,2)} ({pt(row.se_alpha,2)})',pt(row.j),pt(row.p_value)])
    y=table(rows,y,[343,80,177,110,130],17)
    p(f'Principal: {q.first_quarter}–{q.last_quarter}. Beta trimestral = {pt(q.beta)}. Em amostras alternativas, a aversão estimada muda de sinal.',55,y,19)
    end()
    y=page('8 / Extensão conjunta','A Selic muda as restrições testadas no Brasil')
    brrows=[['2001T4–2026T3 (100 trimestres)','Momentos','Aversão','p do J']]
    for label,x in zip(['Só Ibovespa','Ibovespa + proxy Selic real'],ga_br.itertuples()):
        brrows.append([label,str(x.moments),pt(x.gamma,2),pt(x.p_value)])
    y=table(brrows,y,[482,110,120,128],16)
    y=lines([('Em comum.', 'Duas etapas, HAC e dois lags de consumo (2 e 3), além da constante. O modelo conjunto usa Euler para a Selic e para o excesso de retorno do Ibovespa, seguindo o desenho do tutorial.'),
             ('Limite.', 'Selic acumulada e deflacionada por inflação realizada é proxy ex post, não um ativo real livre de risco. Dois ativos trimestrais não equivalem às onze séries mensais americanas.')],y,20)
    end()
    y=page('9 / Diagnósticos','O que muda quando testamos as hipóteses?')
    rows=[['ADF com constante','p-valor'],*[[r.series,pt(r.p_value)] for r in di.itertuples()]]
    y=table(rows,y,[610,230],16)
    y=lines([('Resíduos.', f'Ljung–Box(4) no erro de apreçamento principal: p = {pt(q.lb_p)}.'),
             ('Monte Carlo.', f'200 réplicas por cenário: rejeição a 5% em {pct(mc.iloc[0].rejeicao_5)} com momentos válidos e {pct(mc.iloc[1].rejeicao_5)} com erro previsível.')],y,18)
    end()
    y=page('10 / Conclusão','O que a reprodução sustenta')
    y=lines([('1.', 'O teste J histórico é reproduzível com dados próximos aos originais. Trocar a série de retorno basta para alterar a decisão a 10% na reconstrução.'),
             ('2.', 'No Brasil, as restrições não são rejeitadas nas especificações apresentadas; a aversão ao risco é imprecisa e sensível aos instrumentos e à amostra.'),
             ('3.', 'Para ir além: vintages por data de publicação e estimação conjunta dos retornos da Tabela III. O repositório gera as tabelas e estes slides com um único comando.')],y,22)
    end();c.save()
