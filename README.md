# Netflix — RF/RNF como Código (Engenharia do Caos)

## Empresa Digital: Netflix

A Netflix opera uma das maiores arquiteturas de **microserviços** do mundo, com centenas de serviços independentes que atendem mais de 200 milhões de assinantes globalmente. Para garantir que a falha de qualquer componente não derrube o sistema inteiro, a Netflix pioneirou a disciplina de **Chaos Engineering** (Engenharia do Caos), utilizando ferramentas como o **Chaos Monkey** e a **Simian Army** para injetar falhas controladas em produção.

Este repositório documenta como aspectos funcionais e não funcionais da arquitetura da Netflix são sustentados por código, utilizando **BDD (Behavior-Driven Development)** com cenários executáveis em Gherkin e steps Python com mocks realistas.

---

## Mapeamento de Requisitos

| Requisito | Tipo | Tática | Mecanismo | Massa de Testes |
|-----------|------|--------|-----------|-----------------|
| **RF1:** Recomendar catálogo personalizado baseado no histórico do usuário | RF | N/A | API do serviço de recomendação (microserviço dedicado com modelo de ML) | **Feliz:** usuário com histórico recebe lista personalizada · **Borda:** usuário novo sem histórico recebe top populares · **Falha:** serviço de recomendação offline retorna erro tratado |
| **RF2:** Iniciar reprodução de streaming com seleção automática de qualidade (bitrate adaptativo) | RF | N/A | Serviço de streaming + CDN com adaptive bitrate | **Feliz:** stream inicia em 1080p com banda suficiente · **Borda:** banda baixa faz downgrade para 480p · **Falha:** vídeo não encontrado no catálogo |
| **RF3:** Registrar e consultar histórico de visualização do usuário | RF | N/A | Serviço de histórico (microserviço + banco NoSQL) | **Feliz:** registra visualização e consulta retorna lista · **Borda:** registro duplicado é tratado com idempotência · **Falha:** banco de dados indisponível |
| **RNF1:** Resiliência com Circuit Breaker — disponibilidade ≥ 99.95% | RNF | Circuit Breaker + Fallback | Hystrix / Resilience4j — abre circuito após N falhas, fallback para lista genérica | **Feliz:** circuito fechado, serviço responde normalmente · **Borda:** circuito half-open, tenta reconexão · **Falha:** circuito abre após 3 timeouts consecutivos |
| **RNF2:** Tolerância a falhas com Retry + Timeout — latência máxima 5s | RNF | Retry + Timeout | Multi-CDN com failover automático (Open Connect) | **Feliz:** 1º CDN responde em < 1s · **Borda:** 1º CDN falha, 2º responde · **Falha:** todos os 3 CDNs falham dentro do timeout de 5s |
| **RNF3:** Degradação graciosa com cache local | RNF | Cache + Graceful Degradation | Cache local (EVCache / in-memory) como fallback | **Feliz:** serviço ok, responde e atualiza cache · **Borda:** serviço cai, sistema serve dados do cache · **Falha:** cache expirado + serviço offline = resposta degradada |

---

## Estrutura do Projeto

```
pond_sem7/
├── README.md
├── requirements.txt
├── features/
│   ├── recomendacao.feature            # RF1 — Recomendação personalizada
│   ├── streaming.feature               # RF2 — Streaming adaptativo
│   ├── historico.feature               # RF3 — Histórico de visualização
│   ├── circuit_breaker.feature         # RNF1 — Circuit Breaker
│   ├── retry_cdn.feature               # RNF2 — Retry entre CDNs
│   ├── degradacao_graciosa.feature     # RNF3 — Degradação graciosa
│   ├── environment.py
│   └── steps/
│       ├── recomendacao_steps.py
│       ├── streaming_steps.py
│       ├── historico_steps.py
│       ├── circuit_breaker_steps.py
│       ├── retry_cdn_steps.py
│       └── degradacao_graciosa_steps.py
```

---

## Como Executar

```bash
pip install -r requirements.txt

# Rodar todos os 18 cenários
behave

# Rodar apenas requisitos funcionais (9 cenários)
behave --tags=@rf

# Rodar apenas requisitos não funcionais (9 cenários)
behave --tags=@rnf
```

---

## Referências

- [Netflix Tech Blog — Chaos Engineering](https://netflixtechblog.com/)
- [Principles of Chaos Engineering](https://principlesofchaos.org/)
- [Behave Documentation](https://behave.readthedocs.io/)
- [Resilience4j](https://resilience4j.readme.io/)
