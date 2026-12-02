from dao.tipo_atendimento_dao import TipoAtendimentoDAO
from exceptions.tipo_atendimento_duplicado_exception import TipoAtendimentoDuplicadoException
from exceptions.tipo_atendimento_nao_encontrado_exception import (
    TipoAtendimentoNaoEncontradoException,
)
from model.tipo_atendimento import TipoAtendimento
from view.tela_tipo_atendimento import TelaTipoAtendimento


class ControladorTiposAtendimento:
    def __init__(self, controlador_sistema):
        self.__controlador_sistema = controlador_sistema
        self.__tela_tipo = TelaTipoAtendimento()
        self.__tipo_dao = TipoAtendimentoDAO()

    @property
    def tipos(self) -> list:
        return self.__tipo_dao.get_all()

    # ---------- Busca (usada tambem pelos outros controladores) ----------

    def pega_tipo_por_nome(self, nome: str) -> TipoAtendimento:
        tipo = self.__tipo_dao.get(nome)
        if tipo is None:
            raise TipoAtendimentoNaoEncontradoException(nome)
        return tipo

    def __verifica_nome_livre(self, nome: str):
        if self.__tipo_dao.get(nome) is not None:
            raise TipoAtendimentoDuplicadoException(nome)

    # ---------- Inclusao, alteracao, exclusao e listagem ----------

    def incluir(self):
        dados = self.__tela_tipo.pega_dados_tipo()
        if dados is None:
            return
        try:
            self.__verifica_nome_livre(dados["nome"])
            self.__tipo_dao.add(TipoAtendimento(dados["nome"], dados["descricao"]))
            self.__tela_tipo.mostra_mensagem("Tipo de atendimento cadastrado com sucesso!")
        except TipoAtendimentoDuplicadoException as erro:
            self.__tela_tipo.mostra_mensagem(str(erro))

    def alterar(self):
        if not self.__tem_tipos():
            return
        nome = self.__tela_tipo.seleciona_tipo(self.__dados_de_todos())
        if nome is None:
            return
        try:
            tipo = self.pega_tipo_por_nome(nome)
            dados = self.__tela_tipo.pega_dados_tipo(
                alterando=True, dados_atuais=self.__dados_do_tipo(tipo))
            if dados is None:
                return
            tipo.descricao = dados["descricao"]
            self.__tipo_dao.add(tipo)
            self.__tela_tipo.mostra_mensagem("Tipo de atendimento alterado com sucesso!")
        except TipoAtendimentoNaoEncontradoException as erro:
            self.__tela_tipo.mostra_mensagem(str(erro))

    def excluir(self):
        if not self.__tem_tipos():
            return
        nome = self.__tela_tipo.seleciona_tipo(self.__dados_de_todos())
        if nome is None:
            return
        try:
            tipo = self.pega_tipo_por_nome(nome)
            self.__tipo_dao.remove(tipo.nome)
            self.__tela_tipo.mostra_mensagem("Tipo de atendimento excluido com sucesso!")
        except TipoAtendimentoNaoEncontradoException as erro:
            self.__tela_tipo.mostra_mensagem(str(erro))

    def listar(self):
        if not self.__tem_tipos():
            return
        self.__tela_tipo.mostra_tipos(self.__dados_de_todos())

    def __dados_de_todos(self) -> list:
        return [self.__dados_do_tipo(tipo) for tipo in self.tipos]

    def __dados_do_tipo(self, tipo: TipoAtendimento) -> dict:
        return {"nome": tipo.nome, "descricao": tipo.descricao}

    def __tem_tipos(self) -> bool:
        if not self.tipos:
            self.__tela_tipo.mostra_mensagem("Nenhum tipo de atendimento cadastrado.")
            return False
        return True

    # ---------- Menu ----------

    def abre_tela(self):
        opcoes = {
            1: self.incluir,
            2: self.alterar,
            3: self.excluir,
            4: self.listar,
        }
        while True:
            opcao = self.__tela_tipo.tela_opcoes()
            if opcao == 0:
                return
            opcoes[opcao]()
