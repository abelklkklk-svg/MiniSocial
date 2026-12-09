import storage
import security
from models import Usuario, Publicacion, Comentario, Interaccion
from models import TIPO_LIKE, TIPO_SEGUIR, validar_correo


USUARIOS = "users.parquet"
PUBLICACIONES = "posts.parquet"
COMENTARIOS = "comments.parquet"
INTERACCIONES = "interactions.parquet"


def cargar_usuarios():
    return [Usuario.desde_registro(registro) for registro in storage.leer_datos(USUARIOS)]


def cargar_publicaciones():
    return [Publicacion.desde_registro(registro) for registro in storage.leer_datos(PUBLICACIONES)]


def cargar_interacciones():
    return [Interaccion.desde_registro(registro) for registro in storage.leer_datos(INTERACCIONES)]


def buscar_usuario(user_id):
    for usuario in cargar_usuarios():
        if usuario.id == str(user_id).strip():
            return usuario

    raise ValueError("No existe un usuario con ese ID.")


def buscar_publicacion(post_id):
    for publicacion in cargar_publicaciones():
        if publicacion.id == str(post_id).strip():
            return publicacion

    raise ValueError("No existe una publicación con ese ID.")


def nombres_por_id():
    nombres = {}

    for usuario in cargar_usuarios():
        nombres[usuario.id] = usuario.nombre

    return nombres


def ordenar_publicaciones(lista):
    if len(lista) <= 1:
        return lista

    mitad = len(lista) // 2
    izquierda = ordenar_publicaciones(lista[:mitad])
    derecha = ordenar_publicaciones(lista[mitad:])

    resultado = []
    i = 0
    j = 0

    while i < len(izquierda) and j < len(derecha):
        if izquierda[i].clave_orden() >= derecha[j].clave_orden():
            resultado.append(izquierda[i])
            i += 1
        else:
            resultado.append(derecha[j])
            j += 1

    resultado.extend(izquierda[i:])
    resultado.extend(derecha[j:])
    return resultado


def formatear_publicaciones(lista):
    nombres = nombres_por_id()

    likes = {}
    for interaccion in cargar_interacciones():
        if interaccion.es_like():
            likes[interaccion.objetivo_id] = likes.get(interaccion.objetivo_id, 0) + 1

    comentarios = {}
    for registro in storage.leer_datos(COMENTARIOS):
        post_id = registro["publicacion_id"]
        comentarios[post_id] = comentarios.get(post_id, 0) + 1

    resultado = []
    for publicacion in lista:
        autor = nombres.get(publicacion.usuario_id, "Desconocido")
        resultado.append(publicacion.a_vista(
            autor,
            likes.get(publicacion.id, 0),
            comentarios.get(publicacion.id, 0)
        ))

    return resultado


def registrar_usuario(nombre, correo, contrasena):
    correo = validar_correo(correo)
    security.validar_contrasena(contrasena)

    for registro in storage.leer_datos(USUARIOS):
        if registro["correo"].lower() == correo:
            raise ValueError("Ya existe una cuenta con ese correo.")

    salt = security.generar_salt()
    contrasena_hash = security.hashear_contrasena(contrasena, salt)

    usuario = Usuario(
        storage.siguiente_id(USUARIOS),
        nombre,
        correo,
        "",
        storage.ahora(),
        contrasena_hash,
        salt
    )

    storage.agregar_dato(USUARIOS, usuario.a_registro())
    return usuario.a_publico()


def iniciar_sesion(correo, contrasena):
    correo = correo.strip().lower()

    for registro in storage.leer_datos(USUARIOS):
        if registro["correo"] == correo:
            if security.verificar_contrasena(contrasena, registro["salt"], registro["contrasena_hash"]):
                return Usuario.desde_registro(registro).a_publico()
            break

    raise ValueError("Correo o contraseña incorrectos.")


def obtener_perfil(user_id):
    return buscar_usuario(user_id).a_publico()


def actualizar_perfil(user_id, nombre=None, descripcion=None):
    registros = storage.leer_datos(USUARIOS)

    for i in range(len(registros)):
        if registros[i]["id"] == str(user_id):
            usuario = Usuario.desde_registro(registros[i])
            usuario.actualizar_perfil(nombre, descripcion)

            registros[i] = usuario.a_registro()
            storage.guardar_datos(USUARIOS, registros)
            return usuario.a_publico()

    raise ValueError("No existe un usuario con ese ID.")


def obtener_estadisticas(user_id):
    user_id = str(user_id)
    publicaciones = 0
    seguidores = 0
    siguiendo = 0

    for publicacion in cargar_publicaciones():
        if publicacion.usuario_id == user_id:
            publicaciones += 1

    for interaccion in cargar_interacciones():
        if interaccion.es_seguimiento():
            if interaccion.objetivo_id == user_id:
                seguidores += 1
            if interaccion.usuario_id == user_id:
                siguiendo += 1

    return {
        "publicaciones": publicaciones,
        "seguidores": seguidores,
        "siguiendo": siguiendo
    }


def crear_publicacion(user_id, texto):
    autor = buscar_usuario(user_id)

    publicacion = Publicacion(
        storage.siguiente_id(PUBLICACIONES),
        autor.id,
        texto,
        storage.ahora()
    )

    storage.agregar_dato(PUBLICACIONES, publicacion.a_registro())
    return publicacion.a_vista(autor.nombre)


def listar_publicaciones_usuario(user_id):
    propias = []

    for publicacion in cargar_publicaciones():
        if publicacion.usuario_id == str(user_id):
            propias.append(publicacion)

    return formatear_publicaciones(ordenar_publicaciones(propias))


def editar_publicacion(user_id, post_id, nuevo_texto):
    registros = storage.leer_datos(PUBLICACIONES)

    for i in range(len(registros)):
        if registros[i]["id"] == str(post_id).strip():
            publicacion = Publicacion.desde_registro(registros[i])
            publicacion.editar(user_id, nuevo_texto)

            registros[i] = publicacion.a_registro()
            storage.guardar_datos(PUBLICACIONES, registros)
            return

    raise ValueError("No existe una publicación con ese ID.")


def eliminar_publicacion(user_id, post_id):
    publicacion = buscar_publicacion(post_id)
    publicacion.verificar_autor(user_id, "eliminar")

    restantes = []
    for registro in storage.leer_datos(PUBLICACIONES):
        if registro["id"] != publicacion.id:
            restantes.append(registro)
    storage.guardar_datos(PUBLICACIONES, restantes)

    comentarios = []
    for registro in storage.leer_datos(COMENTARIOS):
        if registro["publicacion_id"] != publicacion.id:
            comentarios.append(registro)
    storage.guardar_datos(COMENTARIOS, comentarios)

    interacciones = []
    for interaccion in cargar_interacciones():
        if not (interaccion.es_like() and interaccion.objetivo_id == publicacion.id):
            interacciones.append(interaccion.a_registro())
    storage.guardar_datos(INTERACCIONES, interacciones)


def dar_like(user_id, post_id):
    publicacion = buscar_publicacion(post_id)

    for interaccion in cargar_interacciones():
        if interaccion.coincide(user_id, TIPO_LIKE, publicacion.id):
            raise ValueError("Ya le diste like a esta publicación.")

    like = Interaccion(
        storage.siguiente_id(INTERACCIONES),
        user_id,
        TIPO_LIKE,
        publicacion.id,
        storage.ahora()
    )
    storage.agregar_dato(INTERACCIONES, like.a_registro())


def quitar_interaccion(user_id, tipo, objetivo_id, mensaje_error):
    restantes = []
    encontrada = False

    for interaccion in cargar_interacciones():
        if interaccion.coincide(user_id, tipo, str(objetivo_id).strip()):
            encontrada = True
        else:
            restantes.append(interaccion.a_registro())

    if not encontrada:
        raise ValueError(mensaje_error)

    storage.guardar_datos(INTERACCIONES, restantes)


def quitar_like(user_id, post_id):
    quitar_interaccion(user_id, TIPO_LIKE, post_id, "No le has dado like a esta publicación.")


def comentar(user_id, post_id, texto):
    autor = buscar_usuario(user_id)
    publicacion = buscar_publicacion(post_id)

    comentario = Comentario(
        storage.siguiente_id(COMENTARIOS),
        publicacion.id,
        autor.id,
        texto,
        storage.ahora()
    )
    storage.agregar_dato(COMENTARIOS, comentario.a_registro())


def listar_comentarios(post_id):
    publicacion = buscar_publicacion(post_id)
    nombres = nombres_por_id()
    lista = []

    for registro in storage.leer_datos(COMENTARIOS):
        if registro["publicacion_id"] == publicacion.id:
            comentario = Comentario.desde_registro(registro)
            autor = nombres.get(comentario.usuario_id, "Desconocido")
            lista.append(comentario.a_vista(autor))

    return lista


def listar_usuarios(excluir_id):
    excluir_id = str(excluir_id)
    seguidos = set()

    for interaccion in cargar_interacciones():
        if interaccion.es_seguimiento() and interaccion.usuario_id == excluir_id:
            seguidos.add(interaccion.objetivo_id)

    lista = []
    for usuario in cargar_usuarios():
        if usuario.id != excluir_id:
            lista.append({
                "id": usuario.id,
                "nombre": usuario.nombre,
                "siguiendo": usuario.id in seguidos
            })

    return lista


def seguir_usuario(user_id, objetivo_id):
    objetivo = buscar_usuario(objetivo_id)

    if objetivo.id == str(user_id):
        raise ValueError("No puedes seguirte a ti mismo.")

    for interaccion in cargar_interacciones():
        if interaccion.coincide(user_id, TIPO_SEGUIR, objetivo.id):
            raise ValueError("Ya sigues a este usuario.")

    seguimiento = Interaccion(
        storage.siguiente_id(INTERACCIONES),
        user_id,
        TIPO_SEGUIR,
        objetivo.id,
        storage.ahora()
    )
    storage.agregar_dato(INTERACCIONES, seguimiento.a_registro())


def dejar_de_seguir(user_id, objetivo_id):
    quitar_interaccion(user_id, TIPO_SEGUIR, objetivo_id, "No sigues a ese usuario.")


def obtener_feed():
    return formatear_publicaciones(ordenar_publicaciones(cargar_publicaciones()))


def filtrar_por_usuario(nombre_o_id):
    texto = nombre_o_id.strip().lower()
    ids = []

    for usuario in cargar_usuarios():
        if usuario.id == texto or texto in usuario.nombre.lower():
            ids.append(usuario.id)

    if len(ids) == 0:
        raise ValueError("No se encontró ningún usuario con ese nombre o ID.")

    filtradas = []
    for publicacion in cargar_publicaciones():
        if publicacion.usuario_id in ids:
            filtradas.append(publicacion)

    return formatear_publicaciones(ordenar_publicaciones(filtradas))


def buscar_por_palabra(palabra):
    palabra = palabra.strip().lower()

    if palabra == "":
        raise ValueError("Escribe una palabra para buscar.")

    encontradas = []
    for publicacion in cargar_publicaciones():
        if palabra in publicacion.texto.lower():
            encontradas.append(publicacion)

    return formatear_publicaciones(ordenar_publicaciones(encontradas))
