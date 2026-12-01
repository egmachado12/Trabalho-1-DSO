from view.tela_abstrata import TelaAbstrata

CABECALHOS = ["Nome", "Descricao"]


class TelaTipoAtendimento(TelaAbstrata):
    def tela_opcoes(self) -> int:
        return self.abre_menu("Tipos de atendimento", [
            (1, "Incluir tipo de atendimento"),
            (2, "Alterar tipo de atendimento"),
            (3, "Excluir tipo de atendimento"),
            (4, "Listar tipos de atendimento"),
        ])

    def pega_dados_tipo(self, alterando: bool = False, dados_atuais: dict = None):
        campos = [] if alterando else [("nome", "Nome (ex.: Consulta, Exame)", "texto")]
        campos.append(("descricao", "Descricao", "texto"))
        titulo = "Alterar tipo de atendimento" if alterando else "Novo tipo de atendimento"
        return self.abre_formulario(titulo, campos, dados_atuais)

    def seleciona_tipo(self, lista_dados: list):
        """Devolve o nome do tipo escolhido na tabela, ou None."""
        return self.seleciona_na_tabela("Selecione o tipo de atendimento", CABECALHOS,
                                        self.__linhas(lista_dados), coluna_chave=0)

    def mostra_tipos(self, lista_dados: list):
        self.mostra_tabela("Tipos de atendimento", CABECALHOS, self.__linhas(lista_dados))

    def __linhas(self, lista_dados: list) -> list:
        return [[dados["nome"], dados["descricao"]] for dados in lista_dados]
