from view.tela_abstrata import TelaAbstrata

CABECALHOS = ["Nome", "Cidade", "Descricao", "Funcionamento", "Profissionais"]
CABECALHOS_PROFISSIONAIS = ["Nome", "CPF", "Especialidade"]


class TelaClinica(TelaAbstrata):
    def tela_opcoes(self) -> int:
        return self.abre_menu("Clinicas", [
            (1, "Incluir clinica"),
            (2, "Alterar clinica"),
            (3, "Excluir clinica"),
            (4, "Listar clinicas"),
            (5, "Adicionar profissional a uma clinica"),
            (6, "Remover profissional de uma clinica"),
        ])

    def pega_dados_clinica(self, alterando: bool = False, dados_atuais: dict = None):
        campos = [] if alterando else [("nome", "Nome", "texto")]
        campos += [
            ("cidade", "Cidade", "texto"),
            ("descricao", "Descricao", "texto"),
            ("hora_abertura", "Horario de abertura", "hora"),
            ("hora_fechamento", "Horario de fechamento", "hora"),
        ]
        titulo = "Alterar clinica" if alterando else "Nova clinica"
        while True:
            dados = self.abre_formulario(titulo, campos, dados_atuais)
            if dados is None or dados["hora_abertura"] < dados["hora_fechamento"]:
                return dados
            self.mostra_mensagem("O horario de abertura precisa ser antes do fechamento.")
            dados_atuais = dados   # reabre o formulario com o que ja foi digitado

    def seleciona_clinica(self, lista_dados: list):
        """Devolve o nome da clinica escolhida na tabela, ou None."""
        return self.seleciona_na_tabela("Selecione a clinica", CABECALHOS,
                                        self.__linhas(lista_dados), coluna_chave=0)

    def seleciona_profissional(self, lista_dados: list):
        """Devolve o CPF do profissional escolhido na tabela, ou None."""
        linhas = [[d["nome"], d["cpf"], d["especialidade"]] for d in lista_dados]
        return self.seleciona_na_tabela("Selecione o profissional", CABECALHOS_PROFISSIONAIS,
                                        linhas, coluna_chave=1)

    def mostra_clinicas(self, lista_dados: list):
        self.mostra_tabela("Clinicas cadastradas", CABECALHOS, self.__linhas(lista_dados))

    def __linhas(self, lista_dados: list) -> list:
        return [[d["nome"], d["cidade"], d["descricao"], d["funcionamento"], d["profissionais"]]
                for d in lista_dados]
