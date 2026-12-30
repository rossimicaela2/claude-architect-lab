# Datos FICTICIOS de cuentas. Nada de esto es real ni sale de ningun sistema.
# Vive en memoria: si reinicias el servidor, vuelve a este estado.

CUENTAS = {
    "ACC-1001": {
        "id": "ACC-1001",
        "nombre": "Laura Gomez",
        "email": "laura.gomez@ejemplo.com",
        "telefono": "+54 9 249 ***-**12",
        "estado": "activa",
        "verificacion_2fa": "sms",
        "intentos_fallidos": 4,
        "sesiones": [
            {"id": "S-1", "dispositivo": "iPhone 13", "ciudad": "Tandil", "ultima_actividad": "2026-12-20 09:14"},
            {"id": "S-2", "dispositivo": "Chrome en Windows", "ciudad": "Tandil", "ultima_actividad": "2026-12-29 18:02"},
        ],
    },
    "ACC-1002": {
        "id": "ACC-1002",
        "nombre": "Martin Sosa",
        "email": "martin.sosa@ejemplo.com",
        "telefono": "+54 9 11 ***-**48",
        "estado": "bloqueada",
        "verificacion_2fa": "app",
        "intentos_fallidos": 10,
        "sesiones": [
            {"id": "S-3", "dispositivo": "Pixel 8", "ciudad": "Buenos Aires", "ultima_actividad": "2026-12-28 22:40"},
            {"id": "S-4", "dispositivo": "Firefox en Linux", "ciudad": "Oslo", "ultima_actividad": "2026-12-29 03:11"},
        ],
    },
    "ACC-1003": {
        "id": "ACC-1003",
        "nombre": "Sofia Ibarra",
        "email": "sofia.ibarra@ejemplo.com",
        "telefono": "+54 9 223 ***-**07",
        "estado": "activa",
        "verificacion_2fa": "email",
        "intentos_fallidos": 0,
        "sesiones": [
            {"id": "S-5", "dispositivo": "iPad Air", "ciudad": "Mar del Plata", "ultima_actividad": "2026-12-30 08:30"},
        ],
    },
}

POLITICA_RECUPERACION = """\
POLITICA DE RECUPERACION DE CUENTAS (ficticia)

1. Nunca cambiar el telefono ni el email de una cuenta desde el chat:
   eso lo hace un humano del equipo de seguridad, con validacion de identidad.
2. Con 5 o mas intentos fallidos, la cuenta se considera en riesgo.
3. Si hay una sesion desde una ciudad que el usuario no reconoce,
   se puede cerrar esa sesion (con confirmacion) y hay que escalar a seguridad.
4. Reenviar el codigo de verificacion esta permitido, como maximo una vez por
   conversacion, y solo por un canal que la cuenta ya tenga registrado.
5. Una cuenta bloqueada no se desbloquea desde el chat: se escala a un humano.
"""
