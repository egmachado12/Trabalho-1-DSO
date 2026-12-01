from view.tela_abstrata import TelaAbstrata


class TelaSistema(TelaAbstrata):
    def tela_opcoes(self) -> int:
        return self.abre_menu("Sistema de Clinicas", [
            (1, "Pessoas (pacientes e profissionais)"),
            (2, "Clinicas"),
            (3, "Tipos de atendimento"),
            (4, "Atendimentos"),
            (5, "Pagamentos"),
            (6, "Relatorios"),
        ], texto_sair="Sair do sistema")
