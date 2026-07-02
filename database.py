import pymongo
import sys


def conectar_bd():
    """Establece la conexión con MongoDB"""
    try:
        client = pymongo.MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=1000)
        client.admin.command('ping')  # Verificamos que el servidor responda
        db = client["test"]
        return client, db

    except Exception as e:
        print(f"Error al conectar con MongoDB. \nDetalles: {e}")
        sys.exit()


def cerrar_bd(client):
    """Cierra la conexión con MongoDB."""
    client.close()
