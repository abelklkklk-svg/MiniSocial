MAX_NOMBRE = 50
MAX_CORREO = 100
MAX_DESCRIPCION = 200
MAX_TEXTO = 500

TIPO_LIKE = "like"
TIPO_SEGUIR = "seguir"


def validar_texto(valor, campo, maximo, obligatorio=True):
    if not isinstance(valor, str):
        raise ValueError(f"{campo} debe ser texto.")

    valor = valor.strip()

    if obligatorio and valor == "":
        raise ValueError(f"{campo} no puede estar vacío.")

    if len(valor) > maximo:
        raise ValueError(f"{campo} no puede tener más de {maximo} caracteres.")

    return valor


def validar_correo(correo):
    correo = validar_texto(correo, "El correo", MAX_CORREO).lower()

    if " " in correo or correo.count("@") != 1:
        raise ValueError("El correo no es válido.")

    usuario, dominio = correo.split("@")

    if usuario == "" or "." not in dominio or dominio.startswith(".") or dominio.endswith("."):
        raise ValueError("El correo no es válido.")

    return correo


class Usuario:
    def __init__(self, id_usuario, nombre, correo, descripcion, fecha_registro, contrasena_hash, salt):
        if contrasena_hash == "" or salt == "":
            raise ValueError("No se puede crear un usuario sin hash y salt.")

        self.id = str(id_usuario)
        self.nombre = validar_texto(nombre, "El nombre", MAX_NOMBRE)
        self.correo = validar_correo(correo)
        self.descripcion = validar_texto(descripcion, "La descripción", MAX_DESCRIPCION, False)
        self.fecha_registro = fecha_registro
        self.contrasena_hash = contrasena_hash
        self.salt = salt

    def actualizar_perfil(self, nombre=None, descripcion=None):
        if nombre is not None:
            nombre = validar_texto(nombre, "El nombre", MAX_NOMBRE)

        if descripcion is not None:
            descripcion = validar_texto(descripcion, "La descripción", MAX_DESCRIPCION, False)

        if nombre is not None:
            self.nombre = nombre

        if descripcion is not None:
            self.descripcion = descripcion

    def a_publico(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "correo": self.correo,
            "descripcion": self.descripcion,
            "fecha_registro": self.fecha_registro
        }

    def a_registro(self):
        datos = self.a_publico()
        datos["contrasena_hash"] = self.contrasena_hash
        datos["salt"] = self.salt
        return datos

    @classmethod
    def desde_registro(cls, registro):
        return cls(
            registro["id"],
            registro["nombre"],
            registro["correo"],
            registro["descripcion"],
            registro["fecha_registro"],
            registro["contrasena_hash"],
            registro["salt"]
        )


class Publicacion:
    def __init__(self, id_publicacion, usuario_id, texto, fecha):
        self.id = str(id_publicacion)
        self.usuario_id = str(usuario_id)
        self.texto = validar_texto(texto, "El texto de la publicación", MAX_TEXTO)
        self.fecha = fecha

    def es_autor(self, usuario_id):
        return self.usuario_id == str(usuario_id)

    def verificar_autor(self, usuario_id, accion):
        if not self.es_autor(usuario_id):
            raise ValueError(f"No puedes {accion} publicaciones de otra persona.")

    def editar(self, usuario_id, nuevo_texto):
        self.verificar_autor(usuario_id, "editar")
        self.texto = validar_texto(nuevo_texto, "El texto de la publicación", MAX_TEXTO)

    def clave_orden(self):
        if self.id.isdigit():
            return (self.fecha, int(self.id))
        return (self.fecha, 0)

    def a_vista(self, autor, likes=0, comentarios=0):
        return {
            "id": self.id,
            "autor": autor,
            "texto": self.texto,
            "fecha": self.fecha,
            "likes": likes,
            "comentarios": comentarios
        }

    def a_registro(self):
        return {
            "id": self.id,
            "usuario_id": self.usuario_id,
            "texto": self.texto,
            "fecha": self.fecha
        }

    @classmethod
    def desde_registro(cls, registro):
        return cls(registro["id"], registro["usuario_id"], registro["texto"], registro["fecha"])


class Comentario:
    def __init__(self, id_comentario, publicacion_id, usuario_id, texto, fecha):
        self.id = str(id_comentario)
        self.publicacion_id = str(publicacion_id)
        self.usuario_id = str(usuario_id)
        self.texto = validar_texto(texto, "El comentario", MAX_TEXTO)
        self.fecha = fecha

    def a_vista(self, autor):
        return {"autor": autor, "texto": self.texto, "fecha": self.fecha}

    def a_registro(self):
        return {
            "id": self.id,
            "publicacion_id": self.publicacion_id,
            "usuario_id": self.usuario_id,
            "texto": self.texto,
            "fecha": self.fecha
        }

    @classmethod
    def desde_registro(cls, registro):
        return cls(
            registro["id"],
            registro["publicacion_id"],
            registro["usuario_id"],
            registro["texto"],
            registro["fecha"]
        )


class Interaccion:
    def __init__(self, id_interaccion, usuario_id, tipo, objetivo_id, fecha):
        if tipo != TIPO_LIKE and tipo != TIPO_SEGUIR:
            raise ValueError("Tipo de interacción no válido.")

        self.id = str(id_interaccion)
        self.usuario_id = str(usuario_id)
        self.tipo = tipo
        self.objetivo_id = str(objetivo_id)
        self.fecha = fecha

        if tipo == TIPO_SEGUIR and self.usuario_id == self.objetivo_id:
            raise ValueError("No puedes seguirte a ti mismo.")

    def es_like(self):
        return self.tipo == TIPO_LIKE

    def es_seguimiento(self):
        return self.tipo == TIPO_SEGUIR

    def coincide(self, usuario_id, tipo, objetivo_id):
        return (self.usuario_id == str(usuario_id)
                and self.tipo == tipo
                and self.objetivo_id == str(objetivo_id))

    def a_registro(self):
        return {
            "id": self.id,
            "usuario_id": self.usuario_id,
            "tipo": self.tipo,
            "objetivo_id": self.objetivo_id,
            "fecha": self.fecha
        }

    @classmethod
    def desde_registro(cls, registro):
        return cls(
            registro["id"],
            registro["usuario_id"],
            registro["tipo"],
            registro["objetivo_id"],
            registro["fecha"]
        )
