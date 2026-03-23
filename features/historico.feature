@rf @historico
Feature: Registrar e consultar histórico de visualização
  Como serviço de histórico da Netflix
  Quero registrar cada visualização e permitir consultas
  Para alimentar recomendações e permitir retomada de reprodução

  @sucesso
  Scenario: Registrar visualização e consultar histórico com sucesso
    Given um usuário "U-100" autenticado
    And o serviço de histórico está disponível
    When registro a visualização do vídeo "V-12345" com 45 minutos assistidos
    And consulto o histórico do usuário
    Then o histórico contém o vídeo "V-12345"
    And o registro mostra 45 minutos assistidos

  @borda
  Scenario: Registro duplicado é tratado com idempotência
    Given um usuário "U-100" autenticado
    And o serviço de histórico está disponível
    And já existe um registro do vídeo "V-12345" com 30 minutos
    When registro a visualização do vídeo "V-12345" com 60 minutos assistidos
    And consulto o histórico do usuário
    Then o histórico contém apenas 1 registro do vídeo "V-12345"
    And o registro mostra 60 minutos assistidos

  @falha
  Scenario: Banco de dados indisponível ao registrar visualização
    Given um usuário "U-100" autenticado
    And o banco de dados do histórico está indisponível
    When registro a visualização do vídeo "V-12345" com 20 minutos assistidos
    Then recebo um erro do tipo "DatabaseUnavailableError"
    And a mensagem de erro contém "banco de dados indisponível"
