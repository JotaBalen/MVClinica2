from datetime import datetime, date
from models.pessoa import Paciente
from daos.paciente_dao import PacienteDAO
from views.tela_paciente import TelaPaciente
from exceptions.excecoes_clinica import (
    CpfDuplicadoException, CpfInvalidoException, CampoObrigatorioException, EntidadeEmUsoException
)


class ControladorPaciente:
    def __init__(self, controlador_principal):
        self.__controlador_principal = controlador_principal
        self.__paciente_dao = PacienteDAO()
        self.__tela_paciente = TelaPaciente()

    @property
    def pacientes(self):
        return self.__paciente_dao.get_all()

    def buscar_por_cpf(self, cpf: str):
        return self.__paciente_dao.get(cpf)

    def abrir_tela(self):
        while True:
            linhas = [
                [p.cpf, p.nome, p.celular, p.data_nascimento.strftime("%d/%m/%Y"), p.calcular_idade()]
                for p in self.pacientes
            ]
            acao, cpf = self.__tela_paciente.abrir_tela(linhas)

            if acao == "voltar":
                break
            elif acao == "incluir":
                self.incluir()
            elif acao == "alterar":
                self.alterar(cpf)
            elif acao == "excluir":
                self.excluir(cpf)

    def incluir(self):
        dados = self.__tela_paciente.pegar_dados_paciente()
        if not dados:
            return

        try:
            nome = dados["nome"].strip()
            cpf = dados["cpf"].strip()
            celular = dados["celular"].strip()

            if not nome:
                raise CampoObrigatorioException("Nome")
            if not cpf.isdigit() or len(cpf) != 11:
                raise CpfInvalidoException()
            if self.buscar_por_cpf(cpf):
                raise CpfDuplicadoException("paciente")
            if not celular:
                raise CampoObrigatorioException("Celular")

            nascimento = datetime.strptime(dados["nascimento"].strip(), "%d/%m/%Y").date()
            if nascimento > date.today():
                raise ValueError("Data futura")

            paciente = Paciente(nome, celular, cpf, nascimento)
            self.__paciente_dao.add(paciente)
            self.__tela_paciente.mostrar_mensagem("Paciente cadastrado com sucesso!")

        except (CampoObrigatorioException, CpfInvalidoException, CpfDuplicadoException) as e:
            self.__tela_paciente.mostrar_mensagem(str(e))
        except ValueError:
            self.__tela_paciente.mostrar_mensagem("Data de nascimento inválida. Use o formato DD/MM/AAAA.")

    def alterar(self, cpf: str):
        if not cpf:
            self.__tela_paciente.mostrar_mensagem("Selecione um paciente na tabela para alterar.")
            return

        paciente = self.buscar_por_cpf(cpf)
        if not paciente:
            return

        dados_atuais = {
            "nome": paciente.nome,
            "cpf": paciente.cpf,
            "celular": paciente.celular,
            "nascimento": paciente.data_nascimento.strftime("%d/%m/%Y")
        }
        dados = self.__tela_paciente.pegar_dados_paciente(dados_atuais)
        if not dados:
            return

        try:
            nome = dados["nome"].strip()
            celular = dados["celular"].strip()
            if not nome:
                raise CampoObrigatorioException("Nome")
            if not celular:
                raise CampoObrigatorioException("Celular")

            nascimento = datetime.strptime(dados["nascimento"].strip(), "%d/%m/%Y").date()
            if nascimento > date.today():
                raise ValueError("Data futura")

            paciente.nome = nome
            paciente.celular = celular
            paciente.data_nascimento = nascimento
            self.__paciente_dao.update(paciente)
            self.__controlador_principal.ctrl_atendimento.sincronizar_entidades()
            self.__tela_paciente.mostrar_mensagem("Paciente alterado com sucesso!")

        except CampoObrigatorioException as e:
            self.__tela_paciente.mostrar_mensagem(str(e))
        except ValueError:
            self.__tela_paciente.mostrar_mensagem("Data de nascimento inválida. Use o formato DD/MM/AAAA.")

    def excluir(self, cpf: str):
        if not cpf:
            self.__tela_paciente.mostrar_mensagem("Selecione um paciente na tabela para excluir.")
            return

        paciente = self.buscar_por_cpf(cpf)
        if not paciente:
            return

        try:
            if self.__controlador_principal.ctrl_atendimento.paciente_em_uso(cpf):
                raise EntidadeEmUsoException("este paciente")

            if self.__tela_paciente.confirmar_exclusao(paciente.nome):
                self.__paciente_dao.remove(cpf)
                self.__tela_paciente.mostrar_mensagem("Paciente excluído com sucesso!")
        except EntidadeEmUsoException as e:
            self.__tela_paciente.mostrar_mensagem(str(e))