"""
Episode 1 — Why Trump Wanted Greenland, and What America Actually Got.

Each segment is one narration block. `v` is the list of visuals shown over
that block; their time is split in proportion to `w` (weight, default 1).
Visual kinds:
  ("img", key, motion)        still from assets/images/<key>.jpg; motion in
                              in|out|left|right|up|down
  ("map", preset)             map rendered by pipeline/maps.py
  ("title", part, heading)    chapter card
  ("quote", text, who)        quote card over darkened background image key in `bg`
  ("stat", big, small)        big number card
  ("list", n, heading, line)  numbered point card for the deal terms
Optional `date` shows a date stamp in the corner for the segment.
"""

TITLE = "Why Trump Wanted Greenland — And What America Actually Got"

SEGMENTS = [
    # ---------------- COLD OPEN ----------------
    dict(id="open1", date="DECEMBER 2026",
         text="December 2026. At the G20 summit in Miami, Donald Trump stands at a podium "
              "and says something no American president has managed to say in more than a "
              "century of trying. \"We have Greenland now. Forever.\"",
         v=[("img", "miami", "in"), ("quote", "We have Greenland now, forever.", "Donald Trump, G20 summit, Miami", "trump")]),
    dict(id="open2",
         text="A few days earlier, he went even further. America, he said, now has "
              "\"complete and total control of Greenland.\"",
         v=[("quote", "Complete and total control of Greenland.", "Donald Trump, Reagan National Defense Forum", "trump")]),
    dict(id="open3",
         text="But here is the strange part. Greenland's flag still flies over Nuuk. Denmark "
              "still holds sovereignty. Not a single square mile of territory has changed hands.",
         v=[("img", "greenland_flag", "in"), ("img", "nuuk", "right")]),
    dict(id="open4",
         text="So what actually happened? Why has an American president spent two terms "
              "obsessed with a frozen island of fifty-six thousand people? And did he win, "
              "or did he just say he did?",
         v=[("img", "ice_sheet", "out"), ("img", "icebergs", "left")]),
    dict(id="open5",
         text="To understand it, you have to look at the map the way the Pentagon does. "
              "Not from the side. From the top.",
         v=[("map", "globe_spin")]),

    # ---------------- PART 1 ----------------
    dict(id="p1a",
         text="Greenland is the largest island on Earth. More than two million square "
              "kilometers, about three times the size of Texas. Roughly eighty percent of it "
              "is buried under an ice sheet up to three kilometers thick.",
         v=[("title", "PART 1", "The Island"), ("map", "greenland_size"), ("img", "ice_sheet2", "in")], w=[0.6, 1.4, 1]),
    dict(id="p1b",
         text="Yet only about fifty-six thousand people live there, most of them Inuit, "
              "mostly along the southwest coast. The capital, Nuuk, has fewer residents than "
              "a small American town.",
         v=[("stat", "56,000", "people on 2.1 million km²"), ("img", "nuuk2", "left")]),
    dict(id="p1c",
         text="Politically, Greenland is part of the Kingdom of Denmark, but not quite Danish. "
              "It gained home rule in 1979, and in 2009 a self-government act recognized "
              "Greenlanders as a people with the right to independence, if they ever vote for it. "
              "Copenhagen still handles foreign policy and defense. And that, it turns out, "
              "is where America comes in.",
         v=[("map", "kingdom"), ("img", "inatsisartut", "in"), ("img", "copenhagen", "right")]),

    # ---------------- PART 2 ----------------
    dict(id="p2a", date="1867",
         text="Trump did not invent this idea. In 1867, right after buying Alaska, Secretary "
              "of State William Seward explored acquiring Greenland and Iceland too. "
              "Nothing came of it.",
         v=[("title", "PART 2", "An Old American Idea"), ("img", "seward", "in")], w=[0.6, 1.4]),
    dict(id="p2b", date="1946",
         text="In 1946, President Harry Truman went further. His administration secretly "
              "offered Denmark one hundred million dollars in gold for the island. "
              "Denmark said no.",
         v=[("img", "truman", "in"), ("stat", "$100,000,000", "in gold — Truman's 1946 offer")]),
    dict(id="p2c", date="1951",
         text="What America got instead was a deal. In 1951, the two countries signed a "
              "defense agreement that let the United States build and run bases in Greenland. "
              "The biggest became Thule Air Base, in the far northwest, closer to the North "
              "Pole than to New York.",
         v=[("img", "thule_old", "right"), ("map", "thule_location")]),
    dict(id="p2d", date="1968",
         text="During the Cold War, Thule was a front-line post. Its radars watched for Soviet "
              "missiles flying over the pole. In 1968, a B-52 bomber carrying four hydrogen "
              "bombs crashed onto the sea ice nearby, one of the most serious nuclear "
              "accidents of the era.",
         v=[("img", "bmews", "in"), ("img", "b52", "left")]),
    dict(id="p2e",
         text="Today, Thule is called Pituffik Space Base. It still tracks missiles. It still "
              "watches the sky over the Arctic. And for seventy years, that arrangement was "
              "quietly enough for Washington.",
         v=[("img", "pituffik", "out"), ("img", "pituffik2", "right")]),

    # ---------------- PART 3 ----------------
    dict(id="p3a", date="AUGUST 2019",
         text="In August 2019, during his first term, Trump confirmed he was interested in "
              "buying Greenland. \"Essentially,\" he said, \"it's a large real estate deal.\"",
         v=[("title", "PART 3", "“A Large Real Estate Deal”"),
            ("quote", "Essentially, it's a large real estate deal.", "Donald Trump, August 2019", "trump")], w=[0.6, 1.4]),
    dict(id="p3b",
         text="Danish Prime Minister Mette Frederiksen called the idea absurd. Trump called "
              "her response nasty and cancelled a state visit to Copenhagen. Most of the world "
              "treated it as a joke.",
         v=[("img", "frederiksen", "in"), ("img", "copenhagen2", "left")]),
    dict(id="p3c",
         text="It wasn't a joke. And when Trump returned to the White House in 2025, he came "
              "back with the same idea, and much harder tools.",
         v=[("img", "whitehouse", "in")]),

    # ---------------- PART 4 ----------------
    dict(id="p4a",
         text="Look at the globe from above, and Greenland's value becomes obvious.",
         v=[("title", "PART 4", "The View From the Top"), ("map", "arctic")]),
    dict(id="p4b",
         text="First: missiles. The shortest path for a missile flying between Russia and the "
              "United States runs over the Arctic. Greenland sits right under that path. "
              "A radar there sees threats early. An interceptor there could stop them. "
              "That is why Trump has tied Greenland to his proposed Golden Dome missile "
              "defense shield.",
         v=[("map", "missiles"), ("img", "radar", "in")], w=[1.6, 1]),
    dict(id="p4c",
         text="Second: submarines. Between Greenland, Iceland and the United Kingdom lies a "
              "stretch of ocean NATO calls the GIUK gap. Russian submarines from the Northern "
              "Fleet must pass through it to reach the Atlantic. Whoever watches the gap "
              "watches the Russian navy.",
         v=[("map", "giuk"), ("img", "submarine", "left")], w=[1.6, 1]),
    dict(id="p4d",
         text="Third: ice, or the lack of it. The Arctic is warming nearly four times faster "
              "than the global average. As sea ice retreats, new shipping routes are opening "
              "across the top of the world, and Greenland sits beside them.",
         v=[("img", "sea_ice", "in"), ("map", "routes")]),
    dict(id="p4e",
         text="Fourth: what lies underground. Greenland holds some of the world's largest known "
              "deposits of rare earth elements, the metals inside fighter jets, electric motors "
              "and smartphones. Today, China dominates the processing of those metals. "
              "Washington wants alternatives.",
         v=[("img", "minerals", "in"), ("map", "minerals")]),
    dict(id="p4f", date="2018",
         text="And fifth: China itself. Beijing calls itself a near-Arctic state. In 2018, a "
              "Chinese state-owned company bid to build airports in Greenland. Denmark stepped "
              "in to finance them instead, reportedly after pressure from Washington.",
         v=[("map", "china_arctic"), ("img", "airport", "right")]),
    dict(id="p4g",
         text="Put those five things together, and you see why Greenland is not a real estate "
              "fantasy. To American strategists, it is the high ground of the twenty-first century.",
         v=[("map", "arctic_all")]),

    # ---------------- PART 5 ----------------
    dict(id="p5a", date="JANUARY 2025",
         text="In January 2025, just before his second inauguration, Trump refused to rule out "
              "using military or economic force to take Greenland. The same day, his son, "
              "Donald Trump Junior, landed in Nuuk for a brief, highly publicized visit.",
         v=[("title", "PART 5", "The Pressure Campaign"), ("img", "trump", "in"), ("img", "nuuk3", "left")], w=[0.6, 1.2, 1]),
    dict(id="p5b", date="MARCH 2025",
         text="Greenlanders answered at the ballot box. In March 2025, the centre-right "
              "Demokraatit party won the election, and its leader, thirty-three-year-old "
              "Jens-Frederik Nielsen, became the youngest prime minister in Greenland's history. "
              "His message was blunt: Greenland is not for sale.",
         v=[("img", "nielsen", "in"), ("quote", "Greenland is not for sale.", "The message from Nuuk, 2025", "nuuk")]),
    dict(id="p5c",
         text="Days later, Vice President J.D. Vance flew to Pituffik Space Base. The original "
              "plan had included stops beyond the base. After an outcry, the trip was scaled back "
              "to the American base alone. Nielsen called the visit a sign of a lack of respect.",
         v=[("img", "vance", "in"), ("img", "pituffik3", "right")]),
    dict(id="p5d",
         text="Still, through 2025, most Europeans assumed this was pressure, not policy. "
              "Then came January 2026.",
         v=[("img", "eu_flags", "in")]),

    # ---------------- PART 6 ----------------
    dict(id="p6a", date="JANUARY 2026",
         text="In early January 2026, the pressure became a full diplomatic crisis. Trump again "
              "refused to rule out force. He argued that the world would not be secure unless "
              "America had, in his words, complete and total control of Greenland.",
         v=[("title", "PART 6", "The Crisis"),
            ("quote", "The world is not secure unless we have complete and total control of Greenland.",
             "Donald Trump, January 2026", "trump")], w=[0.5, 1.5]),
    dict(id="p6b",
         text="Europe did something it had never done before. It sent troops to protect NATO "
              "territory from the threats of a NATO ally. From mid-January, France, Germany, the "
              "United Kingdom, Norway, Sweden and the Netherlands sent small contingents to "
              "Greenland, alongside reinforced Danish forces.",
         v=[("map", "troops"), ("img", "soldiers", "in")], w=[1.5, 1]),
    dict(id="p6c",
         text="The numbers were symbolic. The message was not. Analysts called them a tripwire: "
              "any move against Greenland would now be a move against half of Europe.",
         v=[("img", "soldiers2", "left")]),
    dict(id="p6d",
         text="Washington answered with economics. Trump announced tariffs on eight European "
              "countries over the troop deployments, starting at ten percent and rising to "
              "twenty-five percent by June. Markets fell. The European Parliament froze work on "
              "its trade deal with the United States.",
         v=[("stat", "10% → 25%", "tariffs threatened on eight European allies"), ("img", "stock_market", "in")]),
    dict(id="p6e",
         text="For a few days, the NATO alliance looked closer to breaking than at any point in "
              "its seventy-seven-year history.",
         v=[("img", "nato", "out")]),

    # ---------------- PART 7 ----------------
    dict(id="p7a", date="21 JANUARY 2026",
         text="Then, on January twenty-first, at the World Economic Forum in Davos, Trump "
              "reversed course. He said he would not take Greenland by force. After meeting NATO "
              "Secretary General Mark Rutte, he announced what he called the framework of a "
              "future deal, and dropped the tariffs.",
         v=[("title", "PART 7", "The Davos Turn"), ("img", "davos", "in"), ("img", "rutte", "right")], w=[0.5, 1.2, 1]),
    dict(id="p7b",
         text="Vice President Vance, Secretary of State Marco Rubio and envoy Steve Witkoff were "
              "put in charge of the talks. Critics called the framework vague. But it held.",
         v=[("img", "rubio", "in")]),

    # ---------------- PART 8 ----------------
    dict(id="p8a", date="SEPTEMBER 2026",
         text="In September 2026, the United States, Denmark and Greenland signed a new "
              "three-way defense agreement. Here is what it actually says.",
         v=[("title", "PART 8", "The Deal"), ("img", "un", "in")]),
    dict(id="p8b",
         text="One: the United States can modernize and expand its operations at Pituffik Space Base.",
         v=[("list", "1", "PITUFFIK", "Expanded and modernized US operations")]),
    dict(id="p8c",
         text="Two: America gets new defense areas at two more sites, Narsarsuaq in the south "
              "and Mestersvig in the east. The exact terms are still to be negotiated.",
         v=[("map", "sites")]),
    dict(id="p8d",
         text="Three: US forces get rights of movement between those areas by land, air and sea, "
              "including Greenland's territorial waters.",
         v=[("list", "3", "ACCESS", "Movement by land, air and sea")]),
    dict(id="p8e",
         text="Four: the deal allows elements of Trump's Golden Dome missile defense system to be "
              "deployed on the island.",
         v=[("list", "4", "GOLDEN DOME", "Missile defense on Greenland")]),
    dict(id="p8f",
         text="Five, and this matters most to Washington: no country outside NATO may set up "
              "military installations in Greenland without the consent of all parties. That "
              "line is aimed squarely at China and Russia.",
         v=[("list", "5", "NO RIVALS", "No non-NATO military installations")]),
    dict(id="p8g", date="NOVEMBER 2026",
         text="The agreement builds on the 1951 treaty and has no end date. Greenland's "
              "parliament approved it on November third: sixteen votes to none, with seven "
              "abstentions. Denmark's parliament followed on November nineteenth, reportedly "
              "without a single vote against.",
         v=[("stat", "16 – 0", "Greenland's parliament, 3 November 2026"), ("img", "folketing", "in")]),

    # ---------------- PART 9 ----------------
    dict(id="p9a",
         text="So, does America own Greenland now? No.",
         v=[("title", "PART 9", "Did America Get Greenland?")]),
    dict(id="p9b",
         text="The agreement does not transfer sovereignty. It does not hand over land. Greenland "
              "keeps its natural resources, and its right to independence is untouched. "
              "Fact-checkers have pointed out that phrases like complete and total control go "
              "far beyond the text.",
         v=[("img", "greenland_flag2", "in"), ("img", "nuuk4", "left")]),
    dict(id="p9c",
         text="But it would also be wrong to say Trump got nothing. In practice, the United States "
              "now has a permanent, open-ended military foothold across Greenland: more bases, "
              "more freedom of movement, and a veto on rival powers. Strategically, that is most "
              "of what Truman wanted in 1946, without paying a hundred million dollars in gold.",
         v=[("map", "sites_all"), ("img", "truman", "out")], w=[1.5, 1]),
    dict(id="p9d",
         text="Denmark and Greenland got something too. The threats stopped, the tariffs vanished, "
              "and the alliance survived. Their real victory may be the thing that didn't happen.",
         v=[("img", "fjord", "in")]),

    # ---------------- PART 10 ----------------
    dict(id="p10a", date="DECEMBER 2026",
         text="The story is not over. In December 2026, Greenland's prime minister said his "
              "government is still waiting to hear what America actually plans to build at the "
              "two new sites. Greenland is also pushing for a permanent NATO presence, so the "
              "island's security is not tied to Washington alone.",
         v=[("title", "PART 10", "What Comes Next"), ("img", "narsarsuaq", "in"), ("img", "mestersvig", "right")], w=[0.5, 1, 1]),
    dict(id="p10b",
         text="At home, the opposition party Naleraq, which won more than a quarter of the vote in "
              "2025, has attacked the deal and called for a referendum. And the deeper question "
              "remains: if Greenland one day votes for independence, who will it lean on? "
              "Copenhagen, Washington, or someone else entirely?",
         v=[("img", "nuuk5", "in"), ("img", "village", "left")]),
    dict(id="p10c",
         text="Because that is the real game being played at the top of the world. Melting ice, "
              "missile paths, rare metals, and great powers circling. Greenland was never just a "
              "real estate deal. It is a chess piece. And in 2026, the board moved.",
         v=[("map", "arctic_all"), ("img", "icebergs2", "out")]),
    dict(id="outro",
         text="If you want to understand the moves behind the headlines, from the Arctic to "
              "Ukraine to the South China Sea, subscribe. The next move is already being made.",
         v=[("img", "aurora", "in")]),
]

SOURCES = [
    "Council on Foreign Relations — The U.S., Denmark, and Greenland Reached a Security Deal: https://www.cfr.org/articles/greenlands-independence-what-would-mean-us-interests",
    "Belfer Center — Making Sense of the 2026 U.S.-Greenland-Denmark Defense Agreement: https://www.belfercenter.org/2026-us-greenland-defense-agreement-explained",
    "Copenhagen Post — Greenland parliament approves security agreement (4 Nov 2026): https://cphpost.dk/2026-11-04/news/round-up/greenland-parliament-approves-security-agreement-allowing-more-u-s-military-bases/",
    "High North News — Greenland's parliament has ratified the security agreement: https://en.highnorthnews.com/notice/1124360",
    "Al Arabiya — Greenland awaits US plans for new military bases (9 Dec 2026): https://english.alarabiya.net/News/world/2026/12/09/greenland-awaits-us-plans-for-new-military-bases-pm",
    "NPR — Trump backs off tariff threats, hails 'framework of a future deal' (21 Jan 2026): https://www.npr.org/2026/01/21/nx-s1-5683078/trump-davos-speech-tariffs-greenland",
    "Al Jazeera — Trump drops tariff threat, says he won't take Greenland by force: https://www.aljazeera.com/news/2026/1/21/trump-nixes-european-tariff-threats-over-greenland-after-nato-chief-talks",
    "CNN — European nations send additional troops to Greenland (15 Jan 2026): https://www.cnn.com/2026/01/15/world/europe-troops-greenland-trump-nato-intl-hnk",
    "PBS NewsHour — European troops arrive in Greenland: https://www.pbs.org/newshour/world/european-troops-arrive-in-greenland-as-talks-with-u-s-highlight-disagreement-over-islands-future",
    "CNBC — Greenland: how Trump's push reached crisis point: https://www.cnbc.com/2026/01/21/greenland-trump-denmark-timeline-of-diplomatic-tensions.html",
    "Bloomberg — Greenland forms government amid Trump rhetoric (27 Mar 2025): https://www.bloomberg.com/news/articles/2025-03-27/greenland-forms-government-amid-intensified-trump-rhetoric",
    "Dawn/AFP — US VP lands in Greenland; PM says visit shows 'lack of respect': https://www.dawn.com/news/1901034",
    "Brussels Signal — Greenland seeks permanent NATO mission (Dec 2026): https://brusselssignal.eu/2026/12/greenland-seeks-permanent-nato-mission-as-washington-sets-no-date-for-new-bases/",
    "Rantanen et al. (2022), The Arctic has warmed nearly four times faster than the globe, Communications Earth & Environment.",
]
