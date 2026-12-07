from fastapi import FastAPI, Form
from pydantic import BaseModel, EmailStr
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime

# 1. Inicializamos el servidor
app = FastAPI()

# 2. Configuración de CORS para autorizar la conexión desde el frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permite que cualquier puerto (como el 63342) se conecte
    allow_credentials=True,
    allow_methods=["*"],  # Permite métodos GET, POST y DELETE
    allow_headers=["*"],
)
# 2. Nuestra base de datos simulada con sellos de tiempo
database = {
    "diego@empresa.com": {
        "password": "secreto123",
        "nombre": "Diego Gutierrez",
        "rol": "admin",
        "ultimo_acceso": None
    },
    "invitado@gmail.com": {
        "password": "1234",
        "nombre": "Usuario Invitado",
        "rol": "estandar",
        "ultimo_acceso": None
    }
}

# 3.1 Validar las credenciales
class CredencialesLogin(BaseModel):
    correo: EmailStr
    password: str


# 3.2 Registrar Usuario
class NuevoUsuario(BaseModel):
    correo: EmailStr
    password: str
    nombre: str

# 4. Endpoint POST /login
@app.post("/login")
def iniciar_sesion(datos: CredencialesLogin = Form(...)):
    try:
        usuario_encontrado = database[datos.correo]
    except KeyError:
        return {"error": "Credenciales Inválidas"}

    if datos.password != usuario_encontrado["password"]:
        return {"error": "Credenciales inválidas"}

    tiempo_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    usuario_encontrado["ultimo_acceso"] = tiempo_actual

    nivel_acceso = ""
    match usuario_encontrado["rol"]:
        case "admin":
            nivel_acceso = "Control total del sistema"
        case "estandar":
            nivel_acceso = "Acceso estandar de usuario"
        case _:
            nivel_acceso = "Acceso invitado"

    return {
        "mensaje": f"Bienvenido, {usuario_encontrado['nombre']}",
        "rol": usuario_encontrado["rol"],
        "permiso": nivel_acceso,
        "ultimo_acceso": tiempo_actual
    }

# endpoint POST /register
@app.post("/registro")
def registrar_usuario(datos: NuevoUsuario = Form(...)):
    if datos.correo in database:
        return {"error": "Este identificador ya esta en uso."}



# 5. Endpoint GET /usuarios
@app.get("/usuarios")
def listar_usuarios():
    lista_usuarios = []
    for correo, datos_usuario in database.items():
        usuario_publico = {
            "correo": correo,
            "nombre": datos_usuario["nombre"],
            "rol": datos_usuario["rol"],
            "ultimo_acceso": datos_usuario["ultimo_acceso"]
        }
        lista_usuarios.append(usuario_publico)

    return lista_usuarios

@app.delete("/usuarios/{correo}")
def eliminar_ususario(correo: EmailStr):
    if correo in database:
        del database[correo]
        return{"mensaje": f"El usuario con correo {correo} ha sido eiminado con exito."}
    return {"error": "El usuario no existe en la base de datos"}

