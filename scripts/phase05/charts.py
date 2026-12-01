"""Delivery, review and seller figures from disclosure-checked tables."""
from matplotlib import pyplot as plt
from matplotlib.ticker import PercentFormatter

from src.analytics.figures import figure, finish

BLUE="#215d77"
GOLD="#b56d25"


def charts(folder,tables):
    folder.mkdir(parents=True,exist_ok=True)
    whole=[r for r in tables["logistics"] if r["scope"]=="all"]
    fig,ax=figure("Tiempo de cada tramo logístico","CO-01 · horas civiles · cada tramo tiene su denominador propio.")
    names={"approval":"Aprobación","preparation":"Preparación","transit":"Tránsito","delivery":"Total"}
    x=range(len(whole))
    ax.bar([i-.17 for i in x],[float(r["p50"]) for r in whole],.34,color=BLUE,label="p50")
    ax.bar([i+.17 for i in x],[float(r["p90"]) for r in whole],.34,color=GOLD,label="p90")
    ax.set_xticks(list(x),[f'{names[r["stage"]]}\nn={r["valid"]:,}' for r in whole])
    ax.set_ylabel("Horas");ax.legend()
    finish(fig,folder,"m04_tramos")
    rows=[r for r in tables["promise"] if r["scope"]=="month"]
    fig,ax=figure("Dos criterios de retraso sobre el mismo pedido","CO-01 por mes de compra · promesa elegible · criterio por hora como sensibilidad.")
    for name,color,label in (("rate",BLUE,"Día"),("hour_rate",GOLD,"Hora")):
        ax.plot([r["label"] for r in rows],[r[name] for r in rows],label=label,color=color)
    ax.yaxis.set_major_formatter(PercentFormatter(1));ax.set_ylabel("Pedidos elegibles");ax.legend()
    finish(fig,folder,"m04_promesa")
    rows=[r for r in tables["distance"] if r["scope"]=="band" and r["freight_p50"] is not None]
    fig,ax=figure("Flete observado según distancia aproximada","Ítems entregados en CO-01 · distancia CEP, en km · incluye flete de distancia desconocida.")
    ax.bar([r["label"] for r in rows],[r["freight_p50"] for r in rows],color=BLUE,label="Mediana")
    ax.plot([r["label"] for r in rows],[r["freight_p90"] for r in rows],color=GOLD,marker="o",label="p90")
    ax.tick_params(axis="x",rotation=25);ax.set_ylabel("BRL por línea");ax.legend()
    finish(fig,folder,"m04_flete")
    fig,ax=figure("Valoración según retraso por día","Pedidos L con reseña elegible · CO-01 · cada brazo se normaliza por su D.")
    row=next(r for r in tables["review_gap"] if r["scope"]=="all")
    for step,arm,color,label in ((-.17,"late",GOLD,"Tardío"),(.17,"not_late",BLUE,"Temprano/en fecha")):
        ax.bar([i+step for i in range(1,6)],[row[f"{arm}_score_{i}"]/row[f"{arm}_score_valid"] for i in range(1,6)],
                width=.34,color=color,label=f'{label} (n={row[f"{arm}_score_valid"]:,})')
    ax.set_xticks(range(1,6));ax.set_xlabel("Score de pedido");ax.yaxis.set_major_formatter(PercentFormatter(1));ax.legend()
    finish(fig,folder,"m05_score_retraso")
    rows=[r for r in tables["review_orders"] if r["scope"]=="month"]
    fig,ax=figure("Cobertura de respuestas por mes de compra","D CO-01 · al menos una reseña vs. score de pedido elegible · ambos sobre D.")
    ax.plot([r["label"] for r in rows],[r["review_coverage"] for r in rows],color=BLUE,label="Con reseña")
    ax.plot([r["label"] for r in rows],[r["eligible_score_coverage"] for r in rows],color=GOLD,label="Con score")
    ax.yaxis.set_major_formatter(PercentFormatter(1));ax.legend()
    finish(fig,folder,"m05_cobertura")
    rows=tables["seller_concentration"]
    fig,ax=figure("Concentración de GMV atribuible por línea","CO-01 · vendedores ordenados por GMV de mercancía · sin identificadores.")
    ax.plot([r["top"] for r in rows],[r["share"] for r in rows],color=BLUE,marker="o")
    ax.set_xscale("log");ax.set_xlabel("Primeros k vendedores");ax.yaxis.set_major_formatter(PercentFormatter(1))
    finish(fig,folder,"m06_concentracion")
    rows=tables["scorecard"]
    fig,ax=figure("Sensibilidad del scorecard monovendedor","CO-01 · p50 a p90 por mínimo de cada componente y peso del retraso.")
    for weight,color in ((30,BLUE),(50,GOLD),(70,"#417853")):
        sub=[r for r in rows if r["late_weight"]==weight]
        x=[r["minimum"] for r in sub]
        ax.plot(x,[r["p50"] for r in sub],marker="o",label=f"Peso retraso {weight}%",color=color)
        ax.fill_between(x,[float(r["p50"]) for r in sub],[float(r["p90"]) for r in sub],alpha=.10,color=color)
    ax.set_ylabel("Puntuación (0–100)");ax.set_xlabel("Mínimo por componente");ax.legend()
    finish(fig,folder,"m06_scorecard")
