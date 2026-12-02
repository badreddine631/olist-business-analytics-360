"""Static figures and reproducible offline choropleths for public state boundaries."""
from hashlib import sha256
import json
from math import cos,radians
from matplotlib import pyplot as plt
from matplotlib.colors import LogNorm, Normalize
from matplotlib.path import Path
from matplotlib.patches import PathPatch
from matplotlib.ticker import PercentFormatter

from src.analytics.contracts import ROOT, UFS
from src.analytics.figures import figure, finish

BLUE="#215d77"
GOLD="#b56d25"
GREEN="#287a5d"
MAP_SHA="735c0454841c3ea69e4e6bc3259cd4daeb98cd3baa9348ca0e717ea9ae1b7e84"
BOUNDARY=ROOT/"docs/phase06/brazil_states.geojson"


def geometry():
    payload=BOUNDARY.read_bytes()
    if sha256(payload).hexdigest()!=MAP_SHA:
        raise ValueError("Administrative resource hash does not match the fixed map source")
    data=json.loads(payload)
    result={}
    for feature in data["features"]:
        uf=feature["properties"]["sigla"]
        if uf in result or uf not in UFS:
            raise ValueError("Invalid or repeated UF geometry")
        g=feature["geometry"]
        polys=[g["coordinates"]] if g["type"]=="Polygon" else g["coordinates"] if g["type"]=="MultiPolygon" else []
        if not polys:
            raise ValueError("Reference must contain all 27 polygons")
        result[uf]=polys
        for poly in polys:
            for ring in poly:
                if len(ring)<4 or ring[0]!=ring[-1] or any(not(-75<x<-25 and -35<y<7) for x,y in ring):
                    raise ValueError("Invalid polygon coordinates or CRS expectation")
    if result.keys()!=UFS:
        raise ValueError("Brazil state geometries must cover 27 UFs including DF")
    return result


def map_view(folder,geo,values,key,title,note,name,unit,log_scale=False):
    fig,ax=figure(title,note,shape=(10,6.6))
    values_by_uf={r["label"]:r for r in values if r["label"] in UFS}
    present=[float(r[key]) for r in values_by_uf.values() if r[key] is not None and r[key]>0]
    low,high=min(present),max(present)
    norm=LogNorm(vmin=low,vmax=high) if log_scale else Normalize(vmin=low,vmax=high)
    palette=plt.get_cmap("cividis")
    for uf,polys in geo.items():
        cell=values_by_uf.get(uf,{})
        value=cell.get(key)
        color="#dce3e6" if value is None else "#f5f6f7" if not value else palette(norm(float(value)))
        for rings in polys:
            coords=[xy for ring in rings for xy in ring]
            kinds=[code for ring in rings for code in [Path.MOVETO]+[Path.LINETO]*(len(ring)-2)+[Path.CLOSEPOLY]]
            polygon=PathPatch(Path(coords,kinds),facecolor=color,edgecolor="#f5f7f8",linewidth=.45,
                              hatch="///" if cell.get("privacy_state")=="suppressed" else None)
            ax.add_patch(polygon)
    ax.set_xlim(-74.2,-28.5)
    ax.set_ylim(-34.2,6)
    ax.set_aspect(1/cos(radians(-14)))
    ax.axis("off")
    legend=fig.colorbar(plt.cm.ScalarMappable(norm=norm,cmap=palette),ax=ax,shrink=.69,pad=.03)
    legend.set_label(unit)
    if not log_scale and "Proporción" in unit:
        legend.ax.yaxis.set_major_formatter(PercentFormatter(1))
    fig.text(.08,.065,"Gris: sin dato · trama: suprimido · claro: cero",color="#425d6d",fontsize=9)
    finish(fig,folder,name)


def charts(folder,tables):
    folder.mkdir(parents=True,exist_ok=True)
    t=tables["conversion_horizons"]
    fig,ax=figure("Acuerdos observados según horizonte","Fecha de contacto, corte 01/11/2018 · solo contactos maduros para 90 días.")
    for name,color,label in (("principal",BLUE,"Contactos ene–may 2018"),("2017_only",GOLD,"Contactos jul–dic 2017")):
        m=[r for r in t if r["scenario"]==name and r["base"]=="fixed_90"]
        ax.plot([r["horizon"] for r in m],[r["rate"] for r in m],marker="o",color=color,
                label=f'{label} (D={m[-1]["eligible"]:,})')
    ax.set_xticks([30,60,90]);ax.set_xlabel("Días después del contacto");ax.yaxis.set_major_formatter(PercentFormatter(1));ax.legend()
    finish(fig,folder,"m07_conversion")
    fig,ax=figure("Volumen de contactos y acuerdos observados","El junio inicial es de borde · el acuerdo se atribuye al mes de contacto.")
    rows=[r for r in tables["contact_volume"] if r["scope"]=="contact_month"]
    visible=[r for r in rows if r["leads"] is not None]
    ax.bar([r["label"] for r in visible],[r["leads"] for r in visible],width=23,color=BLUE,label="Leads")
    ax.plot([r["label"] for r in rows],[r["observed_agreements"] for r in rows],color=GOLD,marker="o",label="Acuerdos")
    ax.set_ylabel("Registros");ax.legend()
    finish(fig,folder,"m07_contactos")
    fig,ax=figure("Duración del ciclo comercial observado","Días civiles desde contacto · acuerdos válidos antes de noviembre de 2018.")
    rows=[r for r in tables["sales_cycle"] if r["scope"]=="month"]
    ax.plot([r["label"] for r in rows],[r["p50"] for r in rows],color=BLUE,marker="o",label="p50")
    ax.plot([r["label"] for r in rows],[r["p90"] for r in rows],color=GOLD,marker="o",label="p90")
    ax.set_ylabel("Días civiles");ax.legend()
    finish(fig,folder,"m08_ciclo")
    fig,ax=figure("Compras entregadas tras el acuerdo","Enlazados y maduros · distintas fechas de corte · fijo a 90 días dentro de cada curva.")
    for name,color,label in (("principal",BLUE,"Septiembre"),("prudent",GOLD,"Agosto"),("technical",GREEN,"Última compra observada")):
        rows=[r for r in tables["followup_scenarios"] if r["variant"]==name and r["base"]=="fixed_90"]
        ax.plot([r["horizon"] for r in rows],[r["rate"] for r in rows],marker="o",color=color,
                label=f'{label} (D={rows[-1]["mature_linked"]:,})')
    ax.yaxis.set_major_formatter(PercentFormatter(1));ax.set_xticks([30,60,90]);ax.set_xlabel("Días desde el acuerdo");ax.legend()
    finish(fig,folder,"m08_actividad")
    states=geometry()
    for side,field,title,name in (("buyer","buyers","Compradores persistentes por UF","m09_compradores_uf"),
                                  ("seller","gmv","GMV atribuible por UF de origen","m09_gmv_uf")):
        rows=[r for r in tables["territory"] if r["side"]==side]
        map_view(folder,states,rows,field,title,"CO-01 · pedidos D · escala logarítmica · desconocidos figuran en la tabla.",
                 name,"Compradores distintos" if side=="buyer" else "BRL por líneas",True)
    rows=[dict(r,label=r["uf"]) for r in tables["geo_population"] if r["side"]=="customer_record"]
    map_view(folder,states,rows,"usable_share","Cobertura CEP usable de las fichas de cliente",
             "GEO · todos los registros publicados · porcentaje por UF · sin ventana de compra.",
             "m09_cobertura_uf","Proporción usable")
    fig,ax=figure("Sensibilidad de disponibilidad de distancia","CO-01 · líneas D; medoid muestral excluido de esta comparación.")
    rows=[r for r in tables["geo_sensitivity"] if r["scope"]=="total" and r["variant"]!="medoid_hybrid_sample"]
    labels={"observed_10":"Observado 10 km","observed_25":"Observado 25 km","observed_50":"Observado 50 km",
            "median_25":"Mediana 25 km","observed_25_city":"+ ciudad estricta"}
    ax.barh([labels[r["variant"]] for r in rows],[r["usable_share"] for r in rows],color=BLUE)
    ax.xaxis.set_major_formatter(PercentFormatter(1));ax.set_xlabel("Líneas con dos referencias válidas")
    finish(fig,folder,"m09_sensibilidad")
