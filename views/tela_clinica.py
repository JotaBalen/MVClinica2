import FreeSimpleGUI as sg


class TelaClinica:
    def abrir_tela(self, linhas_clinicas):
        cabecalhos = ["Cód.", "Nome", "Cidade", "Descrição", "Abertura", "Fechamento"]
        layout = [
            [sg.Text("GERENCIAR CLÍNICAS", font=("Helvetica", 13, "bold"))],
            [sg.Table(
                values=linhas_clinicas,
                headings=cabecalhos,
                key="-TABELA-",
                auto_size_columns=False,
                col_widths=[6, 20, 16, 22, 10, 11],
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

        janela = sg.Window("Clínicas", layout, finalize=True)
        evento, valores = janela.read()
        janela.close()

        if evento in (sg.WIN_CLOSED, "voltar"):
            return "voltar", None

        selecionados = valores.get("-TABELA-", [])
        codigo_selecionado = linhas_clinicas[selecionados[0]][0] if selecionados else None
        return evento, codigo_selecionado

    def pegar_dados_clinica(self, dados_atuais=None):
        edicao = dados_atuais is not None
        titulo = "Alterar Clínica" if edicao else "Nova Clínica"

        layout = [
            [sg.Text("Nome:", size=(20, 1)), sg.Input(default_text=dados_atuais["nome"] if edicao else "", key="nome", size=(30, 1))],
            [sg.Text("Cidade:", size=(20, 1)), sg.Input(default_text=dados_atuais["cidade"] if edicao else "", key="cidade", size=(30, 1))],
            [sg.Text("Descrição:", size=(20, 1)), sg.Input(default_text=dados_atuais["descricao"] if edicao else "", key="descricao", size=(30, 1))],
            [sg.Text("Hora Abertura (HH:MM):", size=(20, 1)), sg.Input(default_text=dados_atuais["hora_abertura"] if edicao else "", key="hora_abertura", size=(30, 1))],
            [sg.Text("Hora Fechamento (HH:MM):", size=(20, 1)), sg.Input(default_text=dados_atuais["hora_fechamento"] if edicao else "", key="hora_fechamento", size=(30, 1))],
            [sg.Button("Salvar", key="salvar", size=(12, 1)), sg.Button("Cancelar", key="cancelar", size=(12, 1))]
        ]

        janela = sg.Window(titulo, layout, finalize=True)
        evento, valores = janela.read()
        janela.close()

        if evento != "salvar":
            return None
        return valores

    def confirmar_exclusao(self, nome: str) -> bool:
        resp = sg.popup_yes_no(f"Deseja realmente excluir a clínica '{nome}'?", title="Confirmar Exclusão")
        return resp == "Yes"

    def mostrar_mensagem(self, msg: str):
        sg.popup(msg, title="Clínicas")