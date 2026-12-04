class IdadeInvalidaException(Exception):
    def __init__(self):
        super().__init__("O paciente deve ter 18 anos ou mais para realizar o atendimento.")


class HorarioInvalidoException(Exception):
    def __init__(self, msg="O horário do atendimento é inválido ou está fora do funcionamento da clínica."):
        super().__init__(msg)


class DataPagamentoInvalidaException(Exception):
    def __init__(self):
        super().__init__("A data do pagamento não pode ser posterior à data do atendimento.")


class ValorPagamentoInvalidoException(Exception):
    def __init__(self, msg="O valor do pagamento deve ser maior que zero e não pode ultrapassar o saldo restante."):
        super().__init__(msg)


class ObjetoNaoEncontradoException(Exception):
    def __init__(self, objeto: str):
        super().__init__(f"{objeto} não encontrado(a) no sistema.")


class CpfInalteravelException(Exception):
    def __init__(self):
        super().__init__("O CPF é um identificador único e não pode ser alterado.")


class CpfDuplicadoException(Exception):
    def __init__(self, tipo="registro"):
        super().__init__(f"Já existe um {tipo} cadastrado com este CPF.")


class CpfInvalidoException(Exception):
    def __init__(self):
        super().__init__("CPF inválido. Informe exatamente 11 dígitos numéricos.")


class CampoObrigatorioException(Exception):
    def __init__(self, campo: str):
        super().__init__(f"O campo '{campo}' é obrigatório.")


class EntidadeEmUsoException(Exception):
    def __init__(self, entidade: str):
        super().__init__(f"Não é possível excluir: {entidade} está vinculado(a) a atendimentos registrados.")