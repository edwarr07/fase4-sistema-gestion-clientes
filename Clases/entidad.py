from abc import ABC, abstractmethod


class EntidadSistema(ABC):

    @abstractmethod
    def validar(self):
        """Valida la información de la entidad."""
        pass