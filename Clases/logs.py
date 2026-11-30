
import logging
import os

RUTA_LOG = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "registro.txt"
)

logging.basicConfig(
    filename=RUTA_LOG,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8",
    filemode="a",
    force=True
)

logger = logging.getLogger("SoftwareFJ")


def registrar_evento(mensaje):
    logger.info(mensaje)


def registrar_advertencia(mensaje):
    logger.warning(mensaje)


def registrar_error(mensaje):
    logger.error(mensaje)
