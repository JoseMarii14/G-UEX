"""
Genera el guion de ejercicios en PDF.
Uso: python generar_guion.py <salida.pdf>      (requiere reportlab)
Los fragmentos de código salen de guion_fragmentos.py.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pdf_estilo import *          # estilos y utilidades comunes
import pdf_estilo
import guion_fragmentos as G
from reportlab.platypus import NextPageTemplate

OUT = sys.argv[1]
pdf_estilo.PIE_TITULO[0] = "G-UEX · Guion de ejercicios"
st["code"].fontSize = 8.3
st["code"].leading = 11.4

FICHERO = {"schema": "schema.graphqls", "java": "GatewayController.java"}
PREFIJO = {"schema": "#", "java": "//"}


def frag(nombre):
    fichero, marcador, _ = G.FRAGMENTOS[nombre]
    titulo = f"{FICHERO[fichero]}  ·  pegar debajo de:  {PREFIJO[fichero]} {marcador}"
    return codigo(G.codigo(nombre), titulo)


def graphiql(texto, titulo="GraphiQL"):
    return codigo(texto, titulo)


def ok(texto):
    return caja(texto, "ok")


doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                      topMargin=2 * cm, bottomMargin=2.1 * cm,
                      title="G-UEX · Guion de ejercicios", author="Grupo G-UEX",
                      subject="Arquitecturas Orientadas a Servicios")
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
doc.addPageTemplates([PageTemplate(id="primera", frames=frame, onPage=portada_fondo),
                      PageTemplate(id="resto", frames=frame, onPage=pie)])

s = []
s += [Spacer(1, 0.6 * cm),
      P('<font color="#E10098" size="10"><b>ARQUITECTURAS ORIENTADAS A SERVICIOS · GRAPHQL</b></font>'),
      Spacer(1, 4),
      P("G-UEX: Guion de ejercicios", "titulo"),
      Spacer(1, 4),
      P("Completa paso a paso el gateway GraphQL de un catálogo de videojuegos: schema, consultas, "
        "resolvers, mutaciones y suscripciones.", "subtitulo"),
      NextPageTemplate("resto"),
      Spacer(1, 0.5 * cm)]

# ======================================================================= 1. El sistema
s.append(P("1. El sistema G-UEX", "h1"))
s.append(P("G-UEX es un catálogo de videojuegos en el que los usuarios pueden publicar reseñas. "
           "Está formado por tres microservicios Spring Boot que se ejecutan a la vez en tu equipo. "
           "Tú solo hablarás con el <b>gateway</b>, que expone una única API GraphQL y, por detrás, "
           "llama a los otros dos servicios mediante REST."))
s.append(diagrama())
s.append(Spacer(1, 6))
s.append(tabla(["Servicio", "Puerto", "Qué hace"], [
    ["<b>msgateway</b>", "8080", "API GraphQL (schema y resolvers) e interfaz GraphiQL. "
                                 "<b>Es el único servicio que modificarás.</b>"],
    ["<b>mscontenido</b>", "8081", "Videojuegos, desarrolladores, géneros y plataformas (REST)"],
    ["<b>msusuario</b>", "8082", "Usuarios y reseñas (REST)"],
], [3.2, 1.6, 12.2]))
s.append(P("Fíjate en que los datos están repartidos: un videojuego vive en <i>mscontenido</i>, pero sus "
           "reseñas viven en <i>msusuario</i>. Unir ambos en una sola respuesta es justo lo que hará el "
           "gateway GraphQL."))
s.append(caja("Cada servicio usa una base de datos <b>H2 en memoria</b>. Al arrancar se cargan los datos de "
              "ejemplo de la tabla siguiente y <b>todo lo que crees se borra al detener los servicios</b>.",
              "info"))
s.append(P("Datos de ejemplo", "h2"))
s.append(tabla(["Tipo", "Datos (id: nombre)"], [
    ["Videojuegos", "1: The Witcher 3 · 2: Baldur's Gate 3 · 3: Elden Ring · 4: Zelda: Tears of the Kingdom · "
                    "5: Grand Theft Auto VI"],
    ["Desarrolladores", "1: CD Projekt Red · 2: Larian Studios · 3: Rockstar Games · 4: Nintendo EPD · "
                        "5: FromSoftware · 6: Naughty Dog · 7: Mojang Studios"],
    ["Géneros", "1: RPG · 2: Acción · 3: Aventura · 4: Mundo abierto · 5: Soulslike · 6: Sandbox"],
    ["Plataformas", "1: PC · 2: PS5 · 3: Xbox Series X|S · 4: Nintendo Switch · 5: PS4"],
    ["Usuarios", "1: Joel · 2: José María"],
    ["Reseñas", "1: Joel sobre The Witcher 3 (5/5) · 2: José María sobre Baldur's Gate 3 (5/5)"],
], [3.2, 13.8]))

# ======================================================================= 2. Ejecución
s.append(P("2. Ejecutar y detener el sistema", "h1"))
s.append(P("2.1 Arrancar", "h2"))
s.append(P("Los scripts arrancan los tres servicios en orden (primero los dos REST y por último el gateway) "
           "y esperan a que cada uno esté listo antes de lanzar el siguiente."))
s.append(tabla(["Sistema", "Cómo arrancar"], [
    ["Windows", f"Doble clic en {C('iniciar.bat')} (o ejecútalo desde una terminal en la carpeta G-UEX). "
                "Se abre una ventana por servicio con sus logs: <b>no las cierres</b> mientras trabajas."],
    ["Linux / macOS", f"{C('./iniciar.sh')} en la carpeta G-UEX. Los logs se guardan en la carpeta "
                      f"{C('logs/')}; para verlos en directo: {C('tail -f logs/msgateway.log')}"],
], [3.2, 13.8]))
s.append(P("Al terminar verás algo así:"))
s.append(codigo("""
Arrancando mscontenido (puerto 8081)...
  mscontenido listo.
Arrancando msusuario (puerto 8082)...
  msusuario listo.
Arrancando msgateway (puerto 8080)...
  msgateway listo.

Todos los servicios están arrancados:
  GraphiQL     -> http://localhost:8080/graphiql
"""))
s.append(P("2.2 Comprobar que funciona", "h2"))
s.append(P("Abre <b>http://localhost:8080/graphiql</b> en el navegador, escribe esta consulta y pulsa el botón "
           "de ejecutar (o Ctrl+Enter):"))
s.append(graphiql("""
query {
  videojuegos {
    titulo
    desarrollador { nombre }
  }
}
"""))
s.append(ok("Deberías recibir los 5 videojuegos de ejemplo con sus desarrolladores."))
s.append(P("2.3 Detener", "h2"))
s.append(tabla(["Sistema", "Cómo detener"], [
    ["Windows", f"Doble clic en {C('detener.bat')}. Las ventanas de los servicios se cierran solas."],
    ["Linux / macOS", f"{C('./detener.sh')}"],
], [3.2, 13.8]))
s.append(caja("<b>Después de cada cambio en el código hay que reiniciar</b> (detener e iniciar) para que se "
              "compile de nuevo. Al reiniciar, los datos vuelven a ser los de ejemplo.", "aviso"))
s.append(P("2.4 Si algo falla al arrancar", "h2"))
s.append(tabla(["Síntoma", "Solución"], [
    ["<i>ERROR: el puerto 8080 ya está en uso</i>",
     "Los servicios ya estaban arrancados (ejecuta detener) u otro programa usa ese puerto."],
    ["<i>msgateway no ha podido arrancar</i>",
     "Casi siempre es un error de compilación o del schema en tu código. Lee el error en la ventana "
     "<i>G-UEX: msgateway</i> (Windows) o en logs/msgateway.log (Linux/macOS)."],
    ["Windows pide permiso al firewall para Java", "Pulsa <b>Permitir</b>."],
], [6.2, 10.8]))

# ======================================================================= 3. Cómo trabajar
s.append(P("3. Cómo están planteados los ejercicios", "h1"))
s.append(P("El proyecto que tienes está <b>incompleto</b>: arranca y funciona, pero solo con videojuegos y su "
           "catálogo. En cada ejercicio añadirás una pieza de GraphQL hasta tener el sistema completo. "
           "Todo el trabajo se hace en dos ficheros de <b>codigo/msgateway</b>:"))
s.append(tabla(["Fichero", "Dónde está", "Qué contiene"], [
    ["<b>schema.graphqls</b>", "src/main/resources/graphql/",
     "El <b>schema</b>: los tipos y las operaciones que ofrece la API."],
    ["<b>GatewayController.java</b>", "src/main/java/es/unex/aos/msgateway/controller/",
     "Los <b>resolvers</b>: los métodos Java que obtienen los datos llamando a los microservicios REST."],
], [4.2, 6.0, 6.8]))
s.append(P("Cada hueco está marcado con un comentario <b>TODO Ejercicio N</b>. En cada ejercicio encontrarás:"))
s += lista([
    "<b>El código que hay que añadir</b>, listo para copiar y pegar. Encima de cada bloque se indica el "
    "fichero y el comentario TODO <b>debajo del cual</b> hay que pegarlo. No borres el comentario.",
    "<b>Una comprobación</b>: tras reiniciar, una consulta para GraphiQL y el resultado esperado.",
])
s.append(caja("Algunos visores de PDF pierden la sangría al copiar el código. No afecta a que funcione, pero "
              "puedes recuperar el formato con la opción <i>Formatear documento</i> de tu editor.", "info"))
s.append(caja("Dos pistas para entender los errores de GraphiQL: si recibes <i>Field 'X' ... is undefined</i>, "
              "falta algo en el <b>schema</b>; si el campo existe pero devuelve <i>null</i>, falta su "
              "<b>resolver</b> en el controlador.", "info"))
s.append(tabla(["Ejercicio", "Pieza de GraphQL", "Qué añadirás"], [
    ["0", "GraphiQL (sin programar)", "Explorar la API con lo que ya funciona"],
    ["1", "Schema", "Los tipos Usuario y Resena"],
    ["2", "Queries", "Consultas de usuarios y reseñas"],
    ["3", "Resolvers de campo", "Las relaciones entre videojuegos, usuarios y reseñas"],
    ["4", "Mutations", "Crear usuarios y crear, modificar y borrar reseñas"],
    ["5", "Subscriptions", "Avisos en tiempo real de videojuegos nuevos"],
    ["Retos", "Varios", "Ampliaciones opcionales"],
], [2.2, 4.4, 10.4]))

# ======================================================================= Ejercicio 0
s.append(P("Ejercicio 0. Explorar la API con GraphiQL", "h1"))
s.append(P("<b>Objetivo:</b> familiarizarte con el lenguaje de consultas de GraphQL usando lo que ya funciona. "
           "No hay que programar nada. Arranca el sistema, abre GraphiQL y prueba cada consulta."))
s.append(P("0.1 Pedir solo los campos que necesitas", "h2"))
s.append(P("A diferencia de REST, el cliente decide qué campos quiere recibir. Compara estas dos consultas:"))
s.append(graphiql("""
query {
  videojuegos { titulo }
}
"""))
s.append(graphiql("""
query {
  videojuegos {
    id
    titulo
    anioLanzamiento
    desarrollador { nombre pais }
    genero { nombre }
    plataformas { nombre }
  }
}
"""))
s.append(P("0.2 Argumentos", "h2"))
s.append(graphiql("""
query {
  videojuegoPorId(id: 3) { titulo anioLanzamiento }
  videojuegos(plataforma: "Nintendo Switch") { titulo }
}
"""))
s.append(P("0.3 Alias: la misma consulta varias veces", "h2"))
s.append(P("Sin alias, no se puede repetir un campo con argumentos distintos. Con ellos, varias consultas "
           "viajan en una sola petición:"))
s.append(graphiql("""
query {
  rpg:      videojuegos(genero: "RPG") { titulo }
  rockstar: videojuegos(desarrollador: "Rockstar Games") { titulo }
  zelda:    videojuegos(titulo: "zelda") { titulo }
}
"""))
s.append(P("0.4 Fragmentos: reutilizar una selección de campos", "h2"))
s.append(graphiql("""
query {
  witcher: videojuegoPorId(id: 1) { ...Ficha }
  elden:   videojuegoPorId(id: 3) { ...Ficha }
}

fragment Ficha on Videojuego {
  titulo
  anioLanzamiento
  genero { nombre }
  plataformas { nombre }
}
"""))
s.append(P("0.5 Variables", "h2"))
s.append(P("Los valores se pasan aparte de la consulta. Escribe el JSON en el panel <b>Variables</b> de "
           "GraphiQL (abajo) y cambia el id para ver otros juegos:"))
s.append(graphiql("""
query BuscarJuego($id: ID!) {
  videojuegoPorId(id: $id) { titulo desarrollador { nombre } }
}
"""))
s.append(codigo('{ "id": 5 }', "Panel Variables"))
s.append(P("0.6 Introspección: la API se describe a sí misma", "h2"))
s.append(P("Pulsa <b>Ctrl+Espacio</b> mientras escribes para ver qué campos ofrece el schema, o abre el panel "
           "de <b>documentación</b> de GraphiQL. Toda esa información sale de una consulta de introspección:"))
s.append(graphiql("""
query {
  __schema {
    queryType { fields { name } }
    mutationType { fields { name } }
  }
}
"""))
s.append(P("0.7 Una mutación ya implementada", "h2"))
s.append(P("Crea un videojuego (Rockstar Games, Mundo abierto, PC y PS5) y vuelve a lanzar la consulta 0.1 "
           "para verlo en la lista:"))
s.append(graphiql("""
mutation {
  crearVideojuego(
    titulo: "Red Dead Redemption 2"
    anioLanzamiento: 2018
    desarrolladorId: 3
    generoId: 4
    plataformaIds: [1, 2]
  ) {
    id
    titulo
  }
}
"""))
s.append(P("0.8 Lo que todavía no existe", "h2"))
s.append(KeepTogether([graphiql("""
query {
  usuarios { nombre }
}
"""), caja("Obtendrás <i>Field 'usuarios' in type 'Query' is undefined</i>: la consulta se rechaza contra el "
              "schema antes de llegar a ningún microservicio. Esto es lo que irás completando en los ejercicios.",
              "info")]))

# ======================================================================= Ejercicio 1
s.append(P("Ejercicio 1. Schema: tipos Usuario y Resena", "h1"))
s.append(P("<b>Objetivo:</b> describir en el schema los datos de usuarios y reseñas. El schema es el contrato "
           "de la API: define qué tipos existen y qué campos tienen. El signo <b>!</b> indica que el campo "
           "nunca es nulo y los corchetes <b>[ ]</b>, una lista. Un campo cuyo tipo es otro tipo "
           "(por ejemplo, <i>videojuego: Videojuego</i>) crea una relación en el grafo."))
s.append(frag("ej1_usuario"))
s.append(frag("ej1_resena"))
s.append(P("<b>Comprobación.</b> Reinicia y lanza esta consulta de introspección:"))
s.append(graphiql("""
query {
  usuario: __type(name: "Usuario") { fields { name } }
  resena:  __type(name: "Resena")  { fields { name } }
}
"""))
s.append(ok("Aparecen los campos de los dos tipos (id, nombre, email, resenas... y id, puntuacion, comentario, "
            "fecha, videojuego, usuario). También puedes buscarlos en el panel de documentación. Todavía no hay "
            "ninguna consulta que los devuelva: eso es el ejercicio 2."))

# ======================================================================= Ejercicio 2
s.append(P("Ejercicio 2. Queries: consultar usuarios y reseñas", "h1"))
s.append(P("<b>Objetivo:</b> añadir las consultas de usuarios y reseñas. Cada campo del tipo <b>Query</b> es "
           "un punto de entrada a la API. En el controlador, <b>@QueryMapping</b> enlaza el campo con el método "
           "del mismo nombre, y <b>@Argument</b> recibe sus argumentos. Cada método llama al microservicio "
           "<i>msusuario</i> con su cliente REST (<i>usuarioClient</i>)."))
s.append(P("Primero, las operaciones en el schema, dentro del tipo <b>Query</b>:"))
s.append(frag("ej2_schema"))
s.append(P("Después, los resolvers en el controlador:"))
s.append(frag("ej2_usuarios"))
s.append(P("<b>Comprobación.</b> Reinicia y lanza:"))
s.append(graphiql("""
query {
  usuarios { id nombre email }
  usuarioPorId(id: 1) { nombre }
  resenas(videojuegoId: 1) {
    puntuacion
    comentario
    usuario { nombre }
  }
}
"""))
s.append(ok("Recibes los dos usuarios (Joel y José María), el usuario 1 (Joel) y la reseña de The Witcher 3 "
            "(<i>Obra maestra absoluta del RPG</i>, de Joel). Si pides <i>videojuego { titulo }</i> dentro de "
            "una reseña obtendrás <i>null</i>: lo resolverás en el ejercicio 3."))

# ======================================================================= Ejercicio 3
s.append(P("Ejercicio 3. Resolvers de campo: unir los microservicios", "h1"))
s.append(P("<b>Objetivo:</b> conectar videojuegos, usuarios y reseñas aunque vivan en microservicios "
           "distintos. Una reseña de <i>msusuario</i> solo guarda el <i>id</i> de su videojuego, y un videojuego "
           "de <i>mscontenido</i> no sabe nada de sus reseñas. Con <b>@SchemaMapping</b> indicamos cómo obtener "
           "un campo concreto de un tipo. Ese método solo se ejecuta si el cliente pide el campo."))
s.append(P("Añade el campo de reseñas al tipo <b>Videojuego</b>:"))
s.append(frag("ej3_schema"))
s.append(P("Y los tres resolvers de campo:"))
s.append(frag("ej3_java"))
s.append(P("<b>Comprobación.</b> Reinicia y lanza esta consulta, que combina datos de los dos microservicios "
           "en una sola petición:"))
s.append(graphiql("""
query {
  videojuegoPorId(id: 1) {
    titulo
    resenas {
      puntuacion
      comentario
      usuario { nombre }
    }
  }
  usuarioPorId(id: 2) {
    nombre
    resenas {
      puntuacion
      videojuego { titulo desarrollador { nombre } }
    }
  }
}
"""))
s.append(ok("The Witcher 3 aparece con la reseña de Joel, y José María con su reseña de Baldur's Gate 3 "
            "(Larian Studios). Una sola consulta GraphQL ha provocado varias llamadas REST a dos servicios."))
s.append(caja("Si pides la lista de videojuegos con sus reseñas, el gateway hace una llamada a <i>msusuario</i> "
              "por cada videojuego. Es el llamado <b>problema N+1</b>; en los retos verás cómo evitarlo.", "info"))

# ======================================================================= Ejercicio 4
s.append(P("Ejercicio 4. Mutations: crear, modificar y borrar", "h1"))
s.append(P("<b>Objetivo:</b> permitir modificar datos desde la API. Las operaciones que cambian datos se "
           "declaran en el tipo <b>Mutation</b> y se implementan con <b>@MutationMapping</b>. Fíjate en "
           "<i>crearResena</i>: antes de guardar la reseña en <i>msusuario</i>, el gateway comprueba en "
           "<i>mscontenido</i> que el videojuego existe (validación entre servicios)."))
s.append(P("Las operaciones en el schema, dentro del tipo <b>Mutation</b>:"))
s.append(frag("ej4_schema"))
s.append(P("Los resolvers, uno detrás de otro, debajo del mismo comentario:"))
s.append(frag("ej4_crear_usuario"))
s.append(frag("ej4_crear_resena"))
s.append(frag("ej4_actualizar_eliminar"))
s.append(P("<b>Comprobación.</b> Reinicia y lanza estas operaciones <b>en orden</b> (los ids que se indican "
           "son los que se generan justo después de reiniciar):"))
s.append(graphiql("""
mutation {
  crearUsuario(nombre: "Laura", email: "laura@unex.es") { id nombre email }
}
""", "GraphiQL · 1. Crear un usuario (se crea con el id 3)"))
s.append(graphiql("""
mutation {
  crearResena(puntuacion: 5, comentario: "Imprescindible", videojuegoId: 3, usuarioId: 3) {
    id
    puntuacion
    comentario
    usuario { nombre }
    videojuego { titulo }
  }
}
""", "GraphiQL · 2. Laura opina sobre Elden Ring (la reseña se crea con el id 3)"))
s.append(graphiql("""
mutation {
  actualizarResena(id: 3, puntuacion: 4, comentario: "Muy bueno, pero difícil") {
    id puntuacion comentario
  }
}
""", "GraphiQL · 3. Modificar la reseña"))
s.append(graphiql("""
mutation {
  eliminarResena(id: 3)
}
""", "GraphiQL · 4. Borrar la reseña (devuelve true)"))
s.append(graphiql("""
mutation {
  crearResena(puntuacion: 5, comentario: "No existe", videojuegoId: 99, usuarioId: 1) { id }
}
""", "GraphiQL · 5. Reseña de un videojuego que no existe"))
s.append(ok("Las cuatro primeras operaciones funcionan y la última devuelve un error <i>NOT_FOUND</i>: "
            "el gateway no ha encontrado el videojuego 99 en <i>mscontenido</i> y no ha creado la reseña."))

# ======================================================================= Ejercicio 5
s.append(P("Ejercicio 5. Subscriptions: avisos en tiempo real", "h1"))
s.append(P("<b>Objetivo:</b> que los clientes reciban un aviso cada vez que se crea un videojuego. Una "
           "suscripción mantiene abierta una conexión <b>WebSocket</b> por la que el servidor envía datos "
           "cuando ocurre algo. En el gateway usaremos un <b>Sink</b> (un canal en el que se publican eventos) "
           "y un <b>Flux</b> (el flujo de eventos al que se conecta cada suscriptor)."))
s.append(P("El tipo <b>Subscription</b> en el schema:"))
s.append(frag("ej5_schema"))
s.append(P("El Sink, como atributo del controlador:"))
s.append(frag("ej5_sink"))
s.append(caja("El segundo parámetro (<i>false</i>) desactiva el <i>autoCancel</i>. Sin él, cuando se desconecta el "
              "último suscriptor el Sink se cierra para siempre y nadie más recibiría avisos hasta reiniciar.",
              "info"))
s.append(P("Publicar el videojuego en el Sink cuando se crea, dentro del método <i>crearVideojuego</i>:"))
s.append(frag("ej5_emitir"))
s.append(P("Y la suscripción, que devuelve el flujo de eventos del Sink:"))
s.append(frag("ej5_suscripcion"))
s.append(KeepTogether([
    P("<b>Comprobación.</b> Reinicia y abre <b>dos pestañas</b> de GraphiQL:"),
    Paragraph("En la primera, lanza la suscripción. Se quedará esperando:", st["li"], bulletText="1."),
    graphiql("""
subscription {
  nuevoVideojuego { id titulo desarrollador { nombre } }
}
""", "GraphiQL · Pestaña 1"),
    Paragraph("En la segunda, crea un videojuego (puedes usar la mutación del ejercicio 0.7).",
              st["li"], bulletText="2."),
    Spacer(1, 4),
    ok("En cuanto se crea el videojuego, aparece en la pestaña 1 sin haber hecho ninguna petición. "
       "Detén la suscripción, vuelve a lanzarla y crea otro juego: el aviso debe seguir llegando."),
]))

# ======================================================================= Retos
s.append(P("Retos opcionales", "h1"))
s.append(P("Si has terminado, prueba a ampliar el gateway. Aquí no hay código para copiar: solo pistas."))
s.append(P("Reto 1. Completar el CRUD de usuarios", "h2"))
s.append(P(f"Añade {C('actualizarUsuario(id, nombre, email): Usuario')} y {C('eliminarUsuario(id): Boolean')}. "
           f"Los endpoints ya existen en <i>msusuario</i>: {C('PUT /api/usuarios/{id}')} y "
           f"{C('DELETE /api/usuarios/{id}')} (al borrar un usuario, se borran también sus reseñas). "
           "Fíjate en cómo están hechas las mutaciones de reseñas."))
s.append(P("Reto 2. Suscripción a las reseñas de un videojuego", "h2"))
s.append(P(f"Crea {C('nuevaResena(videojuegoId: ID): Resena')}, que avise de las reseñas nuevas. Si se indica "
           "<i>videojuegoId</i>, solo debe avisar de las de ese juego. Pistas: un segundo Sink de tipo "
           f"<i>Resena</i>, emitir desde {C('crearResena')} y filtrar el flujo con {C('flux.filter(...)')}."))
s.append(P("Reto 3. Tipos input", "h2"))
s.append(P(f"{C('crearVideojuego')} recibe cinco argumentos sueltos. Define en el schema un "
           f"{C('input VideojuegoInput')} con esos campos, cambia la mutación a "
           f"{C('crearVideojuego(datos: VideojuegoInput!)')} y recibe en Java un <i>record</i> con "
           f"{C('@Argument')}."))
s.append(P("Reto 4. Evitar el problema N+1", "h2"))
s.append(P(f"Sustituye el {C('@SchemaMapping')} de <i>Videojuego.resenas</i> por un {C('@BatchMapping')}, que "
           "recibe la lista completa de videojuegos de la respuesta. Haz una única llamada a "
           f"{C('GET /api/resenas')} y reparte las reseñas por <i>videojuegoId</i> en un "
           f"{C('Map&lt;Videojuego, List&lt;Resena&gt;&gt;')}."))


# ----------------------------------------------------------------------- maquetación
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
        grupo = [f]
        i += 1
        while i < len(s) and not es_titulo(s[i]) and len(grupo) < 4:
            grupo += aplanar(s[i])
            i += 1
            if not isinstance(grupo[-1], Paragraph) or grupo[-1].style.name not in ("p",):
                break
        agrupado.append(KeepTogether(grupo))
    elif isinstance(f, Paragraph) and f.style.name == "p" and i + 1 < len(s) and not es_titulo(s[i + 1]):
        # Un párrafo que presenta un bloque ("Reinicia y lanza:") va junto a ese bloque
        agrupado.append(KeepTogether([f] + aplanar(s[i + 1])))
        i += 2
    elif isinstance(f, KeepTogether):
        # Los KeepTogether anidados provocan saltos de página innecesarios: se aplanan
        agrupado.append(KeepTogether(aplanar(f)))
        i += 1
    else:
        agrupado.append(f)
        i += 1

doc.build(agrupado)
print("OK", OUT)
