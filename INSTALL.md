0)Comandos paso a paso:
A- docker compose up -d --build
B- crear la bd
C- docker exec -it shopping-cart-system-backend-1 python -m app.seed

1. Conectar a la bd en postgres: localhost:5050 >> TiendaDB; postgres; shopping; user; password
2. Para ver la API backend: localhost:8000/docs >> Contiene swagger
3. Para Angular: localhost:4200/register
4. Para Streamlit: localhost:8501 >> admin@tienda.com y admin123

---

5. Instalar la libreria faltante em el backend: docker exec -it shopping-cart-system-backend-1 pip install email-validator
6. Ejeuctar la libreria q falta: docker exec -it shopping-cart-system-backend-1 pip install bcrypt==4.0.1
7. Ejecutar el seed que está em backend: docker exec -it shopping-cart-system-backend-1 python -m app.seed
8. Para actualizar Angular: docker compose up -d --build angular
9. Para actaulizar el backend: docker compose restart backend
