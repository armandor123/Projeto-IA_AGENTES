"""Trilha prática. Mantenha os títulos estáveis, pois identificam cada aula."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Aula:
    titulo: str
    conceito: str
    codigo: str
    exercicio: str
    projeto: str


TRILHA = (
    # Java
    Aula("Records e invariantes em Java",
         "Um record agrupa dados e gera os métodos de acesso. O construtor compacto "
         "valida os argumentos antes da atribuição. Assim, um item já nasce válido.",
         """record Item(String sku, int quantidade) {
    Item {
        if (quantidade < 1) {
            throw new IllegalArgumentException("Quantidade inválida");
        }
    }
}""",
         "Rejeite também SKU nulo ou em branco. Teste com zero, um e dois itens. Qual caso deve falhar?",
         "Crie uma API de pedidos no Spring Initializr com Java 21, Maven e Spring Web. "
         "Adicione Item ao domínio e registre no README como rodar o projeto."),
    Aula("Collections e cópias defensivas",
         "Se o chamador guarda a lista original, ele pode alterar o pedido sem passar pelas regras. "
         "List.copyOf copia a estrutura, mas ainda compartilha os objetos internos.",
         """record Pedido(List<Item> itens) {
    Pedido { itens = List.copyOf(itens); }
}""",
         "Passe um ArrayList ao construtor e limpe a lista original. Verifique quantos itens sobraram no pedido.",
         "Adicione Pedido à API e rejeite pedidos vazios. Mostre um exemplo de uso no README."),
    Aula("Streams e responsabilidade única",
         "mapToInt transforma cada item em um número. sum agrega esses números. "
         "Isolar o cálculo permite mudá-lo sem mexer no recebimento do pedido.",
         """int unidades(Pedido pedido) {
    return pedido.itens().stream().mapToInt(Item::quantidade).sum();
}""",
         "Calcule só as unidades de um SKU com filter. Confira o resultado quando nenhum item coincide.",
         "Extraia a regra de contagem para uma classe de domínio sem dependências do Spring."),

    # Spring Boot
    Aula("Injeção por construtor",
         "O Spring monta o serviço e entrega suas dependências ao construtor. "
         "No teste você pode criar o mesmo serviço manualmente com um repositório em memória.",
         """@Service
class CriarPedido {
    private final Pedidos pedidos;
    CriarPedido(Pedidos pedidos) { this.pedidos = pedidos; }
    void executar(Pedido pedido) { pedidos.salvar(pedido); }
}""",
         "Defina a interface Pedidos e uma implementação que armazene pedidos em uma lista.",
         "Registre o adaptador em memória como @Repository e confirme que a aplicação inicia."),
    Aula("Criação de recursos HTTP",
         "Um POST recebe dados e pode criar um recurso. O status 201 comunica a criação. "
         "Um identificador permite localizar o novo pedido depois.",
         """@PostMapping("/pedidos")
@ResponseStatus(HttpStatus.CREATED)
void criar(@RequestBody Pedido pedido) {
    criarPedido.executar(pedido);
}""",
         "Monte um JSON válido com dois itens e faça o POST. Inspecione o status da resposta.",
         "Adicione um @RestController e devolva o UUID do pedido criado no corpo da resposta."),
    Aula("Validação na borda da API",
         "Um DTO descreve o contrato HTTP. @Valid aciona as regras de validação inclusive nos itens. "
         "O domínio continua protegendo suas próprias regras.",
         """record EntradaItem(@NotBlank String sku, @Min(1) int quantidade) {}
record EntradaPedido(@NotEmpty List<@NotNull @Valid EntradaItem> itens) {}""",
         "Adicione o starter de validação e use @Valid @RequestBody. Compare lista vazia e quantidade zero.",
         "Converta o DTO em Pedido. Documente dois exemplos que retornam 400."),

    # Dados
    Aula("Integridade no PostgreSQL",
         "Uma restrição CHECK protege os dados até quando a escrita ocorre fora da aplicação. "
         "NOT NULL é necessário porque uma comparação com nulo não é falsa em SQL.",
         """CREATE TABLE item (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    sku text NOT NULL,
    quantidade int NOT NULL CHECK (quantidade > 0)
);""",
         "Execute a tabela em um banco local descartável. Tente inserir quantidade negativa, nula e positiva.",
         "Modele a tabela pedido com chave UUID e ligue item a ela por chave estrangeira."),
    Aula("Mapeamento de entidades JPA",
         "Uma entidade tem identidade persistente. Diferente de um DTO, ela é acompanhada "
         "pelo Hibernate durante a transação.",
         """@Entity
@Table(name = "pedido")
class PedidoEntity {
    @Id UUID id;
    String status;
    protected PedidoEntity() {}
}""",
         "Adicione Spring Data JPA e o driver PostgreSQL. Crie um JpaRepository<PedidoEntity, UUID>.",
         "Faça o adaptador persistir um pedido com status NOVO no banco local e recarregue pelo ID."),
    Aula("Transações e rollback",
         "Uma transação agrupa escritas. Por padrão, uma exceção não verificada que sai do método "
         "transacional provoca rollback quando a chamada passa pelo proxy do Spring.",
         """@Transactional
public void registrar(PedidoEntity p, List<ItemEntity> itens) {
    pedidos.save(p);
    itensRepo.saveAll(itens);
}""",
         "Force uma IllegalStateException após salvar o pedido. Verifique fora da transação se ele ficou no banco.",
         "Mapeie os itens e grave o agregado em uma única transação. Registre o cenário de rollback."),

    # Testes
    Aula("Partições de equivalência com JUnit",
         "Um teste parametrizado executa a mesma regra com várias entradas. "
         "Concentre os testes nos limites, onde um pequeno erro muda o resultado.",
         """@ParameterizedTest
@ValueSource(ints = {-1, 0})
void rejeitaQuantidade(int q) {
    assertThrows(IllegalArgumentException.class, () -> new Item("A", q));
}""",
         "Cubra o menor valor válido. Troque temporariamente < por <= e observe qual teste acusa a mudança.",
         "Adicione os testes de domínio ao Maven e confirme a execução com ./mvnw test."),
    Aula("Isolamento com Mockito",
         "Um mock substitui a dependência externa. verify confere uma interação relevante "
         "sem precisar abrir conexão com o banco.",
         """var repo = mock(Pedidos.class);
var pedido = new Pedido(List.of(new Item("A", 1)));
new CriarPedido(repo).executar(pedido);
verify(repo).salvar(pedido);""",
         "Simule uma falha do repositório com doThrow e confira o erro que chega ao chamador.",
         "Escreva testes de CriarPedido para sucesso e falha de persistência, sem subir o Spring."),
    Aula("Contrato HTTP com MockMvc",
         "MockMvc atravessa o fluxo MVC sem abrir uma porta HTTP. "
         "Ele permite testar conversão de JSON, validação e formato da resposta juntos.",
         """mvc.perform(post("/pedidos")
    .contentType(MediaType.APPLICATION_JSON)
    .content("{}"))
    .andExpect(status().isBadRequest());""",
         "Adicione um teste com JSON malformado e outro com um pedido válido.",
         "Configure o teste do controlador com o serviço simulado e confira o corpo retornado no 201."),

    # Segurança
    Aula("Autenticação e autorização",
         "Autenticação identifica quem chama. Autorização decide o que essa pessoa pode fazer. "
         "Uma regra final restritiva protege rotas futuras.",
         """http.authorizeHttpRequests(auth -> auth
    .requestMatchers("/publico/status").permitAll()
    .anyRequest().authenticated());""",
         "Crie uma SecurityFilterChain. Compare acessos anônimos à rota pública e à consulta de pedidos.",
         "Proteja a API com Spring Security. Atualize os testes MVC para representar o usuário e o CSRF quando aplicável."),
    Aula("Validação de JWT pelo Spring",
         "O Resource Server usa um JwtDecoder para verificar assinatura e validade. "
         "Configure um emissor confiável e a audiência da API. Ler o payload sozinho não autentica ninguém.",
         """http.oauth2ResourceServer(oauth -> oauth.jwt(Customizer.withDefaults()));""",
         "Adicione o starter OAuth2 Resource Server. Em teste, simule o decoder e confira uma requisição sem token.",
         "Documente emissor e audiência para execução local. Use valores fictícios e mantenha tokens fora do Git."),
    Aula("Permissões por escopo",
         "Um escopo representa uma permissão delegada. Spring mapeia os escopos para autoridades "
         "com prefixo SCOPE_. Também verifique se o pedido pertence ao usuário.",
         """@PreAuthorize("hasAuthority('SCOPE_pedidos:ler')")
public Pedido consultar(UUID id) {
    return consultarDoUsuarioAtual(id);
}""",
         "Ative @EnableMethodSecurity e compare duas identidades de teste com e sem o escopo.",
         "Restrinja a consulta ao proprietário do pedido e adicione um teste de acesso cruzado."),

    # Docker
    Aula("Imagem em múltiplos estágios",
         "Um estágio compila o JAR. O outro recebe apenas o artefato e o ambiente de execução, "
         "reduzindo o que vai para a imagem final.",
         """FROM maven:3.9-eclipse-temurin-21 AS build
WORKDIR /src
COPY pom.xml .
COPY src src
RUN mvn -B package -DskipTests
FROM eclipse-temurin:21-jre
COPY --from=build /src/target/*.jar /app.jar
USER 10001
ENTRYPOINT ["java","-jar","/app.jar"]""",
         "Rode os testes separadamente, construa a imagem e confira o usuário configurado.",
         "Versione o Dockerfile e um .dockerignore que exclua .env, .git e target."),
    Aula("DNS interno no Compose",
         "Cada contêiner tem seu próprio localhost. Na rede padrão do Compose, "
         "o nome do serviço resolve o endereço do contêiner correto.",
         """services:
  api:
    build: .
    environment:
      SPRING_DATASOURCE_URL: jdbc:postgresql://db:5432/pedidos""",
         "Adicione o serviço db com PostgreSQL e defina o banco pedidos. Passe usuário e senha pelo ambiente local.",
         "Conecte os serviços com Docker Compose. Não publique a porta do banco se só a API precisa acessá-lo."),
    Aula("Prontidão do banco",
         "Um processo iniciado pode ainda estar carregando dados. Um healthcheck permite ao Compose "
         "esperar o banco aceitar conexões antes de iniciar a API.",
         """healthcheck:
  test: ["CMD-SHELL", "pg_isready -U $$POSTGRES_USER -d pedidos"]
  interval: 5s
  timeout: 3s
  retries: 10""",
         "Adicione o trecho ao serviço db. Observe a transição de starting para healthy.",
         "Configure depends_on com condition: service_healthy e documente o primeiro boot."),

    # Arquitetura
    Aula("Portas e adaptadores",
         "Uma porta expressa uma necessidade do domínio. Adaptadores traduzem essa necessidade "
         "para tecnologias concretas sem colocar detalhes da infraestrutura no caso de uso.",
         """interface NotificarPedido {
    void criado(UUID id);
}""",
         "Crie implementações em memória e para o console. Use apenas dados sintéticos no teste.",
         "Separe domínio, aplicação e adaptadores em pacotes. Injete a porta para notificação."),
    Aula("Eventos depois do commit",
         "Notificar antes do commit pode anunciar um pedido que nunca existiu. Um listener após "
         "o commit evita esse erro, mas não garante entrega se o processo cair.",
         """@TransactionalEventListener(phase = TransactionPhase.AFTER_COMMIT)
void receber(PedidoCriado evento) {
    notificacoes.criado(evento.id());
}""",
         "Publique um evento dentro de uma transação e compare commit e rollback.",
         "Extraia o fluxo de notificações e descreva quando valeria separá-lo em um microsserviço."),
    Aula("Idempotência entre serviços",
         "Uma mensagem pode chegar duas vezes. Uma chave única impede registrar o mesmo evento "
         "duas vezes. Faça a deduplicação e a alteração local na mesma transação.",
         """INSERT INTO processados (evento_id) VALUES (?)
ON CONFLICT (evento_id) DO NOTHING;""",
         "Crie processados com evento_id como chave primária. Insira o mesmo UUID duas vezes e compare as contagens.",
         "Só aplique a alteração local quando uma linha for inserida. Teste o consumidor com uma mensagem duplicada."),

    # Entrega
    Aula("Integração contínua com Maven",
         "A fase verify inclui as fases anteriores do ciclo Maven e as verificações configuradas. "
         "O wrapper fixa a versão usada pela equipe e pela automação.",
         "./mvnw --batch-mode --no-transfer-progress verify",
         "Provoque uma falha em um teste local e confira o código de saída. Restaure o teste.",
         "Adicione um workflow de testes ao projeto de portfólio com runner padrão público, Java 21 e contents: read."),
    Aula("Migrações versionadas",
         "Uma migração descreve uma mudança incremental no esquema. Em ambientes já atualizados, "
         "crie uma nova versão em vez de editar uma migração aplicada.",
         """-- V2__indice_item_pedido.sql
CREATE INDEX idx_item_pedido ON item (pedido_id);""",
         "Organize o esquema inicial em V1 e o índice em V2. Aplique as duas migrações em banco descartável.",
         "Integre o Flyway ao projeto e valide a criação do esquema a partir de um banco vazio."),
    Aula("Entrega contínua e rastreabilidade",
         "Uma etiqueta com o commit liga a imagem ao código revisado. O digest identifica "
         "o conteúdo exato, mesmo quando alguém muda uma etiqueta.",
         'docker build -t "pedidos:$(git rev-parse --short HEAD)" .',
         "Liste as imagens locais e identifique qual commit originou a imagem recém-criada.",
         "Acrescente uma etapa de build após os testes e descreva como voltar à imagem anterior, sem publicar em um registro."),

    # IA aplicada
    Aula("Isolamento da IA por interface",
         "Com uma porta para o modelo, você consegue desenvolver e testar uma função de IA "
         "com uma resposta previsível mesmo sem internet ou cota.",
         """interface Resumidor {
    String resumir(String textoPublico);
}
Resumidor simulado = texto -> "Resumo de teste";""",
         "Crie um teste de serviço que injete o simulado e receba uma descrição fictícia.",
         "Ofereça uma prévia de resumo da descrição pública de um produto. Não envie dados de clientes."),
    Aula("Saída estruturada de um modelo",
         "Um esquema reduz variações na resposta. O aplicativo ainda precisa validar "
         "os dados recebidos antes de usá-los.",
         """record Resumo(@NotBlank @Size(max = 160) String texto) {}
var erros = validator.validate(resumo);""",
         "Teste resumos em branco, com 160 e com 161 caracteres. Separe falha de formato de falha de conteúdo.",
         "Converta a saída simulada de JSON para Resumo e devolva uma alternativa segura se a validação falhar."),
    Aula("Limites de tempo em integrações",
         "Uma dependência lenta pode ocupar todas as threads. Limite tanto a abertura "
         "da conexão quanto a duração da requisição.",
         """var cliente = HttpClient.newBuilder()
    .connectTimeout(Duration.ofSeconds(2)).build();
var req = HttpRequest.newBuilder(uri)
    .timeout(Duration.ofSeconds(5)).GET().build();""",
         "Use um servidor local lento e trate HttpTimeoutException. Meça o tempo até a resposta alternativa.",
         "Implemente o adaptador HTTP de resumos contra um servidor simulado. Mostre a descrição original se ele falhar."),

    # Portfólio
    Aula("Observabilidade por métricas",
         "Um contador acumula ocorrências. Use categorias com poucos valores para que "
         "o número de séries permaneça previsível. Nunca use IDs pessoais como rótulo.",
         """registry.counter("resumos.total", "resultado", "alternativo").increment();""",
         "Use um SimpleMeterRegistry do Micrometer. Simule duas falhas e confira o contador.",
         "Instrumente o caminho de sucesso e a resposta alternativa. Documente como comparar os dois."),
    Aula("Contrato de erros com ProblemDetail",
         "Um contrato previsível permite ao cliente tratar erros sem interpretar frases de texto. "
         "Evite revelar a exceção ou detalhes internos do banco.",
         """var problema = ProblemDetail.forStatus(HttpStatus.NOT_FOUND);
problema.setTitle("Pedido não encontrado");
problema.setProperty("codigo", "PEDIDO_AUSENTE");""",
         "Retorne o objeto em um @ExceptionHandler. Confira o status HTTP e o campo codigo.",
         "Crie um @RestControllerAdvice e inclua exemplos dos erros mais comuns na documentação da API."),
    Aula("Teste de fumaça da entrega",
         "Um teste de fumaça percorre um caminho essencial após a inicialização e falha cedo "
         "se a aplicação está indisponível. Os demais testes cobrem as regras em detalhe.",
         "curl --fail --silent --show-error http://localhost:8080/publico/status",
         "Execute com a aplicação ligada e desligada. Compare os códigos de saída e imponha um timeout.",
         "Valide o projeto a partir de um clone limpo. Grave uma demonstração com dados fictícios e documente três decisões técnicas."),
)

# Após a trilha, use estas aulas somente se o Gemini estiver indisponível.
RESERVA = (
    Aula("Bloqueio otimista com JPA",
         "O Hibernate compara a versão lida com a gravada. Uma alteração concorrente "
         "pode causar conflito em vez de sobrescrever silenciosamente o pedido.",
         "@Version\nprivate long versao;",
         "Carregue o mesmo pedido em duas transações e salve versões diferentes.",
         "Traduza o conflito de atualização em HTTP 409 e cubra com teste de integração."),
    Aula("Paginação por cursor",
         "O cursor marca a última posição lida. Uma segunda coluna de ordenação "
         "desempata pedidos que chegaram no mesmo instante.",
         "SELECT id, criado_em FROM pedido WHERE (criado_em, id) > (?, ?)\nORDER BY criado_em, id LIMIT 20;",
         "Insira dois pedidos no mesmo instante. Verifique se o cursor lê cada um uma vez.",
         "Inclua criado_em e um índice composto. Adicione paginação à consulta de pedidos."),
    Aula("Plano de execução de consultas",
         "EXPLAIN mostra o caminho escolhido pelo PostgreSQL. ANALYZE executa de fato "
         "a consulta e mede quantas linhas cada etapa processou.",
         "EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM item WHERE sku = 'A';",
         "Compare a consulta de leitura com e sem índice em uma base descartável com muitos SKUs.",
         "Anote os planos e justifique no README uma decisão de indexação."),
    Aula("Relógio injetável em testes",
         "Clock separa a lógica de expiração do relógio real. Um teste pode avançar "
         "no tempo sem dormir ou depender do dia da execução.",
         """Clock fixo = Clock.fixed(Instant.EPOCH, ZoneOffset.UTC);
Instant agora = Instant.now(fixo);""",
         "Crie uma regra de expiração em 15 minutos. Teste um segundo antes e no instante exato.",
         "Injete Clock no serviço e cubra a expiração de pedidos não confirmados."),
    Aula("Precisão monetária com BigDecimal",
         "Um literal decimal em texto evita a aproximação binária de double. "
         "Escolha uma regra de arredondamento para o limite da operação.",
         """var total = new BigDecimal("19.95").multiply(BigDecimal.valueOf(3));""",
         "Divida o total em quatro parcelas. Calcule e distribua os centavos restantes.",
         "Acrescente um cálculo de preço com política de arredondamento testada."),
    Aula("Consultas N+1 no Hibernate",
         "Buscar os itens de cada pedido separadamente multiplica viagens ao banco. "
         "Uma busca conjunta pode reduzir o número de consultas em resultados pequenos.",
         """@EntityGraph(attributePaths = "itens")
Optional<PedidoEntity> findById(UUID id);""",
         "Mapeie a coleção itens e compare as consultas SQL com e sem o grafo.",
         "Adicione um teste de leitura detalhada e meça quantas consultas dispara."),
    Aula("Máquina de estados com enum",
         "Transições explícitas impedem operações impossíveis, como enviar um pedido cancelado.",
         """boolean podeEnviar(Status atual) {
    return atual == Status.PAGO;
}""",
         "Monte uma tabela com as transições aceitas e rejeitadas para quatro estados.",
         "Implemente uma transição de envio e teste a tentativa de envio repetido."),
    Aula("Fila transacional de saída",
         "Uma outbox registra o evento junto com o pedido. Um processo separado "
         "pode tentar a publicação de novo sem perder o evento já confirmado.",
         "INSERT INTO outbox (evento_id, pedido_id, tipo) VALUES (?, ?, 'CRIADO');",
         "Crie a tabela outbox. Force rollback e verifique se pedido e evento desapareceram juntos.",
         "Implemente a gravação do evento e simule o leitor de eventos pendentes."),
    Aula("Correlação de requisições",
         "Um identificador técnico aleatório ajuda a ligar logs da mesma requisição. "
         "Limpe o contexto ao final para não misturar chamadas que usam a mesma thread.",
         """try (var ctx = MDC.putCloseable("trace", UUID.randomUUID().toString())) {
    chain.doFilter(request, response);
}""",
         "Crie duas chamadas consecutivas e confira identificadores diferentes.",
         "Adicione um filtro de correlação, sem registrar corpos ou tokens."),
    Aula("Avaliação de respostas de IA",
         "Uma métrica determinística ajuda a comparar versões. Conformidade com "
         "o formato é só uma dimensão e não garante veracidade.",
         """long validos = resumos.stream()
    .filter(r -> validator.validate(r).isEmpty()).count();""",
         "Crie cinco exemplos sintéticos. Inclua uma resposta com formato correto e informação falsa.",
         "Registre taxa de validade e revisão manual de fidelidade para o resumidor."),
)
