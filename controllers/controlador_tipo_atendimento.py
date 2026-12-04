from models.atendimento import TipoAtendimento
from daos.tipo_atendimento_dao import TipoAtendimentoDAO
from views.tela_tipo_atendimento import TelaTipoAtendimento
from exceptions.excecoes_clinica import CampoObrigatorioException, EntidadeEmUsoException


class ControladorTipoAtendimento:
    def __init__(self, controlador_principal):
        self.__controlador_principal = controlador_principal
        self.__tipo_dao = TipoAtendimentoDAO()
        self.__tela_tipo = TelaTipoAtendimento()

    @property
    def tipos(self):
        return self.__tipo_dao.get_all()

    def buscar_por_codigo(self, codigo: int):
        return self.__tipo_dao.get(codigo)

    def abrir_tela(self):
        while True:
            linhas = [[t.codigo, t.nome] for t in self.tipos]
            acao, codigo = self.__tela_tipo.abrir_tela(linhas)

            if acao == "voltar":
                break
            elif acao == "incluir":
                self.incluir()
            elif acao == "alterar":
                self.alterar(codigo)
            elif acao == "excluir":
                self.excluir(codigo)

    def incluir(self):
        nome = self.__tela_tipo.pegar_dados_tipo()
        if nome is None:
            return

        try:
            nome = nome.strip()
            if not nome:
                raise CampoObrigatorioException("Nome do Tipo")
            if any(t.nome.lower() == nome.lower() for t in self.tipos):
                self.__tela_tipo.mostrar_mensagem("Já existe um tipo de atendimento com esse nome.")
                return

            tipo = TipoAtendimento(nome)
            self.__tipo_dao.add(tipo)
            self.__tela_tipo.mostrar_mensagem("Tipo de atendimento cadastrado com sucesso!")
        except CampoObrigatorioException as e:
            self.__tela_tipo.mostrar_mensagem(str(e))

    def alterar(self, codigo: int):
        if codigo is None:
            self.__tela_tipo.mostrar_mensagem("Selecione um tipo na tabela para alterar.")
            return

        tipo = self.buscar_por_codigo(codigo)
        if not tipo:
            return

        novo_nome = self.__tela_tipo.pegar_dados_tipo(tipo.nome)
        if novo_nome is None:
            return

        try:
            novo_nome = novo_nome.strip()
            if not novo_nome:
                raise CampoObrigatorioException("Nome do Tipo")
            if any(t.nome.lower() == novo_nome.lower() and t.codigo != codigo for t in self.tipos):
                self.__tela_tipo.mostrar_mensagem("Já existe outro tipo de atendimento com esse nome.")
                return

            tipo.nome = novo_nome
            self.__tipo_dao.update(tipo)
            self.__controlador_principal.ctrl_atendimento.sincronizar_entidades()
            self.__tela_tipo.mostrar_mensagem("Tipo de atendimento alterado com sucesso!")
        except CampoObrigatorioException as e:
            self.__tela_tipo.mostrar_mensagem(str(e))

    def excluir(self, codigo: int):
        if codigo is None:
            self.__tela_tipo.mostrar_mensagem("Selecione um tipo na tabela para excluir.")
            return

        tipo = self.buscar_por_codigo(codigo)
        if not tipo:
            return

        try:
            if self.__controlador_principal.ctrl_atendimento.tipo_em_uso(codigo):
                raise EntidadeEmUsoException("este tipo de atendimento")

            if self.__tela_tipo.confirmar_exclusao(tipo.nome):
                self.__tipo_dao.remove(codigo)
                self.__tela_tipo.mostrar_mensagem("Tipo de atendimento excluído com sucesso!")
        except EntidadeEmUsoException as e:
            self.__tela_tipo.mostrar_mensagem(str(e))