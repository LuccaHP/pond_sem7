@rnf @resiliencia @circuit_breaker
Feature: Circuit Breaker no serviço de recomendação
  Como sistema resiliente da Netflix
  Quero proteger contra falhas cascata no gateway de recomendação
  Para manter disponibilidade >= 99.95% mesmo com falhas de componentes

  @sucesso
  Scenario: Circuit breaker fechado permite requisições normalmente
    Given o serviço de recomendação está operacional
    And o circuit breaker está no estado "CLOSED"
    When realizo 5 requisições de recomendação
    Then todas as 5 requisições são bem-sucedidas
    And o circuit breaker permanece no estado "CLOSED"
    And o contador de falhas é 0

  @borda
  Scenario: Circuit breaker em half-open testa reconexão
    Given o circuit breaker está no estado "OPEN" há 30 segundos
    And o serviço de recomendação voltou a funcionar
    When o tempo de reset de 30 segundos expira
    Then o circuit breaker muda para o estado "HALF_OPEN"
    And uma requisição de teste é enviada ao serviço
    And o serviço responde com sucesso
    And o circuit breaker retorna ao estado "CLOSED"

  @falha
  Scenario: Circuit breaker abre após 3 timeouts e ativa fallback
    Given o serviço de recomendação está instável
    And o circuit breaker está no estado "CLOSED"
    When ocorrem 3 timeouts consecutivos no serviço
    Then o circuit breaker muda para o estado "OPEN"
    And requisições seguintes retornam a lista de fallback com top 10
    And o fallback contém 10 títulos genéricos
