import FreeSimpleGUI as sg

from view.tela_abstrata import TelaAbstrata, COR_DESTAQUE, FONTE_TITULO, BOTAO_SECUNDARIO


class TelaRelatorio(TelaAbstrata):
    def tela_opcoes(self) -> int:
        return self.abre_menu("Relatorios", [
            (1, "Clinicas com mais atendimentos"),
            (2, "Atendimentos mais caros e mais baratos"),
            (3, "Procedimentos mais realizados"),
            (4, "Procedimentos mais caros e mais baratos"),
        ])

    def mostra_relatorio(self, titulo: str, linhas: list):
        layout = [
            [sg.Text(titulo.capitalize(), font=FONTE_TITULO, text_color=COR_DESTAQUE)],
            [sg.HorizontalSeparator()],
        ]
        for linha in linhas:
            destaque = linha.endswith(":")          # "Mais caro(s):", "Mais barato(s):"
            fonte = ("Segoe UI", 11, "bold") if destaque else ("Segoe UI", 11)
            layout.append([sg.Text(linha.strip(), font=fonte, pad=((6 if destaque else 24), 3))])
        layout.append([sg.HorizontalSeparator()])
        layout.append([sg.Button("Fechar", size=(12, 1), button_color=BOTAO_SECUNDARIO)])
        janela = sg.Window(titulo.capitalize(), layout, finalize=True)
        janela.read()
        janela.close()
