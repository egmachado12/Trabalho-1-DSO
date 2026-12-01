from abc import ABC, abstractmethod
from datetime import datetime

import FreeSimpleGUI as sg

# ---------- Visual do sistema (vale para todas as telas) ----------

COR_FUNDO = "#F3F6F8"
COR_TEXTO = "#1E2A33"
COR_DESTAQUE = "#1F7A8C"
COR_SECUNDARIA = "#5C6B73"
FONTE = ("Segoe UI", 11)
FONTE_TITULO = ("Segoe UI", 18, "bold")
FONTE_SUBTITULO = ("Segoe UI", 10)

sg.theme_add_new("Clinicas", {
    "BACKGROUND": COR_FUNDO,
    "TEXT": COR_TEXTO,
    "INPUT": "#FFFFFF",
    "TEXT_INPUT": COR_TEXTO,
    "SCROLL": "#C9D3D9",
    "BUTTON": ("#FFFFFF", COR_DESTAQUE),
    "PROGRESS": (COR_DESTAQUE, "#D9E2E7"),
    "BORDER": 1,
    "SLIDER_DEPTH": 0,
    "PROGRESS_DEPTH": 0,
})
sg.theme("Clinicas")
sg.set_options(font=FONTE, element_padding=(6, 5), margins=(24, 20))

BOTAO_SECUNDARIO = ("#FFFFFF", COR_SECUNDARIA)


class TelaAbstrata(ABC):
    """Classe mae de todas as telas: guarda o visual e os componentes comuns."""

    @abstractmethod
    def tela_opcoes(self) -> int:
        pass

    # ---------- Mensagens ----------

    def mostra_mensagem(self, mensagem: str):
        """Mensagem com o botao OK centralizado. Espera o usuario clicar."""
        layout = [
            [sg.Text(mensagem, justification="center", pad=(10, (4, 14)))],
            [sg.Button("OK", size=(10, 1), bind_return_key=True)],
        ]
        janela = sg.Window("Sistema de Clinicas", layout, element_justification="center",
                           keep_on_top=True, finalize=True)
        janela.read()
        janela.close()

    def mostra_mensagem_rapida(self, mensagem: str, segundos: float = 1.5):
        """Mensagem sem botao que fecha sozinha depois de alguns segundos."""
        layout = [[sg.Text(mensagem, justification="center", pad=(20, 12))]]
        janela = sg.Window("Sistema de Clinicas", layout, element_justification="center",
                           keep_on_top=True, no_titlebar=True, finalize=True)
        janela.read(timeout=int(segundos * 1000))
        janela.close()

    # ---------- Menu ----------

    def abre_menu(self, titulo: str, opcoes: list, texto_sair: str = "Voltar") -> int:
        """opcoes: lista de (numero, texto). Devolve o numero escolhido ou 0."""
        layout = [
            [sg.Text(titulo, font=FONTE_TITULO, text_color=COR_DESTAQUE)],
            [sg.Text("Escolha uma opcao", font=FONTE_SUBTITULO, text_color=COR_SECUNDARIA)],
            [sg.HorizontalSeparator()],
        ]
        # As chaves dos botoes sao textos ("-OPCAO-1-"), e nao numeros, porque o
        # FreeSimpleGUI numera sozinho os elementos sem chave (0, 1, ...) e
        # um botao com chave 0 entraria em conflito com eles.
        for numero, texto in opcoes:
            layout.append([sg.Button(texto, key=f"-OPCAO-{numero}-", size=(36, 1))])
        layout.append([sg.HorizontalSeparator()])
        layout.append([sg.Button(texto_sair, key="-OPCAO-0-", size=(36, 1),
                                 button_color=BOTAO_SECUNDARIO)])

        janela = sg.Window(titulo, layout, element_justification="center", finalize=True)
        evento, _ = janela.read()
        janela.close()
        if evento is None:          # fechou a janela no X
            return 0
        return int(evento.split("-")[2])   # "-OPCAO-3-" -> 3

    # ---------- Formulario ----------

    def abre_formulario(self, titulo: str, campos: list, valores_iniciais: dict = None):
        """campos: lista de (chave, rotulo, tipo) ou (chave, rotulo, "escolha", opcoes).
        Tipos: texto, data, hora, decimal, inteiro e escolha (lista de opcoes).
        Para "escolha", opcoes e uma lista de (valor, texto_mostrado).
        Devolve um dicionario com os valores convertidos, ou None se cancelar."""
        valores_iniciais = valores_iniciais or {}
        layout = [
            [sg.Text(titulo, font=FONTE_TITULO, text_color=COR_DESTAQUE)],
            [sg.HorizontalSeparator()],
        ]
        dicas = {"data": " (dd/mm/aaaa)", "hora": " (hh:mm)"}
        largura = max(len(c[1] + dicas.get(c[2], "")) for c in campos) + 4
        for campo in campos:
            chave, rotulo, tipo = campo[0], campo[1], campo[2]
            if tipo == "escolha":
                opcoes = campo[3]
                textos = [texto for _, texto in opcoes]
                atual = next((t for v, t in opcoes if v == valores_iniciais.get(chave)), "")
                entrada = sg.Combo(textos, default_value=atual, key=chave, size=(38, 1),
                                   readonly=True)
            else:
                entrada = sg.Input(self._formata(valores_iniciais.get(chave, "")),
                                   key=chave, size=(30, 1))
            layout.append([sg.Text(rotulo + dicas.get(tipo, ""), size=(largura, 1)), entrada])
        layout.append([sg.HorizontalSeparator()])
        layout.append([
            sg.Button("Salvar", key="-SALVAR-", size=(12, 1), bind_return_key=True),
            sg.Button("Cancelar", key="-CANCELAR-", size=(12, 1), button_color=BOTAO_SECUNDARIO),
        ])

        janela = sg.Window(titulo, layout, finalize=True)
        while True:
            evento, valores = janela.read()
            if evento in (None, "-CANCELAR-"):
                janela.close()
                return None
            try:
                dados = {}
                for campo in campos:
                    chave, rotulo, tipo = campo[0], campo[1], campo[2]
                    if tipo == "escolha":
                        dados[chave] = self.__valor_escolhido(valores[chave], rotulo, campo[3])
                    else:
                        dados[chave] = self._converte(valores[chave], rotulo, tipo)
                janela.close()
                return dados
            except ValueError as erro:
                self.mostra_mensagem(str(erro))

    def __valor_escolhido(self, texto: str, rotulo: str, opcoes: list):
        for valor, texto_opcao in opcoes:
            if texto_opcao == texto:
                return valor
        raise ValueError(f"Escolha uma opcao em '{rotulo}'.")

    def _converte(self, texto: str, rotulo: str, tipo: str):
        """Converte o texto digitado no tipo certo. Lanca ValueError se for invalido."""
        texto = texto.strip()
        if not texto:
            raise ValueError(f"O campo '{rotulo}' nao pode ficar vazio.")
        try:
            if tipo == "data":
                return datetime.strptime(texto, "%d/%m/%Y").date()
            if tipo == "hora":
                return datetime.strptime(texto, "%H:%M").time()
            if tipo == "decimal":
                numero = float(texto.replace(",", "."))
                if numero <= 0:
                    raise ValueError
                return numero
            if tipo == "inteiro":
                return int(texto)
        except ValueError:
            formatos = {"data": "dd/mm/aaaa", "hora": "hh:mm",
                        "decimal": "um numero maior que zero, ex.: 150.00", "inteiro": "um numero inteiro"}
            raise ValueError(f"O campo '{rotulo}' esta invalido. Use {formatos[tipo]}.")
        return texto

    def _formata(self, valor) -> str:
        if hasattr(valor, "strftime") and hasattr(valor, "year"):
            return valor.strftime("%d/%m/%Y")
        if hasattr(valor, "strftime"):
            return valor.strftime("%H:%M")
        return str(valor)

    # ---------- Tabelas ----------

    def mostra_tabela(self, titulo: str, cabecalhos: list, linhas: list):
        layout = [
            [sg.Text(titulo, font=FONTE_TITULO, text_color=COR_DESTAQUE)],
            [self.__tabela(cabecalhos, linhas, "-TABELA-")],
            [sg.Button("Fechar", size=(12, 1), button_color=BOTAO_SECUNDARIO)],
        ]
        janela = sg.Window(titulo, layout, finalize=True)
        janela.read()
        janela.close()

    def seleciona_na_tabela(self, titulo: str, cabecalhos: list, linhas: list,
                            coluna_chave: int = None):
        """Mostra a tabela e devolve o valor da coluna_chave da linha escolhida, ou None.
        Sem coluna_chave, devolve a posicao (indice) da linha escolhida."""
        layout = [
            [sg.Text(titulo, font=FONTE_TITULO, text_color=COR_DESTAQUE)],
            [sg.Text("Clique em uma linha e depois em Selecionar",
                     font=FONTE_SUBTITULO, text_color=COR_SECUNDARIA)],
            [self.__tabela(cabecalhos, linhas, "-TABELA-")],
            [sg.Button("Selecionar", key="-OK-", size=(12, 1)),
             sg.Button("Cancelar", key="-CANCELAR-", size=(12, 1), button_color=BOTAO_SECUNDARIO)],
        ]
        janela = sg.Window(titulo, layout, finalize=True)
        while True:
            evento, valores = janela.read()
            if evento in (None, "-CANCELAR-"):
                janela.close()
                return None
            if valores["-TABELA-"]:
                indice = valores["-TABELA-"][0]
                janela.close()
                return indice if coluna_chave is None else linhas[indice][coluna_chave]
            self.mostra_mensagem("Selecione uma linha da tabela.")

    def __tabela(self, cabecalhos: list, linhas: list, chave: str):
        larguras = [max([len(str(c))] + [len(str(l[i])) for l in linhas]) + 2
                    for i, c in enumerate(cabecalhos)]
        return sg.Table(
            values=linhas, headings=cabecalhos, key=chave,
            auto_size_columns=False, col_widths=[min(w, 40) for w in larguras],
            num_rows=min(max(len(linhas), 3), 12), justification="left",
            select_mode=sg.TABLE_SELECT_MODE_BROWSE,
            header_background_color=COR_DESTAQUE, header_text_color="#FFFFFF",
            alternating_row_color="#E6EEF1", selected_row_colors=("#FFFFFF", COR_SECUNDARIA),
            row_height=28,
        )
