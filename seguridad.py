import os
from cryptography.fernet import Fernet
from dotenv import load_dotenv  # lee el archivo .env
import numpy as np  

load_dotenv()

def fernet():
    "Se crea el objeto cifrado con la clave guardada en .env"
    return Fernet(os.environ["CLAVE_BIOMETRICA"].encode())

def cifrar_vector(vector):
    """Convierte el vector a float32, luego a bytes, y lo cifra."""
    return fernet().encrypt(vector.astype(np.float32).tobytes()) 

def descifrar_vector(datos):
    """ Recibe los bites cifrados y los vuelve a converir a vector"""
    noCifrado = fernet().decrypt(datos)
    return np.frombuffer(noCifrado, dtype=np.float32).reshape(1, -1)