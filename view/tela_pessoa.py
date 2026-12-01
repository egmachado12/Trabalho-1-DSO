from view.tela_abstrata import TelaAbstrata

CABECALHOS = ["Tipo", "Nome", "CPF", "Celular", "Nascimento", "Idade",
              "Especialidade", "Registro"]
CHAVES = ["tipo", "nome", "cpf", "celular", "data_nascimento", "idade",
          "especialidade", "registro_profissional"]


class TelaPessoa(TelaAbstrata):
    def tela_opcoes(self) -> int:
        return self.abre_menu("Pessoas", [
            (1, "Incluir paciente"),
            (2, "Incluir profissional"),
            (3, "Alterar pessoa"),
            (4, "Excluir pessoa"),
            (5, "Listar pessoas"),
        ])

    def pega_dados_paciente(self, alterando: bool = False, dados_atuais: dict = None):
        campos = [("nome", "Nome", "texto"), ("celular", "Celular", "texto")]
        if not alterando:
            campos.append(("cpf", "CPF", "texto"))
        campos.append(("data_nascimento", "Data de nascimento", "data"))
        titulo = "Alterar paciente" if alterando else "Novo paciente"
        return self.abre_formulario(titulo, campos, dados_atuais)

    def pega_dados_profissional(self, alterando: bool = False, dados_atuais: dict = None):
        campos = [("nome", "Nome", "texto"), ("celular", "Celular", "texto")]
        if not alterando:
            campos.append(("cpf", "CPF", "texto"))
        campos.append(("especialidade", "Especialidade", "texto"))
        campos.append(("registro_profissional", "Registro profissional", "texto"))
        titulo = "Alterar profissional" if alterando else "Novo profissional"
        return self.abre_formulario(titulo, campos, dados_atuais)

    def seleciona_pessoa(self, lista_dados: list):
        """Mostra as pessoas em uma tabela e devolve o CPF da escolhida, ou None."""
        return self.seleciona_na_tabela("Selecione a pessoa", CABECALHOS,
                                        self.__linhas(lista_dados), coluna_chave=2)

    def mostra_pessoas(self, lista_dados: list):
        self.mostra_tabela("Pessoas cadastradas", CABECALHOS, self.__linhas(lista_dados))

    def __linhas(self, lista_dados: list) -> list:
        return [[dados.get(chave, "-") for chave in CHAVES] for dados in lista_dados]
