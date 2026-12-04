import FreeSimpleGUI as sg


class TelaAtendimento:
    def abrir_tela(self, linhas_atendimentos):
        cabecalhos = ["Cód.", "Data", "Horário", "Paciente", "Profissional", "Clínica", "Tipo", "Total (R$)", "Pago (R$)", "Saldo (R$)"]
        layout = [
            [sg.Text("GERENCIAR ATENDIMENTOS", font=("Helvetica", 13, "bold"))],
            [sg.Table(
                values=linhas_atendimentos,
                headings=cabecalhos,
                key="-TABELA-",
                auto_size_columns=False,
                col_widths=[5, 10, 12, 18, 16, 15, 14, 10, 10, 10],
                justification="left",
                num_rows=12,
                select_mode=sg.TABLE_SELECT_MODE_BROWSE
            )],
            [
                sg.Button("Novo Atendimento", key="incluir", size=(15, 1)),
                sg.Button("Alterar", key="alterar", size=(11, 1)),
                sg.Button("Excluir", key="excluir", size=(11, 1)),
                sg.Button("Procedimentos", key="procedimentos", size=(14, 1)),
                sg.Button("Pagamentos", key="pagamentos", size=(13, 1)),
                sg.Push(),
                sg.Button("Voltar", key="voltar", size=(11, 1))
            ]
        ]

        janela = sg.Window("Atendimentos", layout, finalize=True)
        evento, valores = janela.read()
        janela.close()

        if evento in (sg.WIN_CLOSED, "voltar"):
            return "voltar", None

        selecionados = valores.get("-TABELA-", [])
        codigo_selecionado = linhas_atendimentos[selecionados[0]][0] if selecionados else None
        return evento, codigo_selecionado

    def pegar_dados_atendimento(self, opcoes_pacientes, opcoes_profissionais, opcoes_clinicas, opcoes_tipos, dados_atuais=None):
        edicao = dados_atuais is not None
        titulo = "Alterar Atendimento" if edicao else "Registrar Atendimento"

        layout = [
            [sg.Text("Paciente:", size=(18, 1)), sg.Combo(opcoes_pacientes, default_value=dados_atuais["paciente"] if edicao else "", key="paciente", readonly=True, size=(34, 1))],
            [sg.Text("Profissional:", size=(18, 1)), sg.Combo(opcoes_profissionais, default_value=dados_atuais["profissional"] if edicao else "", key="profissional", readonly=True, size=(34, 1))],
            [sg.Text("Clínica:", size=(18, 1)), sg.Combo(opcoes_clinicas, default_value=dados_atuais["clinica"] if edicao else "", key="clinica", readonly=True, size=(34, 1))],
            [sg.Text("Tipo Atendimento:", size=(18, 1)), sg.Combo(opcoes_tipos, default_value=dados_atuais["tipo"] if edicao else "", key="tipo", readonly=True, size=(34, 1))],
            [sg.Text("Data (DD/MM/AAAA):", size=(18, 1)), sg.Input(default_text=dados_atuais["data"] if edicao else "", key="data", size=(36, 1))],
            [sg.Text("Hora Início (HH:MM):", size=(18, 1)), sg.Input(default_text=dados_atuais["hora_inicio"] if edicao else "", key="hora_inicio", size=(36, 1))],
            [sg.Text("Hora Fim (HH:MM):", size=(18, 1)), sg.Input(default_text=dados_atuais["hora_fim"] if edicao else "", key="hora_fim", size=(36, 1))],
            [sg.Text("Valor Base (R$):", size=(18, 1)), sg.Input(default_text=dados_atuais["valor"] if edicao else "", key="valor", size=(36, 1))],
            [sg.Button("Salvar", key="salvar", size=(12, 1)), sg.Button("Cancelar", key="cancelar", size=(12, 1))]
        ]

        janela = sg.Window(titulo, layout, finalize=True)
        evento, valores = janela.read()
        janela.close()

        if evento != "salvar":
            return None
        return valores

    def abrir_tela_procedimentos(self, resumo_atend: str, linhas_procedimentos, opcoes_profissionais):
        cabecalhos = ["#", "Descrição", "Profissional Responsável", "Custo (R$)"]
        layout = [
            [sg.Text(f"PROCEDIMENTOS — {resumo_atend}", font=("Helvetica", 11, "bold"))],
            [sg.Table(
                values=linhas_procedimentos,
                headings=cabecalhos,
                key="-TABELA_PROC-",
                auto_size_columns=False,
                col_widths=[4, 28, 24, 12],
                justification="left",
                num_rows=7,
                select_mode=sg.TABLE_SELECT_MODE_BROWSE
            )],
            [sg.Frame("Adicionar Novo Procedimento", [
                [sg.Text("Descrição:", size=(16, 1)), sg.Input(key="descricao", size=(36, 1))],
                [sg.Text("Profissional:", size=(16, 1)), sg.Combo(opcoes_profissionais, key="profissional", readonly=True, size=(34, 1))],
                [sg.Text("Custo (R$):", size=(16, 1)), sg.Input(key="custo", size=(16, 1)), sg.Button("Adicionar", key="adicionar", size=(12, 1))]
            ])],
            [
                sg.Button("Remover Selecionado", key="remover", size=(18, 1)),
                sg.Push(),
                sg.Button("Fechar", key="fechar", size=(12, 1))
            ]
        ]

        janela = sg.Window("Procedimentos do Atendimento", layout, finalize=True)
        evento, valores = janela.read()
        janela.close()

        if evento in (sg.WIN_CLOSED, "fechar"):
            return "fechar", None

        selecionados = valores.get("-TABELA_PROC-", [])
        indice = selecionados[0] if selecionados else None
        valores["indice"] = indice
        return evento, valores

    def abrir_tela_pagamentos(self, resumo_financeiro: str, linhas_pagamentos, data_padrao: str):
        cabecalhos = ["Data", "Forma", "Valor Pago (R$)", "Detalhes"]
        layout = [
            [sg.Text(resumo_financeiro, font=("Helvetica", 11, "bold"))],
            [sg.Table(
                values=linhas_pagamentos,
                headings=cabecalhos,
                key="-TABELA_PAG-",
                auto_size_columns=False,
                col_widths=[12, 12, 15, 30],
                justification="left",
                num_rows=6,
                select_mode=sg.TABLE_SELECT_MODE_BROWSE
            )],
            [sg.Frame("Registrar Pagamento", [
                [sg.Text("Forma de Pagamento:", size=(18, 1)), sg.Combo(["Dinheiro", "Pix", "Cartão"], default_value="Dinheiro", key="forma", readonly=True, size=(20, 1))],
                [sg.Text("Data (DD/MM/AAAA):", size=(18, 1)), sg.Input(default_text=data_padrao, key="data_pag", size=(22, 1))],
                [sg.Text("Valor Pago (R$):", size=(18, 1)), sg.Input(key="valor_pago", size=(22, 1))],
                [sg.Text("CPF Pagador (Pix):", size=(18, 1)), sg.Input(key="cpf_pagador", size=(22, 1))],
                [sg.Text("Nº Cartão (Cartão):", size=(18, 1)), sg.Input(key="numero_cartao", size=(22, 1))],
                [sg.Text("Bandeira (Cartão):", size=(18, 1)), sg.Input(key="bandeira", size=(22, 1))],
                [sg.Button("Registrar Pagamento", key="registrar", size=(18, 1))]
            ])],
            [sg.Push(), sg.Button("Fechar", key="fechar", size=(12, 1))]
        ]

        janela = sg.Window("Pagamentos do Atendimento", layout, finalize=True)
        evento, valores = janela.read()
        janela.close()

        if evento in (sg.WIN_CLOSED, "fechar"):
            return "fechar", None
        return evento, valores

    def confirmar_exclusao(self, codigo: int) -> bool:
        resp = sg.popup_yes_no(f"Deseja realmente excluir o atendimento #{codigo}?", title="Confirmar Exclusão")
        return resp == "Yes"

    def mostrar_mensagem(self, msg: str):
        sg.popup(msg, title="Atendimentos")