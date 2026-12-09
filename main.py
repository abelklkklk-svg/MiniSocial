import getpass

import storage
import services


LINEA = "=" * 50


def titulo(texto):
    print(f"\n{LINEA}\n  {texto}\n{LINEA}")


def pausar():
    input("\nPresiona Enter para continuar...")


def leer_texto(mensaje, obligatorio=True):
    while True:
        valor = input(mensaje).strip()
        if valor or not obligatorio:
            return valor
        print("  [!] Este campo no puede estar vacío.")


def leer_contrasena(mensaje="Contraseña: "):
    try:
        valor = getpass.getpass(mensaje)
    except Exception:
        valor = input(mensaje)
    return valor


def leer_opcion(mensaje, opciones_validas):
    while True:
        valor = input(mensaje).strip()
        if valor in opciones_validas:
            return valor
        print("  [!] Opción no válida.")


def confirmar(mensaje):
    return leer_opcion(f"{mensaje} (s/n): ", ("s", "n", "S", "N")).lower() == "s"


def mostrar_publicacion(post):
    print(f"\n[{post['id']}] {post['autor']} - {post['fecha']}")
    print(f"  {post['texto']}")
    print(f"  Likes: {post['likes']} | Comentarios: {post['comentarios']}")


def mostrar_lista_publicaciones(posts, vacio="No hay publicaciones para mostrar."):
    if not posts:
        print(f"\n{vacio}")
        return
    for post in posts:
        mostrar_publicacion(post)


def ejecutar(accion, *args, **kwargs):
    try:
        return True, accion(*args, **kwargs)
    except ValueError as error:
        print(f"\n  [!] {error}")
        return False, None


def pantalla_registro():
    titulo("REGISTRO DE USUARIO")
    nombre = leer_texto("Nombre: ")
    correo = leer_texto("Correo electrónico: ")
    contrasena = leer_contrasena()
    confirmacion = leer_contrasena("Confirmar contraseña: ")

    if contrasena != confirmacion:
        print("\n  [!] Las contraseñas no coinciden.")
        return

    ok, _ = ejecutar(services.registrar_usuario, nombre, correo, contrasena)
    if ok:
        print("\n  Usuario registrado correctamente. Ya puedes iniciar sesión.")


def pantalla_login():
    titulo("INICIAR SESIÓN")
    correo = leer_texto("Correo electrónico: ")
    contrasena = leer_contrasena()

    ok, usuario = ejecutar(services.iniciar_sesion, correo, contrasena)
    if ok:
        print(f"\n  Bienvenido, {usuario['nombre']}.")
        return usuario
    return None


def menu_perfil(usuario):
    while True:
        titulo("MI PERFIL")
        print("1. Ver mi información")
        print("2. Modificar nombre y descripción")
        print("3. Ver mis publicaciones")
        print("4. Ver estadísticas")
        print("0. Volver")
        opcion = leer_opcion("Opción: ", ("0", "1", "2", "3", "4"))

        if opcion == "0":
            return usuario

        if opcion == "1":
            ok, datos = ejecutar(services.obtener_perfil, usuario["id"])
            if ok:
                print(f"\nNombre: {datos['nombre']}")
                print(f"Correo: {datos['correo']}")
                print(f"Descripción: {datos['descripcion'] or '(sin descripción)'}")
                print(f"Fecha de registro: {datos['fecha_registro']}")

        elif opcion == "2":
            nombre = leer_texto("Nuevo nombre (Enter para dejarlo igual): ", False)
            descripcion = leer_texto("Nueva descripción (Enter para dejarla igual): ", False)
            if not nombre and not descripcion:
                print("\n  No se realizaron cambios.")
            else:
                ok, actualizado = ejecutar(
                    services.actualizar_perfil,
                    usuario["id"],
                    nombre=nombre or None,
                    descripcion=descripcion or None,
                )
                if ok:
                    usuario = actualizado
                    print("\n  Perfil actualizado.")

        elif opcion == "3":
            ok, posts = ejecutar(services.listar_publicaciones_usuario, usuario["id"])
            if ok:
                mostrar_lista_publicaciones(posts, "Aún no has publicado nada.")

        elif opcion == "4":
            ok, stats = ejecutar(services.obtener_estadisticas, usuario["id"])
            if ok:
                print(f"\nPublicaciones: {stats['publicaciones']}")
                print(f"Seguidores:    {stats['seguidores']}")
                print(f"Siguiendo:     {stats['siguiendo']}")

        pausar()


def menu_publicaciones(usuario):
    while True:
        titulo("MIS PUBLICACIONES")
        print("1. Crear publicación")
        print("2. Ver mis publicaciones")
        print("3. Editar una publicación")
        print("4. Eliminar una publicación")
        print("0. Volver")
        opcion = leer_opcion("Opción: ", ("0", "1", "2", "3", "4"))

        if opcion == "0":
            return

        if opcion == "1":
            texto = leer_texto("Escribe tu publicación: ")
            ok, _ = ejecutar(services.crear_publicacion, usuario["id"], texto)
            if ok:
                print("\n  Publicación creada.")

        elif opcion == "2":
            ok, posts = ejecutar(services.listar_publicaciones_usuario, usuario["id"])
            if ok:
                mostrar_lista_publicaciones(posts, "Aún no has publicado nada.")

        elif opcion == "3":
            post_id = leer_texto("ID de la publicación a editar: ")
            nuevo = leer_texto("Nuevo texto: ")
            ok, _ = ejecutar(services.editar_publicacion, usuario["id"], post_id, nuevo)
            if ok:
                print("\n  Publicación editada.")

        elif opcion == "4":
            post_id = leer_texto("ID de la publicación a eliminar: ")
            if confirmar("¿Seguro que deseas eliminarla?"):
                ok, _ = ejecutar(services.eliminar_publicacion, usuario["id"], post_id)
                if ok:
                    print("\n  Publicación eliminada.")

        pausar()


def menu_interacciones(usuario):
    while True:
        titulo("INTERACCIONES")
        print("1. Dar like a una publicación")
        print("2. Quitar like")
        print("3. Comentar una publicación")
        print("4. Ver comentarios de una publicación")
        print("5. Seguir a un usuario")
        print("6. Dejar de seguir a un usuario")
        print("0. Volver")
        opcion = leer_opcion("Opción: ", ("0", "1", "2", "3", "4", "5", "6"))

        if opcion == "0":
            return

        if opcion == "1":
            post_id = leer_texto("ID de la publicación: ")
            ok, _ = ejecutar(services.dar_like, usuario["id"], post_id)
            if ok:
                print("\n  Like registrado.")

        elif opcion == "2":
            post_id = leer_texto("ID de la publicación: ")
            ok, _ = ejecutar(services.quitar_like, usuario["id"], post_id)
            if ok:
                print("\n  Like eliminado.")

        elif opcion == "3":
            post_id = leer_texto("ID de la publicación: ")
            texto = leer_texto("Comentario: ")
            ok, _ = ejecutar(services.comentar, usuario["id"], post_id, texto)
            if ok:
                print("\n  Comentario agregado.")

        elif opcion == "4":
            post_id = leer_texto("ID de la publicación: ")
            ok, comentarios = ejecutar(services.listar_comentarios, post_id)
            if ok:
                if not comentarios:
                    print("\n  Esta publicación aún no tiene comentarios.")
                for c in comentarios:
                    print(f"\n  {c['autor']} ({c['fecha']}): {c['texto']}")

        elif opcion in ("5", "6"):
            seguir = opcion == "5"
            ok, usuarios = ejecutar(services.listar_usuarios, usuario["id"])
            if ok:
                if not usuarios:
                    print("\n  No hay otros usuarios registrados.")
                else:
                    print("\nUsuarios:")
                    for u in usuarios:
                        marca = " (siguiendo)" if u["siguiendo"] else ""
                        print(f"  {u['id']} - {u['nombre']}{marca}")
                    objetivo = leer_texto("ID del usuario: ")
                    accion = services.seguir_usuario if seguir else services.dejar_de_seguir
                    ok, _ = ejecutar(accion, usuario["id"], objetivo)
                    if ok:
                        print("\n  Ahora sigues a ese usuario." if seguir
                              else "\n  Dejaste de seguir a ese usuario.")

        pausar()


def menu_feed():
    while True:
        titulo("FEED")
        print("1. Ver todas las publicaciones (más recientes primero)")
        print("2. Filtrar por usuario")
        print("3. Buscar por palabra clave")
        print("0. Volver")
        opcion = leer_opcion("Opción: ", ("0", "1", "2", "3"))

        if opcion == "0":
            return

        if opcion == "1":
            ok, posts = ejecutar(services.obtener_feed)
            if ok:
                mostrar_lista_publicaciones(posts)

        elif opcion == "2":
            usuario_filtro = leer_texto("Nombre o ID del usuario: ")
            ok, posts = ejecutar(services.filtrar_por_usuario, usuario_filtro)
            if ok:
                mostrar_lista_publicaciones(posts, "Ese usuario no tiene publicaciones.")

        elif opcion == "3":
            palabra = leer_texto("Palabra clave: ")
            ok, posts = ejecutar(services.buscar_por_palabra, palabra)
            if ok:
                mostrar_lista_publicaciones(posts, "No se encontraron coincidencias.")

        pausar()


def menu_principal(usuario):
    while True:
        titulo(f"MINISOCIAL - Sesión de {usuario['nombre']}")
        print("1. Mi perfil")
        print("2. Mis publicaciones")
        print("3. Interacciones (likes, comentarios, seguir)")
        print("4. Feed y búsqueda")
        print("0. Cerrar sesión")
        opcion = leer_opcion("Opción: ", ("0", "1", "2", "3", "4"))

        if opcion == "1":
            usuario = menu_perfil(usuario)
        elif opcion == "2":
            menu_publicaciones(usuario)
        elif opcion == "3":
            menu_interacciones(usuario)
        elif opcion == "4":
            menu_feed()
        elif opcion == "0":
            print("\n  Sesión cerrada.")
            return


def main():
    storage.inicializar_archivos()

    while True:
        titulo("MINISOCIAL")
        print("1. Iniciar sesión")
        print("2. Registrarse")
        print("0. Salir")
        opcion = leer_opcion("Opción: ", ("0", "1", "2"))

        if opcion == "1":
            usuario = pantalla_login()
            if usuario:
                menu_principal(usuario)
        elif opcion == "2":
            pantalla_registro()
            pausar()
        elif opcion == "0":
            print("\n  ¡Hasta luego!")
            break


if __name__ == "__main__":
    main()
