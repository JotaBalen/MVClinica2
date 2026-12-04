import FreeSimpleGUI as sg


class TelaPrincipal:
    def __init__(self):
        sg.theme("SystemDefaultForReal")

    def mostrar_opcoes(self):
        layout = [
            [sg.Text("SISTEMA DE GESTÃO DE CLÍNICAS", font=("Helvetica", 15, "bold"), justification="center", expand_x=True)],
            [sg.HorizontalSeparator()],
            [sg.Button("Pacientes", key="1", size=(28, 2))],
            [sg.Button("Profissionais", key="2", size=(28, 2))],
            [sg.Button("Clínicas", key="3", size=(28, 2))],
            [sg.Button("Tipos de Atendimento", key="4", size=(28, 2))],
            [sg.Button("Atendimentos, Procedimentos e Pagamentos", key="5", size=(28, 2))],
            [sg.Button("Relatório Financeiro e Atendimentos", key="6", size=(28, 2))],
            [sg.HorizontalSeparator()],
            [sg.Button("Sair", key="0", size=(28, 1), button_color=("white", "#b02a37"))]
        ]

        janela = sg.Window("MVClínica - Menu Principal", layout, element_justification="center", finalize=True)
        evento, _ = janela.read()
        janela.close()

        if evento in (sg.WIN_CLOSED, "0"):
            return "0"
        return evento

    def mostrar_mensagem(self, msg: str):
        sg.popup(msg, title="Aviso")