# Living world: plan

**Status: approved on 23 December 2026 with the changes in section 13. Stages 1 to 4 are built: luck, families, relationships, the peacetime levers and rulers who choose. Stage 4 still needs its test of 20 worlds. War and peace come next.** Existing rules are described in the [build log](README%20-%20Modern%20Economy.md). Numbers marked *guess* are starting points to test.

**The goal:** run the same 1942 world many times and get a different, believable history each time. Rulers make choices, relationships change, luck plays a part, and the economy's rules stay as they are.

## 1. Where we are

- **Every run is the same.** You are right about this. The only luck in the game is fashion crazes, and even those repeat unless a setting is changed.
- **Relationships never change.** They are fixed for all twenty years. Of the 703 pairs of nations, 592 have no relationship at all.
- **Rulers decide nothing.** Companies, families and banks react to events. Crowns do not.
- **Some levers already exist but nobody pulls them:** tariffs, export bans, quotas, building orders, mobilization and war can all be set by hand before a run starts.

## 2. The main idea

Every season, the same five things happen:

1. **The world changes.** Harvests, accidents, discoveries, deaths.
2. **Relationships move** because of what nations did to each other.
3. **Each ruler looks at the situation** and lists what they could do.
4. **Ministers strike out the foolish options.** The ruler picks from the rest, by national interest, character and some luck.
5. **Others respond.**

A human ruler gets the same list of levers as the computer rulers.

## 3. Randomness

Each world gets a **world number**. The same number always gives the same history, so an interesting world can be replayed. A new number gives a new history.

| Where luck enters | How it works |
|---|---|
| **The opening** | Small differences at the start: relationships a point up or down, harvests and mine output a few percent either way |
| **Events** | See the list below |
| **Rulers' choices** | A ruler usually picks the best option, but sometimes the second or third best |
| **Fashions** | Already built. They would use the world number too |

**Events**

| Event | Effect |
|---|---|
| Good or bad harvest | Up to 15% either way for a region, for one season *(guess)* |
| Drought, flood or crop disease | A larger loss of one crop in one or two nations, for about a year |
| Mine or factory accident, strike | One industry in one nation slows for a few months |
| New oil field or ore deposit | Rare. A nation gains a new source over several years |
| Mine or field running out early | Rare. The reverse |
| Severe storm season | More ships lost, and insurers pay more |
| Epidemic | People work less in one region for a season |
| Border or naval incident | Two rivals lose friendship, and one may demand an apology |
| Scandal, plot or palace quarrel | A ruler loses support at home |
| Royal birth, marriage or death | Changes relationships and sometimes who rules |

**Two rules for events:** good and bad luck balance out over time, so luck does not push the world up or down. No single event may ruin a nation on its own.

There is one dial for all of this: **off, calm, normal or wild**. Off gives today's economy exactly.

## 4. Relationships that change

The scale stays as it is: -10 for bitter enemies to +10 for the closest allies. It already affects who trades, lends, invests, keeps savings and insures with whom, so once scores move, the economy will follow. Four things decide a score.

- **Root** is the old feeling between two peoples: history, inherited rivalry and culture. Savarene and Aravela are rivals by history and temperament, not because of one quarrel. The root moves only over decades.
- **Culture** is part of the root. Shared ancestry, old empires, faiths and customs bring nations closer. Closed or very different societies start a little cooler. So most neutral pairs no longer start at exactly zero.
- **Memory** is what nations did to each other lately. Each act adds or takes points, then fades slowly. Half the bitterness of a war is still there after 25 years.
- **Trust** is whether a nation keeps its word. Everyone sees it. A ruler who breaks treaties finds it harder to get loans, allies and insurance anywhere.

**What moves a relationship** *(all guesses)*

| Act | Points | Half gone after |
|---|---|---|
| Years of large, steady trade | Up to +2 | While it lasts |
| Trade treaty | +1 | While it lasts |
| Loan in a crisis, or food sent in hunger | +2 | 10 years |
| Royal marriage | +2, or +1 away from the throne | 15 years |
| State visit | +1 | 5 years |
| Fighting on the same side | Up to +4 | 20 years |
| Sharing an enemy | Up to +1.5 | While it lasts |
| Helping someone's enemy | Up to -1.5 | While it lasts |
| Border or naval incident | -1 | 5 years |
| High tariff aimed at one nation | -1 | 5 years |
| Ban on selling one good | -2 | 6 years |
| Full trade ban | -4 | 10 years |
| Refusing insurance or passage | -2 | 6 years |
| Not repaying a loan | -2 from lenders, -1 from everyone | 10 years |
| Broken treaty | -4, and trust falls with everyone | 20 years |
| Large arms build-up next door | Up to -2 | While it lasts |
| War | -8 | 25 years |

All of these work now. Tariffs, bans, tolls, seizures and gifts are added when a lever is pulled. Close friends of an insulted nation feel a fifth of the insult.

**Status follows the score, with a delay.** Neutral nations become trade partners at about +3. An alliance needs +7, trust, and a decision by both rulers. Rivalry starts at about -4, and open hostility at -8. The line for going back is different, so nations do not flip between two states every month.

**Friends matter.** If you embargo my ally, I like you a little less.

**Neutral pairs** start from culture and old ties instead of zero, and trade then adds to it.

## 5. The levers

**Built.** Every lever in this section works in a script, except convoys, mobilizing, blockade, war, peace, alliances, non-aggression treaties, mediation, demands and guarantees. Those belong to stage 5. Marriages happen by themselves. The "Today" column shows how things stood before stage 3. Results are in the [build log](README%20-%20Modern%20Economy.md).

### Trade

| Lever | What it does | What it costs | Today |
|---|---|---|---|
| **Raise or cut tariffs** | On everyone or one nation. Protects home industry and earns customs money | Dearer goods at home, and others may answer | Works |
| **Tax an export** | Earns money from a good others need | Buyers look elsewhere | Works |
| **Ban selling a good to a nation** | Oil, steel, rubber, food or arms | The seller loses that income | Works |
| **Full trade ban** | Stops everything both ways | Hurts both sides | Works |
| **Limit an export** | Keeps a scarce good at home, or raises its price | Less income | Works |
| **Trade treaty** | Low tariffs both ways for some years | Less protection at home | Partly |
| **Preferred supplier** | Buys from a friend first, even if a bit dearer | Higher cost | Works |
| **Producers' agreement** | A few sellers of one good cut output together | Members are tempted to cheat | New |
| **Buy a strategic reserve** | Stores oil, grain or metal for a crisis | Money tied up | Partly |

### Taxes and the treasury

| Lever | What it does | What it costs | Today |
|---|---|---|---|
| **Raise or cut taxes** | More money for the crown, or more for families | High taxes anger families and slow industry | Partly |
| **Special levy on the great houses** | Quick money from the rich | The houses turn against the crown | New |
| **Sell crown lands or monopolies** | Quick money once | Lower income for years | New |
| **Borrow from the public or abroad** | Money now | Interest later | Partly |
| **Refuse to pay a debt** | Frees money at once | Trust collapses and credit dries up | Partly |

### Industry

| Lever | What it does | What it costs | Today |
|---|---|---|---|
| **Pay for a new industry** | A shipyard, refinery, arsenal or merchant fleet | Crown money, and years of waiting | Works |
| **Support an industry** | Steady help to a favored sector | A yearly bill, and waste if it cannot compete | Partly |
| **Grant a royal charter** | Rich families invest in a chosen business with some protection | Prices rise a little, and rivals complain | New |
| **Change national direction** | Naval, land army, farming, heavy industry, trade, mining or science | Slow. It cannot be changed again for several years | Works |
| **Invite foreign investors** | Faster growth | Profits leave, and foreigners gain influence | Partly |
| **Seize foreign-owned works** | Immediate control | A deep, lasting quarrel | New |

### Food and people

| Lever | What it does | What it costs | Today |
|---|---|---|---|
| **Food subsidy** | Families eat better in bad years | Crown money | New |
| **Rationing** | Shares out food or fuel fairly in a crisis | People resent it | New |
| **Schools, health, housing** | Slow gains in skill and output | Money with no quick return | Works |
| **Send food abroad** | Wins gratitude | Less at home | New |

### Banking, insurance and money

| Lever | What it does | What it costs | Today |
|---|---|---|---|
| **Refuse insurance to a nation** | Its ships pay more elsewhere, or sail without cover | Lost business, and a quarrel. Mostly Suravena's weapon, and Aravela can undercut it | New |
| **Refuse loans to a nation** | It must borrow elsewhere or cut spending | Lost interest | Partly |
| **Rescue loan to a friend** | Saves it, and wins loyalty | May not be repaid | Partly |
| **Freeze a nation's money** | Locks what an enemy keeps in your banks | Other savers get nervous and may leave | New |
| **Raise or cut interest rates** | High rates protect the currency, low rates help building | Slower growth, or a weaker currency | New |

### Ships and straits

| Lever | What it does | What it costs | Today |
|---|---|---|---|
| **Raise or cut a strait's toll** | Chavaran and other strait nations earn from passing ships | Traffic goes around, and users object | New |
| **Close a strait to a nation** | Severe pressure | Close to an act of war | Partly |
| **Offer or cancel transit rights** | Matters most to landlocked nations | A quarrel, and lost fees | Partly |
| **Protect convoys** | Fewer ships lost near a war | Uses warships and fuel | New |

### Armed forces and war

| Lever | What it does | What it costs | Today |
|---|---|---|---|
| **Raise or cut the military budget** | More or fewer ships and arms | Money, and nervous neighbors | Partly |
| **Mobilize** | Calls up men. A threat short of war | Lost workers, and rivals may answer | Works |
| **Sell or give arms** | Money, or a stronger friend | Angers the friend's enemies | Partly |
| **Blockade** | Cuts an enemy's sea trade | Neutrals are hurt and object | New |
| **Declare war** | See section 8 | Very high | Works |
| **Offer or accept peace** | Ends the war, and the game names a winner | Pride | New |

### Diplomacy and the royal family

| Lever | What it does | What it costs | Today |
|---|---|---|---|
| **Alliance** | Each promises to defend the other | You can be pulled into a war | New |
| **Non-aggression treaty** | Calms a rivalry | Breaking it ruins trust | New |
| **State visit or gift** | A small, cheap improvement | A little money | New |
| **Royal marriage** | Strong, lasting tie | Each family has few children to marry | New |
| **Offer to mediate** | Prestige for the peacemaker, and calmer trade | Fails if neither side trusts you | New |
| **Demand something** | An apology, a debt paid, a ban lifted | Backing down looks weak | New |
| **Guarantee a small nation** | Protects it, and wins influence | You may have to fight for it | New |

## 6. These are monarchies

### Royal families

**Built.** Every ruler, spouse, child and relative in the family trees is in the game with their age.

- **Everyone can die,** at rates that fit wealthy families of the 1940s. About half of the rulers are replaced in twenty years.
- **Marriages:** most royals marry into their own nation's great houses. About one royal marriage in five is with another crown, and only between friendly courts. Matches your canon proposes are more likely, never certain.
- **Children** are born at realistic rates, so most thrones have several heirs. A few lines are thin. Varmeya has no heir at all until Isabela has a child.
- **Succession** follows each nation's own custom. A child ruler gets a regent. Some successions are disputed, and if a line ends, the strongest great house takes the throne.

### The great houses

**Built.** Every great house in your canon has a trade, power from 1 to 10, and a feeling about the crown from -10 to 10. They also have feelings about each other. A royal wedding pleases one house and disappoints the rest. Houses that hate the crown do not marry into it.

### Support for the crown

**Built.** Both run from 0 to 100, and about 60 is ordinary. A crown can act quickly, but not freely. It needs two kinds of support:

- **The great houses:** landowners, bankers and industrialists. They dislike levies, lost trade and seized property.
- **The people.** They dislike hunger, high taxes, call-ups and long wars. They like victories, cheap food and jobs.

Bold acts use up support, and good years bring it back. Below 35 people dodge taxes, below 30 factories strike, and below 25 unpopular levers are refused. Below 20 for two years, the crown must give way and take back what was hated. A powerful minister or a handover to the heir is not built yet.

## 7. How a computer ruler decides

**Built for peacetime.** Results are in the [build log](README%20-%20Modern%20Economy.md).

### Character

Each ruler gets six traits from 1 to 10. They come from your ruler profiles. A new ruler takes after a parent who ruled, but not closely.

- **Ambition:** wants more power. **Caution:** avoids risk. **Honor:** keeps promises.
- **Temper:** answers insults. **Trade:** likes open markets. **Skill:** judges well and picks fewer bad options.

| Realm | Ruler | Amb. | Caut. | Hon. | Temp. | Trade | Skill | Leans toward |
|---|---|---|---|---|---|---|---|---|
| Suravena | Zainal | 3 | 8 | 9 | 2 | 9 | 7 | Sound finances, mediation, insurance as a trusted service |
| Naviraya | Vijaya | 5 | 6 | 5 | 8 | 4 | 7 | Arms and guarantees against Mazheran |
| Mazheran | Rashid | 3 | 5 | 6 | 4 | 6 | 3 | Comfort, and putting decisions off |
| Vardburg | Lorenzo | 7 | 7 | 7 | 4 | 6 | 9 | Patient regional leadership |
| Dunseol | Seong-jun | 4 | 8 | 7 | 3 | 6 | 6 | Keeping the great houses content |
| Oravento | Sonny | 7 | 2 | 5 | 8 | 6 | 3 | Neglect, then one sudden glorious idea |
| Seyakara | Akihiro | 8 | 5 | 4 | 4 | 6 | 9 | Industry and science, quietly |
| Doramet | Sekar | 2 | 6 | 10 | 4 | 4 | 5 | Relief for the hungry, and moral stands |
| Merekhet | Arya | 8 | 6 | 6 | 7 | 6 | 6 | Catching up with Seyakara |
| Farvik | Hamzah | 4 | 8 | 7 | 3 | 7 | 7 | Careful budgets, and one late temptation |
| Zhaoren | Weitian | 6 | 6 | 5 | 5 | 6 | 5 | Proving herself, and holding the frontier with Ner |
| Ner | Hassan | 10 | 2 | 5 | 9 | 4 | 6 | Heavy industry, a big army, pressure on Zhaoren |
| Orunaka | Rama Oyang | 4 | 7 | 8 | 3 | 8 | 7 | Neutral shipping |
| Tamaruq | Tu Anuk | 4 | 6 | 8 | 4 | 6 | 8 | Using oil money before it fades |
| Koralen | Tamati | 4 | 7 | 10 | 5 | 3 | 7 | Independence from Navarisse |
| Varmeya | Isabela | 4 | 7 | 8 | 2 | 7 | 4 | Listening to advisers, and learning; skill grows |
| Nurakai | Mappalarang | 9 | 3 | 6 | 9 | 6 | 5 | Industry, a fleet and old imperial claims |
| Navarisse | Natalia | 8 | 6 | 6 | 6 | 7 | 8 | Influence through money and trade |
| Indravai | Auguste | 3 | 6 | 8 | 2 | 9 | 7 | Prosperity, culture and polite independence |
| Walim | Samira | 5 | 8 | 5 | 5 | 7 | 6 | Protecting her son's throne |
| Talumara | Willem | 6 | 6 | 7 | 3 | 9 | 8 | Practical building and exports |
| Aruhanga | Mele | 2 | 8 | 8 | 4 | 4 | 7 | Local control, and refusing bad bargains |
| Chavaran | Pieter | 6 | 5 | 8 | 7 | 3 | 5 | Bringing back strait tolls |
| Isandlmarke | Iskandar | 10 | 6 | 6 | 6 | 4 | 9 | A trained army, and a way to the sea |
| Veyland | Safiyya | 5 | 4 | 7 | 6 | 7 | 7 | Ships and trade |
| Omarvik | Mansur | 4 | 8 | 10 | 4 | 8 | 7 | Treaties kept to the letter |
| Taluyr | Arslan I | 5 | 6 | 8 | 6 | 6 | 7 | A strong army, used carefully |
| Samarvan | Timur | 7 | 8 | 6 | 1 | 9 | 9 | Economic union and preventing a great war |
| Yaxara | Itzam | 5 | 6 | 6 | 7 | 3 | 5 | Order at home, and firm borders |
| Savarene | Marisol | 8 | 5 | 6 | 8 | 7 | 8 | Rivalry with Aravela |
| Daranow | Jan | 4 | 7 | 8 | 8 | 6 | 6 | Debts of honor, and a fleet at home |
| Maravia | Seru | 5 | 8 | 2 | 10 | 2 | 5 | Suspicion, grudges and plots |
| Aravela | Edward | 4 | 9 | 8 | 2 | 7 | 8 | Security, and keeping things as they are |
| Rakhthai | Nuku Siraya | 4 | 8 | 6 | 2 | 8 | 9 | Bargaining with every side |
| Tharawa | Jian Pan | 4 | 6 | 8 | 7 | 6 | 7 | Equal treatment by Aravela |
| Vairao | Mareva | 2 | 5 | 10 | 1 | 9 | 6 | Generosity, sometimes too much |
| Walaroa | Daeng | 4 | 8 | 6 | 6 | 4 | 7 | Royal control of the islands' resources |
| Nalaru | Nahla | 4 | 3 | 5 | 5 | 6 | 3 | Splendor, and the arts |

**Traits push a ruler's choices but never fix them.** Hassan may stay at peace in one world and attack in another.

### Choosing

1. **What is wrong or tempting?** Hunger, debt, a threat, a fading industry, a rival's weakness, a market to win. Each points to a few levers.
2. **What would it bring and cost?** An estimate from figures the game already has. A banned good, for example, is judged by how much the seller earns from it, how badly the buyer needs it, and who else sells it.
3. **Ministers' check** (section 9). Foolish options are removed.
4. **Character and mood** weight the rest. Then luck decides between options that score closely.
5. **Doing nothing is always on the list,** and usually wins.

**A ruler learns.** A lever that hurts its own nation for two seasons without a result is dropped. So bans and high tariffs end, unless pride or real danger keeps them.

**An example.** Pieter wants his tolls back. He raises them a little. Varmeya protests, and some traffic goes around. If money is good and Varmeya only complains, he raises them again. If traffic falls and his merchants protest, he backs down. In another world Varmeya is at war elsewhere and he gets everything he wants.

### Limits on speed

- At most one major act a year and two small ones a season *(guess)*.
- Most policies stay for at least a year.
- Tariffs and taxes move in steps, not jumps.

## 8. War and peace

**Starting a war is rare and has to make sense.** It needs a hostile relationship, a reason, a fair chance of winning, enough food, fuel and money, and support at home. Most quarrels should end in bans, demands and backing down.

**The usual ladder** is protest, tariff, ban, demand, mobilization, war. Either side can step off at any point, and friends can mediate. A bold ruler skips steps now and then.

**Ending a war.** Each month the two sides' strength, supplies, losses and support at home decide who has the upper hand. A side offers peace when it is losing, exhausted or broke.

**A winner, and nothing else.** The game names a winner, or a draw. Borders do not move. The loser pays in what the war already cost it. You can also name the winner yourself.

**Allies** choose whether to join. A treaty makes it likely, and refusing costs trust.

## 9. Keeping rulers from wrecking the world

Four layers:

1. **Ministers' check, for every computer ruler.** An act is refused if it would probably:
   - leave the nation short of food or fuel
   - cost more than about 5% of what it earns abroad *(guess)*, unless it is at war or directly threatened
   - lead to a default
   - start a second war

   Low skill makes these estimates less accurate, so weak rulers still make some mistakes. The food and fuel rule has no exceptions.
2. **Speed limits,** so a mistake can be noticed and undone.
3. **The economy's own reactions.** Buyers find other sellers, factories change over, and new producers step in. That is already built.
4. **Reasons to calm down.** Bad feeling fades, long wars exhaust both sides, bans hurt the sender, and neutrals profit from peace and offer to mediate.

Computer rulers may **not** ban food sales to a nation that is going hungry, except in war.

**A human ruler gets a warning from the ministers but may go ahead.** Being foolish should be your right.

There will still be crises, and there should be. The aim is that they stay local most of the time, and that nations recover.

## 10. Running many worlds

- **A batch runner:** choose how many worlds, how long and how wild, and leave it running.
- **A short history for each world:** "1944: Ner bans grain to Zhaoren. 1945: Suravena mediates. 1947: Chavaran doubles its tolls."
- **One comparison page:** how often each nation rose or fell, how many wars and defaults there were, which levers were used and what they did.

**How long it takes.** A twenty-year world took about 26 minutes in the last tests, with two or three running together. Running three at a time, about 50 twenty-year worlds should fit in one night. Ten-year worlds take about half as long. Rulers' decisions will add a little.

**What counts as healthy, across at least 20 worlds** *(guesses for you to set)*:

| Measure | Target |
|---|---|
| Average world output | Within 5% of today's calm world after twenty years |
| The worst single world | No more than 15% below it |
| Hunger | World shortage under 1% in most years, and never above 3% |
| Wars in twenty years | Usually 4 to 8, most of them small |
| Defaults in twenty years | Usually 0 to 5 |
| A war of six nations or more | At most one world in five |
| Variety | No nation is the biggest winner in more than a third of the worlds |
| Character | Hassan and Mappalarang mobilize more often than Edward and Mele |

## 11. Build order

Each stage has an off switch, and you see results before the next one starts. With everything off, today's economy comes back exactly.

| Stage | Work | It passes if |
|---|---|---|
| **1. Luck and many worlds** | World number, events, batch runner and comparison page | Worlds differ, but average output is the same as today's |
| **2. Living relationships** | History, memory, trust and changing status | Relationships move for clear reasons, and old rivalries last |
| **3. The peacetime levers** | Trade, taxes, industry, banking, insurance, tolls and support at home. Set by you or by a script, not yet by rulers | Each lever does what it should when tested alone |
| **4. Rulers who choose** | Character, ministers' check and choices, in peacetime only | The healthy targets above hold, and characters act differently |
| **5. War and peace** | Rulers start and end wars, alliances, and a named winner | The war targets hold, and no world collapses for good |
| **6. A human seat** | The same levers for a player, with warnings | You can rule one nation through a run |

Wars come late on purpose. If rulers went to war before the peacetime choices worked, we could not tell which part had broken something.

**Left for later:** borders that move, spying, home banks for families and companies, and the map screen.

## 12. What could go wrong

- **A wave of trade bans that shrinks the world.** This is the biggest danger. Bans hurt the sender, need a reason, and are dropped when they do not work.
- **Everyone turns hostile over time, or everyone becomes friends.** Scores drift back toward history. I will check the average in every batch.
- **Rulers all act alike.** Checked with the character target.
- **Too much happens, and it feels like noise.** The dial turns it down, and most seasons a ruler does nothing.
- **It gets slow.** Decisions are made each season, not each month, and use figures the game already has.

## 13. Decisions made on 23 December 2026

1. **Levers:** approved as listed.
2. **Characters:** about right, on a scale of 1 to 10.
3. **Every ruler can die,** at realistic rates. Marriages and births happen, mostly inside the nation.
4. **Crowns have relationships with their great houses.**
5. **Wars end with a named winner** and no change of borders. They should be somewhat more common than first proposed.
6. **Relationships fade slowly,** and history, inherited rivalry and culture count.
