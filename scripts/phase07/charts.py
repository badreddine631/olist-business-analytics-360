"""Charts from Phase 07 aggregate statistics only."""
from datetime import date
from decimal import Decimal

import numpy as np
from matplotlib.ticker import PercentFormatter

from src.analytics.figures import figure, finish

BLUE="#246887"
GOLD="#b46d2d"
METHODS={"boleto":"Boleto","credit_card":"Crédito","debit_card":"Débito","voucher":"Vale"}
REGIONS={"all":"Global","center_west":"Centro-oeste","north":"Norte","northeast":"Nordeste",
         "south":"Sur","southeast":"Sudeste"}


def charts(folder,tables):
    folder.mkdir(parents=True,exist_ok=True)
    fig,ax=figure("Pagos, mercancía y flete en la misma población",
                  "CO-01 · Fecha civil de compra · Intersección de importes completos · Millones de BRL")
    months=[r for r in tables["reconciliation_month"] if r["status"]=="all"]
    x=np.arange(len(months))
    amount=lambda col:np.array([float(r[col])/1e6 for r in months])
    ax.bar(x,amount("merchandise_brl"),color=BLUE,label="Mercancía")
    ax.bar(x,amount("freight_brl"),bottom=amount("merchandise_brl"),color=GOLD,label="Flete")
    ax.plot(x,amount("paid_brl"),color="#202226",marker=".",label="Pagos observados")
    ax.set_xticks(x[::2],[date.fromisoformat(str(r["period"])).strftime("%m/%y") for r in months[::2]])
    ax.set_ylabel("Millones de BRL");ax.legend(loc="upper left")
    finish(fig,folder,"m10_reconciliacion")
    fig,ax=figure("Tres denominadores para cada medio de pago",
                  "CO-01 · Todos los estados · Un pedido puede figurar en más de un método")
    methods=[r for r in tables["payment_methods"] if r["scope"]=="all_statuses" and r["method"] not in {"all","not_defined","unknown"}]
    x=np.arange(len(methods))
    for j,(field,label,color) in enumerate([("line_share","Líneas",BLUE),("order_reach","Cobertura de pedidos",GOLD),("amount_share","Importe","#608246")]):
        ax.bar(x+(j-1)*.22,[float(r[field]) for r in methods],width=.21,label=label,color=color)
    ax.set_xticks(x,[METHODS.get(row["method"],row["method"]) for row in methods]);ax.yaxis.set_major_formatter(PercentFormatter(1));ax.legend()
    finish(fig,folder,"m10_medios")

    fig,ax=figure("Cuotas positivas registradas por medio",
                  "CO-01 · Cada barra suma las líneas con número positivo de cuotas para ese medio")
    parts={"1":{},"2–3":{},"4–6":{},"7+":{}}
    payment_methods=[r["method"] for r in methods]
    for row in tables["payment_installments"]:
        if row["scope"]!="all_statuses" or row["method"] not in payment_methods:
            continue
        count=row["installments"]
        group="1" if count==1 else "2–3" if count<=3 else "4–6" if count<=6 else "7+"
        shares=parts[group]
        shares[row["method"]]=shares.get(row["method"],Decimal(0))+Decimal(row["share"])
    baseline=np.zeros(len(payment_methods))
    for (label,shares),color in zip(parts.items(),(BLUE,GOLD,"#608246","#785d91"),strict=True):
        values=np.asarray([float(shares.get(method,0)) for method in payment_methods])
        ax.bar([METHODS.get(method,method) for method in payment_methods],values,bottom=baseline,label=label,color=color)
        baseline+=values
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.set_ylabel("Líneas con cuotas positivas")
    fig.subplots_adjust(bottom=.22)
    ax.legend(title="Número de cuotas",loc="upper center",ncols=4,bbox_to_anchor=(0.5,-0.09),frameon=False)
    finish(fig,folder,"m10_cuotas")
    fig,ax=figure("Valoración de pedidos tardíos frente a puntuales",
                  "Diferencia en puntos · Bootstrap de comprador, IC95% individuales · CO-01")
    rows=[r for r in tables["stat_confirmatory"] if r["ci_low"] is not None][::-1]
    for j,r in enumerate(rows):
        value=r["estimate"]
        ax.errorbar(value,j,xerr=[[value-r["ci_low"]],[r["ci_high"]-value]],fmt="o",color=BLUE,capsize=3)
    fig.subplots_adjust(left=.14)
    ax.set_yticks(range(len(rows)),[REGIONS.get(r["scope"],r["scope"]) for r in rows]);ax.axvline(0,color="gray",lw=1)
    ax.axvspan(-.25,.25,color="#d8e4ed",alpha=.7);ax.set_xlabel("Puntos de score")
    finish(fig,folder,"m11_brecha")
    fig,ax=figure("Asociación ajustada y sensibilidad de errores",
                  "Monovendedor · Enero–agosto 2018 · Score 1–5 · IC95% individuales")
    picks=[r for r in tables["model_sensitivity"] if r["model"]=="score" and r["ci_low"] is not None]
    for j,r in enumerate(picks):
        v=r["estimate"]
        ax.errorbar(v,j,xerr=[[v-r["ci_low"]],[r["ci_high"]-v]],fmt="o",color=BLUE,capsize=3)
    ax.set_yticks(range(len(picks)),[r["covariance"] for r in picks]);ax.set_xlabel("Coeficiente de retraso en puntos")
    finish(fig,folder,"m11_coeficiente")
    fig,ax=figure("Dispersión de residuos por decil de predicción",
                  "Monovendedor · OLS score · Residuos observados de la muestra de ajuste")
    res=[r for r in tables["residual_deciles"] if r["model"]=="score"]
    ax.plot([r["decile"] for r in res],[r["residual_sd"] for r in res],color=BLUE,marker="o",label="Desviación")
    ax.plot([r["decile"] for r in res],[r["residual_mean"] for r in res],color=GOLD,marker="s",label="Media")
    ax.axhline(0,color="gray",lw=1);ax.set_xlabel("Decil de valor ajustado");ax.set_ylabel("Puntos");ax.legend()
    finish(fig,folder,"m11_residuos")
