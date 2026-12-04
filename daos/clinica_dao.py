from daos.dao import DAO
from models.clinica import Clinica


class ClinicaDAO(DAO):
    def __init__(self):
        super().__init__("dados/clinicas.pkl")

    def proximo_codigo(self) -> int:
        clinicas = self.get_all()
        if not clinicas:
            return 1
        return max(c.codigo for c in clinicas) + 1

    def add(self, clinica: Clinica):
        if isinstance(clinica, Clinica):
            if clinica.codigo is None:
                clinica.codigo = self.proximo_codigo()
            super().add(clinica.codigo, clinica)

    def update(self, clinica: Clinica):
        if isinstance(clinica, Clinica) and isinstance(clinica.codigo, int):
            super().update(clinica.codigo, clinica)

    def get(self, codigo: int):
        if isinstance(codigo, int):
            return super().get(codigo)
        return None

    def remove(self, codigo: int):
        if isinstance(codigo, int):
            super().remove(codigo)