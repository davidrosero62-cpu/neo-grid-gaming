# ==============================================================================
# RUTAS DE GESTIÓN DE PRODUCTOS Y CATÁLOGO (Solo HTTP)
# ==============================================================================

from flask import Blueprint, current_app, jsonify, request


# Servicios y Helpers
from services.productos_service import (
    listar_productos,
    obtener_productos_con_categoria_servicio,
    agregar_producto_servicio,
    eliminar_producto_por_id_servicio,
    actualizar_producto_servicio,
)
from utils.auth_helpers import obtener_usuario_desde_token

productos_bp = Blueprint('productos', __name__)


@productos_bp.route("/", methods=["GET"])
def index():
    """Ruta del catálogo general público."""
    try:
        productos = listar_productos()
        return jsonify(productos), 200
    except Exception:
        return jsonify({"error": "Error al conectar con la base de datos"}), 500


@productos_bp.route("/api/productos", methods=["GET"])
def api_productos():
    """Obtiene la lista de productos con detalle de categoría (Requiere rol Admin)."""
    usuario = obtener_usuario_desde_token()
    if not usuario or usuario.get("rol") != "admin":
        return jsonify({"error": "Acceso denegado: Se requieren permisos de administrador"}), 403

    try:
        productos = obtener_productos_con_categoria_servicio()
        return jsonify( productos), 200
    except Exception as e:
        return jsonify({"error": f"Error al obtener los productos: {str(e)}"}), 500


@productos_bp.route("/api/productos", methods=["POST"])
def api_agregar_productos():
    """Registra un nuevo producto en la base de datos y guarda su imagen (Solo Admin)."""
    usuario = obtener_usuario_desde_token()
    if not usuario or usuario.get("rol") != "admin":
        return jsonify({"error": "Acceso denegado: Se requieren permisos de administrador"}), 403

    datos = {
        "nombre": request.form.get("nombre"),
        "precio": request.form.get("precio"),
        "stock": request.form.get("stock"),
        "categoria_id": request.form.get("categoria_id"),
        "descripcion": request.form.get("descripcion",""),
    }

    imagen = request.files.get("imagen")

    try:
        agregar_producto_servicio(
            datos=datos,
            imagen=imagen,
            upload_folder=current_app.config["UPLOAD_FOLDER"])
        return jsonify({"mensaje": "Producto creado con éxito"}), 201

    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as err:
        print("Error al crear el producto", err)
        return jsonify({"error": "Error interno al crear el producto"}), 500



@productos_bp.route("/api/productos/<int:id>", methods=["DELETE"])
def api_eliminar_producto(id):
    """Elimina un producto mediante su ID (Solo Admin)."""
    usuario = obtener_usuario_desde_token()
    if not usuario or usuario.get("rol") != "admin":
        return jsonify({"error": "Acceso denegado: Se requieren permisos de administrador"}), 403

    try:
        eliminar_producto_por_id_servicio(id)
        return jsonify({"mensaje": "Producto eliminado"}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except LookupError as e:
        return jsonify({"error": str(e)}), 404
    except Exception:
        return jsonify({"error": "Error al eliminar producto"}), 500


@productos_bp.route("/api/productos/<int:id_producto>", methods=["PUT"])
def api_modificar_producto(id_producto):
    usuario = obtener_usuario_desde_token()
    if not usuario or usuario.get("rol") != "admin":
        return jsonify ({"error": "Acceso denegado: Se requieren permisos de administrador"}), 403

    datos = {
        "nombre": request.form.get("nombre"),
        "precio": request.form.get("precio"),
        "stock": request.form.get("stock"),
        "categoria_id": request.form.get("categoria_id"),
        "descripcion": request.form.get("descripcion"),
    }
    imagen = request.files.get("imagen")

    try:
        actualizar_producto_servicio(
            id_producto=id_producto,
            datos=datos,
            imagen=imagen,
            upload_folder=current_app.config["UPLOAD_FOLDER"])
        return jsonify({"mensaje": "Producto modificado con éxito"}), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except LookupError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as err:
        print("Error al modificar producto", err)
        return jsonify({"error": "Error al modificar el producto"}), 500


# funcion para calcular el total del carrito
