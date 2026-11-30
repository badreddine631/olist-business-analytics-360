"""Render aggregate tables without querying the warehouse."""

import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib import ticker
import numpy as np

BLUE="#226073"
TEAL="#188C7C"
AMBER="#C47A2B"
INK="#213544"
GRAY="#566875"
MUTE="#CEDAE1"
PALETTE=[BLUE,TEAL,AMBER,"#72629B"]
FONT="DejaVu Sans"
plt.rcParams.update({"font.family":FONT,"axes.spines.top":False,"axes.spines.right":False,
                     "axes.labelcolor":INK,"xtick.color":GRAY,"ytick.color":GRAY,"axes.titlecolor":INK,
                     "figure.facecolor":"white","savefig.facecolor":"white"})


def figure(title,note,shape=(10,5)):
    fig,ax=plt.subplots(figsize=shape)
    fig.text(.08,.94,title,fontsize=16,fontweight="bold",color=INK)
    fig.text(.08,.895,note,fontsize=8.9,color=GRAY)
    fig.subplots_adjust(left=.10,right=.96,top=.82,bottom=.15)
    ax.grid(axis="y",alpha=.2)
    return fig,ax


def finish(fig,folder,name):
    path=folder/(name+".png")
    fig.savefig(path,dpi=145,metadata={"Software":"Olist Phase 04 aggregate charts"})
    plt.close(fig)


def float_or_nan(value):
    return float(value) if value is not None else math.nan


def sales(figures,data):
    months=data["sales_month"]
    fig,ax=figure("GMV observado de mercancía","Pedidos entregados. Fecha de compra. Los meses fuera de CO-01 se muestran aparte.")
    for selector,color,label in [(True,BLUE,"19 meses comparables"),(False,AMBER,"Cobertura débil o fuera de ventana")]:
        selected=[r for r in months if r["comparison_ready"] is selector]
        ax.scatter([r["month"] for r in selected],[float_or_nan(r["gmv"])/1e6 for r in selected],color=color,s=25,label=label,zorder=3)
        if selector:
            ax.plot([r["month"] for r in selected],[float_or_nan(r["gmv"])/1e6 for r in selected],color=color,lw=1.7)
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%y"))
    ax.set_ylabel("GMV (millones BRL)")
    ax.legend(frameon=False,fontsize=9,loc="upper left")
    finish(fig,figures,"m01_gmv")

    selected=[r for r in months if r["comparison_ready"]]
    fig,ax=figure("Cabeceras de compra por mes y estado","Fecha de compra; los estados reflejan la clasificación final observada. CO-01.")
    x=[r["month"] for r in selected]
    ax.plot(x,[r["orders"] for r in selected],color=GRAY,lw=2,label="Todas las cabeceras")
    ax.plot(x,[float_or_nan(r["delivered"]) for r in selected],color=BLUE,lw=2,label="Entregados")
    ax.plot(x,[float_or_nan(r["canceled"]) for r in selected],color=AMBER,lw=1.4,label="Cancelados (controles de supresión)")
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%y"))
    ax.set_ylabel("Pedidos")
    ax.legend(frameon=False,fontsize=8)
    finish(fig,figures,"m01_orders")

    for row in data["decomposition"]:
        fig,ax=figure(f"{row['comparison']}: contribuciones al cambio de GMV",
            f"{row['base_month']:%m/%Y} a {row['current_month']:%m/%Y} · precio válido · categorías comunes y entradas/salidas.")
        terms=("volume","mix","price","new","discontinued")
        label=("Volumen","Mezcla","Precio medio","Entran","Salen","Δ total")
        cumulative=0
        for j,key in enumerate(terms):
            delta=float(row[key])/1000
            ax.bar(j,delta,bottom=cumulative,color=TEAL if delta>=0 else AMBER,width=.62)
            cumulative+=delta
        ax.bar(5,float(row["delta"])/1000,color=BLUE,width=.62)
        ax.axhline(0,color=GRAY,lw=.7)
        ax.set_xticks(range(6),label)
        ax.set_ylabel("Cambio acumulado (miles BRL)")
        finish(fig,figures,f"m01_decomposition_{row['comparison'].lower()}")

    fig,ax=figure("Concentración del GMV por grupos","CO-01 · denominador total de mercancía, incluidos grupos desconocidos cuando existen.")
    for (dim,label,color) in [("seller","Vendedor",BLUE),("category","Categoría",TEAL),("uf","UF del comprador",AMBER)]:
        rows=[r for r in data["concentration"] if r["dimension"]==dim and r["share"] is not None and r["k"]<=r["groups_in_scope"]]
        ax.plot([r["k"] for r in rows],[float(r["share"]) for r in rows],marker="o",ms=4,color=color,label=label)
    ax.set(xscale="log",xlabel="Primeros grupos (escala logarítmica)",ylabel="Participación acumulada")
    ax.yaxis.set_major_formatter(ticker.PercentFormatter(1))
    ax.legend(frameon=False)
    finish(fig,figures,"m01_concentration")

    territories=sorted((r for r in data["territories"] if r["gmv"] is not None),key=lambda r:-r["gmv"])[:10]
    fig,ax=figure("GMV por UF del comprador","Primeras 10 UFs según GMV · CO-01 · BRL de mercancía atribuida al pedido.")
    ax.bar([r["label"] or "s/d" for r in territories],[float(r["gmv"])/1e6 for r in territories],color=BLUE)
    ax.set_ylabel("Millones BRL")
    finish(fig,figures,"m01_uf")


def customers(figures,data):
    rows=[r for r in data["rfm_segments"] if r["scenario"]=="rfm6" and r["buyers"] is not None]
    labels={"recent_frequent":"Recientes y frecuentes","recent_one":"Recientes, una compra",
            "more_distant":"Más distantes","higher_observed_spend":"Mayor gasto observado",
            "intermediate":"Intermedios","incomplete":"Información incompleta"}
    fig,ax=figure("Perfiles RFM de seis meses","Marzo–agosto 2018 · referencia 01/09/2018 · compradores por segmento exclusivo.")
    ax.barh([labels[r["segment"]] for r in rows],[r["buyers"] for r in rows],color=BLUE)
    ax.set_xlabel("Compradores")
    fig.subplots_adjust(left=.25)
    finish(fig,figures,"m02_rfm")

    rows=data["cohorts"]
    cohorts=sorted({r["cohort"] for r in rows})
    display_months=range(7)
    lookup={(r["cohort"],r["month_age"]):r for r in rows}
    matrix=np.array([[float_or_nan(lookup[c,k]["rate"]) if k>0 else np.nan for k in display_months] for c in cohorts])
    fig,ax=figure("Repetición por cohorte de compra observada",
                  "Ventana CO-01 · el fondo gris indica censura o supresión · n es el tamaño fijo de la cohorte.",(11,7))
    cmap=plt.colormaps["YlGnBu"].copy()
    cmap.set_bad(MUTE)
    img=ax.imshow(matrix[:,1:],aspect="auto",cmap=cmap,vmin=0,vmax=max(.015,float(np.nanmax(matrix[:,1:]))))
    ax.set_xticks(range(6),list(range(1,7)))
    ax.set_yticks(range(len(cohorts)),[f"{c:%m/%y}   n={lookup[c,0]['cohort_size'] or 'N/D'}" for c in cohorts],fontsize=7.3)
    ax.set_xlabel("Mes relativo después del mes 0")
    fig.colorbar(img,ax=ax,format=ticker.PercentFormatter(1),pad=.02)
    fig.subplots_adjust(left=.19)
    finish(fig,figures,"m02_cohorts")

    fig,ax=figure("Sensibilidad de repetición observada","Mismos grupos por curva, con seis meses completamente observables · mes 0 omitido.")
    labels={"baseline":"Principal","exclude_first_quarter":"Sin primer trimestre","washout_60d":"Lavado de 60 días"}
    for i,(variant,label) in enumerate(labels.items()):
        rows=[r for r in data["cohort_curves"] if r["variant"]==variant and r["month_age"]>0]
        ax.plot([r["month_age"] for r in rows],[float_or_nan(r["rate"]) for r in rows],marker="o",ms=4,
                color=PALETTE[i],label=label)
    ax.set(xlabel="Mes de seguimiento",ylabel="Compradores activos / cohorte")
    ax.yaxis.set_major_formatter(ticker.PercentFormatter(1))
    ax.legend(frameon=False)
    finish(fig,figures,"m02_cohort_curves")

    fig,ax=figure("Distribución del gasto histórico por comprador","Importe de cestas completas entregadas en CO-01 · bandas en BRL.")
    rows=data["spending"]
    ax.bar([r["band"] for r in rows],[float_or_nan(r["buyers"]) for r in rows],color=TEAL)
    ax.set_ylabel("Compradores")
    finish(fig,figures,"m02_spend")


def products(figures,data):
    fig,ax=figure("Concentración de valor en el catálogo","CO-01 · productos con GMV positivo · puntos agrupados sin identificar productos.")
    curve=data["product_pareto"]
    ax.plot([r["products"]/r["total_products"] for r in curve],[float(r["share"]) for r in curve],
            marker="o",color=BLUE)
    ax.axhline(.8,ls="--",color=GRAY,lw=.8)
    ax.set(xlabel="Primeros productos (% del universo positivo)",ylabel="GMV acumulado")
    ax.xaxis.set_major_formatter(ticker.PercentFormatter(1))
    ax.yaxis.set_major_formatter(ticker.PercentFormatter(1))
    finish(fig,figures,"m03_pareto")

    fig,ax=figure("Volumen y valor de producto por grupo ABC","CO-01 · cada punto es una media agregada de una clase ABC y una banda de unidades.")
    for idx,cls in enumerate("ABC"):
        rows=[r for r in data["product_dispersion"] if r["abc"]==cls]
        ax.scatter([float(r["units_per_product"]) for r in rows],
                   [float(r["gmv_per_product"]) for r in rows],
                   s=46,label=cls,color=PALETTE[idx])
    ax.set(xscale="log",yscale="log",xlabel="Líneas medias por producto (log)",ylabel="GMV medio por producto (BRL, log)")
    ax.legend(frameon=False,title="ABC")
    finish(fig,figures,"m03_volume_value")

    fig,ax=figure("Composición de las cestas entregadas","CO-01 · cada cesta se cuenta una vez, incluidos pedidos de un solo producto.")
    rows=data["basket_distribution"]
    ax.bar([r["size"] for r in rows],[float_or_nan(r["baskets"]) for r in rows],color=TEAL)
    ax.set(xlabel="Productos distintos en el pedido",ylabel="Cestas")
    ax.bar_label(ax.containers[0],fmt="%.0f",padding=3,color=INK,fontsize=9)
    finish(fig,figures,"m03_baskets")

    groups=sorted({r["label"] for r in data["price_trend"]})
    fig,axes=plt.subplots(2,3,figsize=(12,6.8),sharex=True)
    fig.text(.075,.94,"Distribución de precios por categoría",fontweight="bold",fontsize=16,color=INK)
    fig.text(.075,.89,"CO-01 · P50 y P90 del precio de ítem, mínimo 100 líneas válidas para interpretar.",fontsize=9,color=GRAY)
    fig.subplots_adjust(left=.08,right=.97,bottom=.12,top=.82,hspace=.38,wspace=.23)
    for ax,group in zip(axes.flat,groups):
        rows=[r for r in data["price_trend"] if r["label"]==group]
        x=[r["month"] for r in rows]
        for quantile,color in (("p50",BLUE),("p90",AMBER)):
            ax.plot(x,[float_or_nan(r[quantile]) if r["interpretation_ready"] else np.nan for r in rows],color=color,lw=1.5,label=quantile.upper())
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=6))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%y"))
        ax.set_title(group.replace("_"," "),fontsize=9)
        ax.grid(axis="y",alpha=.20)
    axes[0,0].set_ylabel("BRL por ítem")
    axes[1,0].set_ylabel("BRL por ítem")
    axes[0,0].legend(frameon=False,fontsize=8)
    finish(fig,figures,"m03_prices")


def make_figures(folder,data):
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    sales(folder,data)
    customers(folder,data)
    products(folder,data)
