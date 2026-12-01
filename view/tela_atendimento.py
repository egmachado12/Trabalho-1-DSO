from view.tela_abstrata import TelaAbstrata

CABECALHOS = ["Codigo", "Data", "Horario", "Clinica", "Tipo", "Paciente", "Profissional",
              "Valor", "Proced.", "Total", "Pago", "Restante"]
CHAVES = ["codigo", "data", "horario", "clinica", "tipo", "paciente", "profissional",
          "valor", "procedimentos", "valor_total", "valor_pago", "restante"]
CABECALHOS_PROCEDIMENTOS = ["Descricao", "Custo", "Profissional"]


class TelaAtendimento(TelaAbstrata):
    def tela_opcoes(self) -> int:
        return self.abre_menu("Atendimentos", [
            (1, "Incluir atendimento"),
            (2, "Alterar atendimento"),
            (3, "Excluir atendimento"),
            (4, "Listar atendimentos"),
            (5, "Incluir procedimento em um atendimento"),
            (6, "Alterar procedimento de um atendimento"),
            (7, "Excluir procedimento de um atendimento"),
            (8, "Listar procedimentos de um atendimento"),
        ])

    def pega_dados_atendimento(self, opcoes: dict, dados_atuais: dict = None):
        """opcoes: listas de (valor, texto) para pacientes, profissionais, clinicas e tipos.
        Devolve o mesmo dicionario do T1 (cpf_paciente, nome_clinica...) ou None."""
        campos = [
            ("cpf_paciente", "Paciente", "escolha", opcoes["pacientes"]),
            ("cpf_profissional", "Profissional", "escolha", opcoes["profissionais"]),
            ("nome_clinica", "Clinica", "escolha", opcoes["clinicas"]),
            ("nome_tipo", "Tipo de atendimento", "escolha", opcoes["tipos"]),
            ("data", "Data", "data"),
            ("hora_inicio", "Horario de inicio", "hora"),
            ("hora_fim", "Horario de fim", "hora"),
            ("valor", "Valor (R$)", "decimal"),
        ]
        titulo = "Alterar atendimento" if dados_atuais else "Novo atendimento"
        while True:
            dados = self.abre_formulario(titulo, campos, dados_atuais)
            if dados is None or dados["hora_inicio"] < dados["hora_fim"]:
                return dados
            self.mostra_mensagem("O horario de inicio precisa ser antes do horario de fim.")
            dados_atuais = dados   # reabre com o que ja foi digitado

    def pega_dados_procedimento(self, profissionais: list, dados_atuais: dict = None):
        """profissionais: lista de (cpf, texto). Devolve descricao, custo e cpf_profissional."""
        campos = [
            ("descricao", "Descricao", "texto"),
            ("custo", "Custo (R$)", "decimal"),
            ("cpf_profissional", "Profissional responsavel", "escolha", profissionais),
        ]
        titulo = "Alterar procedimento" if dados_atuais else "Novo procedimento"
        return self.abre_formulario(titulo, campos, dados_atuais)

    def seleciona_atendimento(self, lista_dados: list):
        """Devolve o codigo do atendimento escolhido na tabela, ou None."""
        return self.seleciona_na_tabela("Selecione o atendimento", CABECALHOS,
                                        self.__linhas(lista_dados), coluna_chave=0)

    def seleciona_procedimento(self, lista_dados: list):
        """Devolve a descricao do procedimento escolhido na tabela, ou None."""
        linhas = [[d["descricao"], d["custo"], d["profissional"]] for d in lista_dados]
        return self.seleciona_na_tabela("Selecione o procedimento",
                                        CABECALHOS_PROCEDIMENTOS, linhas, coluna_chave=0)

    def mostra_atendimentos(self, lista_dados: list):
        self.mostra_tabela("Atendimentos", CABECALHOS, self.__linhas(lista_dados))

    def mostra_procedimentos(self, codigo_atendimento: int, lista_dados: list):
        linhas = [[d["descricao"], d["custo"], d["profissional"]] for d in lista_dados]
        self.mostra_tabela(f"Procedimentos do atendimento {codigo_atendimento}",
                           CABECALHOS_PROCEDIMENTOS, linhas)

    def __linhas(self, lista_dados: list) -> list:
        return [[dados[chave] for chave in CHAVES] for dados in lista_dados]
