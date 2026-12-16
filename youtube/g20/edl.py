"""Edit decision list for the G20 Miami episode (see ../pipeline/montage.py).

Shots inside a narrated block are spread over the block's audio length (weights `w`).
SOT items play original sound with burned English subtitles.
"""
WH = "Footage: White House pool"
PR = "Photo: Ricardo Stuckert / PR (CC BY-ND 4.0)"
MUSIC_DEFAULT = "Crypto.mp3"


def C(clip, start, **k):
    return {"clip": clip, "start": start, **k}


def P(photo, **k):
    return {"photo": photo, "credit": PR, **k}


def K(**k):
    return k


DORAL = ["familia-55707257232", "familia-55707302957", "familia-55708698385"]
FAMILY_WIDE = ["familia-55707203812", "familia-55707203832", "familia-55708246171", "familia-55708367193",
               "familia-55708436559", "familia-55708597850"]
FRONT = ["familia-55708313728", "familia-55708313738", "familia-55707257182", "familia-55708382029"]
LULA_CLOSE = ["sessao1-55710100743", "sessao1-55710175809", "sessao1-55710100748"]

TIMELINE = [
    # ------------------------------------------------------------------ 01 cold open
    {"id": "01", "music": "Crypto.mp3", "shots": [
        P(DORAL[1], w=1.2),
        C("lula-seated.mp4", 0.0, w=1.3, credit=WH),
        C("lula-seated.mp4", 4.5, w=1.0, credit=WH),
        C("maralago-dinner.mp4", 20, w=0.9, credit="Footage: The Hill"),
        K(card="tweet", who="Russian Embassy in Kenya", handle="@RusEmbKenya",
          text="Isolation of Russia in process", foot="Posted the morning after the Mar-a-Lago dinner", w=1.3),
        C("lavrov-arrival-honorguard.mp4", 3.0, w=1.0),
        C("collins-presser-AP.mp4", 42.0, w=1.1, cap="\"Listen to me!\"", credit="Footage: AP"),
        C("collins-presser-AP.mp4", 50.0, w=0.9, credit="Footage: AP"),
        P(FAMILY_WIDE[0], w=1.0),
        K(card="big", kicker="Miami · December 2026", text="THE STRANGEST G20 IN HISTORY", size=120, w=1.2),
    ]},
    # ------------------------------------------------------------------ 02 his house
    {"id": "02", "chapter": "His House, His Rules", "music": "Stay the Course.mp3", "shots": [
        P(DORAL[0], w=1.2, lower=("Trump National Doral", "Miami, Florida · G20 venue")),
        P("chegada-*"),
        P(FAMILY_WIDE[1]),
        K(card="big", kicker="2019", text="G7 AT DORAL? CANCELLED.", sub="Bipartisan backlash over conflicts of interest", size=110),
        C("maralago-dinner.mp4", 30, credit="Footage: The Hill"),
        K(card="big", kicker="White House", text="\"AT COST\"", sub="No profit, says the administration", size=150),
        K(card="big", kicker="Doral room rates, per night", text="$400 – $900", color=(242, 169, 59), sub="Foreign delegation official, via CNN", size=170),
        P("sessao1-*"),
        K(card="list", title="Stayed somewhere else (reported)", rows=[("✕", "China", (226, 61, 52)), ("✕", "France", (226, 61, 52)), ("✕", "India", (226, 61, 52))]),
        C("collins-presser-AP.mp4", 8.0, credit="Footage: AP"),
        K(card="big", kicker="Hanoi, Vietnam", text="$920 MILLION TRUMP TOWER", sub="Approved days before Trump signed a trade deal with Vietnam", size=104),
        C("collins-presser-AP.mp4", 20.0, cap="\"I'm not involved in that.\"", credit="Footage: AP"),
    ]},
    # ------------------------------------------------------------------ 03 water
    {"id": "03", "chapter": "Three-Dollar Water", "music": "Stay the Course.mp3", "shots": [
        P(DORAL[2]),
        K(card="bill", rows=[("Trump water", "$3.00"), ("Coffee", "$3.00"), ("Soft drink", "$3.00"), ("Service charge", "26%")], w=1.6),
        K(card="big", text="A TIP. ON A BOTTLE OF WATER.", size=120),
        P(LULA_CLOSE[0], cap="Inside the room: the leaders' blue bottles"),
        P("sessao1-*"),
        P(FAMILY_WIDE[2]),
        C("maralago-dinner.mp4", 230, credit="Footage: The Hill"),
    ]},
    # ------------------------------------------------------------------ 04 guest list
    {"id": "04", "chapter": "The Guest List", "music": "Intrepid.mp3", "shots": [
        P("sessao1-*"),
        K(card="list", title="The guest list", rows=[("✕", "South Africa — founding member, not invited", (226, 61, 52)),
                                                     ("✓", "Vladimir Putin — invited (by video)", (90, 200, 120)),
                                                     ("✕", "Volodymyr Zelenskyy — not invited", (226, 61, 52))], w=1.6),
        P("sessao2-*"),
        C("zelensky-statement.mp4", 14, credit="Footage: Office of the President of Ukraine"),
        C("zelensky-statement.mp4", 30),
        K(card="big", kicker="Donald Trump", text="\"RUSSIA IS A MEMBER OF THE G20.\"", size=110),
        C("collins-presser-AP.mp4", 2.0, credit="Footage: AP"),
        C("zelensky-statement.mp4", 50),
        K(card="big", kicker="European official", text="\"DIFFICULT FOR US TO UNDERSTAND\"", size=100),
        C("zelensky-statement.mp4", 64),
        K(card="big", kicker="Bali, 2022", text="UKRAINE HAD A VOICE. IN MIAMI, IT HAD NONE.", size=96),
    ]},
    # ------------------------------------------------------------------ 05 family photo
    {"id": "05", "chapter": "The Family Photo", "music": "Intrepid.mp3", "shots": [
        P(FAMILY_WIDE[3], w=1.2),
        P(FAMILY_WIDE[4]),
        P(FRONT[0], cap="FRONT ROW: XI · TRUMP · ERDOĞAN", cap_size=64, w=1.5),
        P(FRONT[3], w=1.2),
        P(FRONT[2], cap="Just behind Trump: Argentina's Javier Milei"),
        P(FAMILY_WIDE[5], cap="Britain's PM: three rows back", w=1.3),
        P(FRONT[1]),
        K(card="list", title="Pushed to the back two rows", rows=[("•", "Canada", (242, 169, 59)), ("•", "Australia", (242, 169, 59)),
                                                                  ("•", "Italy · Japan", (242, 169, 59)), ("•", "European Commission", (242, 169, 59))], w=1.3),
        P(FAMILY_WIDE[0]),
        K(card="big", text="THE FRONT ROW ISN'T FOR FRIENDS. IT'S FOR POWER.", size=104, w=1.3),
    ]},
    # ------------------------------------------------------------------ 06 Lavrov
    {"id": "06", "chapter": "The Russian Who Laughed Last", "music": "Man Down.mp3", "shots": [
        C("merz-x.mp4", 116.5, lower=("Sergey Lavrov", "Russian Foreign Minister"), credit=WH),
        K(card="big", kicker="Atlanta · October 30, 2026", text="EUROPE REFUSES TO POSE WITH LAVROV", sub="Rubio cancels the G20 foreign ministers' photo", size=96),
        K(card="big", kicker="Sergey Lavrov", text="\"THAT SAYS IT ALL.\"", size=130),
        C("lavrov-arrival-mfa.mp4", 2.0, credit="Footage: Russian MFA"),
        C("lavrov-arrival-mfa.mp4", 8.0, cap="Brown polo. Jeans."),
        C("lavrov-arrival-honorguard.mp4", 0.0, w=1.3),
        C("lavrov-arrival-honorguard.mp4", 9.0),
        K(card="big", text="\"JUST DISGUSTING\"", sub="Critics online, on the honor guard and the Russian flag", size=140),
        C("maralago-dinner.mp4", 300, cap="Mar-a-Lago, Monday night", credit="Footage: The Hill"),
        C("maralago-dinner.mp4", 200),
        K(card="list", title="Photos published by Russian state media", rows=[("•", "Lavrov + JD Vance", (242, 169, 59)), ("•", "Lavrov + Marco Rubio", (242, 169, 59)),
                                                                              ("•", "Elon Musk · Steve Witkoff", (242, 169, 59))], w=1.3),
        K(card="tweet", who="Russian Embassy in Kenya", handle="@RusEmbKenya", text="Isolation of Russia in process", foot="", w=1.3),
        C("maralago-dinner.mp4", 380),
        C("merz-x.mp4", 60.0),
    ]},
    # ------------------------------------------------------------------ 07 Merz
    {"id": "07", "chapter": "\"You Are Not Fighting Nazis\"", "music": "Man Down.mp3", "shots": [
        C("merz-x.mp4", 22.0, credit=WH),
        C("merz-x.mp4", 0.5, lower=("Friedrich Merz", "Chancellor of Germany")),
        K(card="big", text="700,000", color=(226, 61, 52), sub="Russian troops lost, according to Merz", size=220),
        C("zelensky-statement.mp4", 3.6),
        C("merz-x.mp4", 14.0),
    ]},
    {"id": "07/sot", "sot": "merz-x.mp4", "start": 33.6, "end": 59.2, "credit": WH, "subs": [
        (0.0, 8.4, "\"A Russian soldier who is being sent to the front on average lives less than half an hour before he is killed.\""),
        (8.4, 11.5, "\"That is the reality.\""),
        (14.4, 19.2, "\"Mr. Lavrov, allow me to ask you the following questions:\""),
        (19.2, 25.6, "\"How many soldiers from Russia do you intend to sacrifice for this senseless war?\""),
    ]},
    {"id": "07B", "music": "Man Down.mp3", "shots": [
        C("merz-x.mp4", 63.0),
        C("zelensky-statement.mp4", 25.0),
        C("merz-x.mp4", 95.0),
    ]},
    {"id": "07B/sot", "sot": "merz-x.mp4", "start": 104.0, "end": 112.0, "credit": WH, "subs": [
        (0.0, 8.0, "\"You are not fighting Nazis in Ukraine, nor are we Nazis.\""),
    ]},
    {"id": "07C", "music": "Man Down.mp3", "shots": [
        C("merz-x.mp4", 118.0, w=1.3),
        P("sessao1-*", cap="UK PM Andy Burnham: \"One person could end the killing now\""),
        C("zelensky-statement.mp4", 43.0),
        K(card="big", kicker="Putin, by video", text="DEFENDED THE INVASION", size=120),
        K(card="big", kicker="Friedrich Merz", text="\"HE DOESN'T LISTEN.\"", size=140),
        C("maralago-dinner.mp4", 260, cap="Night: Mar-a-Lago"),
        C("merz-x.mp4", 66.0, cap="Day: the summit table"),
        K(card="big", text="SAME SUMMIT. TWO WORLDS.", size=130),
    ]},
    # ------------------------------------------------------------------ 08 Lula
    {"id": "08", "chapter": "The Man Who Didn't Stand Up", "music": "Tyrant.mp3", "shots": [
        P(LULA_CLOSE[1], lower=("Luiz Inácio Lula da Silva", "President of Brazil")),
        C("lula-seated.mp4", 0.0, w=1.4, credit=WH),
        C("lula-seated.mp4", 3.0, w=1.2, cap="Mexico's Sheinbaum, Japan's Takaichi rise. Lula stays seated."),
        C("lula-seated.mp4", 6.0, w=1.2),
        P("coletiva-*", cap="Lula: he didn't see Trump walk past"),
        K(card="big", kicker="Brazil, 2025", text="BOLSONARO: 27 YEARS", sub="Convicted of plotting a coup", size=120),
        K(card="big", kicker="Trump's response", text="50% TARIFFS", color=(226, 61, 52), sub="Plus sanctions on the judge in the case", size=170),
        P("coletiva-*"),
        K(card="vote", title="Brazil runoff · October 25, 2026", rows=[("Lula", 51.8, (226, 61, 52)), ("Flávio Bolsonaro", 48.2, (60, 120, 220))], w=1.4),
        P("chegada-*"),
        P(LULA_CLOSE[0]),
        C("lula-seated.mp4", 1.5, cap="Did he really not see him?"),
    ]},
    # ------------------------------------------------------------------ 09 declaration
    {"id": "09", "chapter": "The Declaration Brazil Refused", "music": "Tyrant.mp3", "shots": [
        P("sessao2-*"),
        K(card="big", text="THE \"DORAL DECLARATION\"", size=120),
        K(card="list", title="What's missing", rows=[("✕", "The war in Ukraine", (226, 61, 52)), ("✕", "Climate change", (226, 61, 52))]),
        P("trilateral-*"),
        K(card="list", title="Brazil refuses — because of", rows=[("1", "Silence on climate", (242, 169, 59)), ("2", "South Africa excluded", (242, 169, 59)), ("3", "Wording on forced labor", (242, 169, 59))], w=1.3),
        P("coletiva-*", cap="\"The first G20 summit in 18 years to ignore climate change.\""),
        P("xi-*", lower=("Xi Jinping", "President of China · met Lula at Doral")),
        P("xi-*"),
        P(LULA_CLOSE[2]),
    ]},
    # ------------------------------------------------------------------ 10 presser
    {"id": "10", "chapter": "\"Listen To Me!\"", "music": "Corruption.mp3", "shots": [
        C("trump-doze-2.mp4", 0.0, credit="Footage: White House pool via X"),
        C("trump-doze-2.mp4", 40.0, w=1.3),
        C("trump-doze-1.mp4", 2.0),
        C("trump-doze-3.mp4", 4.0),
        K(card="big", kicker="Trump on Biden, 2024", text="\"YOU'LL NEVER SEE ME SLEEPING\"", size=104),
        C("collins-presser-AP.mp4", 0.0, credit="Footage: AP"),
        K(card="big", kicker="November 2026 midterms", text="DEMOCRATS TAKE CONGRESS", sub="Corruption: one of voters' top concerns", size=110),
        C("collins-presser-AP.mp4", 26.0, lower=("Kaitlan Collins", "CNN")),
    ]},
    {"id": "10/sot", "sot": "collins-presser-AP.mp4", "start": 34.5, "end": 50.8, "credit": "Footage: AP", "subs": [
        (0.0, 5.9, "COLLINS: \"But you've made over $2 billion since being in office, and you're charging voters to stay here at your summit…\""),
        (8.0, 9.2, "TRUMP: \"Listen to me.\""),
        (10.2, 16.3, "\"I gave up millions of dollars in salary. I don't need money. I got a lot of money.\""),
    ]},
    {"id": "10B", "music": "Corruption.mp3", "shots": [
        C("collins-presser-AP.mp4", 60.0, cap="\"You're a corrupt person, because you only do fake news.\"", w=1.4),
        K(card="big", text="\"PEANUTS A DAY\"", size=160),
        C("collins-presser-AP.mp4", 72.0),
        P(DORAL[0], cap="\"The nicest place we've ever stayed at.\""),
        K(card="list", title="Stayed somewhere else (reported)", rows=[("✕", "China", (226, 61, 52)), ("✕", "France", (226, 61, 52)), ("✕", "India", (226, 61, 52))]),
    ]},
    # ------------------------------------------------------------------ 11 who won
    {"id": "11", "chapter": "Who Won?", "music": "Industrial Cinematic.mp3", "shots": [
        P(FRONT[0], cap="WINNER: CHINA"),
        P("xi-*"),
        C("lavrov-arrival-mfa.mp4", 14.0, cap="WINNER: RUSSIA"),
        C("maralago-dinner.mp4", 60, cap="WINNER: TRUMP"),
        C("zelensky-statement.mp4", 70, cap="LOSER: UKRAINE"),
        P(FAMILY_WIDE[5], cap="LOSER: EUROPE"),
        C("lula-seated.mp4", 2.0, cap="AND BRAZIL?"),
        P(FAMILY_WIDE[1], w=1.4),
        K(card="big", text="IN MIAMI, THE TABLE HAD A HEAD.", size=120, w=1.3),
    ]},
    # ------------------------------------------------------------------ 12 outro
    {"id": "12", "music": "Industrial Cinematic.mp3", "tail": 2.5, "shots": [
        P(FAMILY_WIDE[2], cap="Next G20 presidency: United Kingdom"),
        P(DORAL[1]),
        K(card="big", text="THE NEXT MOVE IS ALREADY BEING MADE.", size=110, w=1.4),
    ]},
]
