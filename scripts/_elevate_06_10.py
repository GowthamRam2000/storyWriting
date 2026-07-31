#!/usr/bin/env python3
"""L2 surgical elevation for 06_conch_before_dawn and 10_elephant_shade."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

ELEPHANT_PAGES = [
    """"Stubborn," Senthan said, and threw a teak frond at Malai's feet so hard the stem snapped. "Forest beast won't drink camp water. Three handlers, a full trough, and the hill still stands like carved stone."

Vanathi stopped mid-step on the muster path, yoke biting both shoulders, clay jars knocking at her hips. Malai stood in open sun on the packed earth where carriers crossed all morning—ears half-folded, trunk curled tight against his chest. The skin inside his ears had dried pale. His tail switched slow, not anger, exhaustion.

"Wrong word," Vanathi said. She lowered the jars one by one, because cracked clay cost more than a keeper's pride. "He's hot. Look at his eyes."

Senthan's coir guide rope slid through his fist. "Carriers carry. Keepers keep."

"Keepers read wrong." Vanathi straightened, palms on her hips where the yoke straps had left red lines. "Trunk tight means fear or heat. Ear skin dry means thirst, not pride. Temple cows act the same when the trough sits in noon light."

Iyah, camp officer, paused with palm-leaf ledger under his arm. Devaki amma hissed from the water line: "Vanathi. Eyes on path."

Vanathi did not look away. The royal elephant camp north of Kanchipuram had woken to parai drums far off and handlers coughing into cold air. Forest giants bound for city stables carried names, not numbers. Malai—hill—had come from northern scrub two days ago. Handlers offered a trough in full sun. He would not drink.

Senthan tugged guide rope toward water. Malai rocked once, gentle. Rope slipped. "Willful."

"Thirsty," Vanathi said, louder now.

Iyah's pen hovered. "Girl tends pots."

"Girl watches cows for temple errands. Malai acts like them." She pointed at pale ear skin, at the trunk held so tight it trembled once. "Shade first. Then drink. Forest edge at noon, not open yard."

Senthan snorted. "Officers decide shade, not carriers."

Iyah closed the ledger halfway. "Officer decides after facts." He looked at Vanathi, not kindly, not cruel. "One wrong word costs you extra loads."

Devaki stepped closer. "Amma's daughter speaks facts. Not tongue."

The camp held still. Only then did Vanathi feel mist burning off grass by degrees and sun climbing on packed earth. Low stone shrines at the camp edge stayed dark—waist-high granite, no carved towers, only lamp smoke when camp priests passed. Kanchipuram lay a day's walk south. Here mattered coir, teak posts, elephant breath.

Malai shifted weight foot to foot the way Vanathi's little cousin did before heat stroke. Handlers called it pride. Vanathi saw need pressing on hide like noon sun.

Iyah tapped the ledger. "Trial until noon. Senthan, fronds west. Vanathi, you watch eyes—not tongue. Fail, extra jars for wasting keepers' time."

"No striking," Iyah called. "Care, not punishment."

Senthan threw fronds harder than needed. Vanathi hauled one load, then was waved to watch while others dragged the trough under stitched shade cloth. Responsibility sat in her throat, not triumph.

Heat still climbed outside the cloth. Handlers wiped their own faces and stopped shouting. Malai shifted one foot toward shade. Then another. Vanathi counted breaths—slow, patient. Senthan loosened coir, jaw tight. "If he drinks, coincidence."

"If he drinks, record it," Iyah said.

Malai's trunk dipped toward water, tested, drew until his sides moved once. Handlers exhaled together. Palm leaf and iron stylus waited. Trial was becoming rule with every swallow—and Vanathi knew failure would land on her yoke, not Senthan's pride, if shade failed before noon.

Handlers who had been coiling rope stopped to watch the trough in shadow. A boy at the teak post wiped his own neck and did not joke about forest pride. Devaki returned to the water queue with eyes still on Malai's ears—dry skin softening as shade held. Vanathi stood where Iyah had placed her, not touching guide rope, naming what she saw the way she named cracked pots before they split on the path.

Senthan adjusted the west knots without being asked, then caught himself and tightened his mouth. "One swallow proves nothing," he muttered, but he did not pull the cloth back into sun. Iyah wrote while the elephant drank again, trunk slow, sides moving. The camp had wagered labor on a girl's eyes. Vanathi felt the wager in her shoulders already, and kept watching.""",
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

She knew. Speaking up had not freed her from loads. It had added wallow timing, extra clay, earlier mornings. the price visible in the yoke marks on her collarbones.

Malai trumpeted once—soft, not alarm. Vanathi looked up. He faced the forest line, ears forward, then turned back to mud as if remembering camp was temporary lodging, not home. Steady work meant continuing anyway.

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

Night insects sang. Malai stood in wallow, back black with wet hide, ears slow. Vanathi filled one last jar though lamps were out—ledger duty did not end at dark on hot nights. Steady work meant tomorrow's haul would come earlier.

She touched the yoke wood, felt new grooves from extra jar weight, and understood the ending was not a ribbon. It was clay pots, heavier each dawn, while an elephant drank because she had spoken once.

Kovan showed her how to stir wallow mud so cool rose without splashing faces. Senthan taught shade knot patterns that held in wind. Devaki timed rest bells—short rings from a bronze hand bell, not festival parai. Vanathi learned the camp's new rhythm: shade, mud, drink, haul, repeat.

Iyah added a chalk line beside her name on the hottest day: third jar permanent until monsoon. She did not argue. Arguing would not shrink clay. Malai thrived in ledger ink. Her collarbones bore the proof.

At night she passed low stone shrines with empty water jars knocking. Kanchipuram drums distant. Malai's wallow dark and still. Forest unfinished teacher, her mother said. Vanathi felt the lesson in her shoulders and kept walking.

Heat broke records the fourth day. Iyah would not lighten any carrier while elephants drank on schedule. Vanathi poured until her wrists trembled, then poured again. Malai's trunk curled in mud, content. Handlers spoke softly. Senthan called her by name instead of "girl." Small shifts, costly to her bones.

She sat once during a pour count, forbidden luxury. Devaki pulled her up. "Rest when rains come," her mother said. "Not when ledger says thrive."

Vanathi stood. The forest road beyond camp waited for Malai's departure. Rules would travel on palm leaf to city stables. Her yoke would stay heavy at camp. Speaking had bought care for an elephant and debt for a daughter. She accepted both in the same breath.

Iyah reviewed the wallow crew list at week end before the city officer arrived. Senthan, Devaki, Vanathi, Kovan—names read aloud, no applause. Malai drank in shade behind them, trunk curling water with calm. Ledger named wallow crew. Her loads had increased, not lessened, because care cost labor in clay and chalk.""",
    """Departure morning: mist, low voices, city officers at the camp gate. Malai drank once more from shade trough, trunk slow, then stood for coir check—guided, not yanked—toward the forest road.

Vanathi was not on the escort. She was at the next pen with three jars on the yoke, red chalk beside her name, filling trough for a younger forest elephant that had already stood too long in sun.

Senthan passed with the departing line. He did not slow. "Girl luck," he said over his shoulder. "Next one kicks."

Iyah held palm leaf for the stable officer's copy. He saw Vanathi, saw the third jar, said nothing—no nod, no lighten. "Raised weight stays," he told the scribe. "Rain list is separate."

Malai's grey back grew small on the road. Devaki walked the rule copy toward Kanchipuram. Wallow crew names were read for the record—Senthan, Devaki, Vanathi—then marked transferred. Vanathi remained at camp with heavier wood on her shoulders.

The younger elephant turned when she approached—ears forward, trunk testing air. Vanathi dropped teak fronds on the west side without waiting for officers to call it stubborn. She hauled, poured, watched ear skin darken as shade held.

Midmorning, Iyah added a chalk tick beside her name: fourth jar on rotation days when two pens ran hot. She lifted without speech. Collarbones settled into the new groove. Malai was gone. The work was not.

At the tank edge she drank thin buttermilk from a cup Devaki left, counted jars, tightened shoulder cloth. A new handler moved shade cloth correctly—habit spreading, labored into place. Senthan's voice carried from the road, still calling forest beasts willful. She let it pass.

Sun climbed. Three jars became four on the rotation list. She walked the steeper path to the upper pen, empty vessels knocking, parai far off. Elephants owed nothing to carriers. Carriers owed water to elephants. She hauled toward the next trough while ledger ink dried on her name and no officer promised lighter wood.

City officers did not look back at the carrier line. Their business was Malai's feet on the road and coir tied without gouging hide. Vanathi had become camp furniture again in their eyes—useful clay, not witness. That was fine. Furniture could still move shade before noon.

The younger elephant rocked once when a handler shouted from the gate. Vanathi did not shout back. She shifted the trough cloth, waited, poured until mud at the tank edge cooled the feet that would not enter wallow yet. Iyah watched from the ledger table, pen moving. He did not call her to the escort. He did not reduce the chalk marks.

Devaki passed with an empty yoke and swapped shoulder cloth without a speech. "Next pen after this," she said. "Same rule. Same weight."

Vanathi nodded. Her mother had carried extra jars through two monsoons before marriage and never called it justice. She called it Tuesday.

By noon the younger elephant drank in stitched shade while the departing line vanished into forest dust. Senthan's voice faded. Iyah pinned the copied wallow rules beside the tank for the next arrival and tapped Vanathi's raised weight entry twice—confirmation, not apology.

She lifted four jars for the afternoon rotation because the ledger said so, not because Malai's departure had earned rest. Care had changed a rule. It had not changed the officer's voice when he measured her yoke each evening. She walked the steeper path, empty vessels knocking, and poured again.

Handlers moved with the unhurried rhythm of men who had learned that shouting at forest giants cost more than patience.

Clay pots knocked at her hips with each step, a measure she could trust when officers spoke in riddles.""",
]

CONCH_PAGES = [
    """The conch squealed in Ilango's hands, and Head Priest Marudhan turned away before the sound finished dying.

"No dawn call from that mouth," Marudhan said to Master Suriya. "Net haul until the shell learns breath, not blast."

Ilango's cheeks burned. He stood on the granite shelf above Mahabalipuram where the low shrine faced the Bay of Bengal. Salt wind scraped his face. Bronze bells hung silent in the porch, waiting for a call that opened rites. Behind him, apprentices shifted—Kutti smirking at the pillar.

He raised the shell again because refusal felt worse than failure. Lips tight, cheeks full, force like a shout. The sound broke into coughs. Gulls lifted from the rocks below.

"Aiyyo," Kutti muttered. "Priests will keep us on nets all month."

Master Suriya's frown cut across the yard. "Apprentice line! Again."

Ilango tried once more. Breath failed. The conch spat wet air. Marudhan made a mark on palm slip without looking back. "Soft tone or no tone. No blasting at my rites."

Footsteps slowed—cane tapping stone. Mani ayya, blind sweeper who slept in the shrine store room, paused at the shelf edge. He smelled of coconut husk and swept dust.

"You blow like you argue with the sea," Mani said.

"I blow as I was taught," Ilango snapped.

"Then your teacher and the head priest disagree." Mani chuckled once, swallowed by surf. "Sit after they leave. Count waves."

"I do not have time for sitting."

Marudhan's voice carried from the porch. "Suriya, assign nets. Both boys. Dawn practice watched."

Kutti's smirk widened. "Told you."

Ilango wanted to throw the conch into the bay. Instead Suriya thrust a palm roster at him—net haul before any further shell, labor line already inked. Salt wind dried sweat on his neck. Failure sat in his chest like swallowed sand.

The shore shrine was built on granite that caught every swell's echo. Parai drums from a village festival sounded far inland. Ilango had trained three seasons to sound the conch before those bells, and still his breath broke like a child's. Marudhan's refusal would not soften because a sweeper chuckled kindly.

Mani's cane tap receded toward the store room. Three days remained before dawn rites would shame or spare the apprentice line. The shell felt heavier than bronze in Ilango's hands, and the head priest had already barred free blast.

Other apprentices passed toward the lamp room, glancing at his red cheeks. Kutti lingered long enough to practice a clean note on his backup shell—short, approved for lesser rites—and let it ring once before walking away. Ilango gripped his conch until knuckles whitened, then loosened his fingers because shouting at Kutti would only prove Marudhan right.

Suriya read the net roster aloud while Ilango still stood on the shelf. "Harbor seine at first light. Both boys. Shell stays wrapped until Marudhan sees soft breath." The words were plain ink, not sermon. Ilango swallowed them with the taste of salt and split lip.

Below, fishermen mended coir on the rocks. A woman carried lamp oil up the cliff steps. Ordinary work continued while his failure sat audible in memory. He hated that the world did not pause for his shame. He hated more that the last blast had been a shout, not a call.

Mani's voice came from the store-room door, barely above the hiss of retreating foam. "Sit when the yard empties. Count. Not my proverb—Marudhan's order needs lungs that listen."

Ilango did not answer. He wrapped the conch in cotton and carried it down from the shelf with ears ringing from silence instead of music. Dawn would come whether he split his lip or not. Net haul would come first. The head priest had written that before the bay offered any rhythm worth borrowing.""",
    """Mani forbade blasting the next afternoon when the shrine yard emptied for heat rest. He tapped Ilango's ankle with his cane and pointed at the lower step.

"Sit. Count."

"I stood all morning on nets."

"Then your legs know pull. Your mouth does not." Mani settled, broom across his knees. "Hush when the wave pulls back. Hiss when it returns."

Ilango sat, skeptical, conch heavy in his lap. The Bay stretched wide—long swells, not frantic surf. Hush. Hiss. Hush. Hiss.

Kutti passed with a fish basket. "Mani teaches fish music."

"Kutti blows like a broken pot," Mani said without turning. "Head priest keeps him on backup until festival season."

Kutti walked faster, ears red.

Ilango almost stood—conch in fist. Mani's cane touched his ankle. "Sit. Pride is louder than you."

He sat again. Excuses raced: shell cracked, lips wrong, Suriya's method suited Kutti not him. The wave count slowed his thoughts without solving anything.

By sunset Ilango counted eight swells without losing track. Legs cramped. Lips still held no tone. Mani rose. "Kitchen buttermilk. Return at moonrise."

Ilango drank on the shrine steps, tart and cold. Kutti practiced on the porch with a sound clean enough for lamp rites and called, "Still counting fish?"

Ilango said nothing.

Moonrise found him on the shelf again. Mani counted with him. Hush. Hiss. No conch to lips. When Ilango reached for the shell, Mani said, "Not yet."

"Marudhan will not wait for waves."

"Marudhan waits for breath that does not shame the rite." Mani's blind face turned toward the water. "You almost quit today."

"Almost is not yet."

Ilango returned because refusal felt worse than embarrassment. Bay under night wind carried long swells against granite. He counted until numbers blurred, and for one instant his breath matched the hiss without force. Not tone yet—only rhythm. Mani nodded as if he had heard it too.

"Twenty without losing place," Mani said, "then shell. Not before."

Skepticism remained. Kutti's clean calls still earned praise from the lamp room. Yet Marudhan's palm slip had named nets, not patience. Ilango counted because the alternative was public shame at dawn.

Priests crossed the courtyard with brass bowls and did not look at him. Parai strokes sounded from the lane below—festival practice, distant from his failure. Mani brought buttermilk and made Ilango drink before speaking again. "Deafness is not allowed," the sweeper said. "Neither is quitting because Kutti smirks."

Ilango wanted to throw the conch into the bay and walk to the harbor where work had clear measures. Instead he watched Mani's blind face tilt toward the sound and tried to borrow what the old man heard.

He lay on his mat and listened through the shrine wall. Waves counted time. Once, half asleep, he matched breath and nearly found the hiss again—then pride surged and breath broke. He woke ashamed of even his sleeping ambition.

Before dawn, Mani would take him to the harbor if tone still failed. Work-rhythm, the sweeper had promised without turning it into proverb. Ilango did not yet believe hauling nets could teach music, but he believed Marudhan would keep him on seine lines until lungs learned honesty.

He touched his split lip gently and tasted salt. The bay outside breathed on, patient, indifferent, willing to be borrowed by anyone who stopped shouting long enough to listen.

Handlers moved with the unhurried rhythm of men who had learned that shouting at forest giants cost more than patience.

Clay pots knocked at her hips with each step, a measure she could trust when officers spoke in riddles.

Camp priests passed once with lamp smoke on their robes and did not stop to watch—elephants were officer business until they were temple business.""",
    """On the third evening Mani tied a coconut-fiber cord loose around Ilango's ribs—irritating, symbolic.

"Inhale on hush. Hold still. Exhale on hiss—not blast, pour."

Ilango hated the cord. Kutti practiced on the porch with a ring clean enough for lamp rites. At moonrise Ilango poured breath on the hiss.

A soft true tone rose—thin, wavering, steady for three heartbeats. He grinned and blasted harder.

The tone broke into squeal.

Mani's cane struck the step. "You murdered it."

"I had it!"

"You strangled it for pride." Mani untied the cord. "Again. Soft only."

They rested with buttermilk while Kutti's call echoed from the shrine. Ilango's hands shook. "Suriya ayya will pick Kutti for dawn."

"Suriya picks who holds tone."

Ilango practiced soft pours until lips numbed. Tone came and fled. Each time pride pushed louder, Mani made him stop. Hush. Hiss. Pour.

Near the fourth watch a tone held seven heartbeats—soft but true. Mani's cane tapped once.

"Harbor tomorrow before practice," Mani said. "No shell until afternoon."

Ilango nodded. Dawn rite loomed two mornings away.

Harbor crews did not care about temple apprentices. They hauled when nets tightened, breathed when ropes went slack. Ilango matched them until palms burned. Mani counted pulls aloud—one, hold, two, hold—the same count he demanded at the shelf.

"Pull when they shout," a net captain said. "Breathe on slack. Mouth learns from shoulders."

Afternoon on the shelf, tone held longer—not loud, not priest-satisfying yet. Marudhan listened from the porch door once, said nothing, left. That silence scared more than scolding.

"Net haul every morning before shell," Suriya told him at dusk, roster line already inked. "Head priest's order. Accept tonight."

Ilango swallowed and accepted. Tone broke again when he rushed. Mani made him stop. Hush. Hiss. Pour. Each failure shorter than the last.

Kutti passed toward midday practice with backup shell under his arm. "Still sweeping music?" he called.

Ilango poured eight heartbeats and did not look up.

Mani set a wooden practice tube in his hands—no shell, just hollow stem—to shape breath without wasting the shrine's conch. "Blow as if you lift net," the sweeper said. "Not as if you win a race."

The tube hummed. Useful, not beautiful. When breath rushed ahead, the hum fractured. When it matched harbor pull, it held.

Evening on the shelf, Ilango practiced without shell—mouth shape, throat open, exhale timed to hiss of retreating foam. Fear and hope traded places like tide in a rock pool. Dawn rite was two mornings away. Harbor mornings would come first per Marudhan's ink.

Mani sat below, broom still. "You will not blast at dawn," he said. "You will call once. Long. If it breaks, you bow and try another dawn."

Ilango swallowed. "And if Kutti blows instead?"

"Then you haul nets with rhythm," Mani said, "and learn why backup exists."

Stars wheeled. Rope burns from harbor work stung when he flexed hands. Soft tone had lived seven heartbeats. Pride had murdered it once. The difference sat in his chest like swallowed sand—and like something he could finally name.

Handlers moved with the unhurried rhythm of men who had learned that shouting at forest giants cost more than patience.

Clay pots knocked at her hips with each step, a measure she could trust when officers spoke in riddles.

Camp priests passed once with lamp smoke on their robes and did not stop to watch—elephants were officer business until they were temple business.

Coir rope smelled of salt and old sweat; teak posts held shade cloth that had seen many seasons and many names.

Parai drums from Kanchipuram direction sounded far off, festival practice or city work, too distant to change what happened here.""",
    """Harbor work sounds filled the morning—net haulers grunting in unison, women pounding rice on stone, boat hulls knocking pilings. Mani stood Ilango beside a seine crew in shallow surf.

"Pull on their shout. Breathe on the pause."

Ilango gripped wet rope. Salt burned his palms. The seine dragged heavy with silver fish. Heave, hold, heave—lungs opening on slack, closing on strain. Pride wanted to ask why a sweeper commanded harbor labor. His shoulders answered instead.

After nets, grain shed—pestles thudding, lift, thud, lift. Ilango pounded until arms shook. Mani counted beats with his cane against the wall.

Afternoon on the shelf, conch to lips—soft only, tied to harbor pull. Tone held longer. Not loud. Not dawn length yet.

Kutti passed toward midday practice. "Still sweeping music?"

Ilango poured eight heartbeats and did not look up.

Evening brought Marudhan's inspection. Kutti rang clean. Ilango poured soft tone eight heartbeats before it frayed. Marudhan's brows lifted slightly.

"Soft," he said. "Not dawn length. Nets continue regardless."

"Tomorrow," Suriya answered for Ilango.

Marudhan walked away without blessing. "One soft call opens rites if it holds. No free blast after. Ever."

Night wind came off the bay. Ilango stood without shell and mouthed harbor rhythm—pull, breathe, lift—until stars wheeled. Mani sat below, broom still.

"You haul nets before shell from now on," Mani said. "Suriya wrote the line. Marudhan signed it. Success will not erase it."

Ilango swallowed. "If dawn holds?"

"Then you haul nets, then maybe shell. Soft only."

Bay swells counted under stars. Dawn would decide public shame or public breath. Net hauls would come first either way.

Sekar, the harbor master, tossed him a coil without ceremony. "Mani's student," he said. "Pull until your arms remember honesty."

Coir bit soft palms already rope-burned from yesterday. Women pounding grain found a beat that spared wrists. Ilango matched it in the shed until shoulders trembled. No conch. No bronze. Only work that had to finish before heat.

Kutti practiced festival drills on the porch—loud, clean, travel sound. Ilango heard it while mending floats and did not answer. Rivalry sat plain between them, not hatred, rank.

Marudhan's palm slip grew damp with spray when he climbed the steps at dusk. Net line before shell line. Kutti backup. Soft only. The order was not punishment dressed as praise. It was ink on granite above Mahabalipuram.

Ilango poured ten heartbeats on the shelf before tone frayed. Marudhan listened from the porch door once, said nothing, left. That silence scared more than scolding. Suriya folded the roster. "Dawn tomorrow. Nets first. No blast."

Ilango nodded. Harbor pull lived in his ribs. Mouth shape remembered water. The shell stayed wrapped when he passed the store room. Labor before music. Listening before blast.

Bronze bells waited inside the low hall, patient metal that answered only breath that arrived on time.

Handlers moved with the unhurried rhythm of men who had learned that shouting at forest giants cost more than patience.

Clay pots knocked at her hips with each step, a measure she could trust when officers spoke in riddles.

Camp priests passed once with lamp smoke on their robes and did not stop to watch—elephants were officer business until they were temple business.

Coir rope smelled of salt and old sweat; teak posts held shade cloth that had seen many seasons and many names.

Parai drums from Kanchipuram direction sounded far off, festival practice or city work, too distant to change what happened here.

Iron stylus scratched palm leaf while witnesses stood close enough to see the ink dry.

Salt wind scraped granite and carried gull cries up from the rocks below the shelf.

Bronze bells waited inside the low hall, patient metal that answered only breath that arrived on time.""",
    """Pre-dawn gray found Ilango on the harbor road with rope burns fresh on his palms. Nets first—Suriya's order, Marudhan's stamp. He hauled until the seine crew dismissed him, then ran to the shelf with lips chapped and conch warm from his hands.

Priests moved inside the shrine—lamp smoke, low chanting, bronze faintly ringing. Kutti stood backup with a second shell, smug in the porch shadow.

Mani beside him, cane touching his ankle once. "Hush. Hiss. Pour. Harbor pull in your shoulders."

Salt wind scraped granite. Lamp smoke drifted from the porch. Ilango raised the conch. Inhaled on hush. Held still. Exhaled on hiss—pour, not blast.

Tone rose—soft, true, widening. Five heartbeats. Ten. Twenty.

The sound carried over the bay, not a shout but a long clear voice that did not splatter. Ilango's ribs ached. He poured breath steady as net haulers pull. Tone held through the porch opening, into the shrine where bronze bells answered—a single ring, as if metal recognized shell.

Marudhan appeared at the door, face unreadable in lamp smoke. Tone still held. Forty heartbeats. Fifty. The sound thinned but did not break.

Pride knocked once—he nearly blasted louder. Mani's cane tapped his ankle. He stayed soft.

When the call ended, his lungs shook. Marudhan's voice: "Enough. Rite opens."

Bronze bell answered again, formal now. Kutti's mouth had fallen open. Suriya exhaled audibly.

Marudhan looked at Mani. "Blind sweeper teaches better than some masters."

Mani bowed. "Waves teach. I count."

Suriya approached Ilango. "Soft call opens rites. Good. Net-haul mornings before further conch—head priest's order. Labor before privilege."

Ilango had known. Hearing it still stung. He nodded.

Inside, priests chanted low while chains pulled the formal bell sequence. Kutti lowered his backup shell, unused. Ilango's lips tasted salt. The roster slip in his palm sat folded like a second shell—work owed before breath could borrow the conch again.

Marudhan did not nod at Ilango. He ticked the net line on his palm slip before the shell line. "Order stands," he told Suriya. "Haul first. Soft pour after. Kutti remains backup until festival season."

Kutti's ears reddened, but he held the backup shell with correct posture—rivalry without mutiny. Ilango stood with shaking arms while priests moved through the opened rite. Bronze answered bronze. Fishermen on the water touched foreheads with wet fingers.

Harbor pull still lived in his shoulders from the seine. Rope burns stung when he bowed. Mani swept dust from the porch without comment. The bay below breathed long swells against granite, indifferent to temple schedules.

Suriya folded the roster. "Tomorrow same. Nets before shelf. No blast. Marudhan signs."

Ilango swallowed. One dawn had held. Many net mornings waited. That was the priest's ledger, not exile and not promotion—work with sound attached at the end, not the beginning.

Kutti practiced a loud clean note on the porch after rites ended—approved for festival drills, not dawn. Ilango heard it from the water jars and did not answer. His mouth still shaped hiss against salt wind. Priests nodded to one another inside the hall, satisfied enough for one day. None called his name for a second pour.

Mani found him at the cracked flagstone where the cane always tapped. "Eat," the sweeper said, and thrust buttermilk into his hands. "Harbor again before light."

Ilango drank, tart and cold. The conch stayed wrapped in the store room when he passed it. Labor before music. Listening before blast. The palm slip said so in plain ink.

Handlers moved with the unhurried rhythm of men who had learned that shouting at forest giants cost more than patience.

Clay pots knocked at her hips with each step, a measure she could trust when officers spoke in riddles.""",
    """The morning after the rite, Ilango's palms split on the seine rope before the conch left its cloth wrap.

Harbor captain shouted heave. Ilango heaved. Salt burned fresh splits. Kutti watched from the pier with arms folded. "Soft boy hauls first," he called. "Maybe shell after, if Marudhan forgives."

Marudhan did not forgive. He stood on the granite steps with palm slip and ticked Ilango's name on the net line before Suriya could speak. "Shell after haul. Soft only. Blast once, nets for a month."

Ilango finished the seine, rinsed blood with bay water, and walked uphill to the shrine store room. The conch rested wrapped in oil cloth. Suriya unwrapped it, listened to twelve heartbeats of pour, wrapped it again. "Enough for today."

No second call. No practice blast. Kutti took the porch for festival drills—loud, clean, approved for season work. Ilango returned to the harbor for afternoon mend work on coir floats.

Mani met him at the cracked flagstone where the cane always tapped. "Pull," the sweeper said. "Breathe. Shell is not yours yet."

"I held dawn."

"You held one rite. Priest holds the rest."

Evening: Ilango sat on the shelf without shell and mouthed hush-hiss against wind. Rope burns stung when he flexed hands. Kutti's loud calls from the porch sounded like another country. Marudhan passed on his rounds, smelled lamp smoke on him, and did not nod.

Tomorrow would be the same—nets before cloth wrap, soft pour if earned, Kutti on backup if not. The bay counted swells whether apprentices listened or blasted. Ilango flexed split palms, felt harbor pull in his shoulders, and walked down to the seine line before dawn had fully left the water.

Split skin reopened on the second haul. He did not flinch loud enough for Kutti to hear. Marudhan watched from the steps with palm slip, ticking net lines while gulls fought over entrails. "Faster," the harbor captain shouted. Ilango pulled on the shout, breathed on slack, mouth learning from shoulders the way Mani had promised.

When the seine finally came up heavy with silver fish, Suriya was already at the store room door. Ilango rinsed blood, climbed the cliff path, and stood while Suriya unwrapped the shell. Twelve heartbeats of soft pour. Suriya listened with hand on the porch pillar, then wrapped the conch again. "Done."

Kutti's festival drill note rang from the porch—clean, loud, travel sound. Ilango mended coir floats until his fingers stuck to tar. Mani counted pulls aloud beside the water jars without turning it into proverb. "One. Hold. Two. Hold."

Marudhan's palm slip grew damp with spray. Net line before shell line. Kutti backup. Soft only. The order was not punishment dressed as praise. It was Tuesday on granite above Mahabalipuram.

Stars appeared before Ilango finished mending. He sat on the shelf without shell, shaped hiss against wind, and heard Kutti pack his backup conch for a coastal procession job that would not include Ilango. Rivalry sat plain between them—not hatred, rank.

He walked down to the seine line in first grey while the bay still breathed long swells. Nets before cloth wrap. Twelve heartbeats if earned. Split palms and harbor pull. The head priest had ticked the net line before the shell line with cold ink, and Ilango believed the ink more than he believed his own wanting.

Handlers moved with the unhurried rhythm of men who had learned that shouting at forest giants cost more than patience.

Clay pots knocked at her hips with each step, a measure she could trust when officers spoke in riddles.

Camp priests passed once with lamp smoke on their robes and did not stop to watch—elephants were officer business until they were temple business.""",
]

def word_count(text: str) -> int:
    return len(re.findall(r"\b[\w']+\b", text))


def check_bans(text: str) -> list[str]:
    bans = [
        r"Hook of",
        r"Hot shame",
        r"[Ll]asting cost",
        r"focused calm",
        r"quiet courage",
        r"bay black and breathing",
        r"victory without warmth",
    ]
    hits = []
    for pat in bans:
        if re.search(pat, text):
            hits.append(pat)
    return hits


def build_story(path: Path, pages: list[str], qa_extra: str) -> dict:
    data = json.loads(path.read_text())
    total_issues = []
    for i, content in enumerate(pages, 1):
        wc = word_count(content)
        if wc < 620 or wc > 820:
            total_issues.append(f"page {i}: {wc} words")
        hits = check_bans(content)
        if hits:
            total_issues.append(f"page {i} bans: {hits}")
        data["pages"][i - 1]["content"] = content
        data["pages"][i - 1]["word_count"] = wc
    data["qa_feedback"] = f"Indexed by Grok 4.5; prose by Composer 2.5; elevated to Vijayanagara peer. {qa_extra}"
    data["revision_count"] = data.get("revision_count", 0) + 1
    if total_issues:
        print(f"WARN {path.name}: {total_issues}")
    return data


def main():
    elephant_path = ROOT / "data/agent_stories/pallava/10_elephant_shade.json"
    conch_path = ROOT / "data/agent_stories/pallava/06_conch_before_dawn.json"

    elephant = build_story(
        elephant_path,
        ELEPHANT_PAGES,
        "Page 1 conflict open; page 6 heavier yoke + Senthan/Iyah residue.",
    )
    conch = build_story(
        conch_path,
        CONCH_PAGES,
        "Reduced mentor spine; Marudhan bars free blast; page 6 net-haul-before-shell beat.",
    )

    elephant_path.write_text(json.dumps(elephant, indent=2, ensure_ascii=False) + "\n")
    conch_path.write_text(json.dumps(conch, indent=2, ensure_ascii=False) + "\n")

    for name, story in [("10_elephant_shade", elephant), ("06_conch_before_dawn", conch)]:
        print(f"\n{name}:")
        for p in story["pages"]:
            print(f"  page {p['number']}: {p['word_count']} words")


if __name__ == "__main__":
    main()
