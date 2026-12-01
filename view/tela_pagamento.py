import FreeSimpleGUI as sg

from view.tela_abstrata import TelaAbstrata, BOTAO_SECUNDARIO, COR_DESTAQUE, FONTE_TITULO

CABECALHOS = ["Codigo", "Atendimento", "Paciente", "Data", "Valor pago",
              "Forma de pagamento", "Restante do atendimento"]
CHAVES = ["codigo", "atendimento", "paciente", "data", "valor_pago",
          "forma", "restante"]
FORMAS = {"Dinheiro": "dinheiro", "PIX": "pix", "Cartao de credito": "cartao"}


class TelaPagamento(TelaAbstrata):
    def tela_opcoes(self) -> int:
        return self.abre_menu("Pagamentos", [
            (1, "Incluir pagamento"),
            (2, "Alterar pagamento"),
            (3, "Excluir pagamento"),
            (4, "Listar pagamentos"),
        ])

    def pega_dados_pagamento(self, atendimentos: list = None, dados_atuais: dict = None):
        """atendimentos: lista de (codigo, texto) para escolher (so na inclusao).
        Devolve codigo_atendimento (na inclusao), data, valor_pago, tipo_forma e dados_forma,
        ou None se cancelar."""
        dados_atuais = dados_atuais or {}
        alterando = atendimentos is None
        forma_atual = next((t for t, v in FORMAS.items()
                            if v == dados_atuais.get("tipo_forma")), "Dinheiro")
        extra = dados_atuais.get("dados_forma", {})

        rotulo = (24, 1)
        layout = [[sg.Text("Alterar pagamento" if alterando else "Novo pagamento",
                           font=FONTE_TITULO, text_color=COR_DESTAQUE)],
                  [sg.HorizontalSeparator()]]
        if not alterando:
            layout.append([sg.Text("Atendimento", size=rotulo),
                           sg.Combo([t for _, t in atendimentos], key="atendimento",
                                    size=(48, 1), readonly=True)])
        layout += [
            [sg.Text("Data (dd/mm/aaaa)", size=rotulo),
             sg.Input(self._formata(dados_atuais.get("data", "")), key="data", size=(30, 1))],
            [sg.Text("Valor pago (R$)", size=rotulo),
             sg.Input(self._formata(dados_atuais.get("valor_pago", "")), key="valor_pago",
                      size=(30, 1))],
            [sg.Text("Forma de pagamento", size=rotulo),
             sg.Combo(list(FORMAS), default_value=forma_atual, key="forma", size=(28, 1),
                      readonly=True, enable_events=True)],
            # Campos que so aparecem para PIX ou cartao
            [sg.pin(sg.Column([[sg.Text("CPF do pagador", size=rotulo),
                                sg.Input(extra.get("cpf_pagador", ""), key="cpf_pagador",
                                         size=(30, 1))]],
                              key="-PIX-", visible=forma_atual == "PIX", pad=(0, 0)))],
            [sg.pin(sg.Column([[sg.Text("Numero do cartao", size=rotulo),
                                sg.Input(extra.get("numero_cartao", ""), key="numero_cartao",
                                         size=(30, 1))],
                               [sg.Text("Bandeira", size=rotulo),
                                sg.Input(extra.get("bandeira", ""), key="bandeira",
                                         size=(30, 1))]],
                              key="-CARTAO-", visible=forma_atual == "Cartao de credito",
                              pad=(0, 0)))],
            [sg.HorizontalSeparator()],
            [sg.Button("Salvar", key="-SALVAR-", size=(12, 1), bind_return_key=True),
             sg.Button("Cancelar", key="-CANCELAR-", size=(12, 1),
                       button_color=BOTAO_SECUNDARIO)],
        ]

        janela = sg.Window("Pagamento", layout, finalize=True)
        while True:
            evento, valores = janela.read()
            if evento in (None, "-CANCELAR-"):
                janela.close()
                return None
            if evento == "forma":       # mostra so os campos da forma escolhida
                janela["-PIX-"].update(visible=valores["forma"] == "PIX")
                janela["-CARTAO-"].update(visible=valores["forma"] == "Cartao de credito")
                continue
            try:
                dados = self.__monta_dados(valores, atendimentos)
                janela.close()
                return dados
            except ValueError as erro:
                self.mostra_mensagem(str(erro))

    def __monta_dados(self, valores: dict, atendimentos: list) -> dict:
        dados = {}
        if atendimentos is not None:
            codigo = next((c for c, t in atendimentos if t == valores["atendimento"]), None)
            if codigo is None:
                raise ValueError("Escolha um atendimento.")
            dados["codigo_atendimento"] = codigo
        dados["data"] = self._converte(valores["data"], "Data", "data")
        dados["valor_pago"] = self._converte(valores["valor_pago"], "Valor pago", "decimal")
        dados["tipo_forma"] = FORMAS[valores["forma"]]
        if dados["tipo_forma"] == "pix":
            dados["dados_forma"] = {
                "cpf_pagador": self._converte(valores["cpf_pagador"], "CPF do pagador", "texto")}
        elif dados["tipo_forma"] == "cartao":
            dados["dados_forma"] = {
                "numero_cartao": self._converte(valores["numero_cartao"], "Numero do cartao",
                                                "texto"),
                "bandeira": self._converte(valores["bandeira"], "Bandeira", "texto")}
        else:
            dados["dados_forma"] = {}
        return dados

    def seleciona_pagamento(self, lista_dados: list):
        """Devolve o codigo do pagamento escolhido na tabela, ou None."""
        return self.seleciona_na_tabela("Selecione o pagamento", CABECALHOS,
                                        self.__linhas(lista_dados), coluna_chave=0)

    def mostra_pagamentos(self, lista_dados: list):
        self.mostra_tabela("Pagamentos", CABECALHOS, self.__linhas(lista_dados))

    def __linhas(self, lista_dados: list) -> list:
        return [[dados[chave] for chave in CHAVES] for dados in lista_dados]
