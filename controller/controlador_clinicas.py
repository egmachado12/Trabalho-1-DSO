from dao.clinica_dao import ClinicaDAO
from exceptions.clinica_duplicada_exception import ClinicaDuplicadaException
from exceptions.clinica_nao_encontrada_exception import ClinicaNaoEncontradaException
from exceptions.pessoa_nao_encontrada_exception import PessoaNaoEncontradaException
from model.clinica import Clinica
from model.profissional import Profissional
from view.tela_clinica import TelaClinica


class ControladorClinicas:
    def __init__(self, controlador_sistema):
        self.__controlador_sistema = controlador_sistema
        self.__tela_clinica = TelaClinica()
        self.__clinica_dao = ClinicaDAO()
        self.__religa_profissionais()

    @property
    def clinicas(self) -> list:
        return self.__clinica_dao.get_all()

    # ---------- Persistencia ----------

    def __religa_profissionais(self):
        # clinicas.pkl guarda copias dos profissionais. Ao abrir o sistema,
        # troca cada copia pelo objeto do cadastro de pessoas.
        controlador_pessoas = self.__controlador_sistema.controlador_pessoas
        for clinica in self.clinicas:
            for copia in list(clinica.profissionais):
                try:
                    profissional = controlador_pessoas.pega_profissional_por_cpf(copia.cpf)
                    clinica.remover_profissional(copia)
                    clinica.adicionar_profissional(profissional)
                except PessoaNaoEncontradaException:
                    pass    # foi excluido do cadastro: mantem a copia

    # ---------- Busca (usada tambem pelos outros controladores) ----------

    def pega_clinica_por_nome(self, nome: str) -> Clinica:
        clinica = self.__clinica_dao.get(nome)
        if clinica is None:
            raise ClinicaNaoEncontradaException(nome)
        return clinica

    def __verifica_nome_livre(self, nome: str):
        if self.__clinica_dao.get(nome) is not None:
            raise ClinicaDuplicadaException(nome)

    # ---------- Inclusao, alteracao, exclusao e listagem ----------

    def incluir(self):
        dados = self.__tela_clinica.pega_dados_clinica()
        if dados is None:
            return
        try:
            self.__verifica_nome_livre(dados["nome"])
            clinica = Clinica(dados["nome"], dados["cidade"], dados["descricao"],
                              dados["hora_abertura"], dados["hora_fechamento"])
            self.__clinica_dao.add(clinica)
            self.__tela_clinica.mostra_mensagem("Clinica cadastrada com sucesso!")
        except ClinicaDuplicadaException as erro:
            self.__tela_clinica.mostra_mensagem(str(erro))

    def alterar(self):
        if not self.__tem_clinicas():
            return
        nome = self.__tela_clinica.seleciona_clinica(self.__dados_de_todas())
        if nome is None:
            return
        try:
            clinica = self.pega_clinica_por_nome(nome)
            dados = self.__tela_clinica.pega_dados_clinica(
                alterando=True, dados_atuais=self.__dados_para_formulario(clinica))
            if dados is None:
                return
            clinica.cidade = dados["cidade"]
            clinica.descricao = dados["descricao"]
            clinica.hora_abertura = dados["hora_abertura"]
            clinica.hora_fechamento = dados["hora_fechamento"]
            self.__clinica_dao.add(clinica)
            self.__tela_clinica.mostra_mensagem("Clinica alterada com sucesso!")
        except ClinicaNaoEncontradaException as erro:
            self.__tela_clinica.mostra_mensagem(str(erro))

    def excluir(self):
        if not self.__tem_clinicas():
            return
        nome = self.__tela_clinica.seleciona_clinica(self.__dados_de_todas())
        if nome is None:
            return
        try:
            clinica = self.pega_clinica_por_nome(nome)
            self.__clinica_dao.remove(clinica.nome)
            self.__tela_clinica.mostra_mensagem("Clinica excluida com sucesso!")
        except ClinicaNaoEncontradaException as erro:
            self.__tela_clinica.mostra_mensagem(str(erro))

    def listar(self):
        if not self.__tem_clinicas():
            return
        self.__tela_clinica.mostra_clinicas(self.__dados_de_todas())

    def __dados_de_todas(self) -> list:
        return [self.__dados_da_clinica(clinica) for clinica in self.clinicas]

    def __dados_da_clinica(self, clinica: Clinica) -> dict:
        nomes_profissionais = [p.nome for p in clinica.profissionais]
        return {
            "nome": clinica.nome,
            "cidade": clinica.cidade,
            "descricao": clinica.descricao,
            "funcionamento": f"{clinica.hora_abertura.strftime('%H:%M')} "
                             f"as {clinica.hora_fechamento.strftime('%H:%M')}",
            "profissionais": ", ".join(nomes_profissionais) or "nenhum",
        }

    def __dados_para_formulario(self, clinica: Clinica) -> dict:
        return {"cidade": clinica.cidade, "descricao": clinica.descricao,
                "hora_abertura": clinica.hora_abertura,
                "hora_fechamento": clinica.hora_fechamento}

    def __dados_dos_profissionais(self, profissionais: list) -> list:
        return [{"nome": p.nome, "cpf": p.cpf, "especialidade": p.especialidade}
                for p in profissionais]

    # ---------- Profissionais da clinica (agregacao) ----------

    def adicionar_profissional(self):
        if not self.__tem_clinicas():
            return
        nome = self.__tela_clinica.seleciona_clinica(self.__dados_de_todas())
        if nome is None:
            return
        controlador_pessoas = self.__controlador_sistema.controlador_pessoas
        profissionais = [p for p in controlador_pessoas.pessoas if isinstance(p, Profissional)]
        if not profissionais:
            self.__tela_clinica.mostra_mensagem("Nenhum profissional cadastrado.")
            return
        cpf = self.__tela_clinica.seleciona_profissional(
            self.__dados_dos_profissionais(profissionais))
        if cpf is None:
            return
        try:
            clinica = self.pega_clinica_por_nome(nome)
            profissional = controlador_pessoas.pega_profissional_por_cpf(cpf)
            clinica.adicionar_profissional(profissional)
            self.__clinica_dao.add(clinica)
            self.__tela_clinica.mostra_mensagem(
                f"{profissional.nome} agora atende na clinica {clinica.nome}.")
        except (ClinicaNaoEncontradaException, PessoaNaoEncontradaException) as erro:
            self.__tela_clinica.mostra_mensagem(str(erro))

    def remover_profissional(self):
        if not self.__tem_clinicas():
            return
        nome = self.__tela_clinica.seleciona_clinica(self.__dados_de_todas())
        if nome is None:
            return
        try:
            clinica = self.pega_clinica_por_nome(nome)
            if not clinica.profissionais:
                self.__tela_clinica.mostra_mensagem("Essa clinica nao tem profissionais.")
                return
            cpf = self.__tela_clinica.seleciona_profissional(
                self.__dados_dos_profissionais(clinica.profissionais))
            if cpf is None:
                return
            controlador_pessoas = self.__controlador_sistema.controlador_pessoas
            profissional = controlador_pessoas.pega_profissional_por_cpf(cpf)
            clinica.remover_profissional(profissional)
            self.__clinica_dao.add(clinica)
            self.__tela_clinica.mostra_mensagem("Profissional removido da clinica.")
        except (ClinicaNaoEncontradaException, PessoaNaoEncontradaException) as erro:
            self.__tela_clinica.mostra_mensagem(str(erro))

    def __tem_clinicas(self) -> bool:
        if not self.clinicas:
            self.__tela_clinica.mostra_mensagem("Nenhuma clinica cadastrada.")
            return False
        return True

    # ---------- Menu ----------

    def abre_tela(self):
        opcoes = {
            1: self.incluir,
            2: self.alterar,
            3: self.excluir,
            4: self.listar,
            5: self.adicionar_profissional,
            6: self.remover_profissional,
        }
        while True:
            opcao = self.__tela_clinica.tela_opcoes()
            if opcao == 0:
                return
            opcoes[opcao]()
