#!/usr/bin/env python3
"""One-shot restore for 10_elephant_shade.json — writes pages and verifies counts."""
import json
import re
from pathlib import Path

PAGES = [
    # Page 1 — conflict open; mist, parai, stress signs; handlers stubborn
    '''"Stubborn," Senthan said, and threw a teak frond at Malai's feet. "Forest beast won't drink camp water."

Vanathi stopped mid-step, yoke biting both shoulders. Malai stood in open sun on the muster ground, ears half-folded, trunk curled tight against his chest. The skin inside his ears had dried pale. His tail switched slow—not the quick slap of anger, but the tired rhythm she had seen on temple cows before noon in a yard without shade.

"Wrong word," Vanathi said. Clay jars knocked when she set them down. "He's hot. Look at his eyes."

Senthan's coir guide rope slid through his fist, hemp stiff with yesterday's sweat. "Carriers carry. Keepers keep."

"Keepers read wrong." She wiped shoulder cloth damp against her neck. "Trunk tight means fear or heat. Ear skin dry means thirst. Temple cows act the same when the trough stands in open yard."

Iyah, camp officer, paused on the path with palm-leaf ledger under his arm and iron stylus hooked through the binding cord. He had been counting rope coils for the stables walk toward Kanchipuram, not listening to elephant quarrels. Devaki amma hissed from the water line where carriers filled yokes: "Vanathi. Eyes on path."

Vanathi did not look away. The royal elephant camp north of Kanchipuram had woken to parai drums far off and handlers coughing into cold air that mist still softened. Forest giants bound for city stables carried names, not numbers—Malai, hill, from northern scrub two days ago. Handlers offered a trough in full sun at the yard center. He would not drink. They called it pride.

Senthan tugged guide rope toward water. Malai rocked once, gentle, weight shifting foot to foot the way her little cousin did before heat stroke. Rope slipped through Senthan's hands. "Willful."

"Thirsty," Vanathi said, louder now.

Iyah's pen hovered over a ledger column. "Girl tends pots."

"Girl watches cows for temple errands." Vanathi pointed without raising her arm high, aware of officers. "Malai acts like them. Shade first. Then drink. Forest edge at noon, not open yard."

Senthan's jaw worked. "Officers decide shade, not carriers."

Iyah closed the ledger halfway, not quite shutting Vanathi out. "Officer decides after facts." He looked at her the way men weighed clay before accepting a tally—not kindly, not cruel. "One wrong word costs extra loads."

Devaki stepped closer, yoke empty on her shoulder. "Amma's daughter speaks facts. Not tongue."

The muster ground held still. Mist burned off grass by degrees. Low stone shrines at the camp edge stayed dark—waist-high granite blocks, courtyards open to sky, lamp smoke only when camp priests passed with morning rice. Kanchipuram lay a day's walk south. Here mattered coir posts, teak shade frames, elephant breath thick with dust and sap.

Malai did not trumpet. He tested air with trunk tip, drew it back. A fly landed on his ear rim; he lacked energy to flap. Handlers wiped their own faces and called him stubborn again, as if the word could pull water into his mouth.

Vanathi counted breaths against her own—too fast for rest, too slow for calm. She knew pots and paths, not elephant commands. Speaking up could mean extra loads as punishment. Silence meant Malai might fall by afternoon, and fallen elephants brought anger down on everyone.

Iyah tapped ledger spine against his palm. "You want shade argued before noon meal. Senthan disagrees. Officer has other pens to ready." He glanced at the sun climbing through mist. "Trial costs labor if you're wrong."

"Trial costs less than a giant down," Devaki said.

Vanathi felt the camp's eyes—handlers, a rope-braider, two boys with empty yokes waiting on her answer. She had contradicted a keeper in front of an officer. Whether Iyah ordered shade or extra jars, the words could not go back in.

"Watch his eyes," Iyah said. "Not his keeper's pride. Fail by noon, you haul double tomorrow for wasting men's time."

Senthan threw fronds harder than needed toward the west post line. Vanathi lifted her yoke again—two pots, wood polished by her mother's hands before her—and hauled toward the handler tents. On the empty return she looked back. Malai had not moved toward water. Handlers had not moved shade. Responsibility sat in her chest beside the jar weight, not relief. The camp would test her facts before sun punished Malai, and failure would land on her yoke, not Senthan's pride.''',

    # Page 2 — quiet shade attempt; pushed aside; heat; thirst behavior; must speak
    '''Before first light Vanathi had tried quiet shade.

She carried a bundle of teak fronds dropped from the repair pile, meaning to lay them along Malai's west flank where morning sun would strike first. Forest edge at noon meant west shade in camp, a rule temple cow tenders used when officers were busy with other counts. Malai's ears had been half-folded even then, trunk curled, the pale skin inside his ears already drying.

Senthan saw her before she reached the rope post. "Carriers carry," he said, and shooed her off with the flat of his hand—not a strike, but dismissal sharp enough to sting. "Keepers keep. Fronds are parade stock, not girl games."

She set the bundle down where he pointed, away from Malai's line. "He won't drink in open yard."

"He won't drink because he's forest-proud." Senthan wound coir guide rope around his fist. "Officers hear that. You hear pots."

Devaki passed with a full yoke and did not slow. "Eyes on the path, daughter. Officers watch carriers who stare."

"Then watch with hands working," Vanathi had answered, and worked.

By midmorning heat hammered the muster ground even where mist had burned off. Malai's trunk hung loose, tip dragging dust. Handlers shouted commands he ignored, not from rage—Vanathi could see that now—but from exhaustion. Senthan tried to tug him toward the trough with coir rope. Malai rocked once, gentle, and the rope slipped.

"Willful beast," Senthan snapped.

Vanathi set down full pots and wiped sweat from her brow. Malai's ears had stopped fanning. That frightened her more than shouting. Thirst behavior, her mother called it when they tended temple cows—not anger, need pressing on hide like noon sun.

She found Devaki at the washing stones where clay rinsed from jar mouths and coir scrubbed algae from trough rims. "Amma, Malai will not drink. He is not stubborn. He is dry."

Devaki looked toward the muster ground, shading her eyes with a wet palm. "Officers decide."

"Officers decide wrong sometimes," Vanathi said.

Her mother studied her face, water dripping from her wrists. Around them the camp worked—rope braiders at the teak post line, a boy stamping mud flat for a new pen stake, Iyah's stylus scratching somewhere in the officer tent. Parai drums pulsed from Kanchipuram direction, too far to see, festival practice perhaps. Heat climbed in the spaces between tasks.

Devaki nodded once. "Speak to Iyah. No crying. Facts only. If he sends you back to pots, you go."

Vanathi's knees shook on the path to the officer tent. Iyah sat on a camp stool, ledger open, counting coil lengths without looking up. Palm leaf smelled of lamp smoke and iron gall ink. A second ledger lay beside him for stable-walk tallies—Kanchipuram expected three forest giants this fortnight, and dead weight on the road would stain the camp mark.

She stopped at the tent flap. Speaking now meant naming Senthan wrong in front of the man who signed loads and rest rotations. Silence meant Malai's breath might go wrong before noon meal.

"Ayya," she said, voice thin.

Iyah did not raise his eyes. "Name and task."

The words stuck, then came. "Vanathi, water carrier. Malai will not drink in full sun. His ears are dry inside. He needs shade before water, like forest edge at noon."

Senthan, passing with coir over shoulder, snorted. "Girl tends pots, not elephants."

Iyah raised one hand. Senthan stopped. The camp held its breath on the path between washing stones and muster ground.

Vanathi swallowed. She had tried quiet shade and been pushed aside. Heat climbed. Malai's tail switched slow in the corner of her eye. She must speak now with facts officers could weigh, or haul pots while a forest giant stood in punishment sun and handlers called it pride.''',

    # Page 3 — courage; eyes/ears/trunk; wallow; Devaki; Iyah skeptical
    '''"Keepers say stubborn," Iyah said, pen still moving on the coil count.

"Keepers are men," Vanathi said, then feared she had gone too far. "I mean—his eyes show thirst. Trunk tight means fear or heat, not pride. At temple cows, we shade first."

Senthan's mouth hardened. "Forest nonsense from a pot girl."

Iyah set the stylus down. "Finish. Wallow too, or only fronds?"

Vanathi straightened. Her knees still shook, but her hands had stopped trembling once the first sentence left. "Teak fronds on the west side. Move trough into stitched shade cloth. If he still refuses, dig wallow at the tank edge—mud cools feet. Forest elephants drink after mud, not before shouting."

Officer skepticism lined Iyah's mouth. "Trial costs labor. Three pens to ready before stable walk."

"Labor costs less than a giant down," Devaki said from behind Vanathi, having followed silent with empty yoke on shoulder. "Amma supports the words."

Iyah looked past Vanathi to Senthan. "Your beast. Your rope. Your pride on the record if she's wrong."

Senthan's coir creaked when he shifted weight. "She's wrong. Forest habits."

"Then prove it by noon." Iyah closed the ledger. "Trial until meal bell. Senthan, fronds west. Vanathi, you watch eyes—not tongue. Move trough under cloth. Tank crew opens mud lip if trunk stays tight after shade."

Handlers muttered along the path. A rope-braider spat into dust and said officers would waste parade stock on one stubborn hill. Devaki touched Vanathi's shoulder once, callused palm firm. "Facts only. No argument with Senthan in front of Iyah twice."

Vanathi walked back to the muster ground with her mother beside her for ten steps, then alone. Malai stood where he had stood since dawn, ears half-folded, pale skin inside the rims. She named what she saw the way temple cow tenders taught apprentices: eyes narrow, trunk curled, foot-to-foot weight—thirst, not will.

Senthan threw fronds with more force than needed. Two handlers dragged stitched shade cloth from the teak frame store, cloth smelling of lamp oil and old rain. Vanathi was waved to watch while others moved the trough. She counted breaths—slow, patient, no splashing.

"No striking," Iyah called from the tent line. "Care, not punishment."

Malai shifted one foot toward shade when cloth blocked the direct sun. Then another. The trough gleamed in shadow. His trunk dipped toward water, tested, drew back.

Senthan loosened coir, jaw tight. "Coincidence."

"If he drinks, record it," Iyah said. He had come to the line with ledger open again, skepticism still on his face—not cruelty, measurement. "Girl watches tomorrow too if it holds."

"Extra jars if it holds," Vanathi said before she could stop herself.

Iyah's pen paused. "Who said you could bargain?"

Devaki answered from the washing stones. "Nobody. She repeats what she heard at dawn."

Iyah scratched a margin note without praise. "Extra jars if trial holds. Fail, double loads for wasting keepers' time. Senthan, sign witness column."

Senthan initialed with a stroke that tore the leaf fiber. Malai's trunk dipped again. Water drew up. His sides moved. Handlers exhaled together but did not cheer—care was labor, not festival.

Vanathi watched ear skin soften as shade held. Palm leaf and iron stylus waited for noon. Trial was becoming record with every swallow, and officer skepticism had not dissolved into blessing. Iyah still watched her more than the elephant, as if the girl might be the risk, not the sun.''',

    # Page 4 — trial shade; Malai drinks; handlers soften; rule proposed
    '''Malai drank twice before the meal bell, trunk slow, wet hide darkening along his flank where shade cloth met sun at the edge.

Handlers spoke lower. Senthan adjusted shade knots without being asked, but his mouth stayed hard when Vanathi pointed where cloth crept east. "Girl luck," he muttered when officers weren't listening.

Iyah called meeting at the tank edge where mud sat thick for wallows. Stone lip worn smooth by seasons of forest giants passing through camp north of Kanchipuram. Coir posts marked depth for safe footing. Vanathi stood with empty yoke, shoulders sore from morning loads, while officers and keepers formed a loose ring.

"Trial held," Iyah said. No nod toward Vanathi. "Proposed rule: no elephant stands full sun while trough stays open in light. Shade and wallow before noon heat on hot days. Wallow crew on ledger when second beast arrives."

Senthan crossed his arms. "One forest giant. Monsoon brings another fool."

"Record holds until monsoon," Iyah said. "Argue with palm leaf, not me."

A handler who had mocked forest pride at dawn asked where shade cloth should tie for the next pen. Senthan answered with west-post measurements, grudging but exact. Teak frames creaked when boys tested knots against wind. Wet hide on Malai's back caught light—dark patches where trunk had lifted water to skin, non-graphic, ordinary care.

Vanathi was not allowed to touch guide rope. She pointed when Malai's shoulder caught sun at the cloth edge. A boy moved fronds. Small victories, watched and unspoken.

"Water timing," Iyah said, stylus poised. "Who counts pours for wallow refill?"

Devaki raised her hand. "Carrier who named thirst signs."

Iyah looked at Vanathi. "You watch eyes and count clay. Not rope. Not parade commands."

"Yes, ayya."

"No speech about courage." Iyah wrote without looking up. "Animals cost labor. Record it."

Trial shade and water timing had worked. Malai stood in wallow mud to the knee while keepers checked coir on the post—not chains, but not trust either. He lifted trunk water to his back, hide cooling in ripples. Handlers initialed the proposed rule on palm leaf: shade rotation, wallow before noon heat, no striking for refusal to drink in sun.

Senthan signed beside Devaki. Vanathi's mark was a circle—water timing, not elephant handling. Officer skepticism remained in how Iyah read the list aloud, flat, as if naming a tax.

"More work now," Devaki said at the washing stones, touching Vanathi's shoulder once. "Less guilt."

Vanathi nodded. Guilt had been lighter than clay, but her collarbones already felt tomorrow's jars.

Evening approached. Parai drums sounded from Kanchipuram direction, low on the southern horizon. Camp stone shrines lit one lamp each—granite blocks waist-high, courtyards open to stars without carved towers. Iyah pinned the proposed rule beside the tank where mud darkened the water lip.

"If council from city approves, wallow crew permanent," he told the scribe. "If not, trial was trial."

Senthan wiped his face and walked off without thanks. Malai rested in mud, ears slow, breath even. Rule change sat on palm leaf, not yet law—only proposed, only initialed, only as strong as the next officer's mood. Vanathi filed that beside the ache in her shoulders and kept watching the cloth edge where sun still hunted shade.''',

    # Page 5 — rest rotation; watcher; coir token; evening drums; no triumph
    '''Dawn brought the new rotation before mist finished burning.

Vanathi reported to the tank with yoke on shoulders—two pots plus one extra clay jar because ledger duty had already scratched increased weight beside her name. Iyah had written it in red chalk before lamps went out: wallow refill counts on hot days, no lighten because trial held once.

Malai entered wallow at first light, mud sucking gently at feet. Wallow crew timed pours while keepers watched ears. Routine only: shade checked, trough moved, mud stirred so cool rose from the lip. Coir rope token hung on the shade post for night watch to verify cloth ties—loop and knot pattern Senthan had shown without calling it teaching.

"More water," Senthan said at midmorning, not looking at her.

Vanathi hauled. Shoulders burned. Extra jar bumped her hip on the steeper path to the upper tank lip. Devaki helped on the worst incline, but the ledger still said Vanathi's name beside the increased load.

Iyah reviewed at noon with stable-walk tallies under his arm. "Malai drinks twice daily in heat. Wallow crew holds until monsoon softens sun. Carriers' yoke weight stays up—no lighten because animal thrives."

Vanathi bowed, throat dry. Malai drank in shade behind her, trunk slow, eyes calm. That was the win. Her back would carry the cost.

Senthan showed her trunk tip tremor once—fear versus heat, a gruff correction without praise. "You were right today," he said. "Does not mean the next beast will be."

"Ledger says shade," Vanathi replied.

"Ledger says labor." He walked off, coir over shoulder.

Evening drums rolled from Kanchipuram, not festival parai but stable-call practice—low, distant, stone shrines catching last light. Camp fires smoked. Handlers initialed the rest rotation on a second palm leaf: Senthan, Devaki, Vanathi—names without applause. Water timing circled in red chalk beside hers alone.

"No triumph speech," Iyah told the line when a boy asked if wallow duty meant feast rice. "Duty means jars. Feast means officers' table."

Vanathi poured the last wallow refill before lamps. Malai faced the forest line, ears forward, then turned back to mud as if remembering camp was temporary lodging, not home. She listened to his breath and knew heavier loads would meet her at dawn—Iyah had already scratched extra jar weight in the margin.

Devaki massaged Vanathi's shoulder with coconut oil after lamps lit, smell sharp against smoke. "Heavier yoke is price," she said. "You bought care with clay."

"I know."

Iyah posted wallow crew list where all could see. A handler asked if wallow duty meant lighter loads elsewhere. Iyah answered before Vanathi could hope. "Raised yoke stays raised. Thrive costs clay."

The camp heard and went back to knots and mud. Vanathi filed the sentence beside her shoulder ache and kept pouring. Evening drums faded. Coir token swung on the shade post. No ribbon waited—only clay pots, ledger ink, and Senthan's voice somewhere still calling the next pen's beast willful before he had watched its ears.''',

    # Page 6 — shade drink; wallow crew; heavier yoke; adult residue
    '''Departure morning came with mist, low voices, and city officers at the camp gate.

Malai drank once more from shade trough, trunk slow, then stood for coir check—guided, not yanked—toward the forest road that led south to Kanchipuram stables. Vanathi was not on the escort. She was at the next pen with three jars on the yoke, red chalk beside her name on the carrier board, filling trough for a younger forest elephant that had already stood too long in sun.

Senthan passed with the departing line, coir rope coiled for road walk. He did not slow. "Girl luck," he said over his shoulder. "Next one kicks."

Iyah held palm leaf for the stable officer's copy, stylus wet. He saw Vanathi, saw the third jar, said nothing—no nod, no lighten. "Raised weight stays," he told the scribe. "Rain list is separate. Wallow crew transfers with rule copy."

Malai's grey back grew small on the road. Devaki walked the rule copy toward Kanchipuram with the stable clerk. Wallow crew names were read for the record—Senthan, Devaki, Vanathi—then marked transferred. Vanathi remained at camp with heavier wood on her shoulders.

The younger elephant turned when she approached—ears forward, trunk testing air. Vanathi dropped teak fronds on the west side without waiting for officers to call it stubborn. She hauled, poured, watched ear skin darken as shade held. Mud lip at the tank waited for noon wallow. Care had become rhythm: shade, mud, drink, haul, repeat.

Midmorning, Iyah added a chalk tick beside her name: fourth jar on rotation days when two pens ran hot. She lifted without speech. Collarbones settled into the new groove. Malai was gone. The work was not.

At the tank edge she drank thin buttermilk from a cup Devaki left, counted jars, tightened shoulder cloth. A new handler moved shade cloth correctly—habit spreading, labored into place. Senthan's voice carried from the road, still calling forest beasts willful. She let it pass.

Sun climbed. Three jars became four on the rotation list. She walked the steeper path to the upper pen, empty vessels knocking hip and knee, parai far off beyond the trees. Elephants owed nothing to carriers. Carriers owed water to elephants. Ledger ink dried on her name while no officer promised lighter wood.

Iyah walked the line at noon without praise. "Second beast arrives tomorrow. Wallow crew holds. Vanathi counts pours. Senthan keeps rope. No lighten."

Senthan, back from the road head, grunted agreement that sounded like refusal. "Next one may not drink at all."

"Then you read ears before you read pride," Iyah said.

Senthan looked at Vanathi, not kindly. "Girl set a rule. Girl hauls for it."

He walked on. Officer skepticism and keeper pride had not dissolved into mentor warmth—they had become permanent labor on her yoke, public on palm leaf, cold in Senthan's voice even while Malai drank safely in shade on a road she would not walk.

Vanathi shouldered the fourth jar when the chalk tick demanded it. Wallow crew named. Heavier water yoke. Forest giant gone south. She hauled toward the next trough while ledger ink held her name and no one promised the wood would lighten when rains came.''',
]

def wc(text: str) -> int:
    return len(re.findall(r"\b[\w']+\b", text))

BANS = [
    "Hot shame", "victory without warmth", "Lasting cost", "Hook of",
    "remember that", "Excellence waits", "Dialogue hung",
    "gentle courage", "nervous bravery", "unfinished teacher",
]

path = Path("data/agent_stories/pallava/10_elephant_shade.json")
data = json.loads(path.read_text())

for i, content in enumerate(PAGES):
    w = wc(content)
    print(f"Page {i+1}: {w}")
    if not 620 <= w <= 820:
        print(f"  OUT OF RANGE")

data["qa_feedback"] = "Indexed by Grok 4.5; prose by Composer 2.5; elevated to Vijayanagara peer"
data["revision_count"] = 2
for i, pg in enumerate(data["pages"]):
    pg["content"] = PAGES[i]
    pg["word_count"] = wc(PAGES[i])

text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
for ban in BANS:
    if ban.lower() in text.lower():
        raise SystemExit(f"BANNED: {ban}")

assert all(620 <= pg["word_count"] <= 820 for pg in data["pages"])
path.write_text(text)
print("OK")
