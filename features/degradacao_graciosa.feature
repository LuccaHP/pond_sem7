@rnf @resiliencia @degradacao_graciosa
Feature: Degradação graciosa com cache local
  Como sistema da Netflix com degradação graciosa
  Quero servir dados do cache quando o serviço de histórico falha
  Para manter a experiência do usuário mesmo com falhas parciais

  @sucesso
  Scenario: Serviço de histórico responde e atualiza cache
    Given o serviço de histórico está operacional
    And o cache local está vazio
    When consulto o histórico do usuário "U-200"
    Then recebo o histórico atualizado do serviço
    And o cache local é atualizado com os dados recebidos
    And a origem da resposta é "servico"

  @borda
  Scenario: Serviço cai e sistema serve dados do cache
    Given o serviço de histórico está offline
    And o cache local contém dados do usuário "U-200" com 3 registros
    When consulto o histórico do usuário "U-200"
    Then recebo os dados do cache local com 3 registros
    And a origem da resposta é "cache"
    And a resposta contém o aviso "dados podem estar desatualizados"

  @falha
  Scenario: Cache expirado e serviço offline retorna resposta degradada
    Given o serviço de histórico está offline
    And o cache local está expirado para o usuário "U-200"
    When consulto o histórico do usuário "U-200"
    Then recebo uma resposta degradada vazia
    And a origem da resposta é "degradado"
    And a resposta contém o aviso "histórico temporariamente indisponível"
