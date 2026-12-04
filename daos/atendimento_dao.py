from daos.dao import DAO
from models.atendimento import Atendimento


class AtendimentoDAO(DAO):
    def __init__(self):
        super().__init__("dados/atendimentos.pkl")

    def proximo_codigo(self) -> int:
        atendimentos = self.get_all()
        if not atendimentos:
            return 1
        return max(a.codigo for a in atendimentos) + 1

    def add(self, atendimento: Atendimento):
        if isinstance(atendimento, Atendimento):
            if atendimento.codigo is None:
                atendimento.codigo = self.proximo_codigo()
            super().add(atendimento.codigo, atendimento)

    def update(self, atendimento: Atendimento):
        if isinstance(atendimento, Atendimento) and isinstance(atendimento.codigo, int):
            super().update(atendimento.codigo, atendimento)

    def get(self, codigo: int):
        if isinstance(codigo, int):
            return super().get(codigo)
        return None

    def remove(self, codigo: int):
        if isinstance(codigo, int):
            super().remove(codigo)