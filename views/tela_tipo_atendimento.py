import FreeSimpleGUI as sg


class TelaTipoAtendimento:
    def abrir_tela(self, linhas_tipos):
        cabecalhos = ["Cód.", "Tipo de Atendimento"]
        layout = [
            [sg.Text("TIPOS DE ATENDIMENTO", font=("Helvetica", 13, "bold"))],
            [sg.Table(
                values=linhas_tipos,
                headings=cabecalhos,
                key="-TABELA-",
                auto_size_columns=False,
                col_widths=[8, 42],
                justification="left",
                num_rows=10,
                select_mode=sg.TABLE_SELECT_MODE_BROWSE
            )],
            [
                sg.Button("Incluir", key="incluir", size=(12, 1)),
                sg.Button("Alterar", key="alterar", size=(12, 1)),
                sg.Button("Excluir", key="excluir", size=(12, 1)),
                sg.Push(),
                sg.Button("Voltar", key="voltar", size=(12, 1))
            ]
        ]

        janela = sg.Window("Tipos de Atendimento", layout, finalize=True)
        evento, valores = janela.read()
        janela.close()

        if evento in (sg.WIN_CLOSED, "voltar"):
            return "voltar", None

        selecionados = valores.get("-TABELA-", [])
        codigo_selecionado = linhas_tipos[selecionados[0]][0] if selecionados else None
        return evento, codigo_selecionado

    def pegar_dados_tipo(self, nome_atual=""):
        titulo = "Alterar Tipo de Atendimento" if nome_atual else "Novo Tipo de Atendimento"
        layout = [
            [sg.Text("Nome do Tipo:", size=(16, 1)), sg.Input(default_text=nome_atual, key="nome", size=(32, 1))],
            [sg.Button("Salvar", key="salvar", size=(12, 1)), sg.Button("Cancelar", key="cancelar", size=(12, 1))]
        ]

        janela = sg.Window(titulo, layout, finalize=True)
        evento, valores = janela.read()
        janela.close()

        if evento != "salvar":
            return None
        return valores["nome"]

    def confirmar_exclusao(self, nome: str) -> bool:
        resp = sg.popup_yes_no(f"Deseja realmente excluir '{nome}'?", title="Confirmar Exclusão")
        return resp == "Yes"

    def mostrar_mensagem(self, msg: str):
        sg.popup(msg, title="Tipos de Atendimento")