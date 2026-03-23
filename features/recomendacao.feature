@rf @recomendacao
Feature: Recomendar catálogo personalizado
  Como serviço de recomendação da Netflix
  Quero sugerir títulos baseados no histórico do usuário
  Para aumentar o engajamento e retenção de assinantes

  @sucesso
  Scenario: Usuário com histórico recebe recomendações personalizadas
    Given um usuário com histórico de visualização de "Stranger Things, Black Mirror, Dark"
    And o serviço de recomendação está disponível
    When solicito recomendações personalizadas
    Then recebo uma lista com pelo menos 5 títulos
    And cada título contém "titulo", "genero" e "score"
    And os títulos são relevantes ao gênero "Sci-Fi"

  @borda
  Scenario: Usuário novo sem histórico recebe top populares
    Given um usuário novo sem histórico de visualização
    And o serviço de recomendação está disponível
    When solicito recomendações personalizadas
    Then recebo a lista de top 10 populares como fallback
    And a lista contém exatamente 10 títulos

  @falha
  Scenario: Serviço de recomendação offline retorna erro tratado
    Given um usuário com histórico de visualização de "Breaking Bad, Narcos"
    And o serviço de recomendação está offline
    When solicito recomendações personalizadas
    Then recebo um erro do tipo "ServiceUnavailableError"
    And a mensagem de erro contém "recomendação indisponível"
