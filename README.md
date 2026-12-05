# G-UEX

Plataforma de información y reseñas de videojuegos construida como un sistema de microservicios con un **gateway GraphQL**.
Proyecto de la asignatura *Arquitecturas Orientadas a Servicios*.

El cliente hace todas sus peticiones a un único endpoint GraphQL. El gateway las resuelve llamando a dos microservicios REST y une sus datos en una sola respuesta: por ejemplo, un videojuego (que vive en un servicio) con sus reseñas y los autores de esas reseñas (que viven en otro).

## Arquitectura

```
                    ┌──────────────────────────────┐
  Cliente  ───────► │  msgateway  (8080)           │
  (GraphiQL,        │  GraphQL: queries, mutations │
   página web)      │  y subscriptions             │
                    └───────┬──────────────┬───────┘
                       REST │              │ REST
               ┌────────────▼───┐    ┌─────▼───────────┐
               │ mscontenido    │    │ msusuario       │
               │ (8081)         │    │ (8082)          │
               │ Videojuegos y  │    │ Usuarios y      │
               │ catálogo       │    │ reseñas         │
               └────────────────┘    └─────────────────┘
```

| Servicio | Puerto | Qué hace |
|---|---|---|
| `msgateway` | 8080 | Gateway GraphQL. Expone el schema, resuelve las relaciones entre servicios y emite las suscripciones. No tiene base de datos. |
| `mscontenido` | 8081 | API REST de videojuegos, desarrolladores, géneros y plataformas. |
| `msusuario` | 8082 | API REST de usuarios y reseñas. Las reseñas guardan solo el `videojuegoId`. |

Cada microservicio usa una base de datos **H2 en memoria** que se rellena con datos de ejemplo al arrancar. Los datos creados se pierden al detener el servicio.

## Tecnologías

- Java 17 y Spring Boot 4.2
- Spring for GraphQL (con GraphiQL) y WebSocket para las suscripciones
- Spring Web (`RestClient`) para la comunicación entre servicios
- Spring Data JPA, Bean Validation y H2
- Maven Wrapper (no hace falta instalar Maven)

## Estructura del repositorio

```
G-UEX/
├── codigo/
│   ├── msgateway/      Gateway GraphQL (schema en src/main/resources/graphql/schema.graphqls)
│   ├── mscontenido/    Microservicio de videojuegos y catálogo
│   └── msusuario/      Microservicio de usuarios y reseñas
├── docs/               Guía de instalación, guion de ejercicios y scripts que generan los PDF
├── iniciar.bat / iniciar.sh    Arrancan los tres servicios
└── detener.bat / detener.sh    Los detienen
```

## Requisitos

Solo un **JDK 17 o superior** (`java -version` y `javac -version` deben funcionar). La [guía de instalación](docs/Guia_de_instalacion_G-UEX.pdf) explica cómo instalarlo en Windows, Ubuntu y macOS.

## Ejecutar y detener

Desde la raíz del repositorio:

| | Windows | Linux / macOS |
|---|---|---|
| Arrancar | `iniciar.bat` | `sh iniciar.sh` |
| Detener | `detener.bat` | `sh detener.sh` |

El script arranca los servicios en orden (`mscontenido`, `msusuario` y `msgateway`) y espera a que cada uno responda.

- **Windows:** cada servicio se abre en su propia ventana, donde se ven sus logs.
- **Linux / macOS:** los logs se guardan en `logs/` (`tail -f logs/msgateway.log`).

La primera ejecución tarda más porque Maven descarga las dependencias.

Para arrancar un servicio suelto, entra en su carpeta y ejecuta `.\mvnw.cmd spring-boot:run` (Windows) o `sh mvnw spring-boot:run` (Linux/macOS).

## Direcciones

| Dirección | Qué hay |
|---|---|
| http://localhost:8080/ | Página web del catálogo, que consume la API GraphQL |
| http://localhost:8080/graphiql | GraphiQL, para lanzar consultas a mano |
| http://localhost:8080/graphql | Endpoint GraphQL (HTTP POST y WebSocket) |
| http://localhost:8081/h2-console | Consola de la base de datos de `mscontenido` (JDBC URL: `jdbc:h2:mem:contenidodb`, usuario `sa`) |
| http://localhost:8082/h2-console | Consola de la base de datos de `msusuario` (JDBC URL: `jdbc:h2:mem:usuariodb`, usuario `sa`) |

## La API GraphQL

| Tipo | Operaciones |
|---|---|
| Query | `videojuegos(titulo, genero, desarrollador, plataforma)`, `videojuegoPorId`, `desarrolladores`, `generos`, `plataformas`, `usuarios`, `usuarioPorId`, `resenas(videojuegoId, usuarioId)` |
| Mutation | `crearVideojuego`, `actualizarVideojuego`, `eliminarVideojuego`, `crearUsuario`, `actualizarUsuario`, `eliminarUsuario`, `crearResena`, `actualizarResena`, `eliminarResena` |
| Subscription | `nuevoVideojuego` |

Algunos detalles de comportamiento:

- `crearResena` comprueba en `mscontenido` que el videojuego existe antes de guardar la reseña.
- `crearVideojuego` y `actualizarVideojuego` rechazan desarrolladores, géneros o plataformas que no existen.
- `eliminarVideojuego` borra también sus reseñas, y `eliminarUsuario` borra las reseñas del usuario.

### Ejemplos para GraphiQL

Un videojuego con sus reseñas y sus autores, datos de los dos microservicios en una sola petición:

```graphql
query {
  videojuegoPorId(id: 1) {
    titulo
    desarrollador { nombre }
    plataformas { nombre }
    resenas {
      puntuacion
      comentario
      usuario { nombre }
    }
  }
}
```

Crear una reseña:

```graphql
mutation {
  crearResena(puntuacion: 5, comentario: "Imprescindible", videojuegoId: 3, usuarioId: 1) {
    id
    videojuego { titulo }
    usuario { nombre }
  }
}
```

Recibir en tiempo real los videojuegos que se crean. Lánzala en una pestaña y crea un videojuego desde otra:

```graphql
subscription {
  nuevoVideojuego { id titulo }
}
```

### Datos iniciales

| Entidad | Datos |
|---|---|
| Videojuegos | The Witcher 3, Baldur's Gate 3, Elden Ring, The Legend of Zelda: Tears of the Kingdom, Grand Theft Auto VI |
| Desarrolladores | CD Projekt Red, Larian Studios, Rockstar Games, Nintendo EPD, FromSoftware, Naughty Dog, Mojang Studios |
| Géneros | RPG, Acción, Aventura, Mundo abierto, Soulslike, Sandbox |
| Plataformas | PC, PS5, Xbox Series X\|S, Nintendo Switch, PS4 |
| Usuarios | Joel, José María (con una reseña cada uno) |

Los ids siguen el orden de cada lista, empezando por 1. Para consultarlos, usa `desarrolladores`, `generos` y `plataformas`.

## Ramas

| Rama | Contenido |
|---|---|
| `main` | Versión estable del proyecto completo |
| `develop` | Desarrollo del proyecto completo |
| `ejercicios` | Versión incompleta del gateway para la sesión práctica. Las partes que hay que completar están marcadas con comentarios `TODO Ejercicio N`. |

El tag `ejercicios-version-antigua` guarda el estado de la rama `ejercicios` antes de convertirla en la versión incompleta.

## Documentación

- [Guía de instalación](docs/Guia_de_instalacion_G-UEX.pdf): instalar Java y preparar el proyecto.
- [Guion de ejercicios](docs/Guion_de_ejercicios_G-UEX.pdf): descripción del sistema, cómo ejecutarlo y ejercicios guiados sobre schema, queries, resolvers de campo, mutations y subscriptions.

Los PDF se generan con los scripts de `docs/` (necesitan Python y `reportlab`):

```bash
python docs/generar_guia_instalacion.py docs/Guia_de_instalacion_G-UEX.pdf
python docs/generar_guion.py docs/Guion_de_ejercicios_G-UEX.pdf
```
