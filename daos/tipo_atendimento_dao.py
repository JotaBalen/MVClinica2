from daos.dao import DAO
from models.atendimento import TipoAtendimento


class TipoAtendimentoDAO(DAO):
    def __init__(self):
        super().__init__("dados/tipos_atendimento.pkl")

    def proximo_codigo(self) -> int:
        tipos = self.get_all()
        if not tipos:
            return 1
        return max(t.codigo for t in tipos) + 1

    def add(self, tipo: TipoAtendimento):
        if isinstance(tipo, TipoAtendimento):
            if tipo.codigo is None:
                tipo.codigo = self.proximo_codigo()
            super().add(tipo.codigo, tipo)

    def update(self, tipo: TipoAtendimento):
        if isinstance(tipo, TipoAtendimento) and isinstance(tipo.codigo, int):
            super().update(tipo.codigo, tipo)

    def get(self, codigo: int):
        if isinstance(codigo, int):
            return super().get(codigo)
        return None

    def remove(self, codigo: int):
        if isinstance(codigo, int):
            super().remove(codigo)