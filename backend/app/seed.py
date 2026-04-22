from sqlalchemy.orm import Session
from .database import SessionLocal, engine, Base
from . import models, auth

def seed_db():
    print("Iniciando creación de tablas y población de datos...")
    # Crear tablas
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # 1. Crear usuario admin si no existe
        admin_email = "admin@tienda.com"
        db_admin = db.query(models.Usuario).filter(models.Usuario.email == admin_email).first()
        if not db_admin:
            db_admin = models.Usuario(
                email=admin_email,
                password_hash=auth.get_password_hash("admin123"),
                nombre="Administrador",
                rol=models.UserRole.admin
            )
            db.add(db_admin)
            print(f"Usuario admin creado: {admin_email} / password: admin123")
        else:
            print("El usuario admin ya existe.")

        # 2. Crear productos de ejemplo si no hay ninguno
        if db.query(models.Producto).count() == 0:
            productos = [
                models.Producto(
                    nombre="Laptop Gamer", 
                    descripcion="Ryzen 9, 32GB RAM, RTX 3080", 
                    precio=1500.0, 
                    stock=10, 
                    categoria="Electrónica",
                    imagen_url="https://images.unsplash.com/photo-1603302576837-37561b2e2302?w=500"
                ),
                models.Producto(
                    nombre="Mouse Inalámbrico", 
                    descripcion="Ergonómico, 16000 DPI", 
                    precio=50.0, 
                    stock=50, 
                    categoria="Accesorios",
                    imagen_url="https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=500"
                ),
                models.Producto(
                    nombre="Teclado Mecánico", 
                    descripcion="RGB, Switches Blue", 
                    precio=80.0, 
                    stock=30, 
                    categoria="Accesorios",
                    imagen_url="https://images.unsplash.com/photo-1511467687858-23d96c32e4ae?w=500"
                ),
                models.Producto(
                    nombre="Monitor 4K", 
                    descripcion="27 pulgadas, 144Hz", 
                    precio=400.0, 
                    stock=15, 
                    categoria="Electrónica",
                    imagen_url="https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?w=500"
                ),
                models.Producto(
                    nombre="Silla Ergonómica", 
                    descripcion="Cuero sintético, reclinable", 
                    precio=250.0, 
                    stock=20, 
                    categoria="Muebles",
                    imagen_url="https://images.unsplash.com/photo-1592078615290-033ee584e267?w=500"
                ),
            ]
            db.add_all(productos)
            print(f"{len(productos)} productos de prueba creados.")
        else:
            print("Ya existen productos en la base de datos.")

        db.commit()
        print("¡Proceso completado con éxito!")
    except Exception as e:
        print(f"Error al poblar la base de datos: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_db()
