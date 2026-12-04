import FreeSimpleGUI as sg


class TelaRelatorio:
    def abrir_tela(self, opcoes_clinicas, filtro_atual, indicadores, linhas_relatorio):
        cabecalhos = ["Cód.", "Data", "Clínica", "Profissional", "Paciente", "Total (R$)", "Pago (R$)", "Saldo (R$)", "Status"]
        layout = [
            [sg.Text("RELATÓRIO FINANCEIRO E DE ATENDIMENTOS", font=("Helvetica", 13, "bold"))],
            [
                sg.Text("Clínica:"),
                sg.Combo(opcoes_clinicas, default_value=filtro_atual["clinica"], key="clinica", readonly=True, size=(24, 1)),
                sg.Text("Data Início:"),
                sg.Input(default_text=filtro_atual["data_inicio"], key="data_inicio", size=(12, 1)),
                sg.Text("Data Fim:"),
                sg.Input(default_text=filtro_atual["data_fim"], key="data_fim", size=(12, 1)),
                sg.Button("Filtrar", key="filtrar", size=(10, 1)),
                sg.Button("Limpar", key="limpar", size=(10, 1))
            ],
            [sg.Frame("Resumo Consolidado", [
                [
                    sg.Text(f"Atendimentos: {indicadores['qtd_atendimentos']}", size=(20, 1), font=("Helvetica", 10, "bold")),
                    sg.Text(f"Procedimentos: {indicadores['qtd_procedimentos']}", size=(20, 1), font=("Helvetica", 10, "bold")),
                    sg.Text(f"Faturamento: R$ {indicadores['faturamento']:.2f}", size=(24, 1), font=("Helvetica", 10, "bold")),
                    sg.Text(f"Recebido: R$ {indicadores['recebido']:.2f}", size=(22, 1), font=("Helvetica", 10, "bold")),
                    sg.Text(f"A Receber: R$ {indicadores['pendente']:.2f}", size=(22, 1), font=("Helvetica", 10, "bold"))
                ]
            ])],
            [sg.Table(
                values=linhas_relatorio,
                headings=cabecalhos,
                key="-TABELA_REL-",
                auto_size_columns=False,
                col_widths=[5, 10, 16, 16, 18, 11, 11, 11, 10],
                justification="left",
                num_rows=12,
                select_mode=sg.TABLE_SELECT_MODE_BROWSE
            )],
            [sg.Push(), sg.Button("Voltar", key="voltar", size=(12, 1))]
        ]

        janela = sg.Window("Relatório Gerencial", layout, finalize=True)
        evento, valores = janela.read()
        janela.close()

        if evento in (sg.WIN_CLOSED, "voltar"):
            return "voltar", None
        return evento, valores

    def mostrar_mensagem(self, msg: str):
        sg.popup(msg, title="Relatório")