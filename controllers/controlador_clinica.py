from datetime import datetime
from models.clinica import Clinica
from daos.clinica_dao import ClinicaDAO
from views.tela_clinica import TelaClinica
from exceptions.excecoes_clinica import CampoObrigatorioException, HorarioInvalidoException, EntidadeEmUsoException


class ControladorClinica:
    def __init__(self, controlador_principal):
        self.__controlador_principal = controlador_principal
        self.__clinica_dao = ClinicaDAO()
        self.__tela_clinica = TelaClinica()

    @property
    def clinicas(self):
        return self.__clinica_dao.get_all()

    def buscar_por_codigo(self, codigo: int):
        return self.__clinica_dao.get(codigo)

    def abrir_tela(self):
        while True:
            linhas = [
                [c.codigo, c.nome, c.cidade, c.descricao, c.hora_abertura.strftime("%H:%M"), c.hora_fechamento.strftime("%H:%M")]
                for c in self.clinicas
            ]
            acao, codigo = self.__tela_clinica.abrir_tela(linhas)

            if acao == "voltar":
                break
            elif acao == "incluir":
                self.incluir()
            elif acao == "alterar":
                self.alterar(codigo)
            elif acao == "excluir":
                self.excluir(codigo)

    def incluir(self):
        dados = self.__tela_clinica.pegar_dados_clinica()
        if not dados:
            return

        try:
            nome = dados["nome"].strip()
            cidade = dados["cidade"].strip()
            descricao = dados["descricao"].strip()

            if not nome:
                raise CampoObrigatorioException("Nome")
            if not cidade:
                raise CampoObrigatorioException("Cidade")

            abertura = datetime.strptime(dados["hora_abertura"].strip(), "%H:%M").time()
            fechamento = datetime.strptime(dados["hora_fechamento"].strip(), "%H:%M").time()
            if abertura >= fechamento:
                raise HorarioInvalidoException("O horário de abertura deve ser anterior ao horário de fechamento.")

            clinica = Clinica(nome, cidade, descricao, abertura, fechamento)
            self.__clinica_dao.add(clinica)
            self.__tela_clinica.mostrar_mensagem("Clínica cadastrada com sucesso!")

        except (CampoObrigatorioException, HorarioInvalidoException) as e:
            self.__tela_clinica.mostrar_mensagem(str(e))
        except ValueError:
            self.__tela_clinica.mostrar_mensagem("Horário inválido. Use o formato HH:MM.")

    def alterar(self, codigo: int):
        if codigo is None:
            self.__tela_clinica.mostrar_mensagem("Selecione uma clínica na tabela para alterar.")
            return

        clinica = self.buscar_por_codigo(codigo)
        if not clinica:
            return

        dados_atuais = {
            "nome": clinica.nome,
            "cidade": clinica.cidade,
            "descricao": clinica.descricao,
            "hora_abertura": clinica.hora_abertura.strftime("%H:%M"),
            "hora_fechamento": clinica.hora_fechamento.strftime("%H:%M")
        }
        dados = self.__tela_clinica.pegar_dados_clinica(dados_atuais)
        if not dados:
            return

        try:
            nome = dados["nome"].strip()
            cidade = dados["cidade"].strip()
            descricao = dados["descricao"].strip()

            if not nome:
                raise CampoObrigatorioException("Nome")
            if not cidade:
                raise CampoObrigatorioException("Cidade")

            abertura = datetime.strptime(dados["hora_abertura"].strip(), "%H:%M").time()
            fechamento = datetime.strptime(dados["hora_fechamento"].strip(), "%H:%M").time()
            if abertura >= fechamento:
                raise HorarioInvalidoException("O horário de abertura deve ser anterior ao horário de fechamento.")

            clinica.nome = nome
            clinica.cidade = cidade
            clinica.descricao = descricao
            clinica.hora_abertura = abertura
            clinica.hora_fechamento = fechamento
            self.__clinica_dao.update(clinica)
            self.__controlador_principal.ctrl_atendimento.sincronizar_entidades()
            self.__tela_clinica.mostrar_mensagem("Clínica alterada com sucesso!")

        except (CampoObrigatorioException, HorarioInvalidoException) as e:
            self.__tela_clinica.mostrar_mensagem(str(e))
        except ValueError:
            self.__tela_clinica.mostrar_mensagem("Horário inválido. Use o formato HH:MM.")

    def excluir(self, codigo: int):
        if codigo is None:
            self.__tela_clinica.mostrar_mensagem("Selecione uma clínica na tabela para excluir.")
            return

        clinica = self.buscar_por_codigo(codigo)
        if not clinica:
            return

        try:
            if self.__controlador_principal.ctrl_atendimento.clinica_em_uso(codigo):
                raise EntidadeEmUsoException("esta clínica")

            if self.__tela_clinica.confirmar_exclusao(clinica.nome):
                self.__clinica_dao.remove(codigo)
                self.__tela_clinica.mostrar_mensagem("Clínica excluída com sucesso!")
        except EntidadeEmUsoException as e:
            self.__tela_clinica.mostrar_mensagem(str(e))