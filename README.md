# Agente de estudos para back-end Java

Receba uma aula pelo Telegram todos os dias às **8h de São Paulo** e use o terminal para tirar dúvidas, revisar código e planejar projetos. O objetivo é montar um portfólio para uma vaga júnior em back-end, partindo de conhecimentos intermediários de Java, Spring Boot e Docker.

Cada aula propõe **10 minutos** de leitura com um exemplo de código, **20 minutos** de exercício e **30 minutos** para avançar em uma API de pedidos. O GitHub Actions executa o envio mesmo com o computador desligado.

## 1. Experimente sem criar contas nem informar chaves

1. Instale o [Python 3.12](https://www.python.org/downloads/) ou superior. No Windows, marque a opção de incluir o Python no PATH.
2. Na página do repositório, escolha **Code → Download ZIP** e extraia o arquivo. Se você usa Git, também pode clonar pelo endereço HTTPS em **Code**.
3. Abra o terminal na pasta que contém `main.py`. Execute os comandos abaixo. Se o seu sistema usa `python3` ou `py`, substitua `python` por esse comando.

```bash
python --version
python main.py daily --dry-run
python -m unittest discover -v
```

A simulação mostra a próxima aula local. Não lê chaves, não acessa a rede, não envia mensagens e não altera o histórico. A primeira aula ensina a validar quantidades em um `record` Java. Os testes também rodam sem credenciais.

O agente usa a biblioteca padrão do Python. Se aparecer “Fuso indisponível”, comum no Windows, instale a base de fusos com `python -m pip install tzdata`.

## 2. Mantenha o custo em zero

Condições verificadas na documentação oficial em **25/12/2026**. Os provedores podem mudar as condições. Confira novamente antes de configurar.

| Serviço | Limite e configuração adotada |
| --- | --- |
| [GitHub Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions) | O runner padrão em repositório público é gratuito. O job exige repositório público e usa `ubuntu-24.04`. Não usa runners maiores, artefatos ou cache. |
| [Telegram Bot API](https://core.telegram.org/bots) | Plataforma gratuita. O agente faz um envio por dia para uma conversa privada e desliga a transmissão paga. A [recomendação](https://core.telegram.org/bots/faq#my-bot-is-hitting-limits-how-do-i-avoid-this) é evitar mais de uma mensagem por segundo na mesma conversa. O [limite de texto](https://core.telegram.org/bots/api#sendmessage) é de 4.096 caracteres. |
| [Gemini 3.5 Flash-Lite](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite#pricing) | Entrada e saída de texto gratuitas no plano **Free**. O agente não usa buscas, ferramentas extras ou alternativas pagas. Há uma chamada normal por aula e uma por pergunta, além de possíveis novas tentativas. |

As [cotas do Gemini](https://aistudio.google.com/docs/rate-limits) variam por modelo e projeto. Consulte [Rate limits](https://aistudio.google.com/rate-limit) no AI Studio para ver requisições por minuto, tokens por minuto e requisições por dia disponíveis na sua conta. A cota diária reinicia à meia-noite do Pacífico. O chat e as aulas compartilham a cota quando usam o mesmo projeto.

**Não cadastre cartão, não ative faturamento e não compre créditos.** O programa não consegue verificar o plano por meio da chave. A opção `GEMINI_FREE_TIER=true` é sua confirmação de que conferiu o projeto. Se algum serviço exigir pagamento, interrompa essa configuração. As aulas locais e o modo de simulação funcionam sem a API de IA.

## 3. Crie o bot e descubra o ID da conversa

1. No Telegram, abra o [@BotFather oficial](https://t.me/BotFather), toque em **Iniciar** e envie `/newbot`.
2. Escolha um nome e depois um nome de usuário disponível que termine em `bot`. O BotFather devolverá um token que controla o bot. Guarde-o em segredo.
3. Abra o link do bot criado e toque em **Iniciar**. Use uma conversa privada.
4. Na pasta do projeto, copie `.env.example` para `.env`. Faça a cópia uma única vez para preservar as chaves que você inserir.

**Linux ou macOS**

```bash
cp .env.example .env
chmod 600 .env
```

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
```

5. Abra `.env` no editor, cole o token depois de `TELEGRAM_BOT_TOKEN=` e salve o arquivo como texto UTF-8.
6. Execute o comando abaixo. Ele mostra um código descartável. Envie o código na conversa com o seu bot e pressione Enter no terminal.

```bash
python main.py chat-id
```

7. Copie a linha `TELEGRAM_CHAT_ID=...` exibida no terminal e substitua a linha correspondente no `.env`. O comando consulta o Telegram sem enviar nenhuma mensagem por você. Evite compartilhar capturas dessa tela.

Use um bot dedicado. Se o código não aparecer, confira se enviou o desafio correto na conversa privada e se outro aplicativo está consumindo as atualizações do bot.

## 4. Obtenha a chave gratuita do Gemini

1. Entre no [Google AI Studio](https://aistudio.google.com/) com uma conta elegível. Confira os [termos de uso](https://aistudio.google.com/docs/terms) e as [regiões disponíveis](https://aistudio.google.com/docs/available-regions). A API é destinada a desenvolvedores maiores de 18 anos para fins profissionais ou comerciais. Aqui o uso previsto é o desenvolvimento do portfólio profissional.
2. Em [Projects](https://aistudio.google.com/projects), crie um projeto dedicado ou escolha um projeto **Free** sem faturamento vinculado. Se o Google solicitar [verificação pelo celular](https://aistudio.google.com/docs/verification), siga o fluxo gratuito.
3. Em [API keys](https://aistudio.google.com/api-keys), clique em **Create API key**, selecione esse projeto e copie a chave. Confira novamente o plano na página de projetos. Não clique em **Set up billing**. Consulte as [regras de faturamento](https://aistudio.google.com/docs/billing) se houver dúvida.
4. Cole o valor depois de `GEMINI_API_KEY=` no `.env`. Somente depois de confirmar o plano Free, mude `GEMINI_FREE_TIER=false` para `GEMINI_FREE_TIER=true`.

Mantenha cada configuração em uma linha, sem comentários depois do valor. Variáveis de ambiente têm prioridade sobre o arquivo. O Git ignora `.env` e `.estado/`. Nunca use `git add -f` nesses arquivos. Se uma chave vazar, revogue-a no serviço de origem e substitua-a no computador e no GitHub.

## 5. Converse no terminal

```bash
python main.py chat
```

O chat só precisa das duas configurações do Gemini. Digite uma pergunta como “Quando devo usar uma transação no Spring?” ou experimente os comandos abaixo.

| Entrada | Efeito |
| --- | --- |
| `/revisar` | Cole várias linhas de código e termine com `/fim` em uma linha separada. Use `/cancelar` para descartar antes do envio. |
| `/projeto API de estoque` | Planeja entregas de uma hora, com critérios de conclusão. |
| `/entrevista JPA` | Inicia uma entrevista simulada, uma pergunta por vez. |
| `/limpar` | Apaga o contexto local da conversa. |
| `/ajuda` ou `/sair` | Mostra os comandos ou encerra o chat. |

O chat mantém na memória os quatro últimos pares de pergunta e resposta. Ele envia esse contexto e a nova pergunta ao Gemini. Não lê automaticamente arquivos do seu projeto nem executa o código recebido. O plano gratuito pode usar as entradas e respostas para melhorar produtos do Google. **Remova dados pessoais, credenciais e código confidencial antes de colar.** Revise e teste as sugestões da IA.

## 6. Ative o envio diário no GitHub

Use o repositório público em que você tem acesso de administrador. Para usar uma cópia própria, faça um **Fork** público primeiro. Nesse caso, abra **Actions** no fork e habilite os workflows. A configuração local do `.env` não passa para o GitHub.

1. Em **Settings → Secrets and variables → Actions → Secrets**, clique em **New repository secret** três vezes. Copie somente o valor de cada campo do `.env`, sem o nome, o sinal de igual ou as aspas.

   | Nome do Secret | Valor |
   | --- | --- |
   | `TELEGRAM_BOT_TOKEN` | Token fornecido pelo BotFather |
   | `TELEGRAM_CHAT_ID` | Número mostrado por `python main.py chat-id` |
   | `GEMINI_API_KEY` | Chave do projeto Free no AI Studio |

2. Na aba **Variables**, clique em **New repository variable**. Crie `GEMINI_FREE_TIER` com o valor `true` somente se o projeto estiver no plano Free sem faturamento. Sem essa confirmação, o envio usa aulas locais.
3. Em **Actions → Aula diária → Run workflow**, escolha a branch padrão e deixe **Simular** marcado. Abra a execução e confira a aula em **Simular a próxima aula**. Os logs de repositórios públicos são públicos.
4. Para testar uma entrega real, execute novamente com **Simular** desmarcado. Confira o Telegram e a etapa **Gravar somente o histórico na branch progresso**. Esse teste conta como a aula de hoje.
5. Em **Settings → Secrets and variables → Actions → Variables**, crie `AULAS_ATIVAS` com valor `true`. Pronto. Para pausar o agendamento, mude o valor para `false`. O disparo manual continua disponível.

O [workflow](.github/workflows/aula.yml) roda na branch padrão às **08h no fuso America/Sao_Paulo**. O [GitHub](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) pode atrasar ou descartar execuções em horários de pico. Se faltar uma aula, verifique o histórico e use o disparo manual. Após 60 dias sem atividade em repositórios públicos, o GitHub pode desativar o agendamento. Para reativar, abra **Actions → Aula diária → Enable workflow**.

O workflow pede `contents: write` para gravar o histórico com o token automático do GitHub. Não crie um token pessoal. A branch `progresso` precisa aceitar gravações do workflow. Limite quem pode modificar o código e os workflows da branch padrão, pois eles têm acesso aos Secrets durante o envio.

## 7. Entenda o histórico e a progressão

- **Dias 1 a 9** — Java, Collections, Streams, SOLID, Spring Boot, REST, PostgreSQL e JPA.
- **Dias 10 a 18** — JUnit, Mockito, Spring Security, JWT, Docker e Compose.
- **Dias 19 a 30** — arquitetura, eventos, microsserviços, CI/CD, integração com IA e demonstração da API.
- **A partir do dia 31** — o Gemini propõe desafios avançados combinando áreas e cenários. Há dez aulas extras de reserva se a IA falhar.

A progressão conta entregas confirmadas pelo Telegram. Na trilha inicial, o Gemini aprofunda a aula do dia. Se faltar cota, se a resposta for inválida ou se a IA estiver desativada, o bot envia a versão local. Depois de esgotar as 40 aulas locais, será preciso ter o Gemini disponível ou ampliar [a trilha](agente/trilha.py) para continuar. A simulação sempre usa conteúdo local.

No GitHub, cada atualização na branch pública `progresso` contém apenas `historico.json`, com a data da última entrega e hashes SHA-256 dos títulos normalizados. Isso permite detectar títulos repetidos, inclusive com variações de caixa, acentos e pontuação. Conceitos com títulos diferentes ainda podem se sobrepor. As datas e a quantidade de aulas ficam visíveis. Nenhuma conversa, chave, resposta da IA ou identificação do Telegram é gravada nesse arquivo.

O comando `python main.py daily` **envia de verdade** e usa o histórico local em `.estado/historico.json`. Esse histórico é independente do GitHub. Quando o agendamento estiver ativo, prefira disparar pela aba **Actions** para evitar duplicatas entre as duas instalações.

## Se algo falhar

| Sintoma | O que conferir |
| --- | --- |
| Job ignorado | Use um repositório público e a branch padrão. Para os envios automáticos, confira `AULAS_ATIVAS=true` em **Variables**. |
| Telegram recusou o envio | Confirme o token, inicie o bot e execute `chat-id` de novo. Atualize os respectivos Secrets. |
| Gemini desligado ou HTTP 403 | Verifique a chave, a elegibilidade e a confirmação do plano Free. Não habilite faturamento. |
| HTTP 429 ou erro de servidor | O agente tenta até três vezes com espera crescente. Se o provedor pedir mais de 30 segundos, ele interrompe as tentativas. Aguarde a renovação da cota. |
| Telegram sem confirmação | Confira a conversa antes de tentar de novo. Uma resposta perdida pode significar que a mensagem já chegou. |
| Aula chegou, mas o histórico não foi publicado | Pause o agendamento e confira as permissões e regras da branch `progresso`. O envio e o registro são operações separadas. Reexecutar sem restaurar o registro pode duplicar a aula. |
| Histórico inválido | Restaure a última versão válida de `historico.json`. Apagar o histórico reinicia a trilha. |
