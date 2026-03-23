@rf @streaming
Feature: Iniciar reprodução de streaming com bitrate adaptativo
  Como serviço de streaming da Netflix
  Quero selecionar automaticamente a qualidade do vídeo
  Para oferecer a melhor experiência possível dada a banda disponível

  @sucesso
  Scenario: Stream inicia em alta qualidade com banda suficiente
    Given um vídeo "V-12345" disponível no catálogo
    And a banda do usuário é de 25 Mbps
    And o serviço de streaming está disponível
    When inicio a reprodução do vídeo
    Then o stream é iniciado com sucesso
    And a qualidade selecionada é "1080p"
    And o bitrate é de 8000 kbps

  @borda
  Scenario: Stream faz downgrade para qualidade menor com banda baixa
    Given um vídeo "V-12345" disponível no catálogo
    And a banda do usuário é de 3 Mbps
    And o serviço de streaming está disponível
    When inicio a reprodução do vídeo
    Then o stream é iniciado com sucesso
    And a qualidade selecionada é "480p"
    And o bitrate é de 1500 kbps

  @falha
  Scenario: Vídeo não encontrado no catálogo
    Given um vídeo "V-99999" que não existe no catálogo
    And o serviço de streaming está disponível
    When inicio a reprodução do vídeo
    Then recebo um erro do tipo "VideoNotFoundError"
    And a mensagem de erro contém "vídeo não encontrado"
