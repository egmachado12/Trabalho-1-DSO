# Trabalho 2 - DSO: Sistema de Clínicas

Sistema orientado a objetos em Python para gerenciar clínicas, pacientes, profissionais de saúde, atendimentos e pagamentos, com interface gráfica e persistência em arquivo.

## Como executar

Na raiz do projeto:

      pip install FreeSimpleGUI
      python main.py

## Funcionalidades

- **Cadastros:** pessoas (pacientes e profissionais), clínicas e tipos de atendimento
- **Registros:** atendimentos, procedimentos e pagamentos (com pagamento parcial)
- **Relatórios:** clínicas com mais atendimentos, atendimentos mais caros/baratos, procedimentos mais realizados e procedimentos mais caros/baratos
- **Persistência:** os dados são gravados em arquivos `.pkl`, criados na primeira execução, e recuperados ao abrir o sistema

## Estrutura

      model/        classes de dados
      view/         telas (interface gráfica com FreeSimpleGUI)
      controller/   controladores (regras de negócio)
      dao/          persistência em arquivo (padrão DAO com pickle)
      exceptions/   exceções personalizadas
      main.py       ponto de entrada

## Autores

- Lucas Nogara Naschenweng: responsável pelos cadastros, relatórios e interface gráfica
- Eduardo Gutierres Machado: responsável pelos registros (atendimentos, procedimentos e pagamentos) e persistência
