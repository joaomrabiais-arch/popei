// ============================================================================
//  CONFIGURAÇÃO DO SITE — o único ficheiro que precisa de editar.
//  Tudo o que está marcado "A CONFIRMAR" é provisório.
// ============================================================================
window.SITE = {
  // Enquanto for true, aparece uma faixa no topo com o que falta preencher.
  // Ponha false só quando nome, contactos e formulário estiverem tratados.
  rascunho: true,

  marca: {
    nome: "Feixe",            // A CONFIRMAR: nome provisório. Troque também no <title> do index.html.
    descricao: "Gravação e corte a laser por encomenda",
  },

  // Preencha só o que existe. Campos vazios não aparecem no site.
  contactos: {
    email: "",                // ex.: "ola@exemplo.pt"
    telefone: "",             // ex.: "+351 912 345 678"
    whatsapp: "",             // só números com indicativo, ex.: "351912345678"
    instagram: "",            // URL completo
    facebook: "",             // URL completo
    localizacao: "",          // ex.: "Braga, Portugal"
  },

  // Serviço que recebe os pedidos de orçamento (ex.: Formspree, Web3Forms, Basin).
  // Vazio = o formulário valida tudo mas NÃO envia; diz isso ao visitante e,
  // se houver email acima, oferece-se para abrir o email com o pedido já escrito.
  formulario: {
    endpoint: "",             // ex.: "https://formspree.io/f/xxxxxxx"
    aceitaFicheiros: false,   // true só se o serviço aceitar anexos (no Formspree é plano pago)
  },

  // ---------------------------------------------------------------------------
  // Categorias do portefólio. Só aparecem como filtro as que tiverem trabalhos.
  // Para acrescentar vidro, couro, acrílico, etc.: adicione aqui e use o id nos trabalhos.
  categorias: [
    { id: "madeira", nome: "Madeira" },
    { id: "cortica", nome: "Cortiça" },
    { id: "metal", nome: "Metal" },
    { id: "corte", nome: "Corte e montagem" },
  ],

  // Trabalhos reais. A primeira imagem é a capa; pode juntar mais fotografias a cada trabalho. "largura"/"altura" = tamanho real do ficheiro.
  trabalhos: [
    {
      id: "conjunto-natal",
      titulo: "Conjunto de Natal",
      resumo: "Carrinho e porta-velas em contraplacado, cortados e gravados.",
      texto: "Peças cortadas a laser que encaixam umas nas outras, sem pregos. O carrinho tem rodas que giram, toldo às riscas e uma grinalda gravada na frente; o porta-velas tem flocos de neve vazados nas quatro faces.",
      tecnica: "Corte e gravação",
      categorias: ["madeira", "corte"],
      imagens: [
        { src: "assets/img/trabalhos/carrinho-natal.webp", w: 1024, h: 576, alt: "Carrinho de Natal em contraplacado claro com toldo às riscas, roda e grinalda gravada, ao lado de um porta-velas com flocos de neve vazados" },
      ],
    },
    {
      id: "tabua-pizza",
      titulo: "Tábua de pizza e bases",
      resumo: "Tábua em madeira e duas bases em cortiça com nome.",
      texto: "Ilustração de pizza com coroa de folhas e a frase \"Pizza, amore, famiglia, felicità\" gravada na tábua. As bases em cortiça foram personalizadas com um nome.",
      tecnica: "Gravação",
      categorias: ["madeira", "cortica"],
      imagens: [
        { src: "assets/img/trabalhos/tabua-pizza.webp", w: 900, h: 1600, alt: "Tábua de pizza em madeira clara com ilustração de pizza gravada e duas bases redondas em cortiça gravadas" },
      ],
    },
    {
      id: "faca",
      titulo: "Lâmina com paisagem",
      resumo: "Desenho de praia gravado na lâmina de uma faca.",
      texto: "Palmeiras, sol a nascer e prancha de surf numa linha contínua ao longo da lâmina.",
      tecnica: "Gravação em metal",
      categorias: ["metal"],
      imagens: [
        { src: "assets/img/trabalhos/faca.webp", w: 1600, h: 900, alt: "Faca de cozinha com cabo preto e paisagem de praia com palmeiras gravada na lâmina" },
      ],
    },
  ],

  // Serviços. Cada um aponta para um trabalho real (imagem) e para uma categoria (filtro).
  servicos: [
    {
      nome: "Gravação em madeira e cortiça",
      texto: "Nomes, datas, frases, ilustrações e logótipos em tábuas, caixas, bases e outras peças.",
      personalizacao: "Traga o seu texto ou desenho, ou descreva o que imagina.",
      imagem: "assets/img/trabalhos/tabua-pizza.webp", w: 900, h: 1600,
      alt: "Tábua de pizza em madeira com ilustração gravada e bases em cortiça",
      categoria: "madeira",
    },
    {
      nome: "Gravação em metal",
      texto: "Desenhos e textos finos em superfícies metálicas, como lâminas de facas.",
      personalizacao: "Ideal para presentes com nome ou um desenho que diga algo a quem o recebe.",
      imagem: "assets/img/trabalhos/faca.webp", w: 1600, h: 900,
      alt: "Faca com paisagem de praia gravada na lâmina",
      categoria: "metal",
    },
    {
      nome: "Corte e montagem",
      texto: "Peças cortadas em contraplacado que encaixam e formam objetos: decorações, caixas, porta-velas.",
      personalizacao: "O corte e a gravação podem combinar-se na mesma peça.",
      imagem: "assets/img/trabalhos/carrinho-natal.webp", w: 1024, h: 576,
      alt: "Carrinho de Natal e porta-velas em contraplacado cortado e gravado",
      categoria: "corte",
    },
  ],

  // Opções do campo "Tipo de trabalho" do formulário.
  tiposDeTrabalho: [
    "Gravação em madeira ou cortiça",
    "Gravação em metal",
    "Corte e montagem",
    "Presente personalizado",
    "Logótipo ou trabalho para empresa",
    "Outro",
  ],
};
