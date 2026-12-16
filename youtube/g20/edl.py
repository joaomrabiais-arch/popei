"""Edit decision list for the G20 Miami episode (see ../pipeline/montage.py). Bilingual: EN + PT-BR.

T(en, pt) = text in both languages. Shots are spread over each block's narration (weights `w`).
`keys` = hook captions that pop up when the narrator says the anchor phrase (aligned with Whisper).
`tag`  = small context label on a clip (who / where / when).
SOT items play original sound with burned subtitles.
"""


def T(en, pt):
    return {"en": en, "pt": pt}


WH = T("Footage: White House pool", "Imagens: Casa Branca (pool)")
AP = T("Footage: AP", "Imagens: AP")
HILL = T("Footage: The Hill", "Imagens: The Hill")
PR = T("Photo: Ricardo Stuckert / PR (CC BY-ND 4.0)", "Foto: Ricardo Stuckert / PR (CC BY-ND 4.0)")
UA = T("Footage: Office of the President of Ukraine", "Imagens: Presidência da Ucrânia")
MFA = T("Footage: Russian MFA", "Imagens: MRE da Rússia")
MUSIC_DEFAULT = "Crypto.mp3"

RED, GREEN, AMBER = (226, 61, 52), (90, 200, 120), (242, 169, 59)

# context tags
TAG_ROOM = T("G20 SUMMIT ROOM · DEC 15", "SALA DA CÚPULA · 15 DEZ")
TAG_PRESSER = T("TRUMP · FINAL PRESS CONFERENCE", "TRUMP · COLETIVA FINAL")
TAG_DINNER = T("MAR-A-LAGO · LEADERS' DINNER · DEC 14", "MAR-A-LAGO · JANTAR DOS LÍDERES · 14 DEZ")
TAG_ARRIVAL = T("MIAMI AIRPORT · LAVROV ARRIVES", "AEROPORTO DE MIAMI · CHEGADA DE LAVROV")
TAG_MERZ = T("MERZ ADDRESSES LAVROV · LIVE", "MERZ SE DIRIGE A LAVROV · AO VIVO")
TAG_UKR = T("UKRAINE · RUSSIAN STRIKES THIS MONTH", "UCRÂNIA · ATAQUES RUSSOS ESTE MÊS")
TAG_DOZE = T("ROUND TABLE · DAY 2", "MESA REDONDA · DIA 2")


WH_CROP = "1600:900:160:0"  # drop the White House "Text POTUS" banner, keep 16:9
UA_CROP = "710:400:300:400"  # cut out the clip's burned-in captions ("X region / Russian terror")


def C(clip, start, **k):
    return {"clip": clip, "start": start, **k}


def P(photo, **k):
    return {"photo": photo, "credit": PR, **k}


def K(**k):
    return k


def KEY(en_anchor, en, pt_anchor, pt):
    return {"en": (en_anchor, en), "pt": (pt_anchor, pt)}


DORAL = ["familia-55707257232", "familia-55707302957", "familia-55708698385"]
FAMILY_WIDE = ["familia-55707203812", "familia-55707203832", "familia-55708246171", "familia-55708367193",
               "familia-55708436559", "familia-55708597850"]
FRONT = ["familia-55708313728", "familia-55708313738", "familia-55707257182", "familia-55708382029"]
LULA_CLOSE = ["sessao1-55710100743", "sessao1-55710175809", "sessao1-55710100748"]
NOT_INVITED = T("Stayed somewhere else (reported)", "Ficaram em outro lugar (segundo relatos)")
STAYED = [("✕", T("China", "China"), RED), ("✕", T("France", "França"), RED), ("✕", T("India", "Índia"), RED)]

TIMELINE = [
    # ------------------------------------------------------------------ 01 cold open
    {"id": "01", "music": "Five Armies.mp3", "keys": [
        KEY("billion-dollar trade deals", "BILLION-DOLLAR DEALS", "acordos comerciais bilionários", "ACORDOS BILIONÁRIOS"),
        KEY("between Germany and Russia", "GERMANY vs RUSSIA", "entre a Alemanha e a Rússia", "ALEMANHA x RÚSSIA"),
        KEY("stays in his chair", "HE STAYED SEATED", "continua sentado", "ELE NÃO SE LEVANTOU"),
        KEY("bottle of water", "$3 WATER", "uma garrafa de água", "ÁGUA A US$ 3"),
        KEY("refused to sign", "BRAZIL: NO SIGNATURE", "se recusou a assinar", "BRASIL NÃO ASSINA"),
        KEY("loses his patience", "THE HOST LOSES IT", "perde a paciência", "O ANFITRIÃO PERDE A PACIÊNCIA"),
    ], "shots": [
        P(DORAL[1], w=1.0),
        C("maralago-dinner.mp4", 230, w=1.0, credit=HILL, tag=TAG_DINNER),
        P("chegada-*", w=1.0),
        P("trilateral-*", w=1.0, sync="billion-dollar trade deals"),
        C("merz-x.mp4", 2.0, w=1.0, credit=WH, tag=TAG_MERZ, sync="between Germany and Russia"),
        C("lula-seated.mp4", 0.0, crop=WH_CROP, w=1.2, credit=WH, tag=TAG_ROOM, sync="stays in his chair"),
        K(card="bill", head=T("G20 PRESS CENTER", "CENTRO DE IMPRENSA G20"), tip=T("ADD A TIP?", "ADICIONAR GORJETA?"),
          rows=[(T("Trump water", "Água Trump"), "$3.00"), (T("Coffee", "Café"), "$3.00")], w=0.9, sync="bottle of water"),
        P("sessao2-*", w=0.9, sync="refused to sign"),
        C("collins-presser-AP.mp4", 41.0, end=43.8, w=1.1, cap=T("\"Listen to me!\"", "\"Me escute!\""), credit=AP, tag=TAG_PRESSER, sync="loses his patience"),
        P(FAMILY_WIDE[0], w=1.0),
        K(card="big", kicker=T("Miami · December 2026", "Miami · Dezembro de 2026"),
          text=T("G20 MIAMI: THE FULL STORY", "G20 DE MIAMI: A HISTÓRIA COMPLETA"), size=116, w=1.2),
    ]},
    # ------------------------------------------------------------------ 02 venue + bill
    {"id": "02", "chapter": T("The Venue and the Bill", "O Local e a Conta"), "music": "Mountain Emperor.mp3", "keys": [
        KEY("tried this once before", "HE TRIED IN 2019", "já tinha tentado isso antes", "ELE JÁ TENTOU EM 2019"),
        KEY("Germany, Italy and Argentina", "THEY PAID TO STAY", "Alemanha, Itália e Argentina", "ESTES PAGARAM PARA FICAR"),
        KEY("his own property", "HIS OWN GOLF RESORT", "a própria propriedade", "O PRÓPRIO RESORT DE GOLFE"),
        KEY("the plan went ahead", "THIS TIME: IT HAPPENED", "o plano foi adiante", "DESTA VEZ: ACONTECEU"),
        KEY("at cost", "\"AT COST\"", "a preço de custo", "\"A PREÇO DE CUSTO\""),
        KEY("half of the leaders", "HALF STAYED ELSEWHERE", "metade dos líderes", "METADE FICOU FORA"),
        KEY("estimates its own bill", "WHO PAYS?", "estima a própria conta", "QUEM PAGA?"),
    ], "shots": [
        P(DORAL[0], w=1.2, lower=(T("Trump National Doral", "Trump National Doral"), T("Miami, Florida · G20 venue", "Miami, Flórida · sede do G20"))),
        P("chegada-*"),
        K(card="big", kicker="2019", text=T("G7 AT DORAL? CANCELLED.", "G7 NO DORAL? CANCELADO."),
          sub=T("Criticism from both parties", "Críticas dos dois partidos"), size=110, sync="tried this once before"),
        P(FAMILY_WIDE[1]),
        K(card="big", kicker=T("White House", "Casa Branca"), text=T("\"AT COST\"", "\"A PREÇO DE CUSTO\""),
          sub=T("No profit, says the administration", "Sem lucro, diz o governo"), size=150, sync="at cost"),
        K(card="big", kicker=T("Doral room rates, per night", "Diária no Doral"), text="$400 – $900", color=AMBER,
          sub=T("Foreign delegation official, via CNN", "Integrante de delegação estrangeira, via CNN"), size=170),
        P("sessao1-*"),
        K(card="list", title=T("Where the leaders slept (Forbes)", "Onde os líderes dormiram (Forbes)"), rows=[
            ("•", T("About half: somewhere else", "Cerca de metade: em outro lugar"), AMBER),
            ("•", T("Germany · Italy · Argentina: at Doral", "Alemanha · Itália · Argentina: no Doral"), AMBER)], sync="half of the leaders"),
        K(card="big", kicker=T("Miami-Dade security bill", "Conta de segurança de Miami-Dade"), text="$13.98M", color=RED,
          sub=T("Federal reimbursement: not yet decided", "Reembolso federal: ainda indefinido"), size=180, sync="estimates its own bill"),
        C("maralago-dinner.mp4", 210, end=217.5, credit=HILL, tag=TAG_DINNER),
        K(card="big", kicker=T("Sen. Thom Tillis (R)", "Senador Thom Tillis (republicano)"), text=T("\"ABSURD\"", "\"ABSURDO\""), size=170),
    ]},
    # ------------------------------------------------------------------ 03 water
    {"id": "03", "chapter": T("Three-Dollar Water", "A Água de Três Dólares"), "music": "Crypto.mp3", "keys": [
        KEY("journalists covered the summit", "1,000+ JOURNALISTS", "jornalistas cobriram a cúpula", "+1.000 JORNALISTAS"),
        KEY("service charge", "+26% SERVICE CHARGE", "taxa de serviço", "+26% DE TAXA"),
        KEY("no free water", "NO FREE WATER", "não havia água de graça", "NADA DE ÁGUA GRÁTIS"),
        KEY("asked for a tip", "THEN… A TIP?", "pedia gorjeta", "E AINDA… GORJETA?"),
        KEY("went viral", "IT WENT VIRAL", "viralizou", "VIRALIZOU"),
        KEY("never made public", "WHO GOT THE MONEY?", "nunca foi divulgado", "QUEM FICOU COM O DINHEIRO?"),
    ], "shots": [
        P(DORAL[2]),
        K(card="bill", head=T("G20 PRESS CENTER", "CENTRO DE IMPRENSA G20"), tip=T("ADD A TIP?", "ADICIONAR GORJETA?"),
          rows=[(T("Trump water", "Água Trump"), "$3.00"), (T("Coffee", "Café"), "$3.00"), (T("Soft drink", "Refrigerante"), "$3.00"),
                (T("Service charge", "Taxa de serviço"), "26%")], w=1.6),
        K(card="big", text=T("A TIP. ON A BOTTLE OF WATER.", "GORJETA. NUMA GARRAFA DE ÁGUA."), size=120),
        P(LULA_CLOSE[0], cap=T("Inside the room: the leaders' blue bottles", "Dentro da sala: as garrafas azuis dos líderes")),
        P("sessao1-*"),
        P(FAMILY_WIDE[2]),
        C("maralago-dinner.mp4", 230, credit=HILL, tag=TAG_DINNER),
    ]},
    # ------------------------------------------------------------------ 04 guest list
    {"id": "04", "chapter": T("Who Was In, Who Was Out", "Quem Entrou e Quem Ficou de Fora"), "music": "Gathering Darkness.mp3", "keys": [
        KEY("open to peace", "PUTIN: \"OPEN TO PEACE\"", "aberta à paz", "PUTIN: \"ABERTO À PAZ\""),
        KEY("from Poland to Vietnam", "17 GUESTS INVITED", "da Polônia ao Vietnã", "17 CONVIDADOS"),
        KEY("wasn't invited", "SOUTH AFRICA: OUT", "não foi convidada", "ÁFRICA DO SUL: FORA"),
        KEY("No regrets", "\"NO REGRETS\"", "Nenhum arrependimento", "\"NENHUM ARREPENDIMENTO\""),
        KEY("on the other hand, was invited", "PUTIN: INVITED", "por outro lado, foi convidado", "PUTIN: CONVIDADO"),
        KEY("was not invited", "ZELENSKYY: NOT INVITED", "não foi convidado", "ZELENSKY: NÃO CONVIDADO"),
        KEY("Just not Ukraine", "JUST NOT UKRAINE", "Só não a Ucrânia", "SÓ NÃO A UCRÂNIA"),
        KEY("the IMF and the World Bank", "UN · IMF · WORLD BANK: OUT", "o FMI e o Banco Mundial", "ONU · FMI · BANCO MUNDIAL: FORA"),
        KEY("African Union protested", "AFRICAN UNION PROTESTS", "A União Africana protestou", "A UNIÃO AFRICANA PROTESTA"),
    ], "shots": [
        P("sessao1-*"),
        K(card="list", title=T("The guest list", "A lista de convidados"), rows=[
            ("✕", T("South Africa — founding member, not invited", "África do Sul — membro fundador, não convidada"), RED),
            ("✓", T("Vladimir Putin — invited (by video)", "Vladimir Putin — convidado (por vídeo)"), GREEN),
            ("✕", T("Volodymyr Zelenskyy — not invited", "Volodymyr Zelensky — não convidado"), RED)], w=1.6, sync="wasn't invited"),
        P("familia-*", w=0.9, sync="African Union protested"),
        C("collins-presser-AP.mp4", 2.0, w=0.8, credit=AP, tag=TAG_PRESSER, sync="No regrets"),
        P("sessao2-*", sync="on the other hand, was invited"),
        C("zelensky-statement.mp4", 14, crop=UA_CROP, credit=UA, tag=TAG_UKR, sync="was not invited"),
        K(card="big", kicker="Donald Trump", text=T("\"RUSSIA IS A MEMBER OF THE G20.\"", "\"A RÚSSIA É MEMBRO DO G20.\""), size=110),
        C("zelensky-statement.mp4", 30, crop=UA_CROP, tag=TAG_UKR),
        K(card="big", text=T("17 GUEST COUNTRIES. NOT UKRAINE.", "17 PAÍSES CONVIDADOS. A UCRÂNIA NÃO."), size=110, sync="from Poland to Vietnam"),
        K(card="list", title=T("Also not invited", "Também não convidados"), rows=[
            ("✕", T("United Nations", "Nações Unidas"), RED), ("✕", T("IMF", "FMI"), RED), ("✕", T("World Bank", "Banco Mundial"), RED)], sync="the IMF and the World Bank"),
        P("sessao2-*"),
    ]},
    # ------------------------------------------------------------------ 05 deals
    {"id": "05", "chapter": T("The Deals", "Os Acordos"), "music": "Stay the Course.mp3", "keys": [
        KEY("tariff on eligible Indian goods", "17% TARIFF", "sobre produtos indianos elegíveis", "TARIFA DE 17%"),
        KEY("expires in January", "TRUCE ENDS IN JANUARY", "expira em janeiro", "TRÉGUA ACABA EM JANEIRO"),
        KEY("With India", "U.S. – INDIA DEAL", "Com a Índia", "ACORDO EUA – ÍNDIA"),
        KEY("With Vietnam", "U.S. – VIETNAM DEAL", "Com o Vietnã", "ACORDO EUA – VIETNÃ"),
        KEY("raised eyebrows", "COINCIDENCE?", "levantou suspeitas", "COINCIDÊNCIA?"),
        KEY("Trump met Xi Jinping again", "TRUMP + XI, AGAIN", "se reuniu de novo com Xi", "TRUMP + XI, DE NOVO"),
    ], "shots": [
        C("collins-presser-AP.mp4", 8.0, credit=AP, tag=TAG_PRESSER),
        K(card="big", kicker=T("USA – India · framework", "EUA – Índia · acordo-quadro"), text="$500B+", color=AMBER,
          sub=T("Fox News estimate · 17% U.S. tariff on eligible goods · some call it interim",
                "Estimativa da Fox News · tarifa de 17% · alguns falam em acordo provisório"), size=190, w=1.3, sync="With India"),
        K(card="big", kicker=T("USA – Vietnam · joint statement", "EUA – Vietnã · declaração conjunta"), text=T("TARIFFS CAPPED AT 20%", "TARIFAS LIMITADAS A 20%"), size=120, sync="With Vietnam"),
        K(card="big", kicker=T("Hanoi, Vietnam", "Hanói, Vietnã"), text=T("$920 MILLION TRUMP TOWER", "TRUMP TOWER DE US$ 920 MILHÕES"),
          sub=T("Approved days before the trade deal", "Aprovada dias antes do acordo"), size=104, sync="raised eyebrows"),
        C("collins-presser-AP.mp4", 20.0, cap=T("\"I'm not involved in that.\"", "\"Não tenho nada a ver com isso.\""), tag=TAG_PRESSER),
        P("xi-*", lower=(T("Xi Jinping", "Xi Jinping"), T("President of China", "Presidente da China")), sync="Trump met Xi Jinping again"),
        K(card="big", kicker=T("U.S.–China trade truce", "Trégua comercial EUA–China"), text=T("EXPIRES IN JANUARY", "EXPIRA EM JANEIRO"), size=130),
        P(FRONT[0], cap=T("FRONT ROW: XI · TRUMP · ERDOĞAN", "PRIMEIRA FILA: XI · TRUMP · ERDOĞAN"), cap_size=64, w=1.4, music="Inspired.mp3"),
    ]},
    # ------------------------------------------------------------------ 06 Russia
    {"id": "06", "chapter": T("Russia Comes Back", "A Volta da Rússia"), "music": "Prelude and Action.mp3", "keys": [
        KEY("Putin's top diplomat", "PUTIN'S TOP DIPLOMAT", "principal diplomata de Putin", "O DIPLOMATA DE PUTIN"),
        KEY("Isolation of Russia in process", "\"ISOLATION\"?", "Isolamento da Rússia em andamento", "\"ISOLAMENTO\"?"),
        KEY("refused to stand in the same picture", "EUROPE REFUSED THE PHOTO", "se recusaram a aparecer", "A EUROPA RECUSOU A FOTO"),
        KEY("brown polo shirt", "POLO AND JEANS", "camisa polo marrom", "POLO E JEANS"),
        KEY("just disgusting", "\"JUST DISGUSTING\"", "simplesmente nojento", "\"SIMPLESMENTE NOJENTO\""),
        KEY("published the photos", "MOSCOW PUBLISHES THE PHOTOS", "publicou as fotos", "MOSCOU PUBLICA AS FOTOS"),
    ], "shots": [
        C("merz-x.mp4", 118.0, end=124.3, lower=(T("Sergey Lavrov", "Serguei Lavrov"), T("Russian Foreign Minister", "Chanceler da Rússia")), credit=WH, tag=TAG_ROOM),
        K(card="big", kicker=T("Atlanta · October 30, 2026", "Atlanta · 30 de outubro de 2026"),
          text=T("EUROPE REFUSES TO POSE WITH LAVROV", "EUROPA SE RECUSA A POSAR COM LAVROV"),
          sub=T("Rubio cancels the G20 foreign ministers' photo", "Rubio cancela a foto dos chanceleres do G20"), size=96, sync="refused to stand in the same picture"),
        K(card="big", kicker="Sergey Lavrov", text=T("\"THAT SAYS IT ALL.\"", "\"ISSO DIZ TUDO.\""), size=130),
        C("lavrov-arrival-mfa.mp4", 2.0, credit=MFA, tag=TAG_ARRIVAL),
        C("lavrov-arrival-mfa.mp4", 8.0, cap=T("Brown polo. Jeans.", "Polo marrom. Jeans."), tag=TAG_ARRIVAL, sync="brown polo shirt"),
        C("lavrov-arrival-honorguard.mp4", 0.0, w=1.3, tag=TAG_ARRIVAL),
        K(card="big", text=T("\"JUST DISGUSTING\"", "\"SIMPLESMENTE NOJENTO\""),
          sub=T("Critics online, on the honor guard and the Russian flag", "Críticos nas redes, sobre a guarda de honra e a bandeira russa"), size=140, sync="just disgusting"),
        C("maralago-dinner.mp4", 300, cap=T("Mar-a-Lago, first night", "Mar-a-Lago, primeira noite"), credit=HILL, tag=TAG_DINNER, music="Gymnopedie No 1.mp3"),
        K(card="list", title=T("Photos published by Russian state media", "Fotos publicadas pela mídia estatal russa"), rows=[
            ("•", T("Lavrov + JD Vance", "Lavrov + JD Vance"), AMBER), ("•", T("Lavrov + Marco Rubio", "Lavrov + Marco Rubio"), AMBER)], w=1.2, sync="published the photos"),
        K(card="tweet", who=T("Russian Embassy in Kenya", "Embaixada da Rússia no Quênia"), handle="@RusEmbKenya",
          text=T("Isolation of Russia in process", "\"Isolamento da Rússia em andamento\""), foot="", w=1.3, sync="Isolation of Russia in process"),
        C("merz-x.mp4", 60.0, tag=TAG_ROOM),
    ]},
    # ------------------------------------------------------------------ 07 Merz
    {"id": "07", "chapter": T("\"You Are Not Fighting Nazis\"", "\"Vocês Não Lutam Contra Nazistas\""), "music": "Clash Defiant.mp3", "keys": [
        KEY("Russian troops lost", "700,000 LOST", "soldados russos perdidos", "700 MIL PERDIDOS"),
        KEY("He talked about numbers", "HE BROUGHT NUMBERS", "Falou de números", "ELE TROUXE NÚMEROS"),
        KEY("Then he turned", "WATCH THIS", "Então ele se virou", "VEJA ISTO"),
    ], "shots": [
        C("merz-x.mp4", 22.0, credit=WH, tag=TAG_ROOM),
        C("merz-x.mp4", 0.5, lower=(T("Friedrich Merz", "Friedrich Merz"), T("Chancellor of Germany", "Chanceler da Alemanha")), tag=TAG_MERZ),
        K(card="big", text=T("700,000", "700 MIL"), color=RED, sub=T("Russian troops lost, according to Merz", "soldados russos perdidos, segundo Merz"), size=220, sync="Russian troops lost"),
        C("merz-x.mp4", 14.0, tag=TAG_MERZ),
    ]},
    {"id": "07/sot", "sot": "merz-x.mp4", "start": 33.6, "end": 59.2, "credit": WH, "tag": TAG_MERZ, "subs": [
        (0.0, 8.4, T("\"A Russian soldier who is being sent to the front on average lives less than half an hour before he is killed.\"",
                     "\"Um soldado russo enviado para a frente vive, em média, menos de meia hora antes de ser morto.\"")),
        (8.4, 11.5, T("\"That is the reality.\"", "\"Essa é a realidade.\"")),
        (14.4, 19.2, T("\"Mr. Lavrov, allow me to ask you the following questions:\"", "\"Senhor Lavrov, permita-me fazer as seguintes perguntas:\"")),
        (19.2, 25.6, T("\"How many soldiers from Russia do you intend to sacrifice for this senseless war?\"",
                       "\"Quantos soldados russos o senhor pretende sacrificar nesta guerra sem sentido?\"")),
    ]},
    {"id": "07B", "music": "Clash Defiant.mp3", "keys": [
        KEY("claiming it is fighting", "RUSSIA'S JUSTIFICATION", "dizendo que luta contra", "A JUSTIFICATIVA RUSSA"),
        KEY("the line that went around the world", "THE LINE THAT WENT VIRAL", "a frase que rodou o mundo", "A FRASE QUE VIRALIZOU"),
    ], "shots": [
        C("merz-x.mp4", 63.0, tag=TAG_ROOM),
        C("zelensky-statement.mp4", 25.0, crop=UA_CROP, credit=UA, tag=TAG_UKR),
        C("merz-x.mp4", 95.0, tag=TAG_MERZ),
    ]},
    {"id": "07B/sot", "sot": "merz-x.mp4", "start": 104.0, "end": 112.0, "credit": WH, "tag": TAG_MERZ, "subs": [
        (0.0, 8.0, T("\"You are not fighting Nazis in Ukraine, nor are we Nazis.\"",
                     "\"Vocês não estão lutando contra nazistas na Ucrânia. E nós também não somos nazistas.\"")),
    ]},
    {"id": "07C", "music": "Long Note Four.mp3", "keys": [
        KEY("one person who could end the killing", "\"ONE PERSON COULD END IT\"", "uma pessoa que poderia acabar", "\"UMA PESSOA PODE ACABAR COM ISSO\""),
        KEY("sat and listened", "LAVROV: SILENCE", "ficou sentado, ouvindo", "LAVROV: SILÊNCIO"),
        KEY("He doesn't listen", "\"HE DOESN'T LISTEN\"", "Ele não escuta", "\"ELE NÃO ESCUTA\""),
        KEY("Two completely different worlds", "TWO WORLDS", "Dois mundos completamente diferentes", "DOIS MUNDOS"),
    ], "shots": [
        C("merz-x.mp4", 118.0, w=1.3, tag=TAG_ROOM),
        P("sessao1-*", cap=T("UK PM Andy Burnham: \"One person could end the killing now\"", "Premiê britânico: \"Uma pessoa poderia acabar com a matança agora\"")),
        C("zelensky-statement.mp4", 43.0, crop=UA_CROP, credit=UA, tag=TAG_UKR),
        K(card="big", kicker="Friedrich Merz", text=T("\"HE DOESN'T LISTEN.\"", "\"ELE NÃO ESCUTA.\""), size=140, sync="He doesn't listen"),
        C("maralago-dinner.mp4", 260, cap=T("Night: Mar-a-Lago", "Noite: Mar-a-Lago"), credit=HILL, tag=TAG_DINNER),
        C("merz-x.mp4", 66.0, cap=T("Day: the summit table", "Dia: a mesa da cúpula"), credit=WH, tag=TAG_ROOM),
        K(card="big", text=T("SAME SUMMIT. TWO WORLDS.", "MESMA CÚPULA. DOIS MUNDOS."), size=130, sync="Two completely different worlds"),
    ]},
    # ------------------------------------------------------------------ 08 Lula
    {"id": "08", "chapter": T("The Man Who Didn't Stand Up", "O Homem Que Não Se Levantou"), "music": "Hitman.mp3", "keys": [
        KEY("Leaders rose to greet him", "EVERYONE STANDS UP…", "Os líderes se levantaram", "TODOS SE LEVANTAM…"),
        KEY("tense history", "A TENSE HISTORY", "história tensa", "UMA HISTÓRIA TENSA"),
        KEY("stayed in his seat", "LULA STAYS SEATED", "continuou sentado", "LULA CONTINUA SENTADO"),
        KEY("skipped the dinner", "ALSO SKIPPED THE DINNER", "faltado ao jantar", "TAMBÉM FALTOU AO JANTAR"),
        KEY("didn't see Trump walk past", "\"I DIDN'T SEE HIM\"", "não viu Trump passar", "\"NÃO VI\""),
        KEY("On paper", "THE REAL CLASH: ON PAPER", "No papel", "O VERDADEIRO CHOQUE: NO PAPEL"),
    ], "shots": [
        P(LULA_CLOSE[1], lower=(T("Luiz Inácio Lula da Silva", "Luiz Inácio Lula da Silva"), T("President of Brazil", "Presidente do Brasil"))),
        C("lula-seated.mp4", 0.0, crop=WH_CROP, w=1.4, credit=WH, tag=TAG_ROOM, sync="Leaders rose to greet him"),
        C("lula-seated.mp4", 3.0, crop=WH_CROP, w=1.2, cap=T("Sheinbaum and Takaichi rise. Lula stays seated.",
                                               "Sheinbaum e Takaichi se levantam. Lula continua sentado."), tag=TAG_ROOM),
        C("lula-seated.mp4", 6.0, crop=WH_CROP, w=1.2, tag=TAG_ROOM),
        P("coletiva-*", cap=T("Lula: he didn't see Trump walk past", "Lula: não viu Trump passar"), sync="didn't see Trump walk past"),
        K(card="list", title=T("Brazil – USA: background", "Brasil – EUA: contexto"), rows=[
            ("•", T("2025: 50% U.S. tariffs on Brazilian goods", "2025: tarifas americanas de 50%"), AMBER),
            ("•", T("Oct. 2026: Lula re-elected", "Out. 2026: Lula reeleito"), AMBER)], sync="tense history"),
        P(LULA_CLOSE[0]),
    ]},
    # ------------------------------------------------------------------ 09 declaration
    {"id": "09", "chapter": T("The Doral Declaration", "A Declaração de Doral"), "music": "Impact Andante.mp3", "keys": [
        KEY("Strait of Hormuz", "SHIPPING ROUTES", "Estreito de Ormuz", "ROTAS MARÍTIMAS"),
        KEY("counts as an official G20 statement", "OFFICIAL OR NOT?", "declaração oficial do G20", "OFICIAL OU NÃO?"),
        KEY("Here's what's in it", "WHAT'S IN IT", "Veja o que está nela", "O QUE ESTÁ NELA"),
        KEY("Ebola outbreak", "$2.5B+ AGAINST EBOLA", "surto de ebola", "US$ 2,5 BI+ CONTRA O EBOLA"),
        KEY("what's not in it", "WHAT'S MISSING", "o que não está", "O QUE FICOU DE FORA"),
        KEY("Brazil refused to sign", "BRAZIL SAYS NO", "O Brasil se recusou a assinar", "O BRASIL DIZ NÃO"),
        KEY("inoperative", "\"INOPERATIVE\"", "inoperante", "\"INOPERANTE\""),
    ], "shots": [
        P("sessao2-*"),
        K(card="big", text=T("THE \"DORAL DECLARATION\"", "A \"DECLARAÇÃO DE DORAL\""), size=120),
        K(card="list", title=T("What's in it", "O que está nela"), rows=[
            ("✓", T("Safe shipping: Hormuz · Bab al-Mandab · Black Sea", "Navegação: Ormuz · Bab al-Mandab · Mar Negro"), GREEN),
            ("✓", T("Energy · critical minerals · AI", "Energia · minerais críticos · IA"), GREEN),
            ("✓", T("No food as a weapon · no forced labour", "Alimento como arma e trabalho forçado: não"), GREEN),
            ("✓", T("$2.5B+ to fight Ebola", "US$ 2,5 bi+ contra o ebola"), GREEN)], w=1.8, sync="Here's what's in it"),
        P("trilateral-*"),
        K(card="list", title=T("What's missing", "O que ficou de fora"), rows=[
            ("✕", T("The war in Ukraine", "A guerra na Ucrânia"), RED), ("✕", T("Climate change", "A mudança climática"), RED)], sync="what's not in it"),
        K(card="list", title=T("Brazil refuses — because of", "O Brasil recusa — por causa de"), rows=[
            ("1", T("Silence on climate", "Silêncio sobre o clima"), AMBER), ("2", T("South Africa excluded", "Exclusão da África do Sul"), AMBER),
            ("3", T("Wording on forced labour", "Redação sobre trabalho forçado"), AMBER)], w=1.3, sync="Brazil refused to sign"),
        P("coletiva-*", cap=T("\"The first G20 summit in 18 years to ignore climate change.\"",
                              "\"A primeira cúpula do G20 em 18 anos a ignorar o clima.\"")),
        P("xi-*"),
        P(LULA_CLOSE[2]),
    ]},
    # ------------------------------------------------------------------ 10 presser
    {"id": "10", "chapter": T("\"Listen To Me!\"", "\"Me Escute!\""), "music": "Volatile Reaction.mp3", "keys": [
        KEY("final press conference", "FINAL PRESS CONFERENCE", "coletiva final", "COLETIVA FINAL"),
        KEY("The resort, the rooms, the water", "RESORT · ROOMS · WATER", "O resort, os quartos, a água", "RESORT · QUARTOS · ÁGUA"),
        KEY("lost the midterm elections", "MIDTERMS: LOST", "perdido as eleições de meio de mandato", "ELEIÇÕES: DERROTA"),
        KEY("asked him about exactly that", "THE QUESTION", "perguntou exatamente sobre isso", "A PERGUNTA"),
    ], "shots": [
        C("collins-presser-AP.mp4", 0.0, credit=AP, tag=TAG_PRESSER),
        P(DORAL[2]),
        K(card="big", kicker=T("November 2026 midterms", "Eleições de novembro de 2026"), text=T("DEMOCRATS TAKE CONGRESS", "DEMOCRATAS TOMAM O CONGRESSO"), size=110, sync="lost the midterm elections"),
        C("collins-presser-AP.mp4", 26.0, lower=("Kaitlan Collins", "CNN"), tag=TAG_PRESSER, sync="asked him about exactly that"),
    ]},
    {"id": "10/sot", "sot": "collins-presser-AP.mp4", "start": 34.5, "end": 50.8, "credit": AP, "tag": TAG_PRESSER, "subs": [
        (0.0, 5.9, T("COLLINS: \"But you've made over $2 billion since being in office, and you're charging voters to stay here at your summit…\"",
                     "COLLINS: \"Mas o senhor ganhou mais de US$ 2 bilhões desde que assumiu, e está cobrando dos eleitores para ficarem na sua cúpula…\"")),
        (8.0, 9.2, T("TRUMP: \"Listen to me.\"", "TRUMP: \"Me escute.\"")),
        (10.2, 16.3, T("\"I gave up millions of dollars in salary. I don't need money. I got a lot of money.\"",
                       "\"Abri mão de milhões em salário. Não preciso de dinheiro. Tenho muito dinheiro.\"")),
    ]},
    {"id": "10B", "music": "Volatile Reaction.mp3", "keys": [
        KEY("nicest place", "\"THE NICEST PLACE\"", "lugar mais bonito", "\"O LUGAR MAIS BONITO\""),
        KEY("turned it around", "HE TURNS IT AROUND", "virou o jogo", "ELE VIRA O JOGO"),
        KEY("Peanuts a day", "\"PEANUTS\"", "Uns trocados por dia", "\"UNS TROCADOS\""),
        KEY("somewhere else", "HALF STAYED ELSEWHERE", "em outro lugar", "METADE FICOU FORA"),
    ], "shots": [
        C("collins-presser-AP.mp4", 60.0, cap=T("\"You're a corrupt person, because you only do fake news.\"", "\"Você é que é corrupta, porque só faz fake news.\""), w=1.4, tag=TAG_PRESSER),
        K(card="big", text=T("\"PEANUTS A DAY\"", "\"UNS TROCADOS POR DIA\""), size=150, sync="Peanuts a day"),
        C("collins-presser-AP.mp4", 72.0, tag=TAG_PRESSER),
        P(DORAL[0], cap=T("\"The nicest place we've ever stayed at.\"", "\"O lugar mais bonito em que já ficamos.\""), sync="nicest place"),
        P(FAMILY_WIDE[3]),
    ]},
    # ------------------------------------------------------------------ 11 who got what
    {"id": "11", "chapter": T("Who Got What", "Quem Ganhou o Quê"), "music": "Echoes of Time v2.mp3", "keys": [
        KEY("And on the other side", "AND THE OTHER SIDE?", "E do outro lado", "E DO OUTRO LADO?"),
        KEY("the table had a head", "ONE MAN AT THE HEAD", "a mesa tinha cabeceira", "UM HOMEM NA CABECEIRA"),
    ], "shots": [
        C("collins-presser-AP.mp4", 4.0, cap=T("USA: TWO TRADE DEALS · ITS OWN DECLARATION", "EUA: DOIS ACORDOS · A PRÓPRIA DECLARAÇÃO"), tag=TAG_PRESSER, w=1.2),
        P(FRONT[0], cap=T("CHINA: THE FRONT ROW", "CHINA: A PRIMEIRA FILA")),
        C("lavrov-arrival-mfa.mp4", 14.0, cap=T("RUSSIA: THE PHOTOS IT WANTED", "RÚSSIA: AS FOTOS QUE QUERIA"), tag=TAG_ARRIVAL),
        C("merz-x.mp4", 80.0, cap=T("EUROPE: FACE TO FACE WITH RUSSIA", "EUROPA: CARA A CARA COM A RÚSSIA"), tag=TAG_MERZ),
        C("zelensky-statement.mp4", 55, crop=UA_CROP, cap=T("UKRAINE: OUTSIDE THE ROOM", "UCRÂNIA: DO LADO DE FORA"), tag=TAG_UKR),
        C("lula-seated.mp4", 2.0, crop=WH_CROP, cap=T("BRAZIL: SAID NO", "BRASIL: DISSE NÃO"), tag=TAG_ROOM),
        P(FAMILY_WIDE[1], w=1.4),
        K(card="big", text=T("IN MIAMI, THE TABLE HAD A HEAD.", "EM MIAMI, A MESA TINHA CABECEIRA."), size=120, w=1.3),
    ]},
    # ------------------------------------------------------------------ 12 outro
    {"id": "12", "music": "Echoes of Time v2.mp3", "tail": 2.5, "keys": [
        KEY("passes to the United Kingdom", "2027: UK PRESIDENCY", "passa para o Reino Unido", "2027: REINO UNIDO"),
        KEY("about to run the room", "NEXT: THE UK", "prestes a comandar a sala", "PRÓXIMO: REINO UNIDO"),
        KEY("subscribe", "SUBSCRIBE", "inscreva-se", "INSCREVA-SE"),
    ], "shots": [
        P(FAMILY_WIDE[2], cap=T("Next G20 presidency: United Kingdom (2027)", "Próxima presidência do G20: Reino Unido (2027)")),
        P(DORAL[1]),
        K(card="big", text=T("THE NEXT MOVE IS ALREADY BEING MADE.", "A PRÓXIMA JOGADA JÁ ESTÁ SENDO FEITA."), size=110, w=1.4),
    ]},
]
