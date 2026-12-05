import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                Table, TableStyle, Preformatted, KeepTogether, PageBreak)
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon

OUT = sys.argv[1]
F = "C:/Windows/Fonts/"
pdfmetrics.registerFont(TTFont("Arial", F + "arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-B", F + "arialbd.ttf"))
pdfmetrics.registerFont(TTFont("Arial-I", F + "ariali.ttf"))
pdfmetrics.registerFont(TTFont("Arial-BI", F + "arialbi.ttf"))
pdfmetrics.registerFont(TTFont("Mono", F + "consola.ttf"))
pdfmetrics.registerFont(TTFont("Mono-B", F + "consolab.ttf"))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily("Arial", normal="Arial", bold="Arial-B", italic="Arial-I", boldItalic="Arial-BI")

ROSA = colors.HexColor("#E10098")      # color de GraphQL
OSCURO = colors.HexColor("#1F2937")
GRIS = colors.HexColor("#6B7280")
FONDO_CODIGO = colors.HexColor("#F3F4F6")
AZUL_INFO = colors.HexColor("#2563EB")
AMBAR = colors.HexColor("#D97706")
VERDE = colors.HexColor("#059669")

st = {
    "titulo": ParagraphStyle("titulo", fontName="Arial-B", fontSize=26, leading=31, textColor=OSCURO),
    "subtitulo": ParagraphStyle("subtitulo", fontName="Arial", fontSize=13, leading=18, textColor=GRIS),
    "h1": ParagraphStyle("h1", fontName="Arial-B", fontSize=16, leading=20, textColor=OSCURO,
                         spaceBefore=16, spaceAfter=8, keepWithNext=1),
    "h2": ParagraphStyle("h2", fontName="Arial-B", fontSize=12, leading=16, textColor=ROSA,
                         spaceBefore=10, spaceAfter=4, keepWithNext=1),
    "p": ParagraphStyle("p", fontName="Arial", fontSize=10, leading=14.5, textColor=OSCURO, spaceAfter=6),
    "li": ParagraphStyle("li", fontName="Arial", fontSize=10, leading=14.5, textColor=OSCURO,
                         leftIndent=14, bulletIndent=3, spaceAfter=3),
    "code": ParagraphStyle("code", fontName="Mono", fontSize=8.8, leading=12, textColor=OSCURO),
    "celda": ParagraphStyle("celda", fontName="Arial", fontSize=9, leading=12.5, textColor=OSCURO),
    "celdaB": ParagraphStyle("celdaB", fontName="Arial-B", fontSize=9, leading=12.5, textColor=colors.white),
    "caja": ParagraphStyle("caja", fontName="Arial", fontSize=9.5, leading=13.5, textColor=OSCURO),
}


def P(t, s="p"):
    return Paragraph(t, st[s])


def C(t):
    """Código en línea."""
    return f'<font name="Mono" size="9" color="#BE185D">{t}</font>'


def lista(items):
    return [Paragraph(i, st["li"], bulletText="•") for i in items]


def numerada(items):
    return [Paragraph(i, st["li"], bulletText=f"{n}.") for n, i in enumerate(items, 1)]


def codigo(texto, titulo=None):
    filas = []
    if titulo:
        filas.append([Paragraph(f'<font name="Arial-B" size="8" color="#6B7280">{titulo}</font>', st["celda"])])
    filas.append([Preformatted(texto.strip("\n"), st["code"])])
    t = Table(filas, colWidths=[17 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), FONDO_CODIGO),
        ("LINEBEFORE", (0, 0), (0, -1), 2.5, ROSA),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return KeepTogether([t, Spacer(1, 8)])


def caja(texto, tipo="info"):
    color, etiqueta = {"info": (AZUL_INFO, "Nota"), "aviso": (AMBAR, "Importante"),
                       "ok": (VERDE, "Comprobación")}[tipo]
    t = Table([[Paragraph(f'<font name="Arial-B" color="{color.hexval().replace("0x", "#")}">{etiqueta}.</font> {texto}',
                          st["caja"])]], colWidths=[17 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.Color(color.red, color.green, color.blue, alpha=0.07)),
        ("LINEBEFORE", (0, 0), (0, -1), 3, color),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return KeepTogether([t, Spacer(1, 8)])


def tabla(cabecera, filas, anchos):
    datos = [[Paragraph(c, st["celdaB"]) for c in cabecera]]
    datos += [[Paragraph(c, st["celda"]) for c in f] for f in filas]
    t = Table(datos, colWidths=[a * cm for a in anchos], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), OSCURO),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D1D5DB")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return KeepTogether([t, Spacer(1, 10)])


def diagrama():
    d = Drawing(17 * cm, 5.4 * cm)
    W = 17 * cm

    def caja_d(x, y, w, h, titulo, sub, color):
        d.add(Rect(x, y, w, h, rx=6, ry=6, fillColor=colors.white, strokeColor=color, strokeWidth=1.6))
        d.add(Rect(x, y + h - 5, w, 5, fillColor=color, strokeColor=color, strokeWidth=0))
        d.add(String(x + w / 2, y + h - 22, titulo, fontName="Arial-B", fontSize=10.5,
                     textAnchor="middle", fillColor=OSCURO))
        for i, linea in enumerate(sub):
            d.add(String(x + w / 2, y + h - 37 - i * 12, linea, fontName="Arial", fontSize=8.5,
                         textAnchor="middle", fillColor=GRIS))

    def flecha(x1, y1, x2, y2, texto, dy=6):
        d.add(Line(x1, y1, x2, y2, strokeColor=GRIS, strokeWidth=1.2))
        import math
        a = math.atan2(y2 - y1, x2 - x1)
        L = 7
        d.add(Polygon([x2, y2, x2 - L * math.cos(a - 0.4), y2 - L * math.sin(a - 0.4),
                       x2 - L * math.cos(a + 0.4), y2 - L * math.sin(a + 0.4)],
                      fillColor=GRIS, strokeColor=GRIS))
        d.add(String((x1 + x2) / 2, (y1 + y2) / 2 + dy, texto, fontName="Arial-B", fontSize=8,
                     textAnchor="middle", fillColor=ROSA))

    bw, bh = 3.9 * cm, 1.95 * cm
    caja_d(0, 1.7 * cm, bw, bh, "Navegador", ["GraphiQL", "localhost:8080/graphiql"], GRIS)
    caja_d(6.5 * cm, 1.7 * cm, bw, bh, "msgateway", ["Puerto 8080", "Schema y resolvers"], ROSA)
    caja_d(W - bw, 3.3 * cm, bw, bh, "mscontenido", ["Puerto 8081", "Videojuegos y catálogo"], OSCURO)
    caja_d(W - bw, 0.05 * cm, bw, bh, "msusuario", ["Puerto 8082", "Usuarios y reseñas"], OSCURO)
    flecha(bw, 2.67 * cm, 6.5 * cm, 2.67 * cm, "GraphQL")
    flecha(6.5 * cm + bw, 3.0 * cm, W - bw, 4.25 * cm, "REST", dy=8)
    flecha(6.5 * cm + bw, 2.35 * cm, W - bw, 1.0 * cm, "REST", dy=-14)
    return d


def pie(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#E5E7EB"))
    canvas.line(2 * cm, 1.5 * cm, A4[0] - 2 * cm, 1.5 * cm)
    canvas.setFont("Arial", 8)
    canvas.setFillColor(GRIS)
    canvas.drawString(2 * cm, 1.05 * cm, "G-UEX · Guía de instalación")
    canvas.drawRightString(A4[0] - 2 * cm, 1.05 * cm, f"Página {doc.page}")
    canvas.restoreState()


def portada_fondo(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(ROSA)
    canvas.rect(0, A4[1] - 0.6 * cm, A4[0], 0.6 * cm, stroke=0, fill=1)
    canvas.restoreState()
    pie(canvas, doc)


doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                      topMargin=2 * cm, bottomMargin=2.1 * cm,
                      title="G-UEX · Guía de instalación", author="Grupo G-UEX",
                      subject="Arquitecturas Orientadas a Servicios")
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
doc.addPageTemplates([PageTemplate(id="primera", frames=frame, onPage=portada_fondo),
                      PageTemplate(id="resto", frames=frame, onPage=pie)])

from reportlab.platypus import NextPageTemplate

s = []
s += [Spacer(1, 0.6 * cm),
      P('<font color="#E10098" size="10"><b>ARQUITECTURAS ORIENTADAS A SERVICIOS · GRAPHQL</b></font>'),
      Spacer(1, 4),
      P("G-UEX: Guía de instalación", "titulo"),
      Spacer(1, 4),
      P("Catálogo de videojuegos con usuarios y reseñas, construido con microservicios "
        "Spring Boot y un gateway GraphQL.", "subtitulo"),
      NextPageTemplate("resto"),
      Spacer(1, 0.5 * cm)]

# 1. Requisitos
s.append(P("1. Requisitos", "h1"))
s.append(tabla(["Requisito", "Detalle"], [
    ["<b>Java JDK 17 o superior</b>", "Tiene que ser un <b>JDK</b> (no basta con un JRE), porque el proyecto se "
     "compila en tu equipo. Recomendado: Eclipse Temurin 21."],
    ["<b>Conexión a Internet</b>", "Para el paso de preparación (sección 4), que descarga Maven y las "
     "dependencias de Spring: unos cientos de MB que se guardan en la carpeta <i>.m2</i> de tu usuario."],
    ["<b>Editor o IDE</b>", "El que prefieras para trabajar con Java."],
], [4.2, 12.8]))
s.append(P("<b>No necesitas</b> instalar Maven (el proyecto incluye el <i>Maven Wrapper</i>, "
           f"{C('mvnw')}, que lo descarga solo) ni ninguna base de datos (se usa H2 en memoria, incluida "
           "en el proyecto)."))

# 2. Instalar Java
s.append(P("2. Instalar Java", "h1"))
s.append(P("Si ya tienes Java instalado, comprueba la versión con los comandos de la sección 2.4 y salta "
           "este apartado si es la 17 o superior."))
s.append(caja("Sirve <b>cualquier JDK 17 o superior</b>. En esta guía usamos <b>Eclipse Temurin</b> "
              "(adoptium.net), una distribución gratuita de Java, pero también puedes instalar el "
              "<b>Oracle JDK</b> desde <b>oracle.com/java</b>.", "info"))
s.append(P("2.1 Windows", "h2"))
s += numerada([
    "Entra en <b>adoptium.net</b> y descarga el instalador <b>.msi</b> de <b>Temurin 21 (LTS)</b> para Windows x64.",
    "Ejecuta el instalador. En la pantalla de componentes, asegúrate de que estén activadas las opciones "
    "<b>Add to PATH</b> y <b>Set JAVA_HOME variable</b> (esta última viene <b>desactivada</b> por defecto: "
    "pulsa sobre ella y elige <i>Will be installed on local hard drive</i>).",
    "Termina la instalación y <b>abre una terminal nueva</b> (las que ya estuvieran abiertas no ven el cambio).",
])
s.append(P("2.2 Ubuntu / Debian", "h2"))
s.append(codigo("""
sudo apt update
sudo apt install openjdk-21-jdk
""", "Terminal"))
s.append(P(f"En versiones antiguas de Ubuntu donde no exista ese paquete, usa {C('openjdk-17-jdk')}."))
s.append(P("2.3 macOS", "h2"))
s.append(P("Descarga el instalador <b>.pkg</b> de Temurin 21 desde <b>adoptium.net</b>. Elige la versión según "
           "el procesador de tu Mac (menú Apple → <i>Acerca de este Mac</i>): <b>aarch64</b> si tiene un chip "
           "Apple (M1, M2, M3...) o <b>x64</b> si es Intel. Si usas Homebrew, basta con:"))
s.append(codigo("brew install --cask temurin@21", "Terminal"))
s.append(P("2.4 Comprobar la instalación", "h2"))
s.append(codigo("""
java -version
javac -version
""", "Terminal (cualquier sistema)"))
s.append(caja(f"Ambos comandos deben mostrar la versión <b>17 o superior</b>. Si {C('java')} funciona pero "
              f"{C('javac')} no, tienes instalado un JRE en lugar de un JDK.", "ok"))

# 3. Descargar
s.append(P("3. Obtener el proyecto", "h1"))
s.append(P("Descomprime el <b>ZIP del proyecto</b> que te facilitamos en la carpeta que quieras. "
           "Dentro encontrarás esta estructura:"))
s.append(codigo("""
G-UEX/
├── iniciar.bat / iniciar.sh     ← scripts para arrancar los servicios
├── detener.bat / detener.sh     ← scripts para detenerlos
└── codigo/
    ├── msgateway/               ← gateway GraphQL
    ├── mscontenido/             ← microservicio de videojuegos
    └── msusuario/               ← microservicio de usuarios y reseñas
"""))
s.append(caja("Evita rutas con caracteres especiales o muy largas (por ejemplo, dentro de carpetas "
              "sincronizadas con OneDrive). Una ruta sencilla como <i>C:\\AOS\\G-UEX</i> o "
              "<i>~/AOS/G-UEX</i> evita problemas.", "info"))

# 4. Preparar
s.append(P("4. Preparar el proyecto (antes de la sesión)", "h1"))
s.append(P("Este paso compila los tres microservicios y descarga todo lo que necesitan. Solo hay que hacerlo "
           "una vez y sirve también para comprobar que la instalación es correcta."))
s.append(caja("<b>Hazlo antes de la sesión</b> y con una buena conexión: la primera vez tarda varios minutos. "
              "Si toda la clase lo hace a la vez con la misma red, la descarga puede ser muy lenta.", "aviso"))
s.append(KeepTogether([P("Abre una terminal en la carpeta <b>G-UEX</b> y ejecuta:"), codigo("""
cd codigo\\mscontenido
.\\mvnw.cmd package -DskipTests
cd ..\\msusuario
.\\mvnw.cmd package -DskipTests
cd ..\\msgateway
.\\mvnw.cmd package -DskipTests
""", "Windows (CMD o PowerShell)")]))
s.append(codigo("""
cd codigo/mscontenido
sh mvnw package -DskipTests
cd ../msusuario
sh mvnw package -DskipTests
cd ../msgateway
sh mvnw package -DskipTests
""", "Linux / macOS"))
s.append(caja(f"Cada uno de los tres comandos debe terminar con el mensaje {C('BUILD SUCCESS')}. "
              "Si es así, el proyecto está listo para la sesión.", "ok"))

# 5. Problemas
s.append(P("5. Problemas frecuentes", "h1"))
s.append(tabla(["Síntoma", "Solución"], [
    ["<i>no se encuentra 'java'</i> o <i>'java' no se reconoce como un comando</i>",
     "Java no está instalado o no está en el PATH. Revisa la sección 2 y <b>abre una terminal nueva</b> "
     "después de instalarlo."],
    ["<i>JAVA_HOME is not defined correctly</i> / <i>JAVA_HOME not found</i>",
     "Define la variable JAVA_HOME apuntando a la carpeta del JDK. Con Temurin, basta con reinstalarlo "
     "marcando <b>Set JAVA_HOME variable</b>. Con Oracle JDK, en Windows busca <i>Editar las variables de "
     "entorno del sistema</i> y crea JAVA_HOME con la ruta del JDK (por ejemplo, "
     "<i>C:\\Program Files\\Java\\jdk-21</i>)."],
    ["<i>release version 17 not supported</i> o error de versión al compilar",
     f"Tienes un JDK anterior al 17. Instala el 17 o superior y comprueba con {C('java -version')} cuál se "
     "está usando."],
    ["<i>'.\\mvnw.cmd' no se reconoce...</i> (Windows)",
     f"No estás dentro de la carpeta del microservicio. Comprueba con {C('dir')} que ves el fichero "
     f"{C('mvnw.cmd')}."],
    ["Falla la descarga de dependencias (<i>Could not resolve</i>, <i>Connection timed out</i>...)",
     "Problema de red o proxy. Prueba con otra conexión (por ejemplo, los datos del móvil) y repite el "
     "comando: lo ya descargado no se vuelve a descargar."],
    ["<i>Permission denied</i> en los scripts .sh (Linux/macOS)",
     f"Ejecuta {C('chmod +x iniciar.sh detener.sh codigo/*/mvnw')} en la carpeta G-UEX."],
], [6.2, 10.8]))

# Evitar títulos huérfanos: unir cada título con el bloque que le sigue
def aplanar(f):
    if isinstance(f, KeepTogether):
        return [x for c in f._content for x in aplanar(c)]
    return [f]


def es_titulo(f):
    return isinstance(f, Paragraph) and f.style.name in ("h1", "h2")


agrupado = []
i = 0
while i < len(s):
    f = s[i]
    if es_titulo(f) and i + 1 < len(s):
        # El título va junto a los párrafos introductorios que le sigan y al primer bloque (código, tabla...)
        grupo = [f]
        i += 1
        while i < len(s) and not es_titulo(s[i]) and len(grupo) < 4:
            grupo += aplanar(s[i])
            i += 1
            if not isinstance(grupo[-1], Paragraph) or grupo[-1].style.name not in ("p",):
                break
        agrupado.append(KeepTogether(grupo))
    else:
        agrupado.append(f)
        i += 1

doc.build(agrupado)
print("OK", OUT)
