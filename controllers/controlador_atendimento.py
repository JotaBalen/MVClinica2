from datetime import datetime
from models.atendimento import Atendimento, Procedimento
from models.pagamento import PagamentoDinheiro, PagamentoPix, PagamentoCartao
from daos.atendimento_dao import AtendimentoDAO
from views.tela_atendimento import TelaAtendimento
from exceptions.excecoes_clinica import (
    IdadeInvalidaException, HorarioInvalidoException, DataPagamentoInvalidaException,
    ValorPagamentoInvalidoException, CampoObrigatorioException, CpfInvalidoException
)


class ControladorAtendimento:
    def __init__(self, controlador_principal):
        self.__controlador_principal = controlador_principal
        self.__atendimento_dao = AtendimentoDAO()
        self.__tela_atendimento = TelaAtendimento()

    @property
    def atendimentos(self):
        return self.__atendimento_dao.get_all()

    def buscar_por_codigo(self, codigo: int):
        return self.__atendimento_dao.get(codigo)

    # Atualiza referências desserializadas caso cadastros base sejam editados
    def sincronizar_entidades(self):
        for atend in self.atendimentos:
            pac = self.__controlador_principal.ctrl_paciente.buscar_por_cpf(atend.paciente.cpf)
            prof = self.__controlador_principal.ctrl_profissional.buscar_por_cpf(atend.profissional.cpf)
            clin = self.__controlador_principal.ctrl_clinica.buscar_por_codigo(atend.clinica.codigo)
            tipo = self.__controlador_principal.ctrl_tipo.buscar_por_codigo(atend.tipo.codigo)

            if pac:
                atend.paciente = pac
            if prof:
                atend.profissional = prof
            if clin:
                atend.clinica = clin
            if tipo:
                atend.tipo = tipo

            for proc in atend.procedimentos:
                prof_proc = self.__controlador_principal.ctrl_profissional.buscar_por_cpf(
                    proc.profissional_responsavel.cpf
                )
                if prof_proc:
                    proc.profissional_responsavel = prof_proc

            self.__atendimento_dao.update(atend)

    def paciente_em_uso(self, cpf: str) -> bool:
        return any(a.paciente.cpf == cpf for a in self.atendimentos)

    def profissional_em_uso(self, cpf: str) -> bool:
        for a in self.atendimentos:
            if a.profissional.cpf == cpf:
                return True
            if any(p.profissional_responsavel.cpf == cpf for p in a.procedimentos):
                return True
        return False

    def clinica_em_uso(self, codigo: int) -> bool:
        return any(a.clinica.codigo == codigo for a in self.atendimentos)

    def tipo_em_uso(self, codigo: int) -> bool:
        return any(a.tipo.codigo == codigo for a in self.atendimentos)

    def abrir_tela(self):
        while True:
            linhas = [
                [
                    a.codigo,
                    a.data_atend.strftime("%d/%m/%Y"),
                    f"{a.horario_inicio.strftime('%H:%M')}-{a.horario_fim.strftime('%H:%M')}",
                    a.paciente.nome,
                    a.profissional.nome,
                    a.clinica.nome,
                    a.tipo.nome,
                    f"{a.calcular_valor_total():.2f}",
                    f"{a.calcular_total_pago():.2f}",
                    f"{a.calcular_saldo_restante():.2f}"
                ]
                for a in self.atendimentos
            ]
            acao, codigo = self.__tela_atendimento.abrir_tela(linhas)

            if acao == "voltar":
                break
            elif acao == "incluir":
                self.incluir()
            elif acao == "alterar":
                self.alterar(codigo)
            elif acao == "excluir":
                self.excluir(codigo)
            elif acao == "procedimentos":
                self.gerenciar_procedimentos(codigo)
            elif acao == "pagamentos":
                self.gerenciar_pagamentos(codigo)

    def _montar_opcoes_combos(self):
        pacientes = self.__controlador_principal.ctrl_paciente.pacientes
        profissionais = self.__controlador_principal.ctrl_profissional.profissionais
        clinicas = self.__controlador_principal.ctrl_clinica.clinicas
        tipos = self.__controlador_principal.ctrl_tipo.tipos

        if not (pacientes and profissionais and clinicas and tipos):
            return None

        op_pac = [f"{p.cpf} - {p.nome}" for p in pacientes]
        op_prof = [f"{p.cpf} - {p.nome} ({p.especialidade})" for p in profissionais]
        op_clin = [f"{c.codigo} - {c.nome} ({c.hora_abertura.strftime('%H:%M')} às {c.hora_fechamento.strftime('%H:%M')})" for c in clinicas]
        op_tipo = [f"{t.codigo} - {t.nome}" for t in tipos]
        return op_pac, op_prof, op_clin, op_tipo

    def _extrair_e_validar_dados(self, dados):
        if not (dados["paciente"] and dados["profissional"] and dados["clinica"] and dados["tipo"]):
            raise CampoObrigatorioException("Paciente, Profissional, Clínica e Tipo")

        cpf_pac = dados["paciente"].split(" - ")[0]
        cpf_prof = dados["profissional"].split(" - ")[0]
        cod_clin = int(dados["clinica"].split(" - ")[0])
        cod_tipo = int(dados["tipo"].split(" - ")[0])

        paciente = self.__controlador_principal.ctrl_paciente.buscar_por_cpf(cpf_pac)
        profissional = self.__controlador_principal.ctrl_profissional.buscar_por_cpf(cpf_prof)
        clinica = self.__controlador_principal.ctrl_clinica.buscar_por_codigo(cod_clin)
        tipo = self.__controlador_principal.ctrl_tipo.buscar_por_codigo(cod_tipo)

        data_obj = datetime.strptime(dados["data"].strip(), "%d/%m/%Y").date()
        hora_in = datetime.strptime(dados["hora_inicio"].strip(), "%H:%M").time()
        hora_out = datetime.strptime(dados["hora_fim"].strip(), "%H:%M").time()
        valor = float(dados["valor"].strip().replace(",", "."))

        if paciente.calcular_idade() < 18:
            raise IdadeInvalidaException()
        if hora_in >= hora_out:
            raise HorarioInvalidoException("O horário de início deve ser anterior ao horário de término.")
        if hora_in < clinica.hora_abertura or hora_out > clinica.hora_fechamento:
            raise HorarioInvalidoException()
        if valor < 0:
            raise ValueError("Valor negativo")

        return paciente, profissional, clinica, tipo, data_obj, hora_in, hora_out, valor

    def incluir(self):
        combos = self._montar_opcoes_combos()
        if not combos:
            self.__tela_atendimento.mostrar_mensagem(
                "Cadastre ao menos 1 Paciente, 1 Profissional, 1 Clínica e 1 Tipo de Atendimento antes de registrar."
            )
            return

        dados = self.__tela_atendimento.pegar_dados_atendimento(*combos)
        if not dados:
            return

        try:
            paciente, profissional, clinica, tipo, data_obj, hora_in, hora_out, valor = self._extrair_e_validar_dados(dados)
            atendimento = Atendimento(data_obj, hora_in, hora_out, valor, paciente, profissional, clinica, tipo)
            self.__atendimento_dao.add(atendimento)
            self.__tela_atendimento.mostrar_mensagem("Atendimento registrado com sucesso!")

        except (CampoObrigatorioException, IdadeInvalidaException, HorarioInvalidoException) as e:
            self.__tela_atendimento.mostrar_mensagem(str(e))
        except ValueError:
            self.__tela_atendimento.mostrar_mensagem("Dados inválidos. Verifique data (DD/MM/AAAA), hora (HH:MM) e valor.")

    def alterar(self, codigo: int):
        if codigo is None:
            self.__tela_atendimento.mostrar_mensagem("Selecione um atendimento na tabela para alterar.")
            return

        atendimento = self.buscar_por_codigo(codigo)
        if not atendimento:
            return

        combos = self._montar_opcoes_combos()
        dados_atuais = {
            "paciente": f"{atendimento.paciente.cpf} - {atendimento.paciente.nome}",
            "profissional": f"{atendimento.profissional.cpf} - {atendimento.profissional.nome} ({atendimento.profissional.especialidade})",
            "clinica": f"{atendimento.clinica.codigo} - {atendimento.clinica.nome} ({atendimento.clinica.hora_abertura.strftime('%H:%M')} às {atendimento.clinica.hora_fechamento.strftime('%H:%M')})",
            "tipo": f"{atendimento.tipo.codigo} - {atendimento.tipo.nome}",
            "data": atendimento.data_atend.strftime("%d/%m/%Y"),
            "hora_inicio": atendimento.horario_inicio.strftime("%H:%M"),
            "hora_fim": atendimento.horario_fim.strftime("%H:%M"),
            "valor": f"{atendimento.valor_base:.2f}"
        }

        dados = self.__tela_atendimento.pegar_dados_atendimento(*combos, dados_atuais)
        if not dados:
            return

        try:
            paciente, profissional, clinica, tipo, data_obj, hora_in, hora_out, valor = self._extrair_e_validar_dados(dados)

            total_procedimentos = sum(p.custo for p in atendimento.procedimentos)
            if round(valor + total_procedimentos, 2) < round(atendimento.calcular_total_pago(), 2):
                raise ValorPagamentoInvalidoException("O novo valor total não pode ser menor que o valor já pago.")

            atendimento.paciente = paciente
            atendimento.profissional = profissional
            atendimento.clinica = clinica
            atendimento.tipo = tipo
            atendimento.data_atend = data_obj
            atendimento.horario_inicio = hora_in
            atendimento.horario_fim = hora_out
            atendimento.valor_base = valor

            self.__atendimento_dao.update(atendimento)
            self.__tela_atendimento.mostrar_mensagem("Atendimento alterado com sucesso!")

        except (CampoObrigatorioException, IdadeInvalidaException, HorarioInvalidoException, ValorPagamentoInvalidoException) as e:
            self.__tela_atendimento.mostrar_mensagem(str(e))
        except ValueError:
            self.__tela_atendimento.mostrar_mensagem("Dados inválidos. Verifique data (DD/MM/AAAA), hora (HH:MM) e valor.")

    def excluir(self, codigo: int):
        if codigo is None:
            self.__tela_atendimento.mostrar_mensagem("Selecione um atendimento na tabela para excluir.")
            return

        if self.__tela_atendimento.confirmar_exclusao(codigo):
            self.__atendimento_dao.remove(codigo)
            self.__tela_atendimento.mostrar_mensagem("Atendimento excluído com sucesso!")

    def gerenciar_procedimentos(self, codigo: int):
        if codigo is None:
            self.__tela_atendimento.mostrar_mensagem("Selecione um atendimento na tabela para gerenciar procedimentos.")
            return

        profissionais = self.__controlador_principal.ctrl_profissional.profissionais
        op_prof = [f"{p.cpf} - {p.nome} ({p.especialidade})" for p in profissionais]

        while True:
            atendimento = self.buscar_por_codigo(codigo)
            resumo = f"Atend. #{atendimento.codigo} | Paciente: {atendimento.paciente.nome} | Total: R$ {atendimento.calcular_valor_total():.2f}"
            linhas = [
                [i + 1, p.descricao, p.profissional_responsavel.nome, f"{p.custo:.2f}"]
                for i, p in enumerate(atendimento.procedimentos)
            ]

            acao, valores = self.__tela_atendimento.abrir_tela_procedimentos(resumo, linhas, op_prof)
            if acao == "fechar":
                break
            elif acao == "adicionar":
                try:
                    desc = valores["descricao"].strip()
                    if not desc:
                        raise CampoObrigatorioException("Descrição")
                    if not valores["profissional"]:
                        raise CampoObrigatorioException("Profissional")

                    custo = float(valores["custo"].strip().replace(",", "."))
                    if custo <= 0:
                        raise ValueError("Custo inválido")

                    cpf_prof = valores["profissional"].split(" - ")[0]
                    prof = self.__controlador_principal.ctrl_profissional.buscar_por_cpf(cpf_prof)
                    atendimento.adicionar_procedimento(Procedimento(desc, custo, prof))
                    self.__atendimento_dao.update(atendimento)
                    self.__tela_atendimento.mostrar_mensagem("Procedimento adicionado!")
                except CampoObrigatorioException as e:
                    self.__tela_atendimento.mostrar_mensagem(str(e))
                except ValueError:
                    self.__tela_atendimento.mostrar_mensagem("Custo inválido. Informe um valor maior que zero.")

            elif acao == "remover":
                indice = valores["indice"]
                if indice is None:
                    self.__tela_atendimento.mostrar_mensagem("Selecione um procedimento na tabela para remover.")
                else:
                    proc = atendimento.procedimentos[indice]
                    novo_total = round(atendimento.calcular_valor_total() - proc.custo, 2)
                    if novo_total < round(atendimento.calcular_total_pago(), 2):
                        self.__tela_atendimento.mostrar_mensagem(
                            "Não é possível remover este procedimento pois o valor restante ficaria menor que o total já pago."
                        )
                    else:
                        atendimento.remover_procedimento(indice)
                        self.__atendimento_dao.update(atendimento)
                        self.__tela_atendimento.mostrar_mensagem("Procedimento removido!")

    def gerenciar_pagamentos(self, codigo: int):
        if codigo is None:
            self.__tela_atendimento.mostrar_mensagem("Selecione um atendimento na tabela para gerenciar pagamentos.")
            return

        while True:
            atendimento = self.buscar_por_codigo(codigo)
            resumo = (
                f"Atend. #{atendimento.codigo} | Total: R$ {atendimento.calcular_valor_total():.2f} | "
                f"Pago: R$ {atendimento.calcular_total_pago():.2f} | Restante: R$ {atendimento.calcular_saldo_restante():.2f}"
            )

            linhas = []
            for p in atendimento.pagamentos:
                if isinstance(p, PagamentoPix):
                    detalhe = f"CPF Pagador: {p.cpf_pagador}"
                elif isinstance(p, PagamentoCartao):
                    detalhe = f"{p.bandeira} (final {p.numero_cartao[-4:]})"
                else:
                    detalhe = "À vista"
                linhas.append([p.data_pag.strftime("%d/%m/%Y"), p.tipo_pagamento(), f"{p.valor_pago:.2f}", detalhe])

            acao, valores = self.__tela_atendimento.abrir_tela_pagamentos(
                resumo, linhas, atendimento.data_atend.strftime("%d/%m/%Y")
            )
            if acao == "fechar":
                break
            elif acao == "registrar":
                try:
                    saldo = round(atendimento.calcular_saldo_restante(), 2)
                    if saldo <= 0:
                        raise ValorPagamentoInvalidoException("Este atendimento já está totalmente quitado.")

                    data_pag = datetime.strptime(valores["data_pag"].strip(), "%d/%m/%Y").date()
                    if data_pag > atendimento.data_atend:
                        raise DataPagamentoInvalidaException()

                    valor_pago = round(float(valores["valor_pago"].strip().replace(",", ".")), 2)
                    if valor_pago <= 0 or valor_pago > saldo:
                        raise ValorPagamentoInvalidoException()

                    forma = valores["forma"]
                    if forma == "Dinheiro":
                        pagamento = PagamentoDinheiro(data_pag, atendimento.paciente, valor_pago)
                    elif forma == "Pix":
                        cpf_pagador = valores["cpf_pagador"].strip()
                        if not cpf_pagador.isdigit() or len(cpf_pagador) != 11:
                            raise CpfInvalidoException()
                        pagamento = PagamentoPix(data_pag, atendimento.paciente, valor_pago, cpf_pagador)
                    else:
                        numero = valores["numero_cartao"].strip()
                        bandeira = valores["bandeira"].strip()
                        if not numero or not bandeira:
                            raise CampoObrigatorioException("Número e Bandeira do Cartão")
                        pagamento = PagamentoCartao(data_pag, atendimento.paciente, valor_pago, numero, bandeira)

                    atendimento.registrar_pagamento(pagamento)
                    self.__atendimento_dao.update(atendimento)
                    self.__tela_atendimento.mostrar_mensagem("Pagamento registrado com sucesso!")

                except (DataPagamentoInvalidaException, ValorPagamentoInvalidoException, CpfInvalidoException, CampoObrigatorioException) as e:
                    self.__tela_atendimento.mostrar_mensagem(str(e))
                except ValueError:
                    self.__tela_atendimento.mostrar_mensagem("Data (DD/MM/AAAA) ou valor de pagamento inválido.")