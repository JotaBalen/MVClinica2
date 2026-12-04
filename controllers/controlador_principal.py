from controllers.controlador_paciente import ControladorPaciente
from controllers.controlador_profissional import ControladorProfissional
from controllers.controlador_clinica import ControladorClinica
from controllers.controlador_tipo_atendimento import ControladorTipoAtendimento
from controllers.controlador_atendimento import ControladorAtendimento
from controllers.controlador_relatorio import ControladorRelatorio
from views.tela_principal import TelaPrincipal


class ControladorPrincipal:
    def __init__(self):
        self.__ctrl_paciente = ControladorPaciente(self)
        self.__ctrl_profissional = ControladorProfissional(self)
        self.__ctrl_clinica = ControladorClinica(self)
        self.__ctrl_tipo = ControladorTipoAtendimento(self)
        self.__ctrl_atendimento = ControladorAtendimento(self)
        self.__ctrl_relatorio = ControladorRelatorio(self)
        self.__tela_principal = TelaPrincipal()

    @property
    def ctrl_paciente(self):
        return self.__ctrl_paciente

    @property
    def ctrl_profissional(self):
        return self.__ctrl_profissional

    @property
    def ctrl_clinica(self):
        return self.__ctrl_clinica

    @property
    def ctrl_tipo(self):
        return self.__ctrl_tipo

    @property
    def ctrl_atendimento(self):
        return self.__ctrl_atendimento

    def iniciar(self):
        opcoes = {
            "1": self.__ctrl_paciente.abrir_tela,
            "2": self.__ctrl_profissional.abrir_tela,
            "3": self.__ctrl_clinica.abrir_tela,
            "4": self.__ctrl_tipo.abrir_tela,
            "5": self.__ctrl_atendimento.abrir_tela,
            "6": self.__ctrl_relatorio.abrir_tela
        }

        while True:
            try:
                opcao = self.__tela_principal.mostrar_opcoes()
                if opcao == "0":
                    break
                funcao = opcoes.get(opcao)
                if funcao:
                    funcao()
            except Exception as e:
                self.__tela_principal.mostrar_mensagem(f"Erro inesperado: {e}")