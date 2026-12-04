from datetime import datetime
from views.tela_relatorio import TelaRelatorio


class ControladorRelatorio:
    def __init__(self, controlador_principal):
        self.__controlador_principal = controlador_principal
        self.__tela_relatorio = TelaRelatorio()

    def abrir_tela(self):
        filtro = {"clinica": "Todas", "data_inicio": "", "data_fim": ""}

        while True:
            clinicas = self.__controlador_principal.ctrl_clinica.clinicas
            opcoes_clinicas = ["Todas"] + [f"{c.codigo} - {c.nome}" for c in clinicas]

            try:
                atendimentos_filtrados = self._filtrar_atendimentos(filtro)
            except ValueError:
                self.__tela_relatorio.mostrar_mensagem("Filtro de data inválido. Use o formato DD/MM/AAAA.")
                filtro["data_inicio"] = ""
                filtro["data_fim"] = ""
                atendimentos_filtrados = self._filtrar_atendimentos(filtro)

            indicadores = {
                "qtd_atendimentos": len(atendimentos_filtrados),
                "qtd_procedimentos": sum(len(a.procedimentos) for a in atendimentos_filtrados),
                "faturamento": sum(a.calcular_valor_total() for a in atendimentos_filtrados),
                "recebido": sum(a.calcular_total_pago() for a in atendimentos_filtrados),
                "pendente": sum(a.calcular_saldo_restante() for a in atendimentos_filtrados)
            }

            linhas = [
                [
                    a.codigo,
                    a.data_atend.strftime("%d/%m/%Y"),
                    a.clinica.nome,
                    a.profissional.nome,
                    a.paciente.nome,
                    f"{a.calcular_valor_total():.2f}",
                    f"{a.calcular_total_pago():.2f}",
                    f"{a.calcular_saldo_restante():.2f}",
                    "Quitado" if round(a.calcular_saldo_restante(), 2) <= 0 else "Pendente"
                ]
                for a in atendimentos_filtrados
            ]

            acao, valores = self.__tela_relatorio.abrir_tela(opcoes_clinicas, filtro, indicadores, linhas)
            if acao == "voltar":
                break
            elif acao == "limpar":
                filtro = {"clinica": "Todas", "data_inicio": "", "data_fim": ""}
            elif acao == "filtrar":
                filtro = {
                    "clinica": valores["clinica"],
                    "data_inicio": valores["data_inicio"].strip(),
                    "data_fim": valores["data_fim"].strip()
                }

    def _filtrar_atendimentos(self, filtro):
        atendimentos = self.__controlador_principal.ctrl_atendimento.atendimentos
        resultado = []

        cod_clinica = None
        if filtro["clinica"] and filtro["clinica"] != "Todas":
            cod_clinica = int(filtro["clinica"].split(" - ")[0])

        dt_ini = datetime.strptime(filtro["data_inicio"], "%d/%m/%Y").date() if filtro["data_inicio"] else None
        dt_fim = datetime.strptime(filtro["data_fim"], "%d/%m/%Y").date() if filtro["data_fim"] else None

        for a in atendimentos:
            if cod_clinica is not None and a.clinica.codigo != cod_clinica:
                continue
            if dt_ini and a.data_atend < dt_ini:
                continue
            if dt_fim and a.data_atend > dt_fim:
                continue
            resultado.append(a)

        return resultado