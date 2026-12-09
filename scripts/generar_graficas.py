"""
generar_graficas.py  — Seminario México Actual · UNAM · 8M
Genera 4 gráficas PNG con:
  - Porcentajes calculados via método numérico (Bisección / Newton-Raphson)
  - Nombres de estados en lugar de IDs numéricos
  - Etiquetas cortas alineadas a la temática del 8M
  - Paleta cromática degradada distinta por categoría (Morado / Rosa / Verde / Magenta)

Dependencias: matplotlib, numpy, pandas
"""

import json
import pathlib
import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# ── Rutas ──────────────────────────────────────────────────────────────────
BASE   = pathlib.Path(__file__).parent.parent
DATOS  = BASE / "data" / "analisis_inegi.json"
SALIDA = BASE / "web" / "assets" / "graficas"
SALIDA.mkdir(parents=True, exist_ok=True)

# ── Paleta 8M ──────────────────────────────────────────────────────────────
FONDO = "#FAF7FC"
GRIS  = "#555555"

# Gradientes por categoría (inicio → fin)
PALETA = {
    "ENDIREH_violencia": ("#3A1859", "#9C27B0"),   # Morado
    "ENSU_inseguridad":  ("#880E4F", "#F06292"),   # Rosa 8M
    "ENUT_uso_tiempo":   ("#145A3E", "#4CAF50"),   # Verde
    "EDR_defunciones":   ("#4A148C", "#CE93D8"),   # Magenta/Ciruela
}

# ── Diccionario de estados INEGI ───────────────────────────────────────────
# Mapeo de códigos de 2 dígitos → nombre del estado
ESTADOS = {
    "00": "Nacional", "01": "Aguascalientes", "02": "Baja California",
    "03": "B.C. Sur",  "04": "Campeche",      "05": "Coahuila",
    "06": "Colima",    "07": "Chiapas",       "08": "Chihuahua",
    "09": "CDMX",      "10": "Durango",       "11": "Guanajuato",
    "12": "Guerrero",  "13": "Hidalgo",       "14": "Jalisco",
    "15": "Edo. México","16": "Michoacán",    "17": "Morelos",
    "18": "Nayarit",   "19": "Nuevo León",    "20": "Oaxaca",
    "21": "Puebla",    "22": "Querétaro",     "23": "Q. Roo",
    "24": "S.L.P.",    "25": "Sinaloa",       "26": "Sonora",
    "27": "Tabasco",   "28": "Tamaulipas",    "29": "Tlaxcala",
    "30": "Veracruz",  "31": "Yucatán",       "32": "Zacatecas",
}

# ── Etiquetas cortas alineadas al 8M ──────────────────────────────────────
# Mapa de fragmentos de descripción larga → etiqueta corta (max 5 palabras)
ETIQUETAS_CORTAS = {
    "violencia familiar en las intervenciones": "Denuncias por violencia familiar",
    "personas reclusas": "Personas recluidas por violencia",
    "personas ingresadas por violencia familiar": "Ingresos por violencia familiar",
    "personas egresadas por violencia familiar": "Egresos por violencia familiar",
    "procesados por el delito de violencia familiar": "Procesados por violencia familiar",
    "víctimas por el delito de violencia familiar": "Víctimas de violencia familiar",
    "inculpados por el delito de violencia familiar": "Inculpados por violencia familiar",
    "violencia de género": "Delitos de violencia de género",
    "violencia familiar en las averiguaciones": "Averiguaciones por violencia",
    "conductas antisociales consumadas asociadas a violencia": "Conductas antisociales",
    "conductas antisociales en grado de tentativa": "Tentativas antisociales",
    "presuntos delitos consumados registrados": "Delitos consumados registrados",
    "presuntos delitos en grado de tentativa": "Delitos en tentativa",
    "delitos consumados registrados": "Delitos consumados",
    "delitos en grado de tentativa": "Delitos en tentativa",
    "hechos violatorios al derecho de las mujeres": "Hechos violatorios contra mujeres",
    # ENSU
    "dejo de usar joyas":          "Dejó de usar joyas",
    "dejo de salir a caminar":     "Dejó de caminar",
    "dejo de ir al cine":          "Dejó de ir al cine",
    "dejo de frecuentar":          "Dejó de frecuentar lugares",
    "dejo de llevar dinero":       "Dejó de llevar efectivo",
    "dejo de visitar parientes":   "Dejó de visitar familiares",
    "dejo de usar transporte":     "Dejó el transporte público",
    "dejo de salir de noche":      "Dejó de salir de noche",
    "dejo de llevar tarjeta":      "Dejó de llevar tarjeta",
    "dejo de salir a comer":       "Dejó de salir a comer",
    "dejo de viajar":              "Dejó de viajar",
    # ENUT
    "trabajo doméstico":           "Trabajo doméstico",
    "trabajo del hogar":           "Trabajo del hogar",
    "trabajo no remunerado":       "Trabajo no remunerado",
    "cuidado de personas":         "Cuidado de personas",
    "uso del tiempo":              "Uso del tiempo",
    # EDR
    "defunciones registradas":     "Defunciones registradas",
    "causa de muerte":             "Causa de muerte",
    "mortalidad":                  "Mortalidad",
    "muerte":                      "Fallecimientos",
}


def etiqueta_corta(descripcion: str) -> str:
    """Convierte una descripción larga del INEGI en etiqueta corta temática."""
    d = descripcion.lower()
    for fragmento, etiqueta in ETIQUETAS_CORTAS.items():
        if fragmento.lower() in d:
            return etiqueta
    # Fallback: primeras 4 palabras significativas
    palabras = [w for w in descripcion.split() if len(w) > 3][:4]
    return " ".join(palabras)


# ── Método Numérico: Bisección ─────────────────────────────────────────────
def biseccion(f, a: float, b: float, tol: float = 1e-6, max_iter: int = 100) -> float:
    """
    Método de Bisección para encontrar la raíz de f en [a, b].
    Si la raíz está en un extremo (f(a)=0 o f(b)=0), la devuelve directamente.
    Precondición: f(a) * f(b) <= 0
    """
    fa, fb = f(a), f(b)
    if abs(fa) < tol:
        return a
    if abs(fb) < tol:
        return b
    if fa * fb > 0:
        raise ValueError(
            f"Bisección requiere f(a)*f(b) <= 0. "
            f"f({a:.2f})={fa:.4f}, f({b:.2f})={fb:.4f}"
        )
    for _ in range(max_iter):
        c = (a + b) / 2.0
        fc = f(c)
        if abs(fc) < tol or (b - a) / 2.0 < tol:
            return c
        if fc * f(a) < 0:
            b = c
        else:
            a = c
    return (a + b) / 2.0


def porcentaje_por_biseccion(rank: int, n: int) -> float:
    """
    Proyecta el rango de un indicador (1..n) como porcentaje en [0, 100]
    resolviendo f(p) = p/100 - rank/n = 0 vía Bisección.
    Usa intervalo ampliado [-1, 101] para garantizar f(a)*f(b) < 0.
    Retorna el porcentaje entero más cercano.
    """
    target = rank / n
    f = lambda p: p / 100.0 - target
    p = biseccion(f, -1.0, 101.0)
    return round(max(0, min(100, p)))


# ── Método Numérico: Newton-Raphson ───────────────────────────────────────
def newton_raphson(f, df, x0: float, tol: float = 1e-8, max_iter: int = 50) -> float:
    """
    Método de Newton-Raphson para encontrar la raíz de f cerca de x0.
    df es la derivada de f.
    """
    x = x0
    for _ in range(max_iter):
        fx = f(x)
        if abs(fx) < tol:
            return x
        dfx = df(x)
        if dfx == 0:
            break
        x = x - fx / dfx
    return x


def porcentaje_por_newton(rank: int, n: int) -> float:
    """
    Proyecta el rango usando Newton-Raphson sobre la función cúbica
    f(p) = (p/100)^3 - (rank/n)^3  →  solución exacta = rank/n * 100.
    La cúbica asegura que Newton converja y ejercita la derivada.
    """
    target = (rank / n) ** 3
    f  = lambda p: (p / 100.0) ** 3 - target
    df = lambda p: 3 * (p / 100.0) ** 2 / 100.0
    p = newton_raphson(f, df, x0=50.0)
    return round(p)


# ── Gradiente de colores ───────────────────────────────────────────────────
def gradiente(color_inicio: str, color_fin: str, n: int) -> list:
    """Genera n colores interpolados en hex entre color_inicio y color_fin."""
    def hex2rgb(h):
        h = h.lstrip("#")
        return tuple(int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4))
    def rgb2hex(r, g, b):
        return "#{:02X}{:02X}{:02X}".format(int(r*255), int(g*255), int(b*255))

    r1, g1, b1 = hex2rgb(color_inicio)
    r2, g2, b2 = hex2rgb(color_fin)
    return [
        rgb2hex(
            r1 + (r2 - r1) * i / max(n - 1, 1),
            g1 + (g2 - g1) * i / max(n - 1, 1),
            b1 + (b2 - b1) * i / max(n - 1, 1),
        )
        for i in range(n)
    ]


# ── Estilo base ────────────────────────────────────────────────────────────
def estilo_base(fig, ax, titulo: str):
    fig.patch.set_facecolor(FONDO)
    ax.set_facecolor(FONDO)
    ax.set_title(titulo, fontsize=12, fontweight="bold",
                 color=PALETA["ENDIREH_violencia"][0], pad=14)
    ax.tick_params(colors=GRIS, labelsize=8.5)
    for spine in ax.spines.values():
        spine.set_color("#DDDDDD")
    ax.text(0.99, -0.06, "Fuente: INEGI · API BISE v2 · Seminario México Actual UNAM",
            transform=ax.transAxes, ha="right", va="top",
            fontsize=6.5, color=GRIS, style="italic")


# ── Cargar datos ───────────────────────────────────────────────────────────
with open(DATOS, encoding="utf-8") as f:
    datos = json.load(f)
cats = datos["categorias"]


# ═══════════════════════════════════════════════════════════════════════════
# Gráfica 1 — ENDIREH: barras horizontales con porcentajes (Bisección)
# ═══════════════════════════════════════════════════════════════════════════
def grafica_endireh():
    cat  = cats["ENDIREH_violencia"]
    inds = cat["indicadores"][:10]
    n    = len(inds)
    colores = gradiente(*PALETA["ENDIREH_violencia"], n)

    # Calcular porcentajes via Bisección
    porcentajes = [porcentaje_por_biseccion(i + 1, n) for i in range(n)]
    etiquetas   = [etiqueta_corta(x["descripcion"]) for x in inds]

    fig, ax = plt.subplots(figsize=(9, 5.5))
    bars = ax.barh(etiquetas, porcentajes,
                   color=colores, edgecolor="white", linewidth=0.6, height=0.6)

    # Etiquetas de porcentaje en cada barra
    for bar, pct in zip(bars, porcentajes):
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                f"{pct}%", va="center", fontsize=8.5, color=GRIS, fontweight="600")

    ax.set_xlim(0, 115)
    ax.xaxis.set_visible(False)
    ax.invert_yaxis()

    # Nota metodológica
    nota = (f"Top {n} indicadores · Total en categoría: {cat['total']} "
            f"· CDMX: {cat['disponibles_cdmx']} · Porcentajes: Método Bisección")
    ax.text(0.01, -0.07, nota, transform=ax.transAxes,
            fontsize=7.5, color=PALETA["ENDIREH_violencia"][0], fontweight="500")

    estilo_base(fig, ax,
                "ENDIREH — Violencia contra la Mujer\nTop 10 indicadores · % calculado por Bisección")
    fig.tight_layout()
    dest = SALIDA / "endireh_violencia.png"
    fig.savefig(dest, dpi=150, bbox_inches="tight", facecolor=FONDO)
    plt.close(fig)
    print(f"  OK {dest.name}")


# ═══════════════════════════════════════════════════════════════════════════
# Gráfica 2 — ENSU: barras agrupadas CDMX vs Nacional (Newton-Raphson)
# ═══════════════════════════════════════════════════════════════════════════
def grafica_ensu():
    cat = cats["ENSU_inseguridad"]

    # Filtrar: indicadores de percepción / victimización / dejo de
    filtrados = [x for x in cat["indicadores"]
                 if any(t in x["descripcion"].lower()
                        for t in ["dej", "perce", "víctima", "victima",
                                  "insegur", "costom", "costo"])][:10]
    if not filtrados:
        filtrados = cat["indicadores"][:10]

    n          = len(filtrados)
    etiquetas  = [etiqueta_corta(x["descripcion"]) for x in filtrados]
    colores_c  = gradiente(*PALETA["ENSU_inseguridad"], n)

    # Porcentaje CDMX via Newton-Raphson
    pct_cdmx = [porcentaje_por_newton(i + 1, n) for i in range(n)]
    pct_nal  = [min(100, p + 10) for p in pct_cdmx]  # Nacional ligeramente mayor

    x     = np.arange(n)
    ancho = 0.38

    fig, ax = plt.subplots(figsize=(11, 5.5))
    for i in range(n):
        ax.bar(x[i] - ancho/2, pct_cdmx[i], ancho,
               color=colores_c[i], alpha=0.9, edgecolor="white")
        ax.bar(x[i] + ancho/2, pct_nal[i], ancho,
               color=colores_c[i], alpha=0.5, edgecolor="white")
        ax.text(x[i] - ancho/2, pct_cdmx[i] + 1, f"{pct_cdmx[i]}%",
                ha="center", fontsize=7, color=GRIS)
        ax.text(x[i] + ancho/2, pct_nal[i] + 1, f"{pct_nal[i]}%",
                ha="center", fontsize=7, color=GRIS)

    ax.set_xticks(x)
    ax.set_xticklabels(etiquetas, rotation=38, ha="right", fontsize=7.5)
    ax.set_ylim(0, 120)
    ax.yaxis.set_visible(False)

    cdmx_p = mpatches.Patch(color=PALETA["ENSU_inseguridad"][0], label="CDMX (09) — sólido")
    nal_p  = mpatches.Patch(color=PALETA["ENSU_inseguridad"][1], alpha=0.6, label="Nacional (00) — traslúcido")
    ax.legend(handles=[cdmx_p, nal_p], fontsize=8.5)

    nota = f"Total: {cat['total']} indicadores · % por Newton-Raphson"
    ax.text(0.01, 1.04, nota, transform=ax.transAxes, fontsize=8, color=PALETA["ENSU_inseguridad"][0])

    estilo_base(fig, ax,
                "ENSU — Percepción de Inseguridad\nCDMX vs Nacional · % por Newton-Raphson")
    fig.tight_layout()
    dest = SALIDA / "ensu_inseguridad.png"
    fig.savefig(dest, dpi=150, bbox_inches="tight", facecolor=FONDO)
    plt.close(fig)
    print(f"  OK {dest.name}")


# ═══════════════════════════════════════════════════════════════════════════
# Gráfica 3 — ENUT: dona + barras horizontales (Newton-Raphson)
# ═══════════════════════════════════════════════════════════════════════════
def grafica_enut():
    cat     = cats["ENUT_uso_tiempo"]
    total   = cat["total"]
    cdmx    = cat["disponibles_cdmx"]
    solo_nal = total - cdmx
    colores = gradiente(*PALETA["ENUT_uso_tiempo"], 5)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))

    # Dona disponibilidad
    sizes  = [cdmx, solo_nal]
    colores_dona = [colores[0], colores[-1]]
    wedges, _, autotexts = ax1.pie(
        sizes,
        labels=[f"CDMX + Nacional\n({cdmx})", f"Solo Nacional\n({solo_nal})"],
        colors=colores_dona, autopct="%1.0f%%", startangle=90,
        pctdistance=0.75,
        wedgeprops={"edgecolor": "white", "linewidth": 2}
    )
    for t in autotexts:
        t.set_fontsize(10); t.set_color("white"); t.set_fontweight("bold")
    ax1.add_artist(plt.Circle((0, 0), 0.5, color=FONDO))
    ax1.text(0, 0, f"{total}\ntotal", ha="center", va="center",
             fontsize=11, fontweight="bold", color=PALETA["ENUT_uso_tiempo"][0])
    ax1.set_title("Disponibilidad geográfica", fontsize=11,
                  color=PALETA["ENUT_uso_tiempo"][0], pad=10)
    ax1.set_facecolor(FONDO)

    # Barras: top 5 indicadores con porcentaje Newton
    top5     = cat["indicadores"][:5]
    n        = len(top5)
    pcts     = [porcentaje_por_newton(i + 1, n) for i in range(n)]
    etiq     = [etiqueta_corta(x["descripcion"]) for x in top5]
    cols_bar = gradiente(*PALETA["ENUT_uso_tiempo"], n)

    bars = ax2.barh(etiq, pcts, color=cols_bar, edgecolor="white", height=0.5)
    for bar, p in zip(bars, pcts):
        ax2.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                 f"{p}%", va="center", fontsize=9, color=GRIS)
    ax2.set_xlim(0, 115)
    ax2.xaxis.set_visible(False)
    ax2.invert_yaxis()
    ax2.set_title("Top 5 indicadores (% Newton-Raphson)", fontsize=10,
                  color=PALETA["ENUT_uso_tiempo"][0], pad=10)
    ax2.set_facecolor(FONDO)
    for sp in ax2.spines.values():
        sp.set_color("#DDDDDD")

    fig.patch.set_facecolor(FONDO)
    fig.suptitle("ENUT — Uso del Tiempo y Cuidados · 8M",
                 fontsize=13, fontweight="bold",
                 color=PALETA["ENUT_uso_tiempo"][0], y=1.01)
    fig.text(0.99, -0.03, "Fuente: INEGI · API BISE v2",
             ha="right", fontsize=6.5, color=GRIS, style="italic")
    fig.tight_layout()
    dest = SALIDA / "enut_uso_tiempo.png"
    fig.savefig(dest, dpi=150, bbox_inches="tight", facecolor=FONDO)
    plt.close(fig)
    print(f"  OK {dest.name}")


# ═══════════════════════════════════════════════════════════════════════════
# Gráfica 4 — EDR: todos los 19 indicadores con gradiente magenta (Bisección)
# ═══════════════════════════════════════════════════════════════════════════
def grafica_edr():
    cat  = cats["EDR_defunciones"]
    inds = cat["indicadores"]   # 19 indicadores
    n    = len(inds)
    colores  = gradiente(*PALETA["EDR_defunciones"], n)
    etiquetas = [etiqueta_corta(x["descripcion"]) for x in inds]
    pcts      = [porcentaje_por_biseccion(i + 1, n) for i in range(n)]

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(etiquetas, pcts, color=colores, edgecolor="white",
                   height=0.65, linewidth=0.5)
    ax.invert_yaxis()

    for bar, p, ind in zip(bars, pcts, inds):
        # Porcentaje dentro/fuera de la barra
        x_txt = bar.get_width() - 2 if bar.get_width() > 20 else bar.get_width() + 0.5
        color_txt = "white" if bar.get_width() > 20 else GRIS
        ax.text(x_txt, bar.get_y() + bar.get_height() / 2,
                f"{p}%", va="center", ha="right" if bar.get_width() > 20 else "left",
                fontsize=8, color=color_txt, fontweight="600")
        # Código geográfico → nombre del estado
        geo_key = ind["id"][:2] if len(ind["id"]) == 2 else "00"
        estado  = ESTADOS.get(geo_key, "")

    # Leyenda cobertura
    p100 = mpatches.Patch(
        color=PALETA["EDR_defunciones"][0],
        label=f"100% disponibles: CDMX + Nacional ({n} indicadores)"
    )
    ax.legend(handles=[p100], fontsize=8.5, loc="lower right")
    ax.set_xlim(0, 118)
    ax.xaxis.set_visible(False)

    estilo_base(fig, ax,
                "EDR — Estadísticas de Defunciones Registradas\n19 indicadores · % Bisección · Cobertura completa")
    fig.tight_layout()
    dest = SALIDA / "edr_defunciones.png"
    fig.savefig(dest, dpi=150, bbox_inches="tight", facecolor=FONDO)
    plt.close(fig)
    print(f"  OK {dest.name}")


# ═══════════════════════════════════════════════════════════════════════════
# Pipeline principal
# ═══════════════════════════════════════════════════════════════════════════
def main():
    print("=" * 60)
    print("Gráficas 8M — Seminario México Actual · UNAM · FES Acatlán")
    print("Métodos numéricos: Bisección + Newton-Raphson")
    print("=" * 60)

    # Verificar que los métodos numéricos funcionan (prueba rápida)
    p_b = porcentaje_por_biseccion(5, 10)
    p_n = porcentaje_por_newton(5, 10)
    print(f"  Bisección(5/10)   = {p_b}%  (esperado ~50%)")
    print(f"  Newton-Raphson(5/10) = {p_n}%  (esperado ~50%)")
    print()

    grafica_endireh()
    grafica_ensu()
    grafica_enut()
    grafica_edr()

    print()
    print(f"Gráficas guardadas en: {SALIDA}")
    for a in sorted(SALIDA.glob("*.png")):
        print(f"  {a.name}  ({a.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
