from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, String, Integer, Float
from sqlalchemy.orm import declarative_base, sessionmaker
import jwt

# CONFIG
SECRET = "plastock123"

# DB
engine = create_engine("sqlite:///plastock.db")
Session = sessionmaker(bind=engine)
Base = declarative_base()

# MODELOS
class UsuarioDB(Base):
    __tablename__ = "usuarios"
    username = Column(String, primary_key=True)
    password = Column(String)
    rol = Column(String)

class ProductoDB(Base):
    __tablename__ = "productos"
    codigo = Column(String, primary_key=True)
    nombre = Column(String)
    precio = Column(Float)
    cantidad = Column(Integer)
    distribuidor = Column(String)

Base.metadata.create_all(engine)

app = FastAPI()

# SCHEMAS
class Usuario(BaseModel):
    username: str
    password: str

class Producto(BaseModel):
    codigo: str
    nombre: str
    precio: float
    cantidad: int
    distribuidor: str

# CREAR USUARIO ADMIN SI NO EXISTE
db = Session()
if not db.query(UsuarioDB).filter_by(username="admin").first():
    db.add(UsuarioDB(username="admin", password="1234", rol="admin"))
    db.commit()

# AUTH
def verificar_token(token: str):
    try:
        return jwt.decode(token, SECRET, algorithms=["HS256"])
    except:
        raise HTTPException(status_code=401, detail="Token inválido")

# LOGIN
@app.post("/login")
def login(user: Usuario):
    db = Session()
    u = db.query(UsuarioDB).filter_by(username=user.username, password=user.password).first()
    if not u:
        raise HTTPException(status_code=401, detail="Credenciales inválidas")

    token = jwt.encode({"user": u.username}, SECRET, algorithm="HS256")
    return {"token": token}

# PRODUCTOS PROTEGIDOS
@app.get("/productos")
def productos(token: str):
    verificar_token(token)
    db = Session()
    return db.query(ProductoDB).all()

@app.post("/productos")
def agregar(p: Producto, token: str):
    verificar_token(token)
    db = Session()
    db.add(ProductoDB(**p.dict()))
    db.commit()
    return {"ok": True}

@app.post("/entrada/{codigo}/{cantidad}")
def entrada(codigo: str, cantidad: int, token: str):
    verificar_token(token)
    db = Session()
    p = db.query(ProductoDB).filter_by(codigo=codigo).first()
    if p:
        p.cantidad += cantidad
        db.commit()
    return {"ok": True}

@app.post("/salida/{codigo}/{cantidad}")
def salida(codigo: str, cantidad: int, token: str):
    verificar_token(token)
    db = Session()
    p = db.query(ProductoDB).filter_by(codigo=codigo).first()
    if p:
        p.cantidad -= cantidad
        if p.cantidad < 0:
            p.cantidad = 0
        db.commit()
    return {"ok": True}