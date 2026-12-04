from datetime import date, time
from models.pessoa import Paciente, Profissional
from models.clinica import Clinica
from models.pagamento import Pagamento


class TipoAtendimento:
    def __init__(self, nome: str, codigo: int = None):
        self.__codigo = codigo
        self.__nome = nome

    @property
    def codigo(self):
        return self.__codigo

    @codigo.setter
    def codigo(self, codigo: int):
        self.__codigo = codigo

    @property
    def nome(self):
        return self.__nome

    @nome.setter
    def nome(self, nome: str):
        self.__nome = nome

    def __eq__(self, other):
        return isinstance(other, TipoAtendimento) and self.__codigo == other.codigo


class Procedimento:
    def __init__(self, descricao: str, custo: float, profissional_responsavel: Profissional):
        self.__descricao = descricao
        self.__custo = custo
        self.__profissional_responsavel = profissional_responsavel

    @property
    def custo(self):
        return self.__custo

    @property
    def descricao(self):
        return self.__descricao

    @property
    def profissional_responsavel(self):
        return self.__profissional_responsavel

    @profissional_responsavel.setter
    def profissional_responsavel(self, profissional: Profissional):
        self.__profissional_responsavel = profissional


class Atendimento:
    def __init__(self, data_atend: date, horario_inicio: time, horario_fim: time, valor_base: float,
                 paciente: Paciente, profissional: Profissional, clinica: Clinica, tipo: TipoAtendimento,
                 codigo: int = None):
        self.__codigo = codigo
        self.__data_atend = data_atend
        self.__horario_inicio = horario_inicio
        self.__horario_fim = horario_fim
        self.__valor_base = valor_base
        self.__paciente = paciente
        self.__profissional = profissional
        self.__clinica = clinica
        self.__tipo = tipo
        self.__procedimentos = []
        self.__pagamentos = []

    @property
    def codigo(self):
        return self.__codigo

    @codigo.setter
    def codigo(self, codigo: int):
        self.__codigo = codigo

    @property
    def data_atend(self):
        return self.__data_atend

    @data_atend.setter
    def data_atend(self, data: date):
        self.__data_atend = data

    @property
    def horario_inicio(self):
        return self.__horario_inicio

    @horario_inicio.setter
    def horario_inicio(self, hora: time):
        self.__horario_inicio = hora

    @property
    def horario_fim(self):
        return self.__horario_fim

    @horario_fim.setter
    def horario_fim(self, hora: time):
        self.__horario_fim = hora

    @property
    def valor_base(self):
        return self.__valor_base

    @valor_base.setter
    def valor_base(self, valor: float):
        self.__valor_base = valor

    @property
    def paciente(self):
        return self.__paciente

    @paciente.setter
    def paciente(self, pac: Paciente):
        self.__paciente = pac

    @property
    def profissional(self):
        return self.__profissional

    @profissional.setter
    def profissional(self, prof: Profissional):
        self.__profissional = prof

    @property
    def clinica(self):
        return self.__clinica

    @clinica.setter
    def clinica(self, clinica: Clinica):
        self.__clinica = clinica

    @property
    def tipo(self):
        return self.__tipo

    @tipo.setter
    def tipo(self, tipo: TipoAtendimento):
        self.__tipo = tipo

    @property
    def procedimentos(self):
        return self.__procedimentos

    @property
    def pagamentos(self):
        return self.__pagamentos

    def adicionar_procedimento(self, proc: Procedimento):
        self.__procedimentos.append(proc)

    def remover_procedimento(self, indice: int):
        if 0 <= indice < len(self.__procedimentos):
            self.__procedimentos.pop(indice)

    def registrar_pagamento(self, pag: Pagamento):
        self.__pagamentos.append(pag)

    def calcular_valor_total(self) -> float:
        total_procedimentos = sum(p.custo for p in self.__procedimentos)
        return self.__valor_base + total_procedimentos

    def calcular_total_pago(self) -> float:
        return sum(p.valor_pago for p in self.__pagamentos)

    def calcular_saldo_restante(self) -> float:
        return self.calcular_valor_total() - self.calcular_total_pago()

    def __eq__(self, other):
        return isinstance(other, Atendimento) and self.__codigo == other.codigo