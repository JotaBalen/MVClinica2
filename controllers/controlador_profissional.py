from models.pessoa import Profissional
from daos.profissional_dao import ProfissionalDAO
from views.tela_profissional import TelaProfissional
from exceptions.excecoes_clinica import (
    CpfDuplicadoException, CpfInvalidoException, CampoObrigatorioException, EntidadeEmUsoException
)


class ControladorProfissional:
    def __init__(self, controlador_principal):
        self.__controlador_principal = controlador_principal
        self.__profissional_dao = ProfissionalDAO()
        self.__tela_profissional = TelaProfissional()

    @property
    def profissionais(self):
        return self.__profissional_dao.get_all()

    def buscar_por_cpf(self, cpf: str):
        return self.__profissional_dao.get(cpf)

    def abrir_tela(self):
        while True:
            linhas = [
                [p.cpf, p.nome, p.celular, p.especialidade, p.registro_profissional]
                for p in self.profissionais
            ]
            acao, cpf = self.__tela_profissional.abrir_tela(linhas)

            if acao == "voltar":
                break
            elif acao == "incluir":
                self.incluir()
            elif acao == "alterar":
                self.alterar(cpf)
            elif acao == "excluir":
                self.excluir(cpf)

    def incluir(self):
        dados = self.__tela_profissional.pegar_dados_profissional()
        if not dados:
            return

        try:
            nome = dados["nome"].strip()
            cpf = dados["cpf"].strip()
            celular = dados["celular"].strip()
            especialidade = dados["especialidade"].strip()
            registro = dados["registro"].strip()

            if not nome:
                raise CampoObrigatorioException("Nome")
            if not cpf.isdigit() or len(cpf) != 11:
                raise CpfInvalidoException()
            if self.buscar_por_cpf(cpf):
                raise CpfDuplicadoException("profissional")
            if not celular:
                raise CampoObrigatorioException("Celular")
            if not especialidade:
                raise CampoObrigatorioException("Especialidade")
            if not registro:
                raise CampoObrigatorioException("Registro Profissional")

            profissional = Profissional(nome, celular, cpf, especialidade, registro)
            self.__profissional_dao.add(profissional)
            self.__tela_profissional.mostrar_mensagem("Profissional cadastrado com sucesso!")

        except (CampoObrigatorioException, CpfInvalidoException, CpfDuplicadoException) as e:
            self.__tela_profissional.mostrar_mensagem(str(e))

    def alterar(self, cpf: str):
        if not cpf:
            self.__tela_profissional.mostrar_mensagem("Selecione um profissional na tabela para alterar.")
            return

        profissional = self.buscar_por_cpf(cpf)
        if not profissional:
            return

        dados_atuais = {
            "nome": profissional.nome,
            "cpf": profissional.cpf,
            "celular": profissional.celular,
            "especialidade": profissional.especialidade,
            "registro": profissional.registro_profissional
        }
        dados = self.__tela_profissional.pegar_dados_profissional(dados_atuais)
        if not dados:
            return

        try:
            nome = dados["nome"].strip()
            celular = dados["celular"].strip()
            especialidade = dados["especialidade"].strip()
            registro = dados["registro"].strip()

            if not nome:
                raise CampoObrigatorioException("Nome")
            if not celular:
                raise CampoObrigatorioException("Celular")
            if not especialidade:
                raise CampoObrigatorioException("Especialidade")
            if not registro:
                raise CampoObrigatorioException("Registro Profissional")

            profissional.nome = nome
            profissional.celular = celular
            profissional.especialidade = especialidade
            profissional.registro_profissional = registro
            self.__profissional_dao.update(profissional)
            self.__controlador_principal.ctrl_atendimento.sincronizar_entidades()
            self.__tela_profissional.mostrar_mensagem("Profissional alterado com sucesso!")

        except CampoObrigatorioException as e:
            self.__tela_profissional.mostrar_mensagem(str(e))

    def excluir(self, cpf: str):
        if not cpf:
            self.__tela_profissional.mostrar_mensagem("Selecione um profissional na tabela para excluir.")
            return

        profissional = self.buscar_por_cpf(cpf)
        if not profissional:
            return

        try:
            if self.__controlador_principal.ctrl_atendimento.profissional_em_uso(cpf):
                raise EntidadeEmUsoException("este profissional")

            if self.__tela_profissional.confirmar_exclusao(profissional.nome):
                self.__profissional_dao.remove(cpf)
                self.__tela_profissional.mostrar_mensagem("Profissional excluído com sucesso!")
        except EntidadeEmUsoException as e:
            self.__tela_profissional.mostrar_mensagem(str(e))