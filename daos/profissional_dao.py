from daos.dao import DAO
from models.pessoa import Profissional


class ProfissionalDAO(DAO):
    def __init__(self):
        super().__init__("dados/profissionais.pkl")

    def add(self, profissional: Profissional):
        if isinstance(profissional, Profissional) and isinstance(profissional.cpf, str):
            super().add(profissional.cpf, profissional)

    def update(self, profissional: Profissional):
        if isinstance(profissional, Profissional) and isinstance(profissional.cpf, str):
            super().update(profissional.cpf, profissional)

    def get(self, cpf: str):
        if isinstance(cpf, str):
            return super().get(cpf)
        return None

    def remove(self, cpf: str):
        if isinstance(cpf, str):
            super().remove(cpf)