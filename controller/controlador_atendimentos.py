from dao.atendimento_dao import AtendimentoDAO
from exceptions.atendimento_nao_encontrado_exception import AtendimentoNaoEncontradoException
from exceptions.clinica_nao_encontrada_exception import ClinicaNaoEncontradaException
from exceptions.fora_do_horario_exception import ForaDoHorarioException
from exceptions.paciente_menor_de_idade_exception import PacienteMenorDeIdadeException
from exceptions.pessoa_nao_encontrada_exception import PessoaNaoEncontradaException
from exceptions.procedimento_nao_encontrado_exception import ProcedimentoNaoEncontradoException
from exceptions.tipo_atendimento_nao_encontrado_exception import (
    TipoAtendimentoNaoEncontradoException,
)
from model.atendimento import Atendimento
from model.paciente import Paciente
from model.procedimento import Procedimento
from model.profissional import Profissional
from view.tela_atendimento import TelaAtendimento


class ControladorAtendimentos:
    def __init__(self, controlador_sistema):
        self.__controlador_sistema = controlador_sistema
        self.__tela_atendimento = TelaAtendimento()
        self.__atendimento_dao = AtendimentoDAO()
        self.__proximo_codigo = max((a.codigo for a in self.atendimentos), default=0) + 1
        self.__religa_referencias()

    @property
    def atendimentos(self) -> list:
        return self.__atendimento_dao.get_all()

    #Persistencia
    def __religa_referencias(self):
        # atendimentos.pkl guarda copias de pacientes, clinicas etc. Ao abrir o
        # sistema, troca cada copia pelo objeto do seu proprio cadastro.
        pessoas = self.__controlador_sistema.controlador_pessoas
        clinicas = self.__controlador_sistema.controlador_clinicas
        tipos = self.__controlador_sistema.controlador_tipos_atendimento
        for atendimento in self.atendimentos:
            atendimento.paciente = self.__busca_original(
                pessoas.pega_paciente_por_cpf, atendimento.paciente.cpf, atendimento.paciente)
            atendimento.profissional = self.__busca_original(
                pessoas.pega_profissional_por_cpf, atendimento.profissional.cpf,
                atendimento.profissional)
            atendimento.clinica = self.__busca_original(
                clinicas.pega_clinica_por_nome, atendimento.clinica.nome, atendimento.clinica)
            atendimento.tipo_atendimento = self.__busca_original(
                tipos.pega_tipo_por_nome, atendimento.tipo_atendimento.nome,
                atendimento.tipo_atendimento)
            for procedimento in atendimento.procedimentos:
                procedimento.profissional = self.__busca_original(
                    pessoas.pega_profissional_por_cpf, procedimento.profissional.cpf,
                    procedimento.profissional)

    def __busca_original(self, busca, chave: str, copia):
        try:
            return busca(chave)
        except (PessoaNaoEncontradaException, ClinicaNaoEncontradaException,
                TipoAtendimentoNaoEncontradoException):
            return copia    # foi excluido do cadastro: mantem a copia

    #Buscas
    def pega_atendimento_por_codigo(self, codigo: int) -> Atendimento:
        atendimento = self.__atendimento_dao.get(codigo)
        if atendimento is None:
            raise AtendimentoNaoEncontradoException(codigo)
        return atendimento

    def __pega_procedimento_por_descricao(self, atendimento: Atendimento,
                                          descricao: str) -> Procedimento:
        for procedimento in atendimento.procedimentos:
            if procedimento.descricao.lower() == descricao.lower():
                return procedimento
        raise ProcedimentoNaoEncontradoException(descricao)

    #Regras de negocio do atendimento
    def __busca_participantes(self, dados: dict) -> dict:
        controlador_pessoas = self.__controlador_sistema.controlador_pessoas
        controlador_clinicas = self.__controlador_sistema.controlador_clinicas
        controlador_tipos = self.__controlador_sistema.controlador_tipos_atendimento
        return {
            "paciente": controlador_pessoas.pega_paciente_por_cpf(dados["cpf_paciente"]),
            "profissional": controlador_pessoas.pega_profissional_por_cpf(
                dados["cpf_profissional"]),
            "clinica": controlador_clinicas.pega_clinica_por_nome(dados["nome_clinica"]),
            "tipo": controlador_tipos.pega_tipo_por_nome(dados["nome_tipo"]),
        }

    def __verifica_regras(self, participantes: dict, dados: dict):
        paciente = participantes["paciente"]
        if not paciente.maior_de_idade():
            raise PacienteMenorDeIdadeException(paciente)
        clinica = participantes["clinica"]
        if not clinica.esta_aberta(dados["hora_inicio"], dados["hora_fim"]):
            raise ForaDoHorarioException(clinica)

    #Inclusao, alteracao, exclusao e listagem
    def incluir(self):
        opcoes = self.__opcoes_do_formulario()
        if opcoes is None:
            return
        dados = self.__tela_atendimento.pega_dados_atendimento(opcoes)
        if dados is None:
            return
        try:
            participantes = self.__busca_participantes(dados)
            self.__verifica_regras(participantes, dados)
            atendimento = Atendimento(self.__proximo_codigo, dados["data"],
                                      dados["hora_inicio"], dados["hora_fim"], dados["valor"],
                                      participantes["clinica"], participantes["profissional"],
                                      participantes["tipo"], participantes["paciente"])
            self.__atendimento_dao.add(atendimento)
            self.__proximo_codigo += 1
            self.__tela_atendimento.mostra_mensagem(
                f"Atendimento {atendimento.codigo} cadastrado com sucesso!")
        except (PessoaNaoEncontradaException, ClinicaNaoEncontradaException,
                TipoAtendimentoNaoEncontradoException, PacienteMenorDeIdadeException,
                ForaDoHorarioException) as erro:
            self.__tela_atendimento.mostra_mensagem(str(erro))

    def alterar(self):
        if not self.__tem_atendimentos():
            return
        codigo = self.__tela_atendimento.seleciona_atendimento(self.__dados_de_todos())
        if codigo is None:
            return
        opcoes = self.__opcoes_do_formulario()
        if opcoes is None:
            return
        try:
            atendimento = self.pega_atendimento_por_codigo(codigo)
            dados = self.__tela_atendimento.pega_dados_atendimento(
                opcoes, self.__dados_para_formulario(atendimento))
            if dados is None:
                return
            participantes = self.__busca_participantes(dados)
            self.__verifica_regras(participantes, dados)
            atendimento.data = dados["data"]
            atendimento.hora_inicio = dados["hora_inicio"]
            atendimento.hora_fim = dados["hora_fim"]
            atendimento.valor = dados["valor"]
            atendimento.clinica = participantes["clinica"]
            atendimento.profissional = participantes["profissional"]
            atendimento.tipo_atendimento = participantes["tipo"]
            atendimento.paciente = participantes["paciente"]
            self.__atendimento_dao.add(atendimento)
            self.__tela_atendimento.mostra_mensagem("Atendimento alterado com sucesso!")
        except (AtendimentoNaoEncontradoException, PessoaNaoEncontradaException,
                ClinicaNaoEncontradaException, TipoAtendimentoNaoEncontradoException,
                PacienteMenorDeIdadeException, ForaDoHorarioException) as erro:
            self.__tela_atendimento.mostra_mensagem(str(erro))

    def excluir(self):
        if not self.__tem_atendimentos():
            return
        codigo = self.__tela_atendimento.seleciona_atendimento(self.__dados_de_todos())
        if codigo is None:
            return
        try:
            atendimento = self.pega_atendimento_por_codigo(codigo)
            controlador_pagamentos = self.__controlador_sistema.controlador_pagamentos
            if controlador_pagamentos.valor_pago(atendimento) > 0:
                self.__tela_atendimento.mostra_mensagem(
                    "Esse atendimento possui pagamentos. Exclua os pagamentos antes.")
                return
            self.__atendimento_dao.remove(atendimento.codigo)
            self.__tela_atendimento.mostra_mensagem("Atendimento excluido com sucesso!")
        except AtendimentoNaoEncontradoException as erro:
            self.__tela_atendimento.mostra_mensagem(str(erro))

    def listar(self):
        if not self.__tem_atendimentos():
            return
        self.__tela_atendimento.mostra_atendimentos(self.__dados_de_todos())

    def __dados_de_todos(self) -> list:
        return [self.__dados_do_atendimento(a) for a in self.atendimentos]

    def __dados_do_atendimento(self, atendimento: Atendimento) -> dict:
        controlador_pagamentos = self.__controlador_sistema.controlador_pagamentos
        return {
            "codigo": atendimento.codigo,
            "data": atendimento.data.strftime("%d/%m/%Y"),
            "horario": f"{atendimento.hora_inicio.strftime('%H:%M')} "
                       f"as {atendimento.hora_fim.strftime('%H:%M')}",
            "clinica": atendimento.clinica.nome,
            "tipo": atendimento.tipo_atendimento.nome,
            "paciente": atendimento.paciente.nome,
            "profissional": atendimento.profissional.nome,
            "valor": f"R${atendimento.valor:.2f}",
            "procedimentos": len(atendimento.procedimentos),
            "valor_total": f"R${atendimento.valor_total():.2f}",
            "valor_pago": f"R${controlador_pagamentos.valor_pago(atendimento):.2f}",
            "restante": f"R${controlador_pagamentos.valor_restante(atendimento):.2f}",
        }

    def __dados_para_formulario(self, atendimento: Atendimento) -> dict:
        return {
            "cpf_paciente": atendimento.paciente.cpf,
            "cpf_profissional": atendimento.profissional.cpf,
            "nome_clinica": atendimento.clinica.nome,
            "nome_tipo": atendimento.tipo_atendimento.nome,
            "data": atendimento.data,
            "hora_inicio": atendimento.hora_inicio,
            "hora_fim": atendimento.hora_fim,
            "valor": atendimento.valor,
        }

    def __opcoes_do_formulario(self):
        """Listas de (valor, texto) para o usuario escolher no formulario.
        Devolve None (e avisa) se faltar algum cadastro."""
        pessoas = self.__controlador_sistema.controlador_pessoas.pessoas
        opcoes = {
            "pacientes": [(p.cpf, f"{p.nome} (CPF {p.cpf})")
                          for p in pessoas if isinstance(p, Paciente)],
            "profissionais": self.__opcoes_profissionais(),
            "clinicas": [(c.nome, f"{c.nome} - {c.cidade}")
                         for c in self.__controlador_sistema.controlador_clinicas.clinicas],
            "tipos": [(t.nome, t.nome)
                      for t in self.__controlador_sistema.controlador_tipos_atendimento.tipos],
        }
        faltando = [nome for nome, lista in opcoes.items() if not lista]
        if faltando:
            self.__tela_atendimento.mostra_mensagem(
                "Antes de agendar, cadastre pelo menos um item em: " + ", ".join(faltando) + ".")
            return None
        return opcoes

    def __opcoes_profissionais(self) -> list:
        pessoas = self.__controlador_sistema.controlador_pessoas.pessoas
        return [(p.cpf, f"{p.nome} - {p.especialidade} (CPF {p.cpf})")
                for p in pessoas if isinstance(p, Profissional)]

    def __tem_atendimentos(self) -> bool:
        if not self.atendimentos:
            self.__tela_atendimento.mostra_mensagem("Nenhum atendimento cadastrado.")
            return False
        return True

    #Procedimentos do atendimento (composicao)
    def incluir_procedimento(self):
        atendimento = self.__escolhe_atendimento()
        if atendimento is None:
            return
        dados = self.__tela_atendimento.pega_dados_procedimento(self.__opcoes_profissionais())
        if dados is None:
            return
        try:
            controlador_pessoas = self.__controlador_sistema.controlador_pessoas
            profissional = controlador_pessoas.pega_profissional_por_cpf(
                dados["cpf_profissional"])
            atendimento.adicionar_procedimento(dados["descricao"], dados["custo"], profissional)
            self.__atendimento_dao.add(atendimento)
            self.__tela_atendimento.mostra_mensagem("Procedimento incluido com sucesso!")
        except PessoaNaoEncontradaException as erro:
            self.__tela_atendimento.mostra_mensagem(str(erro))

    def alterar_procedimento(self):
        atendimento = self.__escolhe_atendimento()
        if atendimento is None:
            return
        procedimento = self.__escolhe_procedimento(atendimento)
        if procedimento is None:
            return
        dados = self.__tela_atendimento.pega_dados_procedimento(
            self.__opcoes_profissionais(),
            {"descricao": procedimento.descricao, "custo": procedimento.custo,
             "cpf_profissional": procedimento.profissional.cpf})
        if dados is None:
            return
        try:
            controlador_pessoas = self.__controlador_sistema.controlador_pessoas
            profissional = controlador_pessoas.pega_profissional_por_cpf(
                dados["cpf_profissional"])
            procedimento.descricao = dados["descricao"]
            procedimento.custo = dados["custo"]
            procedimento.profissional = profissional
            self.__atendimento_dao.add(atendimento)
            self.__tela_atendimento.mostra_mensagem("Procedimento alterado com sucesso!")
        except PessoaNaoEncontradaException as erro:
            self.__tela_atendimento.mostra_mensagem(str(erro))

    def excluir_procedimento(self):
        atendimento = self.__escolhe_atendimento()
        if atendimento is None:
            return
        procedimento = self.__escolhe_procedimento(atendimento)
        if procedimento is None:
            return
        atendimento.remover_procedimento(procedimento)
        self.__atendimento_dao.add(atendimento)
        self.__tela_atendimento.mostra_mensagem("Procedimento excluido com sucesso!")

    def listar_procedimentos(self):
        atendimento = self.__escolhe_atendimento()
        if atendimento is None or not self.__tem_procedimentos(atendimento):
            return
        self.__tela_atendimento.mostra_procedimentos(
            atendimento.codigo, self.__dados_dos_procedimentos(atendimento))

    def __escolhe_atendimento(self):
        """Mostra a tabela de atendimentos e devolve o escolhido, ou None."""
        if not self.__tem_atendimentos():
            return None
        codigo = self.__tela_atendimento.seleciona_atendimento(self.__dados_de_todos())
        if codigo is None:
            return None
        try:
            return self.pega_atendimento_por_codigo(codigo)
        except AtendimentoNaoEncontradoException as erro:
            self.__tela_atendimento.mostra_mensagem(str(erro))
            return None

    def __escolhe_procedimento(self, atendimento: Atendimento):
        """Mostra os procedimentos do atendimento e devolve o escolhido, ou None."""
        if not self.__tem_procedimentos(atendimento):
            return None
        descricao = self.__tela_atendimento.seleciona_procedimento(
            self.__dados_dos_procedimentos(atendimento))
        if descricao is None:
            return None
        try:
            return self.__pega_procedimento_por_descricao(atendimento, descricao)
        except ProcedimentoNaoEncontradoException as erro:
            self.__tela_atendimento.mostra_mensagem(str(erro))
            return None

    def __tem_procedimentos(self, atendimento: Atendimento) -> bool:
        if not atendimento.procedimentos:
            self.__tela_atendimento.mostra_mensagem(
                f"O atendimento {atendimento.codigo} nao tem procedimentos.")
            return False
        return True

    def __dados_dos_procedimentos(self, atendimento: Atendimento) -> list:
        return [{"descricao": p.descricao, "custo": f"R${p.custo:.2f}",
                 "profissional": p.profissional.nome} for p in atendimento.procedimentos]

    #Menu
    def abre_tela(self):
        opcoes = {
            1: self.incluir,
            2: self.alterar,
            3: self.excluir,
            4: self.listar,
            5: self.incluir_procedimento,
            6: self.alterar_procedimento,
            7: self.excluir_procedimento,
            8: self.listar_procedimentos,
        }
        while True:
            opcao = self.__tela_atendimento.tela_opcoes()
            if opcao == 0:
                return
            opcoes[opcao]()
