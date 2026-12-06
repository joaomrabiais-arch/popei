# Prompt para o Claude na extensão do Chrome

Antes de começar:
1. Abra lovable.dev com a sessão iniciada e crie um projeto novo (ou abra o que já tem).
2. Tenha as 3 fotografias no computador: faca, tábua de pizza, carrinho de Natal.
3. Abra a extensão do Claude nesse separador e cole o texto abaixo.

---

```
Estás a controlar o meu browser no lovable.dev. A tua tarefa é construir, dentro do meu projeto Lovable, um site completo para um negócio de gravação e corte a laser. Fazes isto escrevendo mensagens no chat do Lovable, esperando que ele termine cada uma e verificando o resultado na pré-visualização antes de avançar.

REGRAS PARA TI (extensão)
- Envia ao Lovable UMA mensagem de cada vez, pela ordem abaixo. Espera que o Lovable acabe de gerar antes de enviar a seguinte.
- Depois de cada mensagem, olha para a pré-visualização em computador e em telemóvel (botão de dispositivo móvel do Lovable). Se algo estiver partido, desalinhado ou diferente do pedido, envia uma mensagem curta de correção antes de avançar.
- Não carregues em botões de pagamento, de publicação ("Publish"), de ligação a domínios ou de upgrade de plano. Se o Lovable pedir créditos ou um plano pago, para e avisa-me.
- Não inventes dados do negócio. Se precisares de algo que não está aqui, para e pergunta-me.
- No passo das fotografias, pede-me para arrastar os ficheiros para o chat do Lovable. Não tentes procurar ficheiros no meu computador.
- No fim, dá-me um resumo do que ficou feito, do que falta e de qualquer problema que tenhas visto.

=== MENSAGEM 1 PARA O LOVABLE ===
Cria um site de uma página (com página extra de privacidade e uma página 404) para um negócio de gravação e corte a laser por encomenda. Idioma: português de Portugal. Nome provisório da marca: "Feixe" (vou trocá-lo; guarda o nome numa única constante, junto com os contactos, num ficheiro src/config/site.ts).

O que o negócio faz (confirmado por fotografias reais; não acrescentes outros materiais nem capacidades):
- gravação em madeira e em cortiça (nomes, frases, ilustrações, logótipos);
- gravação em metal (desenhos finos, por exemplo numa lâmina de faca);
- corte de contraplacado em peças que encaixam e formam objetos (decorações, caixas, porta-velas), que também podem ser gravadas.
Não inventes história, anos de experiência, localização, equipa, certificações, avaliações de clientes nem números.

IDENTIDADE VISUAL (segue à letra; nada de template genérico)
- Cores: fundo #F3F3F0 (papel neutro), secções alternadas #E7E0D2 (contraplacado de bétula), texto e botões #241D18 (madeira queimada), texto secundário #675F57, linhas #D3CDC2, acento #CF2A1E (vermelho do feixe laser) usado APENAS em detalhes: o traço do herói, o sublinhado da navegação, o foco do teclado, os números dos passos e os erros do formulário.
- Tipografia: títulos em "Gloock" (Google Fonts, peso 400), texto em "Hanken Grotesk" (400/500/600). Escala: h1 clamp(2.6rem, 1.6rem + 4.4vw, 5.25rem); h2 clamp(1.75rem, 1.3rem + 1.6vw, 2.5rem); texto 17px, altura de linha 1.6; linhas de texto até ~70 caracteres.
- Cantos de 4px. Sem sombras decorativas, sem gradientes, sem emojis, sem ícones genéricos, sem rótulos em maiúsculas por cima dos títulos, sem setas "→" nos botões. Nada de grelhas de cartões iguais.
- Uma única animação de entrada: debaixo do título do herói, um traço vermelho de 2px que se desenha da esquerda para a direita (1,1 s) e termina num pequeno ponto luminoso que se apaga, como o feixe de um laser. Fora isso, só microinterações em resposta ao utilizador (hover, foco, abrir/fechar). Respeita prefers-reduced-motion.

ESTRUTURA (por esta ordem)
1. Cabeçalho fixo: logótipo (pequeno símbolo de mira: círculo vermelho fino com 4 traços, mais o nome em Gloock) e navegação: Trabalhos, Serviços, Como funciona, Sobre, Contactos, e botão "Pedir orçamento". Linha inferior só aparece depois de fazer scroll. No telemóvel: botão de menu que abre um painel com os links em Gloock grande; fecha com Esc, ao tocar num link ou fora do painel.
2. Herói: em computador, duas colunas (texto 5/12, imagem 7/12). Título: "A sua ideia, gravada a laser." Traço vermelho animado. Texto: "Gravamos nomes, desenhos e logótipos em madeira, cortiça e metal, e cortamos peças que se montam em objetos. Cada trabalho é feito por encomenda." Botões: "Ver trabalhos" (cheio) e "Pedir orçamento" (contorno). Imagem: fotografia do carrinho de Natal com a legenda "Conjunto de Natal em contraplacado, cortado e gravado." No telemóvel a fotografia vem primeiro, de ponta a ponta, e os botões ocupam a largura toda.
3. Trabalhos (secção principal): título "Trabalhos" e o texto "Peças feitas para clientes. Toque numa fotografia para a ver em tamanho grande." Filtros em forma de pílula: Todos, Madeira, Cortiça, Metal, Corte e montagem, cada um com o número de trabalhos; só aparecem categorias que tenham trabalhos. Galeria em linhas justificadas: cada fotografia aparece INTEIRA, na proporção original, sem cortes (nada de object-fit: cover nem de quadrados). Debaixo de cada fotografia, o título à esquerda e a técnica à direita. Ao clicar abre um lightbox acessível (foco preso dentro, Esc fecha, setas do teclado e deslizar no telemóvel para mudar de trabalho) com a fotografia grande, título, técnica e materiais, descrição, botões "Anterior"/"Seguinte", contador "1 de 3" e um link "Quero algo parecido" que fecha o lightbox e vai para o formulário com o tipo de trabalho já escolhido.
   Os trabalhos vêm de um array em src/config/site.ts (para eu acrescentar mais tarde):
   a) "Conjunto de Natal": técnica "Corte e gravação", categorias madeira e corte, fotografia do carrinho. Descrição: "Peças cortadas a laser que encaixam umas nas outras, sem pregos. O carrinho tem rodas que giram, toldo às riscas e uma grinalda gravada na frente; o porta-velas tem flocos de neve vazados nas quatro faces."
   b) "Tábua de pizza e bases": técnica "Gravação", categorias madeira e cortiça, fotografia da tábua. Descrição: "Ilustração de pizza com coroa de folhas e a frase \"Pizza, amore, famiglia, felicità\" gravada na tábua. As bases em cortiça foram personalizadas com um nome."
   c) "Lâmina com paisagem": técnica "Gravação em metal", categoria metal, fotografia da faca. Descrição: "Palmeiras, sol a nascer e prancha de surf numa linha contínua ao longo da lâmina."
   Escreve textos alternativos descritivos para cada fotografia.
4. O que fazemos: fundo #E7E0D2. Não uses cartões: uma lista de linhas separadas por linhas finas. Cada linha tem uma miniatura da fotografia real correspondente (inteira, sem cortes), o nome, uma descrição curta, uma frase sobre a personalização e um link "Ver trabalhos de [categoria]" que filtra a galeria e faz scroll até ela.
   - Gravação em madeira e cortiça: "Nomes, datas, frases, ilustrações e logótipos em tábuas, caixas, bases e outras peças." / "Traga o seu texto ou desenho, ou descreva o que imagina."
   - Gravação em metal: "Desenhos e textos finos em superfícies metálicas, como lâminas de facas." / "Ideal para presentes com nome ou um desenho que diga algo a quem o recebe."
   - Corte e montagem: "Peças cortadas em contraplacado que encaixam e formam objetos: decorações, caixas, porta-velas." / "O corte e a gravação podem combinar-se na mesma peça."
   No fim: "Tem uma ideia que não encaixa aqui? Descreva-a no pedido de orçamento e dizemos-lhe se é possível."
5. Como funciona: 4 passos numerados (o número em Gloock vermelho, com uma linha fina por cima de cada passo; 4 colunas em computador, 2 em tablet, 1 no telemóvel):
   1 "Conte-nos a ideia": "O que quer gravar ou cortar, em que objeto e para quando. Uma imagem de referência ajuda."
   2 "Recebe o orçamento": "Respondemos com o preço e as dúvidas que houver. Nada avança sem a sua confirmação."
   3 "Fazemos a peça": "Preparamos o desenho para o material e gravamos ou cortamos."
   4 "Entrega": "Combinamos consigo a forma de entrega ou levantamento."
6. Sobre nós: fundo #241D18, texto claro #EFE9DF. Duas colunas: título à esquerda; à direita: "Trabalhamos com gravação e corte a laser para transformar objetos comuns em peças com significado: um nome numa tábua, um desenho numa lâmina, uma decoração montada peça a peça." e, mais pequeno: "Cada pedido é tratado individualmente. Antes de gravar, confirmamos consigo o texto, o desenho e a posição, porque numa gravação não há borracha."
7. Pedir orçamento: duas colunas (texto fixo à esquerda ao fazer scroll; formulário à direita). Texto: "Quanto mais nos disser, mais rápido conseguimos responder com um preço. O pedido não o compromete a nada." Campos: Nome*, Email*, Telefone (opcional), Tipo de trabalho* (lista: Gravação em madeira ou cortiça; Gravação em metal; Corte e montagem; Presente personalizado; Logótipo ou trabalho para empresa; Outro), Objeto ou material (opcional), Descreva o pedido* (área de texto com a sugestão "O que quer gravar, tamanho aproximado, quantidade e data em que precisa."), Imagem de referência (opcional, JPG/PNG/WEBP até 5 MB, com pré-visualização e botão para remover), caixa de consentimento obrigatória com link para a política de privacidade, e um campo escondido anti-spam. Validação ao sair de cada campo e ao enviar, com mensagens claras em português por baixo do campo e foco no primeiro erro. O botão "Enviar pedido" mostra um indicador de carregamento e fica desativado enquanto envia.
   ENVIO: NÃO simules o envio. Se o Lovable Cloud estiver disponível, ativa-o e guarda os pedidos numa tabela "pedidos_orcamento" (com o ficheiro no armazenamento) e mostra "Pedido enviado. Respondemos para o email indicado." Se não for possível ligar um backend, o formulário deve validar e depois mostrar um aviso honesto: "Este formulário ainda não está ligado, por isso nada foi enviado." e, se houver email nos contactos, um link mailto com o pedido já escrito. Indica-me claramente o que ficou por configurar (por exemplo, a notificação por email quando chega um pedido).
8. Contactos: lista em linhas finas com email, telefone, WhatsApp (link wa.me), Instagram, Facebook e localização. Todos estes campos começam VAZIOS em src/config/site.ts e um campo vazio não aparece. Enquanto todos estiverem vazios, mostra uma caixa tracejada: "Contactos por preencher em src/config/site.ts."
9. Rodapé escuro: nome e descrição "Gravação e corte a laser por encomenda", links (Trabalhos, Serviços, Pedir orçamento, Contactos, Privacidade) e © ano atual.
10. Enquanto a constante "rascunho" em site.ts for true, mostra no topo uma faixa amarela discreta: "Versão de rascunho: falta nome definitivo, contactos e envio do formulário."

PÁGINAS EXTRA
- /privacidade: política de privacidade simples para o formulário de orçamento (que dados, para quê, quanto tempo, direitos RGPD), com o responsável e o contacto marcados a amarelo como "[a preencher]".
- 404 com link para o início.

TÉCNICO
- SEO: title "Feixe | Gravação e corte a laser por encomenda"; meta description "Gravação e corte a laser por encomenda em madeira, cortiça e metal. Nomes, desenhos, logótipos e presentes personalizados. Peça um orçamento."; Open Graph com a fotografia do carrinho; lang="pt-PT"; um único h1.
- Imagens com width/height, loading="lazy" abaixo do herói e fetchpriority alta no herói.
- Acessibilidade: link "Saltar para o conteúdo", foco visível (contorno vermelho de 2px), alvos de toque de pelo menos 44px, contraste AA.
- Nenhum link ou botão sem destino. Nenhum conteúdo de demonstração apresentado como real.

Para já, usa um fundo cor #E7E0D2 com a legenda "Fotografia a carregar" nos lugares das 3 fotografias; na próxima mensagem envio as imagens.

=== MENSAGEM 2 (antes de a enviares, pede-me para arrastar as 3 fotografias para o chat do Lovable) ===
Aqui estão as 3 fotografias reais. Usa-as sem cortar nem alterar o enquadramento: a da faca no trabalho "Lâmina com paisagem" e no serviço de metal; a da tábua de pizza no trabalho "Tábua de pizza e bases" e no serviço de madeira e cortiça; a do carrinho no herói, no trabalho "Conjunto de Natal", no serviço de corte e na imagem Open Graph. Mantém as proporções originais (faca 16:9, tábua 9:16, carrinho 16:9) e remove os fundos provisórios.

=== MENSAGEM 3 (revisão) ===
Revê o site inteiro como um estúdio de design exigente e corrige o que encontrares:
- espaçamentos verticais consistentes entre secções e hierarquia clara;
- nenhuma fotografia cortada ou deformada em 375px, 768px e 1280px;
- o menu do telemóvel abre, fecha (Esc, link, fora) e devolve o foco ao botão;
- os filtros atualizam a galeria e os contadores; o lightbox funciona com rato, teclado e deslizar;
- "Quero algo parecido" e "Ver trabalhos de…" levam ao sítio certo;
- todos os links do cabeçalho e do rodapé funcionam; nenhum erro na consola;
- o formulário mostra erros, estado de envio e resultado, sem fingir que enviou;
- remove qualquer elemento genérico de template que tenha aparecido (cartões repetidos, ícones decorativos, gradientes, emojis, textos de marketing vazios).
Diz-me no fim o que alteraste.
```

---

## Depois de a extensão acabar
- Troque o nome "Feixe" e preencha os contactos em `src/config/site.ts`, e ponha `rascunho: false`.
- Fotografia da tábua: as bases de cortiça têm o símbolo do Benfica, que é uma marca registada. Num site comercial isto pode dar problemas. O ideal é substituí-la por outra fotografia sem o símbolo.
- Publique só depois de rever tudo: o botão "Publish" fica para si.
