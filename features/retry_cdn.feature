@rnf @resiliencia @retry_cdn
Feature: Retry entre CDNs com timeout máximo de 5 segundos
  Como sistema tolerante a falhas da Netflix
  Quero tentar múltiplos CDNs antes de falhar
  Para garantir entrega de conteúdo com latência máxima de 5s

  @sucesso
  Scenario: Primeiro CDN responde com sucesso
    Given os CDNs "cdn-primary, cdn-secondary, cdn-tertiary" estão configurados
    And o CDN "cdn-primary" está operacional com latência de 200ms
    When solicito o stream do vídeo "V-12345"
    Then o conteúdo é entregue pelo CDN "cdn-primary"
    And a latência total é menor que 5000ms
    And nenhum retry foi necessário

  @borda
  Scenario: Primeiro CDN falha e segundo CDN responde
    Given os CDNs "cdn-primary, cdn-secondary, cdn-tertiary" estão configurados
    And o CDN "cdn-primary" está offline
    And o CDN "cdn-secondary" está operacional com latência de 300ms
    When solicito o stream do vídeo "V-12345"
    Then o conteúdo é entregue pelo CDN "cdn-secondary"
    And houve 1 retry
    And a latência total é menor que 5000ms

  @falha
  Scenario: Todos os CDNs falham dentro do timeout
    Given os CDNs "cdn-primary, cdn-secondary, cdn-tertiary" estão configurados
    And todos os CDNs estão offline
    When solicito o stream do vídeo "V-12345"
    Then recebo um erro do tipo "AllCDNsUnavailableError"
    And houve 2 retries
    And a latência total é menor que 5000ms
