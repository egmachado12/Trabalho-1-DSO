from dao.pagamento_dao import PagamentoDAO
from exceptions.atendimento_nao_encontrado_exception import AtendimentoNaoEncontradoException
from exceptions.pagamento_apos_data_exception import PagamentoAposDataException
from exceptions.pagamento_nao_encontrado_exception import PagamentoNaoEncontradoException
from exceptions.pessoa_nao_encontrada_exception import PessoaNaoEncontradaException
from exceptions.valor_excedente_exception import ValorExcedenteException
from model.atendimento import Atendimento
from model.cartao_credito import CartaoCredito
from model.pagamento import Pagamento
from model.pix import Pix
from view.tela_pagamento import TelaPagamento


class ControladorPagamentos:
    def __init__(self, controlador_sistema):
        self.__controlador_sistema = controlador_sistema
        self.__tela_pagamento = TelaPagamento()
        self.__pagamento_dao = PagamentoDAO()
        self.__proximo_codigo = max((p.codigo for p in self.pagamentos), default=0) + 1
        self.__religa_referencias()

    @property
    def pagamentos(self) -> list:
        return self.__pagamento_dao.get_all()

    #Persistencia

    def __religa_referencias(self):
        # pagamentos.pkl guarda copias do atendimento e do paciente. Sem trocar
        # pelos originais, o "is" do valor_pago nunca encontraria os pagamentos.
        atendimentos = self.__controlador_sistema.controlador_atendimentos
        pessoas = self.__controlador_sistema.controlador_pessoas
        for pagamento in self.pagamentos:
            try:
                pagamento.atendimento = atendimentos.pega_atendimento_por_codigo(
                    pagamento.atendimento.codigo)
                pagamento.paciente = pessoas.pega_paciente_por_cpf(pagamento.paciente.cpf)
            except (AtendimentoNaoEncontradoException, PessoaNaoEncontradaException):
                pass    # foi excluido do cadastro: mantem a copia

    #Busca

    def pega_pagamento_por_codigo(self, codigo: int) -> Pagamento:
        pagamento = self.__pagamento_dao.get(codigo)
        if pagamento is None:
            raise PagamentoNaoEncontradoException(codigo)
        return pagamento

    #Valores pagos e restantes de um atendimento

    def valor_pago(self, atendimento: Atendimento) -> float:
        total = 0.0
        for pagamento in self.pagamentos:
            if pagamento.atendimento is atendimento:
                total += pagamento.valor_pago
        return total

    def valor_restante(self, atendimento: Atendimento) -> float:
        return round(atendimento.valor_total() - self.valor_pago(atendimento), 2)

    #Regras de negocio do pagamento

    def __verifica_data(self, data, atendimento: Atendimento):
        if data > atendimento.data:
            raise PagamentoAposDataException(atendimento.data)

    def __verifica_valor(self, valor_pago: float, valor_restante: float):
        if valor_pago > valor_restante:
            raise ValorExcedenteException(valor_pago, valor_restante)

    #Inclusao, alteracao, exclusao e listagem

    def incluir(self):
        atendimentos = self.__controlador_sistema.controlador_atendimentos.atendimentos
        if not atendimentos:
            self.__tela_pagamento.mostra_mensagem(
                "Nenhum atendimento cadastrado. Cadastre um atendimento antes do pagamento.")
            return
        opcoes = [(a.codigo, f"Atendimento {a.codigo} - {a.paciente.nome} - "
                             f"{a.data.strftime('%d/%m/%Y')} - "
                             f"restante R${self.valor_restante(a):.2f}")
                  for a in atendimentos]
        dados = self.__tela_pagamento.pega_dados_pagamento(opcoes)
        if dados is None:
            return
        try:
            controlador_atendimentos = self.__controlador_sistema.controlador_atendimentos
            atendimento = controlador_atendimentos.pega_atendimento_por_codigo(
                dados["codigo_atendimento"])
            self.__verifica_data(dados["data"], atendimento)
            self.__verifica_valor(dados["valor_pago"], self.valor_restante(atendimento))
            pagamento = Pagamento(self.__proximo_codigo, dados["data"], dados["valor_pago"],
                                  atendimento, atendimento.paciente,
                                  dados["tipo_forma"], dados["dados_forma"])
            self.__pagamento_dao.add(pagamento)
            self.__proximo_codigo += 1
            self.__tela_pagamento.mostra_mensagem(
                f"Pagamento {pagamento.codigo} registrado com sucesso! "
                f"Restante do atendimento: R${self.valor_restante(atendimento):.2f}.")
        except (AtendimentoNaoEncontradoException, PagamentoAposDataException,
                ValorExcedenteException) as erro:
            self.__tela_pagamento.mostra_mensagem(str(erro))

    def alterar(self):
        if not self.__tem_pagamentos():
            return
        codigo = self.__tela_pagamento.seleciona_pagamento(self.__dados_de_todos())
        if codigo is None:
            return
        try:
            pagamento = self.pega_pagamento_por_codigo(codigo)
            dados = self.__tela_pagamento.pega_dados_pagamento(
                dados_atuais=self.__dados_para_formulario(pagamento))
            if dados is None:
                return
            atendimento = pagamento.atendimento
            self.__verifica_data(dados["data"], atendimento)
            restante_sem_este = round(self.valor_restante(atendimento) + pagamento.valor_pago, 2)
            self.__verifica_valor(dados["valor_pago"], restante_sem_este)
            pagamento.data = dados["data"]
            pagamento.valor_pago = dados["valor_pago"]
            pagamento.definir_forma_pagamento(dados["tipo_forma"], dados["dados_forma"])
            self.__pagamento_dao.add(pagamento)
            self.__tela_pagamento.mostra_mensagem("Pagamento alterado com sucesso!")
        except (PagamentoNaoEncontradoException, PagamentoAposDataException,
                ValorExcedenteException) as erro:
            self.__tela_pagamento.mostra_mensagem(str(erro))

    def excluir(self):
        if not self.__tem_pagamentos():
            return
        codigo = self.__tela_pagamento.seleciona_pagamento(self.__dados_de_todos())
        if codigo is None:
            return
        try:
            pagamento = self.pega_pagamento_por_codigo(codigo)
            self.__pagamento_dao.remove(pagamento.codigo)
            self.__tela_pagamento.mostra_mensagem("Pagamento excluido com sucesso!")
        except PagamentoNaoEncontradoException as erro:
            self.__tela_pagamento.mostra_mensagem(str(erro))

    def listar(self):
        if not self.__tem_pagamentos():
            return
        self.__tela_pagamento.mostra_pagamentos(self.__dados_de_todos())

    def __dados_de_todos(self) -> list:
        return [self.__dados_do_pagamento(p) for p in self.pagamentos]

    def __dados_do_pagamento(self, pagamento: Pagamento) -> dict:
        atendimento = pagamento.atendimento
        return {
            "codigo": pagamento.codigo,
            "atendimento": atendimento.codigo,
            "paciente": pagamento.paciente.nome,
            "data": pagamento.data.strftime("%d/%m/%Y"),
            "valor_pago": f"R${pagamento.valor_pago:.2f}",
            "forma": pagamento.forma_pagamento.descricao(),
            "restante": f"R${self.valor_restante(atendimento):.2f}",
        }

    def __dados_para_formulario(self, pagamento: Pagamento) -> dict:
        forma = pagamento.forma_pagamento
        if isinstance(forma, Pix):
            tipo, dados_forma = "pix", {"cpf_pagador": forma.cpf_pagador}
        elif isinstance(forma, CartaoCredito):
            tipo, dados_forma = "cartao", {"numero_cartao": forma.numero_cartao,
                                           "bandeira": forma.bandeira}
        else:
            tipo, dados_forma = "dinheiro", {}
        return {"data": pagamento.data, "valor_pago": pagamento.valor_pago,
                "tipo_forma": tipo, "dados_forma": dados_forma}

    def __tem_pagamentos(self) -> bool:
        if not self.pagamentos:
            self.__tela_pagamento.mostra_mensagem("Nenhum pagamento registrado.")
            return False
        return True

    #Menu

    def abre_tela(self):
        opcoes = {
            1: self.incluir,
            2: self.alterar,
            3: self.excluir,
            4: self.listar,
        }
        while True:
            opcao = self.__tela_pagamento.tela_opcoes()
            if opcao == 0:
                return
            opcoes[opcao]()
