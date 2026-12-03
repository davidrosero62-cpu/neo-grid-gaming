import os
from werkzeug.utils import secure_filename

from services.imagenes_service import es_imagen_valida, extension_permitida
from services.products_repository import (
    obtener_productos_filtrados,
    obtener_productos_con_categoria,
    obtener_producto_por_id,
    crear_producto,
    eliminar_producto_por_id,
    modificar_producto_por_id

)

def listar_productos (categoria_id=None, limit=None):
    if limit is not None and limit <= 0:
        raise ValueError("El limite debe ser mayor a 0")
    if categoria_id is not None and categoria_id <= 0:
        raise ValueError("El ID no es válido")
    return obtener_productos_filtrados(categoria_id, limit)


def actualizar_producto_servicio(id_producto, datos, imagen, upload_folder):
    if id_producto <=0:
        raise ValueError("El ID del producto no es válido")

    nombre = datos.get("nombre")
    if not nombre or not str(nombre).strip():
        raise ValueError("El nombre del producto no es válido")
    nombre = str(nombre).strip()
    
    try:
        if any(isinstance(datos.get(k), bool)for k in ("precio", "stock", "categoria_id")):
            raise ValueError()
        
        precio = float(datos["precio"])
        stock = int(datos["stock"])
        categoria_id = int(datos["categoria_id"])

        if precio < 0 or stock <0 or categoria_id <= 0:
            raise ValueError("Precio o Stock inválido")
    except (KeyError, TypeError, ValueError):
        raise ValueError("Precio, stock o categoria inválidos")

    producto_actual = obtener_producto_por_id(id_producto)
    if not producto_actual:
        raise LookupError("El producto no existe")

    nombre_imagen = producto_actual.get("imagen")

    if imagen and imagen.filename !="":
        if not extension_permitida(imagen.filename) or not es_imagen_valida(imagen):
            raise ValueError("El archivo no es una imagen valida")

        nombre_nuevo = secure_filename(imagen.filename)
        if nombre_nuevo == "":
            raise ValueError("Nombre del archivo no válido")

        imagen.save(os.path.join(upload_folder, nombre_nuevo))
        nombre_imagen = nombre_nuevo

    modificar_producto_por_id(
        nombre,
        precio,
        stock,
        nombre_imagen,
        categoria_id,
        (datos.get("descripcion",) or "").strip(),
        id_producto
    )

def agregar_producto_servicio(datos, imagen, upload_folder):
    if not datos.get("nombre") or not datos["nombre"].strip():
        raise ValueError("El nombre del producto es obligatorio")
    try:
        precio = float(datos["precio"])
        stock = int(datos["stock"])
        categoria_id = int(datos.get("categoria_id"))
        if precio < 0 or stock < 0 or categoria_id <= 0:
            raise ValueError("Precio, stock o categoria inválidos")
    except(TypeError, ValueError):
        raise ValueError("Precio, stock o categoria inválidos")

    nombre_imagen = "default.png"
    if imagen and imagen.filename != "":
        if not extension_permitida(imagen.filename) or not es_imagen_valida(imagen):
            raise ValueError("El archivo no es una imagen válida")
        nombre_nuevo = secure_filename(imagen.filename)
        if nombre_nuevo =="":
            raise ValueError("El nombre del archivo no es válido")
        imagen.save(os.path.join(upload_folder, nombre_nuevo))
        nombre_imagen = nombre_nuevo

    crear_producto(
        datos["nombre"].strip(),
        precio,
        stock,
        nombre_imagen,
        categoria_id,
        (datos.get("descripcion") or ""). strip()
    )

def eliminar_producto_por_id_servicio(id_producto):
    if id_producto <= 0:
        raise ValueError ("El ID del producto no es valido")

    producto = obtener_producto_por_id(id_producto)
    if not producto:
        raise LookupError("El producto no existe")
    
    return eliminar_producto_por_id(id_producto)

def obtener_productos_con_categoria_servicio():
    return obtener_productos_con_categoria()
    
