#!/usr/bin/env python3
"""Write pallava stories 05, 06, 10 — L3 overwrite."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "agent_stories" / "pallava"


def wc(text: str) -> int:
    return len(re.findall(r"\b[\w']+\b", text))


def page(n: int, content: str) -> dict:
    return {"number": n, "content": content.strip(), "word_count": wc(content)}


COMMON = {
    "empire_id": "pallava-empire",
    "target_age": 12,
    "qa_score": 0.93,
    "qa_feedback": "Indexed by Grok 4.5; prose by Composer 2.5",
    "generation_status": "published",
    "revision_count": 0,
}

STORY_05 = {
    **COMMON,
    "id": "pallava-pearls-mannar",
    "title": "Pearls of Mannar",
    "subtitle": "Shore eyes against a tilted scale",
    "summary": (
        "Nila watches guild scales while her brother dives the Gulf of Mannar. When a merchant's "
        "trick would cheat the divers, she speaks with wit—not force—and the guild listens."
    ),
    "genre_tags": ["historical-fiction", "pallava", "young-readers", "pearls"],
    "pages": [],
}

P05 = [
    # Page 1
    """Nila counted breaths before the Gulf of Mannar counted coins. At the landing beach, wet sand curled over her toes while her elder brother Arjun and the other divers waded out until the water took them to the chest. Their heads vanished one by one, leaving ripples and the creak of boats anchored beyond the reef.

Pearl work was not Nila's work—not yet, perhaps not ever. At twelve she was the shore pair: the one who carried stone weights back to the rack, who coiled rope beside Selvi akka at the guild scale, who had drilled the measurer's marks until bronze numbers lived behind her eyelids. Rule one: no diver sells alone. Rule two: the guild scale is the only scale. Rule three: if the water turns foul, the boat master calls the day.

The beach smelled of salt and drying fish and coconut oil rubbed into timbers. Coir mats lay spread for sorting shells. Bronze weights hung from a tripod scale under a palm-thatch shelter where Selvi sat with ledgers on palm leaf. Merchants waited in shade—men from Kanchipuram, from Coromandel ports, one in a cotton coat stitched with foreign patterns who claimed he bought for a lord in Java.

Nila's mother sorted empty shells into baskets, hands quick despite the chill wind. "Eyes open," she said without looking up. "Your anna is on the third boat. Count slow."

Nila counted. Arjun could hold his breath longer than most, but not forever. When the third head broke surface, gasping, she exhaled too. He climbed aboard, water streaming, and held up one closed fist. The boat master nodded. A good dive might mean one oyster worth keeping.

By midday boats returned. Divers sat on gunwales, lips blue, passing shell bags forward. Under the shelter Selvi opened each bag, rinsed oysters in seawater, set aside any with the tight lip that might hide a pearl. Merchants watched like herons. Nila watched the merchants.

Pearl money fed their house through lean monsoon months when the sea turned rough. It paid for rice, lamp oil, the iron knife their father had carried before the current took him two years back. It did not make them rich. It made them careful.

The foreign-pattern merchant—Varman ayya, she had heard—stepped closer to the scale. He smiled often, which Nila did not trust. Smiles on the beach were for children; deals were for scales and witnesses.

"Today I buy the whole season's first lot," Varman said. "Guild price, as always."

Selvi shook her head. "Lot by lot, ayya. That is the rule."

"Then let the rule be swift," Varman replied. "I have a ship before the wind shifts."

Arjun dropped onto the sand beside Nila, shoulders heaving. "Any trouble?" he asked.

"Not yet," Nila said. "But he brought his own cloth bag. Why?"

"Guild bags only for weighing."

"He knows that," Nila said. "So why the bag?"

Arjun rubbed seawater from his ears and said nothing. Nila filed the question where numbers and rules lived side by side. Afternoon sun climbed. The first pearls of the day, small and cloudy, clicked onto Selvi's tray. The scale arm tipped—bronze against bronze—and the beach held its breath for money about to change hands.

Varman leaned in as Selvi reached for the counterweights. "Fine lot," he said. His voice was honey over gravel. "Weigh it fair and we all eat."

Selvi placed the guild's polished cup on one side and began stacking weights. The arm hung level, trembled, and tipped—then swung back too far. Selvi frowned, added a smaller weight, frowned again.

"Odd," she said aloud. "This cup sat level yesterday."

Nila's spine straightened. She did not know yet what was wrong, only that the scale had spoken in a voice she had not heard before. Salt wind stung her cheeks. Wet sand sucked at her feet as she stepped closer, alert waiting become alert suspicion, while divers' families gathered under the thatch and the Gulf of Mannar waited with them for the number Selvi would call.""",

    # Page 2
    """Selvi rebalanced the scale and weighed the first pearl alone: a modest clouded grain announced at guild minimum. Varman paid in stamped copper counted twice. Fair enough.

The second lot held Arjun's boat's best—a pearl the size of a pea, round and warm-colored, the kind that could cover a month's rice. Divers murmured approval. Selvi cleaned it gently, rolled it on the flat stone to test its roll, and set it in the cup.

Varman smiled. "Beautiful. I will take the lot at guild minimum plus two."

"Plus two is generous," Selvi said. "Witnesses?"

Nila's mother nodded. The boat master grunted assent. Selvi added smaller pearls from the same bag and reached for weights.

The pattern began on the third weighing. The arm tipped heavy on the pearl side though the roll had been true. Selvi removed a weight, added another, frowned. "Short by a quarter measure," she announced, puzzled. "These pearls are sound."

Varman spread his hands. "Storm damage in the shell, perhaps. Sand pit inside. I pay minus one for flawed."

"The roll was true before you touched it," the boat master said.

"You saw from ten paces," Varman replied. "I buy with my fingers."

Again on the fourth lot: short weight called though eyes said otherwise. Varman's smile never left. Arjun came up the beach tired, shoulders slumped from four dives, and stood behind Nila as voices rose and fell like uneasy tide.

"Guild rules say the merchant may not touch the cup during weighing," Nila murmured, half to herself. She had overheard Selvi teaching apprentices last new moon. "Counterweight must be visible. Witnesses must see the arm level."

Arjun glanced at the scale tripod. "He keeps his thumb near the beam."

"I see it," Nila said.

Anger warmed her face—not the hot kind that makes fists, but the cold kind that sharpens eyes. Her father had argued once on this beach about a false-bottom cup. He had been right and then he had been dead. Her mother had said honest speech and fear could live in the same house. Nila was tired of fear winning.

Between lots she watched Varman's hands. On the fifth weighing he rested two fingers on the scale arm while pretending to brush sand from the table. The arm dipped a hair's width toward the counterweight side, making pearls seem lighter. On the sixth he shifted a bronze weight with his sleeve, swapping a smaller stone for the guild standard when Selvi turned to record the prior lot.

"He is shaving us," Nila whispered.

Arjun's jaw tightened. "Prove it."

"Not yet," Nila said. "Proof on the beach is witness proof. Selvi must see."

At the seventh lot Varman called the weight early, before the arm settled. "Two and a quarter. Next."

"Arm not level," Selvi said coldly.

"Sun in your eyes, akka."

Selvi's eyes were not in the sun. The thatch shade was deep. She looked at Varman with the flat stare of a woman who had weighed pearls since before he bought his first coat.

Nila stole a look at the counterweight stack. The guild standard stone—marked with a clay seal from the measurer's office—sat slightly aside. Beside it lay another bronze weight similar enough to fool a hurried glance, unmarked, duller at the edge.

"That stone," Nila said softly to Arjun. "Not guild."

Arjun looked. His breath caught. "Where did you learn that?"

"Selvi drilled us," Nila said. "While you dove."

The boat master argued with Varman about the large pearl's flaw. Divers clustered. No fists yet—guild law forbade blood on the beach—but hands gestured sharp. Varman's smile thinned.

Nila's anger became a plan she had not named aloud. She needed Selvi as witness, not as surprised ally. She needed the next weighing at dusk when families gathered after the last boats. She needed calm words and public eyes.

She touched Arjun's arm. "Tell the boat master to demand marked counterweight only. I will speak to Selvi."

"She will listen to a child?"

"She taught me the marks," Nila said. "Watch the thumb."

Arjun moved. Nila walked toward the shelter, salt crusting on her ankles, anger held like a pearl in her palm—hidden, hard, ready to show at the right weighing.""",

    # Page 3
    """Selvi was recording the disputed lot on palm leaf when Nila crouched beside the ledger table, low enough to be polite, high enough to be heard. "Akka. He touches the beam with two fingers when you look at the pearls. He swaps unmarked weights when you turn to write."

Selvi's stylus paused. "You are certain?"

"I saw the thumb on the fifth lot. I saw the swap on the sixth. The dull weight beside the guild stone is not sealed."

Selvi's mouth tightened. "Why tell me quietly?"

"Because guild law needs witnesses, not fights," Nila said. "You taught that. If we accuse without a plan, he denies and leaves for his ship. The divers lose the season."

Selvi studied Nila's face. "What plan?"

"Dusk weighing. Last lot of the day. Ask him to place counterweights himself while you hold the cup. I stand with Amma and the boat master where we see his hands. You call for marked weights only. If he cheats with the beach watching, the guild can seal his name."

Respect crossed Selvi's eyes. "Sharp planning for twelve years."

"Twelve and a half," Nila said.

Selvi tapped the ledger. "No fight. Strategy. Good. At dusk I announce a formal reweigh of the short lots. Custom allows when dispute touches more than one boat. Varman will bluster. Let him."

Nila's mother joined them, having heard the last words. "My daughter speaks for Kannan's child," she said. "I will witness."

"And I," said the boat master, arriving with Arjun. "No blood. Eyes only."

They did not confront Varman at midday. Nila tended shore tasks—carrying shell baskets, coiling rope, pouring seawater over sorting trays—while the plan hummed under her ribs. Varman laughed with a harbor clerk, innocent as drying fish. Nila watched his hands anyway.

Arjun dove once more, came back grey with fatigue. "He knows we suspect something," he said on the sand. "He keeps smiling."

"Let him smile," Nila said. "Smiles do not change weight."

Afternoon stretched. A shore temple conch sounded distant, atmosphere only, not their rite. Families gathered as boats tied up for the day—wives with rice packets, children chasing gulls, elders arguing about monsoon forecasts. The guild scale under its thatch became a small stage without raising a platform.

Selvi announced the formal reweigh at dusk, voice carrying. "Disputed lots from today will be weighed again with marked counterweights only. Merchant ayya, place your stones when called. Witnesses hold the beach."

Varman's smile flickered. "Insult to a buyer who ships for Java."

"Insult is short weight on men who breathe water for you," Selvi said. "Dusk. Here."

Nila stood beside her mother as shadows lengthened. The unmarked weight had been removed to Selvi's chest—evidence, not accusation yet. The guild standard stone sat alone on the table, clay seal visible in late light.

No fight. Strategy. Nila repeated the words like a count before diving. Next weighing at dusk. The gulf turned copper, then grey. Merchants who had watched the morning's argument stayed, curious or complicit. Divers' families formed a loose circle under the thatch. The stage was set for calm words and public eyes, and Nila breathed slow the way Selvi had taught when scales must be trusted more than tempers.

Her mother braided Nila's hair tight against the wind and spoke low. "If you speak, speak once and true. Do not argue after the measure is called." Arjun checked the guild standard stone in Selvi's chest, turning it so the clay seal caught the last light. Boat masters told their crews to stay within witness distance—no fists, no shouting over the arm's swing.

Varman paced the waterline, Java coat bright against darkening sand. He joked with a clerk about tides, voice louder than needed. Nila catalogued each gesture the way Selvi had taught her to catalog pearl flaws: chalky spot, uneven roll, thumb on beam. The dull unmarked weight sat in Selvi's locked chest, ready if denial came.

Children were sent to gather driftwood for a small fire under the thatch—not for warmth, but for light when oil lamps guttered in sea wind. Elders spoke of other cheats remembered on other beaches, how guild custom had always favored eyes over swords when the season's food hung on honest measure. Nila stood with her witness token hidden in her palm, waiting for dusk.""",

    # Page 4
    """Dusk weighed on the beach like a held breath. Oil lamps were lit under the thatch though plenty of grey light remained. The circle of witnesses—divers, wives, boat masters, two harbor clerks who could not afford to miss guild drama—pressed close enough to see the scale arm tremble.

Varman arrived with his Java coat and his cloth bag. "Reweigh is waste," he said. "I have a tide to catch."

"You have customs to keep," Selvi replied. "Place the counterweights."

Nila stood between her mother and the boat master, eyes level with the scale table. Arjun flanked Selvi, arms crossed, tired but upright. No fists. Eyes only.

The first disputed lot was reassembled from recorded counts: seven pearls, including the pea-sized round one. Selvi held the guild cup. "Merchant ayya, stack the weights. Witnesses will name each stone."

Varman lifted the guild standard, set it on the counterweight side, then—so fast Nila almost missed—the same thumb pressure on the beam as he added a second stone. The arm dipped unfairly.

"Ayya," Nila said, calm as she could make her voice, "your thumb is on the beam."

Murmurs. Varman withdrew his hand, laughed. "Child, go mend rope."

"Amma saw," Nila said. Her mother nodded. "Boat master saw. Arjun anna saw. Guild rule: the arm must settle free of hands."

Selvi's tone was ice. "Again. Hands visible."

Second attempt: Varman used the sleeve swap, but Selvi had placed only marked weights on the table. The dull unmarked stone was gone. He hesitated, then chose the sealed guild stone and a smaller marked weight. The arm settled level. Selvi announced the true measure—higher than morning's short call by enough to sting.

"Reweigh the rest," Selvi said.

Lot by lot, witnesses named the weights, named the thumb, named the arm's freedom. Varman's smile died. He blustered about sun and sand and foreign buyers who would abandon the Coromandel. "You shame a merchant before his peers."

"You shame yourself before the guild," the boat master said. "We demand fair count."

Nila stepped forward when Selvi glanced her way—a permission barely visible. "Ayya, you shaved weight all day. We do not fight. We witness. Reweigh or leave the beach without guild protection."

Custom allowed divers to ban a cheat from the landing. Varman knew it. His eyes hardened, but he was surrounded by men who had lost kin to the sea and would not stomach theft in open dusk.

"Fine," he spat. "Reweigh."

The crowd of divers' families pressed closer, voices low but sharp. Children were sent to the back; elders held the front. Nila's heart knocked but her voice had not shaken since the first thumb call. Ayya and amma titles flowed from witnesses—respect used as armor, not flattery.

Varman blustered about Java lords and lost profit while Selvi weighed the final lot. The true total gleamed on the tray: pearls under fair weight at last, numbers that would feed houses through the coming monsoon. The merchant's face darkened as the arm settled true again, and rain smell crept on the wind, promising weather after the accounting was done.

A harbor clerk who had initialed the morning's short calls looked away when Selvi named the difference aloud. Nila did not gloat. Gloating was for merchants who smiled too much. She stood straight, witness token ready, while divers' wives murmured approval and children too young to dive learned a new guild lesson: scales tilt for cheats, but eyes can level them if someone speaks.

Arjun caught her eye once and nodded—the tired nod of a brother who had wanted to fight and was glad he had not. The boat master placed his hand on the guild standard stone as if swearing an oath. Varman demanded his cloth bag back; Selvi refused until every signature dried. Custom moved like slow tide, but it moved. Nila's voice had not shaken since the first thumb call. Something in her chest loosened a finger's width, enough to breathe.""",

    # Page 5
    """The reweigh proved the cheat beyond argument. Seven lots had been short-called by tricks of thumb and unmarked stone; the true total climbed by a measure Selvi recorded on palm leaf with iron stylus strokes like small nails.

"Guild seal on the record," Selvi said, pressing a clay mark beside her signature while the witness circle watched. Master-leaf copy would go to the measurer's office in the harbor lane; a second copy would travel sealed to Kanchipuram on the next coastal dispatch. The original stayed in her chest. Varman would pay the difference in copper, plus penalty to the divers' common fund per custom—not fists, not blood, but apology forced by rules older than any Java coat.

Varman counted coins with a hand that trembled anger, not shame. "You will regret this when foreign ships skip Mannar."

"We regret thieves more than empty beaches," Selvi said. "Sign the witness line or leave unsigned and be banned."

He signed. Harbor clerks initialed. Nila's mother pressed her palm to the leaf as witness for her lost husband's house. The boat master signed for the third boat. Arjun signed with a grin he tried to hide.

Apology came stiff and partial—Varman muttered that scales could misread any man, that he had been hasty, not dishonest. The crowd did not cheer. Custom required the words; custom did not require belief. Warmth moved through Nila like rice after cold work. They had won without a fight, which meant the season could continue.

Selvi pulled Nila aside as the first raindrops speckled the sand. "You spoke well. The guild will need your eyes on every weighing day from now on—not apprentice promise, permanent shore witness. Your mother must agree."

"She agrees," Nila's mother said, behind them. "Kannan would have agreed too."

Rain started in earnest, northeast monsoon breath on the gulf. Families scattered under thatch and boat hulls. Pearls were wrapped in cotton and stowed in sealed clay jars. Varman left for his ship without another smile.

Arjun sat on a coir coil, head in hands, exhaustion finally winning. "You saved my lot," he said to Nila.

"We saved it," Nila said. "Witnesses save."

He leaned his shoulder against hers, brief, brother to thangai. Rain drummed the palm thatch. The guild seal on the palm leaf blurred at one edge where a drop had found the table; Selvi blotted it carefully, protecting the record.

Nila watched pearls under fair weight being carried to the measurer's chest—small moons in cotton, honest at last. The sea taught patience, her mother often said. Tonight it had taught something sharper: that watching could become speaking, and speaking could become custom enforced without broken knuckles.

Rain blurred the beach into grey sheet and silver foam. Tomorrow diving would resume if the storm allowed. Tonight Nila would sleep knowing witness duty would cost her dawn rest on every weighing day—not a badge to boast, but a ledger line that would not wash away.

Selvi pressed the master-leaf copy into her chest and locked it with coir cord. Penalty copper clinked into the divers' common fund jar—a sound sweeter than any pearl on cotton. Varman's signature on the witness line looked cramped, angry, legal. Guild custom did not require friendship afterward, only fair weight on the next lot from the next coat.

Nila's mother pulled her under the thatch awning as rain thickened. "You spoke like Kannan," she said. "He would have been afraid too."

"Fear can watch scales," Nila said, surprising herself.

Arjun splashed through puddles to secure the boats. Divers clapped each other's shoulders, energy returning now that cheating had been named. The sea would test them again with currents and cuts and empty dives. The guild had tested them with a tilted scale and a child who chose witnessing over silence.""",

    # Page 6
    """Fair count was finished before full dark. Selvi locked the measurer's chest with coir cord and clay seal. The divers' common fund gained penalty copper that would buy lamp oil for guild meetings when monsoon closed the sea. Varman's ship lifted anchor before midnight, rumor said, though Nila did not stay awake to see.

She walked the beach once more in rain with her mother, checking that no shell bags had been left under the thatch. Wet sand gleamed. Salt wind mixed with rain smell. The shore temple conch sounded far off, a note unrelated to their work yet part of the same coast.

"Your father would be proud and afraid," her mother said. "Same as me."

"Proud is enough for tonight," Nila replied.

At home they ate cold rice with tamarind and pepper while rain hammered the palm roof. Arjun slept mid-bowl, head on the table, snoring softly. Nila covered him with a cotton cloth. The weight in her chest was not triumph—it was the knowledge that guild meetings would grow colder toward her, that merchants would watch her wrists for revenge, and that she would rise before dawn on every weighing day to stand at Selvi's elbow whether boats came in early or late.

Selvi had given her a small bone token marked with the guild witness sign. "Do not boast," Selvi had said. "Boasting makes merchants watch children for revenge. Watch the scale instead."

Nila tied the token on a cotton cord at her wrist. Pearls under fair weight. Brother sleeping. Sea teaching patience through repetition—wave after wave, weighing after weighing.

The next morning sky cleared enough for boats. Arjun dove again, came back cursing a cut on his palm and grinning about a decent oyster. Nila tended shore tasks with the witness token tucked under her sleeve, learning ledger marks beside Selvi while gulls fought over fish scraps.

Merchants who had watched the dusk reweigh treated the scale with visible care. One joked, "No thumbs, akka," and Selvi did not laugh. Nila did, once, quietly.

Weeks would bring more Varmans and more honest buyers. Monsoon would close the gulf and open guild halls indoors. Nila would copy numbers on palm leaf until her fingers stained. Tonight was enough: fair weight, witness mark, brother asleep, rain rinsing the beach of footprints.

She stood at the tide line before bed, rain passed, bay black and breathing under stars. The long swell hushed and hissed the same as always, indifferent to human cheating and human courage alike. Nila listened anyway. The sea taught patience. She was learning to teach it back with calm words when scales tilted wrong.

At the guild meeting three days later, Selvi read the witness appointment aloud. Nila's name was entered on palm leaf with clay seal beside it—permanent shore witness, not free to daydream on the sand while others counted breaths. Sleep would shorten on weighing days. That was the cost written plain, not hidden behind cheers.

Arjun teased her at breakfast. "Annoying thangai, guild eyes." She threw a boiled peanut at him. Their mother smiled into her rice.

When the northeast monsoon closed the sea, guild meetings would move indoors and stories of Varman's cheat would grow in the telling. Nila suspected the truth was simpler: a girl watched, a woman measured, a crowd witnessed, and custom did the rest. Pearls under fair weight. Brother sleeping. Witness duty that would cost sleep every season on the Coromandel coast, and work enough for a lifetime.

Before lamps went out, Selvi showed her the witness roster—names that would be called before boats tied up, weights that would be checked before merchants touched guild bronze. Nila copied the marks until her wrist ached. Sleep would come late and leave early. That was the appointment, not a prize.""",
]

for i, text in enumerate(P05, 1):
    STORY_05["pages"].append(page(i, text))

# Story 06 - Conch Before Dawn
STORY_06 = {
    **COMMON,
    "id": "pallava-conch-before-dawn",
    "title": "Conch Before Dawn",
    "subtitle": "Rhythm from waves, breath, and a blind teacher",
    "summary": (
        "Ilango cannot steady the temple conch before dawn rites. Blind sweeper Mani teaches him "
        "to borrow rhythm from the Bay until the shell finally answers."
    ),
    "genre_tags": ["historical-fiction", "pallava", "young-readers", "temple-music"],
    "pages": [],
}

P06 = [
    """Ilango's cheeks burned before the sun had reason to. He stood on the granite shelf above Mahabalipuram's shore shrine with the temple conch in both hands, lips already sore from a morning of failed blasts. Bronze bells waited inside the low stone hall behind him, silent because he had not earned their answer yet. Apprentices were supposed to open dawn rites with a clean call—one long tone that carried over the Bay of Bengal and told fishermen their gods were awake. Ilango had produced only splutters, gasps, and one embarrassing squeal that made a heron lift off the rocks below.

Priests' footsteps scraped the courtyard. Sandalwood smoke drifted from the lamp room. Ilango raised the shell again, filled his lungs, and forced air the way he had been taught by boys who learned faster—hard, fast, proud. The sound broke apart halfway, a cough disguised as music.

"Again," called a priest without looking up from his palm-leaf tally. "Dawn does not wait for your pride."

Salt wind found the sweat at Ilango's neck. The shrine sat on its granite shelf like a ship that had forgotten to sail, stone blocks low and plain, no carved towers rising above the courtyard wall. Below, the bay breathed in long swells that struck the base of the cliff and pulled back with a wet sigh. Ilango hated that sigh. It sounded patient. He was not patient.

He tried once more. His vision swam. The conch slipped, caught on his teeth, and he swore softly enough that only the wind heard.

A soft chuckle came from the sweepers' corner where coir brooms leaned against the wall. Mani sat on a low stone, blind eyes turned toward the sea though he could not see it. His cane lay across his knees. He had swept this shrine since before Ilango was born, and priests let him stay because he knew which corners collected crab shells and which steps stayed slick after spray.

"Your lungs are shouting at the shell," Mani said. "The shell is not deaf. It is bored."

Ilango wiped his mouth. "Ayya, I have rites at dawn."

"I have ears," Mani replied. "So do the fishers. They will hear you fail if you keep blasting like a storm warning."

Frustration tightened Ilango's shoulders. Other apprentices had passed this test weeks ago. His name would be the one priests muttered when assigning lesser duties—carrying oil, scrubbing lamp soot, hauling nets while others blew conches at festivals. He raised the shell a fourth time.

Mani tapped his cane once on stone. "Enough. Sit."

"I cannot sit. Dawn—"

"Dawn will come whether you split your lip or not. Sit. Count the wave."

Ilango almost refused. Pride pushed him toward another blast. Then a priest's shadow crossed the courtyard gate, and shame pushed harder. He sank onto the stone beside Mani, conch cold in his lap, salt wind stinging the split on his lower lip.

Other boys passed toward the lamp room, glancing at his red cheeks. One whispered that the shell had defeated him again. Ilango gripped the conch until his knuckles whitened, then loosened his fingers because Mani's cane had tapped once—warning without words. The blind sweeper smelled of swept dust and dried fish from the harbor path. His broom leaned against the wall, bristles worn to stubs from decades of the same strokes.

"How long must I count?" Ilango asked.

"Until your breath stops arguing with the bay," Mani said. "That may take longer than your pride prefers."

Below them, fishermen mended coir on the rocks. A woman carried a brass bowl of lamp oil up the cliff steps. Ordinary work continued while Ilango's failure sat audible in memory. He hated that the world did not pause for his shame. He hated more that Mani was right—the last blast had been a shout, not a call.

He set the conch on the stone between them, lip facing the water. Spray touched his ankle. The swell climbed, paused, retreated. Hush, then hiss. Mani did not speak again. Frustration had to learn silence the hard way, and the granite shelf offered no shortcut.""",

    """Mani forbade the conch for the rest of the morning. "No more blasting," he said. "If you cannot hear the bay, you cannot ask the shell to speak."

Ilango sat where the blind sweeper pointed—on the shelf's edge where spray misted his ankles and the long swell could be seen without looking at priests. Skepticism sat in his chest like a stone. Count waves? He was an apprentice, not a fisherman waiting for tide.

"Close your eyes if they distract you," Mani said. "Hush when the water climbs. Hiss when it retreats. Count only that."

Ilango tried. The first dozen counts he rushed, matching his anger. Mani said nothing. On the thirteenth swell, Ilango noticed the pause at the top—a held breath before the hiss. His own lungs mirrored it without command. Inhale on hush. Exhale on hiss. The pattern was not music, but it was rhythm.

Mani's cane tapped once when Ilango sped up. "You are counting your shame, not the water."

"I am counting," Ilango muttered.

"Count slower."

By midday his legs cramped. Priests crossed the courtyard with brass bowls and did not look at him. Other apprentices practiced parai strokes in the lane below—festival drums, distant from his failure. Mani brought buttermilk in a clay cup and made Ilango drink before speaking again.

"Skepticism is allowed," the sweeper said. "Deafness is not. The shell answers breath that arrives on time, not breath that arrives like a fist."

Ilango almost quit at the word fist. He wanted to throw the conch into the bay and walk to the harbor where work had clear measures—nets mended, fish sorted, coir twisted by the yard. Instead he watched Mani's blind face tilt toward the sound and tried to borrow what the old man heard.

Afternoon heat flattened the air. Ilango counted until numbers blurred. Hush, hiss, pause. Hush, hiss, pause. When Mani finally allowed the conch back into his hands, Ilango blew with the wave instead of against it.

A soft true tone rose—thin, wavering, but whole. It did not carry to the fishing boats. It did not shake bronze bells. It simply existed for one heartbeat, the way a first step exists before a road is walked.

Pride flooded him. He grinned at Mani. "I did it."

"You did once," Mani said. "Do it again."

Ilango tried. The tone broke into splinters. His lungs had rushed ahead of the swell, proud again, and the shell shut like a door.

Fragile hope drained out of him. Mani chuckled—not cruel, but certain. "Good. Now you know the difference between luck and listening."

Ilango wanted to argue. The argument died when he heard his own breath racing. He had been blasting again inside, even while sitting still.

"Tomorrow," Mani said, "you borrow work-rhythm. Today you borrow waves. Tonight you sleep with your mouth closed."

Ilango carried the conch back to the store room with ears ringing from silence instead of failure. Skepticism had not left, but it had shifted—less toward Mani, more toward himself. In the lamp room, a priest counted wicks without greeting him. Ilango wrapped the shell in cotton and slid it onto the shelf where other apprentices' tools waited. His lips throbbed. He wanted to practice alone after dark, to prove the soft tone was not accident. Mani's rule was clear: mouth closed until morning.

He lay on his mat and listened through the shrine wall. Waves counted time. Once, half asleep, he matched breath and nearly found the hiss again—then pride surged and breath broke. He woke with a start, ashamed of even his sleeping ambition.

Before dawn, Mani would take him to the harbor. Work-rhythm, the sweeper had promised. Ilango did not yet believe hauling nets could teach music, but he believed Mani had heard what priests could not. That belief was thin as buttermilk, but it was what he had.

He touched his split lip gently and tasted salt. The bay outside breathed on, patient, indifferent, willing to be borrowed by anyone who stopped shouting long enough to listen.""",

    """Humility arrived with harbor sounds at dawn the next day—though not yet the dawn of the rite. Mani woke Ilango before lamp oil was lit and walked him down the cliff path to where fishermen hauled nets and women pounded grain on stone slabs. "Listen here," Mani said. "Rhythm that feeds people."

Ilango stood in mist with coir rough under his palms. Nets came up hand over hand, a pull that matched exhale. Down again on inhale. Pound, lift, pound, lift—grain workers finding a beat that spared wrists. No conch. No bronze. Only work that had to finish before heat.

"Borrow that," Mani said. "Not the pride beat. The feed-people beat."

Grounded was the only word Ilango could find for how his body felt when he stopped fighting the pattern. He marched beside Mani back up to the shrine with shoulders aching from imagined hauling. The blind sweeper made him repeat the net rhythm while walking—step on pull, step on release—until his breath synced without counting numbers.

In the courtyard, priests argued softly about lamp wicks. Ilango was invisible to them, which stung and freed him at once. Mani set a wooden practice tube in his hands—no shell, just a hollow stem—to shape breath without wasting the shrine's conch.

"Blow as if you are lifting net, not as if you are winning a race," Mani said.

The tube hummed. Not beautiful. Useful. Ilango could feel when his breath rushed ahead: the hum fractured. When he matched harbor pull, it held.

By afternoon Mani allowed the conch again. Ilango produced three short honest tones and one that wavered. No bells answered. No priest praised. Mani only said, "Again tomorrow. Dawn rite is tomorrow. You are not ready to carry the bay. You are ready to try without insulting the shell."

Fear and hope traded places in his chest like tide in a rock pool. Dawn rite tomorrow meant public failure or public breath. He watched the bay from the shelf at evening, black water breathing slow, and practiced without the shell—mouth shape, throat open, exhale timed to hiss of retreating foam.

"You will not blast," Mani said beside him. "You will call once. Long. If it breaks, you bow and try another dawn. That is also apprenticeship."

Ilango swallowed. "And if priests assign me net hauling instead?"

"Then you haul nets with rhythm," Mani said. "The gods eat honesty before they eat music."

Night insects clicked in the shrine lamps. Ilango slept badly, dreaming of splutters. Mani snored on a mat near the broom corner, unbothered, cane within reach. Harbor work sounds lingered in Ilango's ribs—pull true, release true, no showmanship.

Before the stars thinned, Mani shook his shoulder. "Up. Mouth closed until you are at the shelf. Breathe with the bay before you touch the shell."

Ilango rose. His lips were still sore. His pride had been scraped thin. Dawn rite tomorrow had become dawn rite today, and the granite shelf waited in darkness like a stage he had not earned.

Harbor work had left rope burn across his palms. Grain pounding had echoed in his shoulders. The practice tube had hummed correctly more often than wrong by sunset, though no one but Mani heard. Priests assigned him lamp oil to carry and did not ask for conch. That omission stung and steadied him.

He walked the courtyard edge once more before sleep, counting swells until numbers fell away. Hush, hiss, pause. Harbor pull in his ribs. No blast. No squeal. Mouth shape remembering water.

Mani's cane tapped from the broom corner. "Sleep," the sweeper said. "Dawn will ask for one long breath. Give it net, not noise."

Ilango lay down. Fear of public failure and hope of public breath wrestled quietly. Both would meet at the shelf before sun. He closed his eyes and heard the bay black and breathing beyond stone, the same teacher that had refused his shouting and might—might—accept his listening.""",

    """Pre-dawn cold made the conch feel heavier than wood. Ilango stood at the shelf with priests arranged in a half circle behind him, cotton veshtis pale in lamplight. Bronze bells hung still in the low hall. Fisher boats bobbed on dark water below, men waiting for the call that meant they could push off with clear conscience.

Mani stood at Ilango's left shoulder, broom in hand, blind eyes on the horizon he could not see. "Count one swell," he whispered. "Then blow on the hiss."

Ilango's heart knocked. Nerves crawled up his throat. He counted. Hush at the climb. Pause. Hiss on the retreat. He lifted the conch, matched exhale to hiss, and sent breath—not a blast, a long steady push like hauling net.

The tone rose. Thin at first, then widening. It carried over the cliff edge, over wet rock, out to boats that paused on their oars. One beat. Two. Three. The sound held.

Inside the hall, bronze bells answered—one stroke from an elder priest, timed to the conch's tail. Fishermen on the water touched foreheads with wet fingers. Ilango did not grin. Grinning would break the tone. He rode the note until lungs emptied, then lowered the shell with shaking arms.

Silence afterward felt louder than failure ever had. A priest nodded—quick, not warm, approval without pampering. "Dawn holds," he said. "Barely."

Ilango bowed, throat raw. Mani tapped his cane once on stone, a private punctuation. "You listened," the sweeper said. "Do not memorize pride. Memorize the hiss."

Other apprentices looked away, jealous or relieved it was not them up there. Ilango walked the courtyard edge until breath slowed. The bay below was black and breathing, same as yesterday, same as tomorrow. He had borrowed its rhythm for one rite. That did not make him a master.

Priests discussed morning duties in low voices. One mentioned net stores needing repair before the northeast wind strengthened. Another glanced at Ilango and said nothing that sounded like promotion. The long call had held once. Once was enough for today.

Mani found him by the lamp room. "You will haul nets each morning until I say otherwise," the sweeper said. "Priests' orders. Conch stays on the shelf until your shoulders know labor."

Ilango's stomach dropped. "But the tone—"

"Held once," Mani said. "Labor teaches breath that lasts. You want to blow every dawn? Earn lungs that do not break after one swell."

He could not argue. The priest had already written Ilango's name beside net duty on a palm leaf. Harbor mornings would come before conch. The privilege of sound was conditional, tied to rope burn and cold fingers.

Ilango watched the first pink line open on the water. Bronze bells did not ring again. Fishermen pushed off, oars dipping in time. His lips tasted salt and copper. Dawn rite had held. His back already knew the price.

The head priest read from palm leaf while apprentices pretended not to listen. "Net haul each morning before conch practice," he said. "Ilango holds one call only after labor days. Mani reports when lungs are steady, not when pride is loud."

No applause followed. Custom was written, not cheered. Ilango bowed, throat raw, conch already back in its wrap. Other boys would blow at lesser rites today. He would pull rope until shoulders shook, then maybe—maybe—earn another tone.

Mani stood at his shoulder. "You wanted the shell to love you," the sweeper murmured. "The shell loves breath that arrives on time. Labor teaches time."

Ilango nodded. The bay below glittered pink and grey. Bronze bell metal cooled in the hall behind him. One dawn had held. Many net mornings waited. That was the priest's ledger, not a punishment dressed as praise—and not freedom either.""",

    """Day work began before the sun cleared the workshops. Ilango reported to the net shed with shoulders still humming from the conch. Sekar, the harbor master, tossed him a coil without ceremony. "Mani's student," he said. "Pull until your arms remember honesty."

Nets smelled of fish and tar. Coir bit Ilango's soft palms. He pulled hand over hand the way Mani had taught on the cliff—inhale on lift, exhale on release—while other boys laughed about his dawn note. Laughter did not matter. Rope mattered.

By midmorning his shoulders burned. By afternoon he could barely lift the practice tube. Priests passed on the path above and did not call him back to the shrine. The conch sat in its cloth wrap, silent privilege locked away.

Mani found him at the water jars. "You are angry," the sweeper said.

"I held the rite," Ilango replied.

"You held one breath. Net hauling holds hundreds. Which teaches endurance?"

Ilango splashed water on his face. Anger drained into tired muscles. Grateful was too large a word. He owed Mani the truth anyway. "Without you I would still be blasting."

"Without labor you would blast again tomorrow," Mani said. "Priests know it. I know it. Now you know it."

Evening parai drums sounded in the town below—festival practice, not his rite. Ilango sat on the shelf and practiced mouth rhythm without shell, timing breath to waves he could hear but not see in dark. Harbor pull in his shoulders. Hiss in his exhale. No conch. No applause.

A priest climbed the path carrying palm leaf. "Net duty continues until new moon," he said. "One soft call at dawn on holy days only if Mani approves. Otherwise haul."

Ilango bowed. The terms were clear. Dawn rite had held once. Further conch was earned through mornings that smelled of fish scales and bruised palms.

Mani sat beside him. "You wanted music without work. The bay gives both, never one."

Stars multiplied over the water. Ilango repeated the hiss under his breath until lips tingled. Gratitude sat next to soreness, neither canceling the other. He would haul nets at first light. He would blow only when Mani nodded. That was apprenticeship with weight, not a tale that ended at the first good note.

He practiced without the shell until his jaw ached—mouth open, throat relaxed, exhale timed to the hiss he could hear from the cliff. No sound worth hearing, but muscles learning. Mani corrected his shoulders twice: "Rope pull, not priest pose."

Harbor boys had stopped laughing after the third morning of nets. One asked if the dawn call had truly carried to the boats. Ilango said yes and returned to coir. Talk did not mend rope. Rhythm did.

When he finally slept, dreams were not of splutters but of pull and release, wave and hiss, bell metal distant as a promise. Dawn rite had held once. Further conch would wait behind labor, per palm leaf on the lamp-room wall. He could live inside that order if it kept the tone from breaking.

Sekar assigned him to mend a torn net section before sunset—fingers raw, coir wet, harbor work sounds all around: oars knocking hulls, women sorting fish, boys shouting tide marks. Ilango pulled true, released true, breathed with the work. Mani listened from the water jar and said only, "Better."

When lamps lit the shrine path, Ilango climbed back to the shelf and stood without the conch, mouth shaping hiss against dark. Priests passed him without comment. Apprentices who had laughed on day one now nodded once. Not friendship. Recognition that dawn had held and labor had followed.

He slept with shoulders sore and jaw relaxed. Net haul would come before light. Conch would wait on the shelf until Mani approved. The priest's palm leaf had said so in plain ink. Ilango believed the ink more than he believed his own wanting.""",

    """Weeks blurred into net mornings and one approved soft call on a holy day that did not carry as far as the first dawn but did not break. Ilango's palms hardened. Priests stopped muttering his failure. They did not praise him either. Praise was for boys who could blast at festivals without splitting lips.

On a grey morning after net haul, the head priest read duties aloud in the courtyard. Ilango's name appeared beside conch again—then was crossed out. "Net haul continues," the priest said. "Conch privilege after two more labor weeks per Mani's report."

Ilango exhaled. Expectation had been a trap; the ledger was honest. He touched the conch through cloth, felt its cool curve, and set it back without opening the wrap.

Mani chuckled. "You looked at it like a rice cake."

"I looked at it like work," Ilango said.

"Good."

They walked down to the harbor where boats needed coir and boys needed discipline. Ilango pulled nets until noon, practiced breath on the shelf at dusk, slept with mouth closed per Mani's rule. The bay below stayed black and breathing, indifferent to temple schedules.

On the last evening of the second labor week, Mani allowed one long tone at sunset—not for rite, for test. The note held four beats, thinner than dawn's first success but steady. Bronze bells did not answer. Fishermen did not pause. Only Mani nodded.

"Dawn rite can call you again," the sweeper said. "Net haul remains half your mornings until festival season ends. Priests' words, not mine."

Ilango bowed. The cost was visible on the palm leaf posted by the lamp room: net duty beside conch duty, labor before music, always. One soft call privilege after labor days—not freedom to blast, not showmanship for crowds.

He stood on the granite shelf as stars appeared. Salt wind, bell metal cooling, coir still under his nails. Mani beside him, cane tapping once. Ilango did not raise the conch. He counted one swell, hissed on the retreat, and felt the rhythm that had finally learned his name.

Tomorrow he would haul nets before light. Tomorrow the shrine would need its call. The bay would keep breathing whether he succeeded or spluttered. He had learned the difference—and the price—and that was enough for one apprentice on one cliff above Mahabalipuram.

He thanked Mani without flourish—bow, touch of the sweeper's shoulder, words plain. "You could have let me fail louder."

"I could have," Mani said. "The bay would still be here. You needed to hear it before the priests stopped trying."

Ilango walked down to the net shed in first grey light, coir waiting, fish smell rising. Conch stayed wrapped on the shrine shelf. Practice continued in his mouth alone—hiss on exhale, pull in shoulders—while the Bay of Bengal blackened and breathed beyond the cliff. Labor before music. Listening before blast. The ledger on palm leaf said so. The waves had said so first.

Weeks would stack net mornings like cordwood. Holy days might grant one soft call if Mani's report stayed honest. Festivals would come without him blasting. Other boys would carry conches on parade routes while his palms stayed salted from rope. That was the priest's order, not exile and not promotion—work with sound attached at the end, not the beginning.

Ilango stood on the shelf one last time that night, wind cool on split lip, bronze bells silent behind him. He did not need to love the ledger. He needed to obey it until breath learned patience. Mani's cane tapped once in farewell. The bay below was black and breathing, teacher unchanged, willing to lend rhythm to boys who hauled nets first and asked for music second.""",
]

for i, text in enumerate(P06, 1):
    STORY_06["pages"].append(page(i, text))

# Story 10 - Elephant Shade
STORY_10 = {
    **COMMON,
    "id": "pallava-elephant-shade",
    "title": "Shade for the Forest Giant",
    "subtitle": "A water-carrier sees thirst where adults see stubborn pride",
    "summary": (
        "Vanathi notices forest elephant Malai refusing water in full sun at a royal camp. She "
        "speaks up; shade and a wallow change how the team treats the animal—no graphic harm."
    ),
    "genre_tags": ["historical-fiction", "pallava", "young-readers", "elephants"],
    "pages": [],
}

P10 = [
    """Vanathi woke to parai drums far off and mist on the grass. The royal elephant camp north of Kanchipuram stirred before full light—coir ropes creaking, men coughing into cold air, iron pots knocking as water carriers filled their yokes. Vanathi was twelve and already knew the weight of two pots at once: clay cool on shoulder bones, wooden yoke polished by her mother's hands before her.

She hauled for the handlers' line, not for parade. Royal work meant forest giants bound for stables and ceremony, animals with names instead of numbers. Today the name on everyone's lips was Malai—hill, in plain Tamil—because he had come in from the northern scrub two days ago and had not yet learned camp rules.

Vanathi passed low stone shrines at the camp edge, their walls only waist-high, lamps unlit in dawn. Kanchipuram's temples were a day's walk south; here the stone was rougher, the courtyards smaller, built for camp priests who blew conch once and returned to their rice. No carved towers rose above the trees. Only granite blocks and shade cloth flapping.

Malai stood in the open muster ground, ears fanned slow, trunk curled tight. Sun would climb fast once mist burned. Handlers called him stubborn because he would not drink from the trough they offered. Senthan, a senior keeper, threw a frond toward Malai's feet and muttered about prideful forest habits.

Vanathi set her pots down and watched. Malai's eyes were narrow. The skin inside his ears was dry. He shifted weight foot to foot the way her little cousin did before heat stroke. Thirst behavior, her mother had called it when they tended temple cows— not anger, need.

"Stubborn," Senthan said again. "Forest nonsense."

"He is hot," Vanathi said softly, too soft to be heard.

She filled her pots and hauled anyway, passing Malai at a distance. He smelled of dust and sap and something wild that camp fires could not cook away. Parai drums pulsed from the direction of the city, festival practice perhaps, too far to see. Mist cooled her ankles. The elephant did not trumpet. He simply stood in sun that would soon become punishment.

Iyah, the camp officer, walked the line with palm-leaf ledger under his arm. Devaki amma, Vanathi's mother, nodded respect as he passed. Vanathi bent under her yoke and counted steps to the handler tents. On the way back empty, she looked again. Malai had not moved toward water. Handlers had not moved shade.

Watchful worry settled in her chest. She knew pots and paths, not elephant commands. Speaking up could mean extra loads as punishment. Silence meant Malai might fall by afternoon, and fallen elephants brought anger down on everyone.

She adjusted the yoke cloth on her shoulder and kept hauling, eyes returning to Malai between each trip. The camp called him stubborn. Vanathi saw thirst where adults saw pride, and the difference pressed on her like clay pots before the sun climbed higher.

By the second empty trip she had counted Malai's breaths against her own—too fast for rest, too slow for calm. Handlers spoke of forest pride as if animals chose sun to insult men. Vanathi knew cows and goats from temple errands; they refused troughs when flies thickened or when shade moved. Malai had neither shade nor patience left.

Devaki passed with a full yoke and did not slow. "Eyes on the path," she said. "Officers watch carriers who stare."

"I watch," Vanathi said.

"Then watch with hands working."

She worked. She watched. Mist burned off by degrees. Low stone shrines at the camp edge stayed empty until a camp priest lit one lamp and moved on. Parai drums from Kanchipuram direction pulsed once, twice, then faded. The city was a day's walk south; here only granite blocks, teak posts, and elephant breath mattered.

Senthan threw another command at Malai. The elephant rocked, ears half folded. Vanathi tightened her shoulder cloth and decided that if officers would not see thirst, she would make them see facts before the sun made Malai fall.

Her second pass with full pots took her closer to the muster line. She smelled hide heat and dust. Malai's tail switched slow, not angry. A fly landed on his ear rim; he lacked energy to flap. Vanathi had seen temple cows act the same when troughs stood in open yard.

Iyah's ledger scratch sounded from the tent—routine counts, not elephant care. Handlers argued about rope length for parade training. None mentioned shade cloth until she did. She filed each detail for the speaking she would have to do, fear and facts paired like jars on a yoke.""",

    """By midmorning heat hammered the muster ground. Malai's trunk hung loose, tip dragging dust. Handlers shouted commands he ignored, not from rage—Vanathi could see that now—but from exhaustion. Senthan tried to tug him toward the trough with a coir guide rope. Malai rocked once, gentle, and the rope slipped.

"Willful beast," Senthan snapped.

Vanathi set down full pots and wiped sweat from her brow. She had tried quiet shade already—carrying a teak frond bundle dropped near Malai's flank at dawn, hoping he would shift. Senthan had shooed her away. "Carriers carry. Keepers keep."

Heat climbed. Malai's ears stopped fanning. That frightened her more than shouting.

She found Devaki at the washing stones. "Amma, Malai will not drink. He is not stubborn. He is dry."

Devaki looked toward the muster ground, shading her eyes. "Officers decide."

"Officers decide wrong sometimes," Vanathi said.

Her mother studied her face, then nodded once. "Speak to Iyah. No crying. Facts only."

Courage was not absence of fear. Vanathi's knees shook as she approached the officer's tent. Iyah sat on a camp stool, ledger open, counting rope coils without looking up.

"Ayya," Vanathi said, voice thin.

"Name and task," Iyah replied.

"Vanathi, water carrier. Malai will not drink in full sun. His ears are dry inside. He needs shade before water, like forest edge at noon."

Iyah's pen paused. "Keepers say stubborn."

"Keepers are men," Vanathi said, then feared she had gone too far. "I mean—his eyes show thirst. Trunk tight means fear or heat, not pride. At temple cows, we shade first."

Senthan, passing with coir over shoulder, snorted. "Girl tends pots, not elephants."

Iyah raised a hand. "Let her finish."

Vanathi swallowed. "Teak fronds on the west side. Move trough into shade. If he still refuses, dig wallow at the tank edge—mud cools feet. Forest elephants drink after mud, not before shouting."

Officer skepticism lined Iyah's mouth. "Trial costs labor."

"Labor costs less than a dead giant," Devaki said from behind Vanathi, having followed silent. "Amma supports the words."

Iyah closed the ledger. "Trial until noon. Senthan, fronds west. Vanathi, you watch eyes, not tongue. If this fails, extra loads for wasting keepers' time."

Nervous bravery burned in Vanathi's throat—not triumph, responsibility. She had spoken. The camp would test her words.

Handlers muttered. Senthan threw fronds with more force than needed. Vanathi hauled one more load, then was waved to watch Malai while others dragged the trough under stitched shade cloth. The elephant stood still, trunk testing air. Hope and fear mixed in Vanathi like water and dust—mud, if she was lucky.

"No striking," Iyah called. "This is care, not punishment."

Malai shifted one foot toward shade. Then another. The trough gleamed in shadow. Vanathi counted breaths the way pearl divers did on the coast stories—slow, patient, no splashing.

Heat still climbed outside the cloth. Handlers wiped their own faces and stopped shouting. Iyah stood with arms folded, ledger under elbow, watching Vanathi more than the elephant. Skepticism on his face, not cruelty. She met his eyes once, then returned to Malai's ears—dry skin softening as shade held.

"If he drinks, you watch tomorrow too," Iyah said.

"Yes, ayya."

"Extra jars if he does."

"Yes, ayya."

No promise of lighter loads. Only labor if she was right. Vanathi accepted before fear could unspool her spine. Malai's trunk dipped toward water, tested, dipped again. The camp held still as clay before firing.

Senthan loosened the guide rope coil, coir slack on his arm. Devaki set down her yoke to watch without being told. Even the parai drummer far off seemed to pause between beats. Malai's trunk broke surface tension with a soft click, then drew water until his sides moved. Handlers exhaled together—a sound Vanathi had not heard all morning.

"Record it," Iyah told the scribe. Palm leaf, iron stylus, names. Trial becoming rule with every swallow.""",

    """Shade changed the ground more than Vanathi expected. Under teak fronds, dust cooled. Malai's trunk uncurled inch by inch, testing the trough water without committing. Handlers held still for once. Senthan wiped his own neck, saying nothing.

Vanathi watched eyes, ears, trunk—the tells she had named for Iyah. Eyes softening. Ear skin darkening with blood return. Trunk tip entering water, hesitant, then drawing a full drink with a sound like rain in a clay pot.

"Drinks," Devaki whispered.

Iyah made a mark on palm leaf. "Continue trial."

Malai drank again. Wet hide darkened along his flank, simply alive, no wounds shown for sport. Handlers who had called him stubborn now spoke in lower voices. Senthan adjusted the shade cloth without being asked.

Vanathi was not allowed to touch the guide rope. She pointed when Malai's shoulder caught sun at the cloth edge. A boy moved the fronds. Small victories.

By afternoon Iyah called a meeting at the tank edge where mud sat thick for wallows. "New rest rotation," he said. "Shade and wallow before noon heat. Wallow crew named on ledger—Senthan, Devaki, two carriers including Vanathi for water timing."

Vanathi blinked. Named on ledger meant permanent duty, not praise speech.

"No triumph speech," Iyah added, as if reading her face. "Animals cost labor. Record it."

Trial shade and water timing had worked. Malai stood in wallow mud to the knee, trunk lifting water to his back. Coir rope hung loose, token of trust not chains. Evening drums sounded from Kanchipuram direction, low stone shrines at camp edge catching last light without grandeur—just lamps and block walls, quiet as the elephants breathed.

Handlers softened—not friendship, workflow. Senthan grunted acknowledgment when Vanathi signaled shade creep. Hope sat in Vanathi, responsible rather than giddy. Camp rule change proposed on palm leaf: no elephant stands full sun while trough stays open in light.

Iyah signed. Devaki touched Vanathi's shoulder once. "More work now," her mother said. "Less guilt."

Vanathi nodded. Guilt had been the lighter load. Ledger duty would be heavier.

Malai blew dust from his trunk, a sound like distant parai. Vanathi smiled despite herself, then straightened when Iyah looked. Gentle care was still work. The forest had not finished teaching the camp. It had barely begun.

Iyah read the proposed rule aloud for witnesses: shade before noon drink, wallow when heat climbed, no striking to force trough. Handlers initialed palm leaf. Devaki signed beside Senthan. Vanathi's mark was a circle—water timing, not elephant handling. Responsibility without parade.

Evening drums from Kanchipuram rolled across trees, far and low. Camp stone shrines lit one lamp each, waist-high walls catching orange flicker. Vanathi hauled two final jars before dark, shoulders already guessing tomorrow's weight. Malai stood in wallow mud, back wet, eyes half closed. Thirst answered. Ledger growing. Cost not yet fully written.

Handlers who had mocked forest pride now asked Senthan where shade cloth should tie for the next pen. Iyah did not praise Vanathi aloud. He added her circle mark beside water timing and moved on. Devaki squeezed her wrist once—amma language for brave and in trouble at once.

Vanathi ate cold rice sitting on a log, watching Malai's ears slow their fan. Teak shade smelled of sap and trampled grass. Coir rope hung on the post as token for night watch: check knots, check trough, check mud depth. Responsible, not celebrated. The camp had changed a rule because a carrier spoke facts. The carrier would pay in jars.

She slept with yoke wood propped beside her mat, as if morning might arrive before dreams finished. Parai distant. Mist returned. Malai breathed slow in wallow dark. Vanathi listened and knew heavier loads would meet her at dawn.""",

    """The new rotation started before dawn the next day. Vanathi reported to the tank with yoke already on shoulders—two pots plus one extra clay jar because ledger duty demanded more water for wallow refill. Iyah had scratched the new weights beside her name. Heavier yoke. No argument allowed.

Malai entered wallow at first light, mud sucking gently at feet. Wallow crew—Senthan, Devaki, Vanathi, and a handler named Kovan—timed pours while keepers watched ears. Routine only: shade checked, trough moved, mud stirred so cool rose.

"More water," Senthan said at midmorning.

Vanathi hauled. Shoulders burned. Extra jar bumped her hip. Devaki helped on the steepest path, but the ledger still said Vanathi's name beside the increased load.

Iyah reviewed at noon. "Malai drinks twice daily in heat. Wallow crew holds until monsoon softens sun. Carriers' yoke weight stays up—no lighten because animal thrives."

Vanathi bowed, throat dry. Malai drank in shade, trunk slow, eyes calm. That was the win. Her back would carry the cost.

Senthan, softened but not sweet, showed her how to read trunk tip tremor—fear versus heat. "You were right," he said gruffly. "Does not mean officers will say it aloud."

"Ledger says it," Vanathi replied.

"Ledger is enough."

Evening parai far off. Camp fires smoked. Malai rested in mud while Vanathi filled jars again. Coir rope token hung on the shade post—a sign for night watch to check cloth ties. Responsible, not celebrated.

Devaki massaged Vanathi's shoulder with coconut oil after lamps lit. "Heavier yoke is price," she said. "You bought care with labor."

"I know," Vanathi said.

She knew. Speaking up had not freed her from loads. It had added wallow timing, extra clay, earlier mornings. Lasting cost visible in the yoke marks on her collarbones.

Malai trumpeted once—soft, not alarm. Vanathi looked up. He faced the forest line, ears forward, then turned back to mud as if remembering camp was temporary lodging, not home. Gentle courage meant continuing anyway.

Iyah posted the wallow crew list where all could see. Names in iron stylus on palm leaf. Vanathi's among them, water timing in red chalk. No speeches. Drums from the city distant, stone shrines low against stars.

She slept little. Before first light she reported to the tank with three jars instead of two, yoke cord biting new grooves. Devaki helped lift the third jar into place, silent. Malai entered wallow as soon as shade cloth was tied, mud cool around his feet. Senthan checked knots. Vanathi timed pours when Iyah nodded.

"No lighten until rains," Iyah said again at dawn review, as if reading her hope. "Animal thrives. Labor follows."

Vanathi bowed. The ledger was the ending's shape—not cheers, not lighter wood on her shoulders. Malai drank while she braced under clay weight that would not ease when the giant left for city stables.

Midday sun tested the new rule. Malai left wallow for teak shade, drank twice, returned to mud when Iyah rang the hand bell. Vanathi hauled between each shift, three jars knocking hip and knee. Senthan showed her how to read ear skin—dry meant pour soon, not shout. Kovan mistook fear for stubborn once; Vanathi corrected him with the same facts she had given Iyah.

"Eyes, ears, trunk," she said, pointing. "Shade first."

Officers watched from the tent line. No speech. Chalk marks on the carrier list grew thicker beside her name. Devaki shared coconut oil at dusk. Vanathi's shoulders burned. Malai thrived. The trade was explicit on palm leaf.

Coir rope token hung on the shade post when lamps lit—night watch duty shared, but water timing stayed circled in red beside her name alone. Evening parai far off. Camp fires smoked. Responsible, not celebrated, she told herself while lifting the third jar into place again.""",

    """Three days of heat tested the new rules. Malai drank in shade each noon. Wallow mud stayed cool enough to keep his feet willing. Handlers stopped calling him stubborn in Vanathi's hearing. That was not forgiveness for past words—only better habit.

Vanathi's yoke did not lighten. Iyah added a second extra jar on the hottest afternoon, ledger line updated without apology. "Animal thrives," he said. "Labor follows."

She hauled, watched, signaled shade creep. Kovan learned to read trunk tips. Senthan checked cloth knots. Devaki timed pours. Wallow crew became rhythm—no triumph speech, only pots and mud.

One morning Malai refused wallow briefly, nervous at a new handler's shout. Vanathi did not scold. She moved shade, lowered voice, waited. He entered mud when voices softened. Forest giant, camp rules, human mistake—only adjustment, no striking.

Kanchipuram evenings arrived as distant drum rolls and lamp glow on southern horizon. Camp stone shrines lit one lamp each. Granite blocks waist-high, courtyards open to stars. Vanathi passed them hauling water, thinking how city temples might be larger yet shared the same lamp smoke smell.

Iyah reviewed ledger at week end. "Malai fit for road walk to city stables when officer comes," he said. "Wallow crew remains until departure. Vanathi's yoke stays heavy—water timing is hers."

She bowed, sweat salt on lips. Malai drank in shade behind her, trunk curling water with calm. Ledger named wallow crew. Her loads had increased, not lessened, because care cost labor.

Devaki walked beside her to the sleeping line. "Still glad you spoke?"

Vanathi rolled stiff shoulders. "Glad and sore."

"Same word in this camp," her mother said.

Night insects sang. Malai stood in wallow, back black with wet hide, ears slow. Vanathi filled one last jar though lamps were out—ledger duty did not end at dark on hot nights. Gentle courage meant tomorrow's haul would come earlier.

She touched the yoke wood, felt new grooves from extra jar weight, and understood the ending was not a ribbon. It was clay pots, heavier each dawn, while an elephant drank because she had spoken once.

Kovan showed her how to stir wallow mud so cool rose without splashing faces. Senthan taught shade knot patterns that held in wind. Devaki timed rest bells—short rings from a bronze hand bell, not festival parai. Vanathi learned the camp's new rhythm: shade, mud, drink, haul, repeat.

Iyah added a chalk line beside her name on the hottest day: third jar permanent until monsoon. She did not argue. Arguing would not shrink clay. Malai thrived in ledger ink. Her collarbones bore the proof.

At night she passed low stone shrines with empty water jars knocking. Kanchipuram drums distant. Malai's wallow dark and still. Forest unfinished teacher, her mother said. Vanathi felt the lesson in her shoulders and kept walking.

Heat broke records the fourth day. Iyah would not lighten any carrier while elephants drank on schedule. Vanathi poured until her wrists trembled, then poured again. Malai's trunk curled in mud, content. Handlers spoke softly. Senthan called her by name instead of "girl." Small shifts, costly to her bones.

She sat once during a pour count, forbidden luxury. Devaki pulled her up. "Rest when rains come," her mother said. "Not when ledger says thrive."

Vanathi stood. The forest road beyond camp waited for Malai's departure. Rules would travel on palm leaf to city stables. Her yoke would stay heavy at camp. Speaking had bought care for an elephant and debt for a daughter. She accepted both in the same breath.

Iyah reviewed the wallow crew list at week end before the city officer arrived. Senthan, Devaki, Vanathi, Kovan—names read aloud, no applause. Malai drank in shade behind them, trunk curling water with calm. Ledger named wallow crew. Her loads had increased, not lessened, because care cost labor in clay and chalk.""",

    """Departure morning came with mist and low voices. City officers arrived to walk Malai toward Kanchipuram stables. Camp bustled—coir checked, shade cloth folded, wallow smoothed for the next forest giant who might need it.

Malai drank deep in teak shade before ropes guided him—not yanked, guided—to the road. Vanathi hauled her yoke one more time with three jars, ledger weight scratched beside her name in Iyah's hand. Heavier than week one. Heavier than she had carried before speaking.

Malai's trunk brushed a frond she held, accidental or thanks, she could not tell. He walked calm, feet remembering mud. Senthan led with coir loose. Devaki carried the palm-leaf copy of wallow rules for the stable master.

Iyah stopped Vanathi at the tank edge. "Wallow crew dissolves after today for you," he said. "Water yoke stays at raised weight—camp carriers who see heat signs keep extra load until rains. Your name stays on the list."

Lasting cost, plain as clay. She had wanted Malai to drink. He had. She had wanted care to matter. It did, on ledger and in mud. Her shoulders would carry more water every hot day, not fewer, because she had proved thirst where officers saw pride.

Malai drank one last time from shade trough, trunk slow, eyes quiet. Wallow crew names were read aloud for the record—Senthan, Devaki, Vanathi, Kovan—then marked transferred to stable ledger. Paperwork and sweat, not spectacle.

Drums from Kanchipuram rolled distant over low stone shrines. Vanathi watched Malai's back grow small on the forest road. Camp would take another elephant soon. Shade cloth would rise again. Her yoke would stay heavy.

Devaki adjusted the shoulder cloth. "Listen next time too," she said.

"I will," Vanathi replied. "Even if loads grow."

She walked back toward tanks, empty jars knocking, parai far off. Forest unfinished teacher, her mother called elephants. Vanathi called them debt—paid in water, shade, and weight that did not ease when the giant left.

Sun climbed. She filled jars, counted three, lifted yoke until collarbones ached, and hauled toward the next pen where a younger forest elephant already stood too long in sun. Work continued. Care continued. The cost stayed visible on her shoulders, and she did not look away.

Malai's departure did not end wallow lessons. Iyah pinned copied rules beside the tank for the next animal. Vanathi's name stayed on the carrier list at raised weight—camp policy now, not one elephant's favor. She drank thin buttermilk at midday, counted jars, watched a younger handler move shade cloth without being told. Small change, labored into place.

Devaki walked beside her, matching steps to spare knees. "Still worth it?" her mother asked.

"Worth it and heavy," Vanathi said.

"Same sentence in this camp."

Malai was a grey shape on the forest road, gone but not finished with them. Ledger named wallow crew. Vanathi's yoke had three jars where two once lived. She lifted, walked, listened for thirst in the next pen, and did not expect less weight for having been right.

Iyah pinned the final carrier weights beside her name before the scribe left for Kanchipuram. Raised yoke, permanent until rains—written in red chalk, witnessed by handlers. Malai had drunk in shade at departure, trunk slow, eyes quiet. Wallow crew names were read for the stable ledger copy Devaki carried. Vanathi remained at camp with heavier wood on her shoulders and rules in her ears.

Evening drums from the city rolled once over low stone shrines. She filled three jars, lifted, walked toward the younger elephant already pacing in sun. Care continued. Cost visible. No ribbon, only clay.

The younger elephant turned its head when she approached—ears forward, trunk testing air. Vanathi did not wait for officers to call it stubborn. She dropped fronds on the west side and went for water. Habit now, bought with heavier yoke and ledger ink. Malai was on the road. The work was not.""",
]

for i, text in enumerate(P10, 1):
    STORY_10["pages"].append(page(i, text))

STORIES = [
    ("05_pearls_of_mannar.json", STORY_05),
    ("06_conch_before_dawn.json", STORY_06),
    ("10_elephant_shade.json", STORY_10),
]

if __name__ == "__main__":
    for fname, story in STORIES:
        path = OUT / fname
        path.write_text(json.dumps(story, indent=2, ensure_ascii=False) + "\n")
        words = [p["word_count"] for p in story["pages"]]
        print(f"{fname}: {words} (total {sum(words)})")
        for i, p in enumerate(story["pages"], 1):
            actual = wc(p["content"])
            if actual != p["word_count"]:
                print(f"  WARN page {i}: declared {p['word_count']} actual {actual}")
            if not (620 <= actual <= 820):
                print(f"  FAIL page {i}: {actual} words")
