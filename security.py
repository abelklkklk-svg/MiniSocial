import hashlib
import secrets


ALGORITMO = "sha256"
ITERACIONES = 600_000
BYTES_SALT = 16
LONGITUD_MINIMA = 8


def generar_salt():
    return secrets.token_hex(BYTES_SALT)


def hashear_contrasena(contrasena, salt):
    contrasena_bytes = contrasena.encode("utf-8")
    salt_bytes = bytes.fromhex(salt)
    hash_bytes = hashlib.pbkdf2_hmac(ALGORITMO, contrasena_bytes, salt_bytes, ITERACIONES)
    return hash_bytes.hex()


def verificar_contrasena(contrasena, salt, hash_guardado):
    hash_calculado = hashear_contrasena(contrasena, salt)
    return secrets.compare_digest(hash_calculado, hash_guardado)


def validar_contrasena(contrasena):
    if len(contrasena) < LONGITUD_MINIMA:
        raise ValueError(f"La contraseña debe tener al menos {LONGITUD_MINIMA} caracteres.")

    tiene_letra = any(caracter.isalpha() for caracter in contrasena)
    tiene_numero = any(caracter.isdigit() for caracter in contrasena)

    if not tiene_letra or not tiene_numero:
        raise ValueError("La contraseña debe contener al menos una letra y un número.")


if __name__ == "__main__":
    contrasena = "MiClave123"
    print(f"Contraseña de prueba: {contrasena}\n")

    salt_1 = generar_salt()
    salt_2 = generar_salt()
    hash_1 = hashear_contrasena(contrasena, salt_1)
    hash_2 = hashear_contrasena(contrasena, salt_2)
    print("Usuario 1 -> salt:", salt_1)
    print("             hash:", hash_1)
    print("Usuario 2 -> salt:", salt_2)
    print("             hash:", hash_2)
    print("¿Los hashes son iguales?", hash_1 == hash_2)

    print("\nVerificar 'MiClave123':", verificar_contrasena("MiClave123", salt_1, hash_1))
    print("Verificar 'miclave123':", verificar_contrasena("miclave123", salt_1, hash_1))

    print()
    for prueba in ("abc", "solamenteletras", "MiClave123"):
        try:
            validar_contrasena(prueba)
            print(f"'{prueba}': válida")
        except ValueError as error:
            print(f"'{prueba}': {error}")