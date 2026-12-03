import psycopg2
from psycopg2.extras import RealDictCursor
from database import obtener_conexion

def obtener_productos_filtrados(categoria_id=None, limit=None):
    conexion = obtener_conexion()
    try:
        cursor = conexion.cursor(cursor_factory=RealDictCursor)
        query = ("SELECT p.*, c.nombre_categoria "
        "FROM producto p "
        "LEFT JOIN categoria c "
        "ON p.categoria_id_categoria = c.id_categoria")
        parametros = []
        if categoria_id is not None:
            query +=" WHERE p.categoria_id_categoria = %s"
            parametros.append(categoria_id)
        query += " ORDER BY p.id_producto DESC"
        if limit is not None:
            query+= " LIMIT %s"
            parametros.append(limit)
        cursor.execute(query, tuple(parametros))
        productos = cursor.fetchall()
        cursor.close()
        return productos
    finally:
        conexion.close()

def obtener_productos_con_categoria():
    """Consulta la lista de productos unida a su categoría (para panel admin)."""
    conexion = obtener_conexion()
    try:
        cursor = conexion.cursor(cursor_factory=RealDictCursor)
        cursor.execute("""
            SELECT p.id_producto, p.nombre, p.precio, p.stock, p.imagen, p.descripcion,
                   p.categoria_id_categoria, c.nombre_categoria
            FROM producto p
            INNER JOIN categoria c ON p.categoria_id_categoria = c.id_categoria
        """)
        productos = cursor.fetchall()
        cursor.close()
        return productos
    finally:
        conexion.close()

def obtener_producto_por_id(id_producto):
    conexion = obtener_conexion()
    try:
        cursor = conexion.cursor(cursor_factory=RealDictCursor) 
        cursor.execute(
            "SELECT id_producto, nombre, precio, stock, imagen, descripcion, categoria_id_categoria FROM producto WHERE id_producto = %s", 
            (id_producto,) 
        )
        producto = cursor.fetchone()
        cursor.close()
        return producto
    finally:
        conexion.close()
        
        


def crear_producto(nombre, precio, stock, nombre_imagen, categoria, descripcion):
    """Inserta un nuevo producto en la base de datos."""
    conexion = obtener_conexion()
    try:
        cursor = conexion.cursor()
        cursor.execute(
            """INSERT INTO producto (nombre, precio, stock, imagen, categoria_id_categoria, descripcion)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (nombre, precio, stock, nombre_imagen, categoria, descripcion)
        )
        conexion.commit()
        cursor.close()
    except Exception as err:
        conexion.rollback()
        raise err
    finally:
        conexion.close()


def eliminar_producto_por_id(id_producto):
    """Elimina un producto mediante su ID."""
    conexion = obtener_conexion()
    try:
        cursor = conexion.cursor()
        cursor.execute("DELETE FROM producto WHERE id_producto = %s", 
                       (id_producto,)
                       )
        conexion.commit()
        cursor.close()
    except Exception as err:
        conexion.rollback()
        raise err
    finally:
        conexion.close()


def modificar_producto_por_id(nombre, precio, stock, imagen, categoria_id_categoria, descripcion, id_producto):
    conexion = obtener_conexion()  
    try:
        cursor = conexion.cursor()  
        cursor.execute(
            """UPDATE producto 
               SET nombre = %s, precio = %s, stock = %s, imagen = %s, categoria_id_categoria = %s, descripcion = %s 
               WHERE id_producto = %s""",
            (nombre, precio, stock, imagen, categoria_id_categoria, descripcion, id_producto)
        )
        conexion.commit()
        cursor.close()
    except Exception as err:
        conexion.rollback()
        raise err
    finally:
        conexion.close()
