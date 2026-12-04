import FreeSimpleGUI as sg


class TelaProfissional:
    def abrir_tela(self, linhas_profissionais):
        cabecalhos = ["CPF", "Nome", "Celular", "Especialidade", "Registro"]
        layout = [
            [sg.Text("GERENCIAR PROFISSIONAIS", font=("Helvetica", 13, "bold"))],
            [sg.Table(
                values=linhas_profissionais,
                headings=cabecalhos,
                key="-TABELA-",
                auto_size_columns=False,
                col_widths=[14, 22, 14, 18, 14],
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

        janela = sg.Window("Profissionais", layout, finalize=True)
        evento, valores = janela.read()
        janela.close()

        if evento in (sg.WIN_CLOSED, "voltar"):
            return "voltar", None

        selecionados = valores.get("-TABELA-", [])
        cpf_selecionado = linhas_profissionais[selecionados[0]][0] if selecionados else None
        return evento, cpf_selecionado

    def pegar_dados_profissional(self, dados_atuais=None):
        edicao = dados_atuais is not None
        titulo = "Alterar Profissional" if edicao else "Novo Profissional"

        layout = [
            [sg.Text("Nome:", size=(18, 1)), sg.Input(default_text=dados_atuais["nome"] if edicao else "", key="nome", size=(30, 1))],
            [sg.Text("CPF (11 dígitos):", size=(18, 1)), sg.Input(default_text=dados_atuais["cpf"] if edicao else "", key="cpf", size=(30, 1), disabled=edicao)],
            [sg.Text("Celular:", size=(18, 1)), sg.Input(default_text=dados_atuais["celular"] if edicao else "", key="celular", size=(30, 1))],
            [sg.Text("Especialidade:", size=(18, 1)), sg.Input(default_text=dados_atuais["especialidade"] if edicao else "", key="especialidade", size=(30, 1))],
            [sg.Text("Registro Profissional:", size=(18, 1)), sg.Input(default_text=dados_atuais["registro"] if edicao else "", key="registro", size=(30, 1))],
            [sg.Button("Salvar", key="salvar", size=(12, 1)), sg.Button("Cancelar", key="cancelar", size=(12, 1))]
        ]

        janela = sg.Window(titulo, layout, finalize=True)
        evento, valores = janela.read()
        janela.close()

        if evento != "salvar":
            return None
        return valores

    def confirmar_exclusao(self, nome: str) -> bool:
        resp = sg.popup_yes_no(f"Deseja realmente excluir o profissional '{nome}'?", title="Confirmar Exclusão")
        return resp == "Yes"

    def mostrar_mensagem(self, msg: str):
        sg.popup(msg, title="Profissionais")