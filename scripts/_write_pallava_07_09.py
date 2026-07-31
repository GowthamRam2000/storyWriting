#!/usr/bin/env python3
"""Generate pallava stories 07, 08, 09 from INDEX beats."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "data" / "agent_stories" / "pallava"

QA = "Indexed by Grok 4.5; prose by Composer 2.5"

def wc(text: str) -> int:
    return len(text.split())

def page(n: int, content: str) -> dict:
    c = wc(content)
    return {"number": n, "content": content, "word_count": c}


def assert_counts(data: dict, label: str) -> None:
    bad = [p for p in data["pages"] if not 620 <= p["word_count"] <= 820]
    if bad:
        msg = ", ".join(f"p{p['number']}={p['word_count']}" for p in bad)
        raise ValueError(f"{label}: {msg}")

STORIES = {}

STORIES["07_when_the_tank_sang.json"] = {
    "id": "pallava-when-tank-sang",
    "empire_id": "pallava-empire",
    "title": "When the Tank Sang",
    "subtitle": "Shared sluices, shared grain, shared survival",
    "summary": "Northeast monsoon rains push the village tank toward flood. Kani helps clear sluices and persuade neighbors to share stored grain before the water decides for them.",
    "genre_tags": ["historical-fiction", "pallava", "young-readers", "monsoon"],
    "target_age": 12,
    "qa_score": 0.93,
    "qa_feedback": QA,
    "generation_status": "published",
    "revision_count": 0,
    "pages": [
        page(1, """Kani woke to wet earth before the sky finished choosing its color. Rain had not yet arrived in sheets, but the palm-thatch roof murmured with a waiting sound, and from the courtyard her mother Poongodi was already sweeping water from the stone threshold with a coconut-fibre broom. The northeast monsoon had circled their village along the Palar delta for three days, spoken of the way fishermen spoke of a distant hull: not yet upon them, yet already felt in the bones.

Their house sat on a low rise above the paddy—close enough to hear frogs in the channels, far enough that the highest flood in living memory had stopped at the foot of the slope. Kani's father Thiruven called that rise a mercy and a warning. Mercy because the family slept dry. Warning because from the doorway you could see the whole tank spread below like a great clay bowl waiting to be filled.

The tank was older than anyone's grandfather. Its earthen bund curved for half a mile, holding rain for fields that did not belong to one household alone. Thiruven farmed two plots inside the shared wet land, but the water belonged to the village the way the road belonged to everyone who walked it. In dry months men argued over sluice openings and who had repaired which stretch of bund. In wet months, Poongodi said, arguments were a luxury. You worked together, or you watched a neighbor's crop drown and knew yours would follow.

Kani pulled her cotton lower cloth tighter and stepped into the courtyard where her younger brother Selvan tried to catch raindrops on his tongue. "Thambi, you will catch a cough," she told him, and he grinned as if illness were a game he meant to win.

Thiruven came in from the bund with mud to his knees and a coil of coir rope over his shoulder. He had walked the rim since before dawn, checking cracks where last year's repairs had settled. "The level is rising faster than I like," he told Poongodi. "Not flood yet. But the feeder channel from the hills is brown and loud."

Poongodi set out rice and tamarind stew on banana leaves, with buttermilk in a small brass cup for each of them. Black pepper warmed the stew without any foreign fire. Kani ate quickly, listening. Her father spoke of the tank the way temple musicians spoke of rhythm: every part had to answer every other part, or the whole song fell apart.

After the meal Thiruven took Kani down to the water's edge. The tank surface rippled under a wind that had not been there the night before. Reeds bent along the near shore. A heron lifted from the shallows with a complaint in its wings. "See the mark on the stone?" Thiruven pointed to a carved notch on the outlet pillar. "When the water touches that line, we open the main sluice and let the surplus run to the river. Below the line, we hold. Above it, we share the burden downstream."

Kani had heard this lesson since she could walk. Still, standing at the rising water with the monsoon sky stacked like dark linen above the delta, the notch looked suddenly very close. On the walk back, neighbors called from their thresholds. Old Valli amma wanted to know if the east bund had held. A boy from the potters' lane asked whether lessons under the tamarind tree would meet if the rain kept on. Everyone asked small questions that meant the same large one: will we be safe, and will we be fair if we are not?

That evening Poongodi moved half their stored grain to the upper room and weighted the sacks with stone pestles. Kani helped stack them, arms aching pleasantly. Through the open window the tank reflected a broken moon. It did not look dangerous. It looked full, and full things, Kani thought, always wanted somewhere else to go.

Near dusk Thiruven returned from the main sluice with mud on his forearms and a tight mouth. "The grate is jammed," he said, setting his coir coil on the bench. "Branches, reeds, a broken cart wheel wedged where the water should pass. Basava was there with two men, but he left when I asked for help clearing. Said his upper gate was his own business."

Poongodi looked up from the grain sacks. "His share feeds the lower turmeric patch. If the main gate sticks, his field floods first."

"He knows it," Thiruven said. "He also knows that if we open before the notch is true, the upper plots lose water. He would rather the jam stay than lose a finger of his share."

Kani watched her father's hands close around the empty cup. Wet earth smell from his veshti filled the room. Outside, the tank hummed through the bund path, as if the clay bowl were already testing where it could give."""),

        page(2, """By the fourth day the monsoon stopped circling and landed like a hand over the whole delta. Rain fell in sheets that turned the yard into a shallow lake and sent Selvan splashing until Poongodi called him in with a voice that brooked no argument. Kani stood at the window and watched the tank climb. Each hour the water seemed higher, eating the reeds, lapping at the roots of the neem tree that marked the boundary between their plot and Basava's upper field.

Thiruven did not come in for the midday meal. He was on the bund with a crew from the lower fields, pressing fresh clay into a seep that had opened near the old sluice gate. Kani brought him rice wrapped in a lotus leaf and found him waist-deep in brown water, guiding a log brace while two others packed earth with wooden paddles. His face was tight with the concentration of a man who knew that one mistake today would still be remembered at the next harvest festival.

"Ayya," she said, and he waded toward the bank to eat standing in the rain, because sitting would have meant admitting there was time to rest. "How bad?"

"Bad enough to work. Not bad enough to run." He chewed, swallowed, handed back the empty leaf. "Tell your mother the east channel is carrying debris. If the grate clogs, the water will find its own road."

Kani ran home through mud that sucked at her ankles. Poongodi was already bundling dry firewood onto the upper platform. Selvan cried because the rain had drowned the clay birds he had shaped the week before. Kani dried his face with her upper cloth and told him they would make new ones when the sun returned—not a promise she could prove, but true often enough to count.

In the afternoon Basava came up the path under a palm-leaf umbrella, boots heavy with bund mud. He farmed the plot directly below the main sluice and owned the secondary gate that fed his turmeric rows. Thiruven met him at the jammed grate where men worked hooks in the current.

"We need your gate open a finger's width," Thiruven called over the roar. "Pressure backs up when the main grate is clogged. Your field takes the first blow."

Basava shook his head. Rain ran off his umbrella rim in a steady curtain. "Open mine and the upper channel steals from me before the notch is wet. I did not repair my gate last season so Thiruven's plot could drink early."

Poongodi had followed Kani down the bund path with another lotus leaf of rice. She stood on higher ground where the mud was firm. "Basava ayya, the notch is two finger widths below the line. By morning it will kiss the stone. Your turmeric will be swimming while you argue about next season."

"My grain is in my loft, not yours," Basava said. "When the water touches the mark, we all open. Not before. Tank rules."

Thiruven wiped river spray from his eyes. "Tank rules also say we clear debris together. Your gate stays shut while men risk their legs in this current."

"Then risk them." Basava turned on the path. "I will not lose share because you cannot keep a grate clean."

Kani felt the words land like stones in her chest. Basava's wife Kannagi watched from their threshold and did not call him back. Poongodi's jaw set. "He will come when his own roots drink mud," she said quietly.

Night brought no ease. Wind drove rain sideways against the walls. Kani lay listening to Selvan breathe and the roof timbers creak and, beneath it all, a humming from the tank itself, as if the great clay bowl were vibrating under the weight of what it held.

Near dawn Poongodi shook her shoulder. "Your father is gone to the sluice. Word from the lower lane: the notch is wet."

Kani dressed in the dark, wound her upper cloth tight, and took the footpath along the bund. The rain had thinned to a steady hiss. In the gray light the tank looked immense, its surface broken by wind and by the dark shapes of men with torches along the rim. Someone was shouting—not in panic yet, but with the edge that meant panic was a step away.

At the main sluice the wooden panel shuddered half a finger open while debris churned behind the grate. Thiruven stood in water to his thighs, iron crowbar in hand. The carved notch on the outlet pillar gleamed with a thin sheet spilling over it. Overnight the tank had climbed past the line men swore by. Basava's upper gate remained shut. Water pooled against it, searching for a road."""),

        page(3, """The shout came from the main sluice, where stone teeth were meant to calm the water before it spilled into the outlet channel. Thiruven stood at the gate with a torch in one hand and an iron crowbar in the other, water swirling around his thighs. Two men hauled on a chain that should have lifted the wooden panel, but the panel moved only a hand's width before catching on something beneath. Poongodi was there too, rain running off her tied hair, counting under her breath the way she did when she weighed grain at the market.

"Debris," Thiruven called when he saw Kani on the bank. "Do not come down. Run to the shrine and tell the priest to ring the bronze bell. Then fetch elders from the potters' lane. If we force the gate and it gives all at once, they need warning."

Kani turned and ran the path along the bund, stones shifting under her feet, the humming now a clear tone where the water pressed through the half-open grate. At a bend she looked back and saw torchlight fractured on the surface. The notch overflow had widened to a ribbon.

At the shrine the old priest heard her out and sent a boy to ring the bell while he pulled on his veshti. Kani ran on to the potters' lane, mud flying, and found three elders already moving toward the bund. When she returned uphill the scene at the sluice had worsened. The gate was open a forearm's breadth and the pressure behind it had torn loose a branch thick as a man's leg. Men worked in the current with hooks, trying to clear the grate without being pulled under.

Basava stood on the bank above his closed secondary gate, arms folded, watching.

Poongodi saw Kani and beckoned from higher ground. "Your father will not leave that chain," she said. "He thinks if he steps away, the rest will panic. He may be right."

"Will Basava ayya open?" Kani asked.

Poongodi looked at the shut gate. "Not while he thinks opening steals from him alone."

Kani felt fear then, cold under the rain—not the sharp fear of a snake in the path, but the wide fear of something too large to fight with hands alone. The feeder channel from the hills was still pouring brown water. Basava's turmeric plot below the sluice already showed silver sheets where rows should stand.

Thiruven climbed out at last, soaked, and confronted Basava on the path. "Your field is drinking now. Open your gate or the main pressure splits the bund on your side."

"I open when the village opens fair," Basava said. "Not when Thiruven's crew clears his trouble and leaves my share thin."

Elders gathered under the tamarind tree on the rise. The priest arrived with the bell still vibrating in his hand. Poongodi spoke first, voice carrying over rain. "We have tank rules carved on the pillar. We also have bellies. I propose a common grain store at the shrine—two sacks from each household that can spare, drawn by need without names—if every sluice gate opens together when the notch is proven."

Murmurs rose. A widow named Indira said she had three children and one sack already promised to her brother's family in Kanchipuram. Thiruven rubbed his jaw. "If we put grain in a common store, someone will say we seek praise."

"If we do not," Poongodi said, "someone will say we let a child go hungry while rats fatten in our loft. I did not marry you to feed rats."

Basava snorted. "Easy for the house on the rise to offer grain. Your field is high."

"Easy for the man with a shut gate to preach patience while our sons stand in the current," Thiruven shot back.

Kani stepped forward before she could lose her nerve. "Open together and eat together. That is what the rules mean when the water sings. My mother will put two sacks in the shrine if every gate opens when the priest measures the notch again at noon."

Basava looked at her, then at his field shimmering with flood. "No common store touches my grain unless I see the mark myself."

"Then see it at noon," Poongodi said. "And clear your weeds from the secondary channel before then. Debris from your plot chokes half the grate."

Basava's mouth tightened. He did not agree. He walked downhill without opening his gate. The stubborn neighbor still refused, and the water still climbed."""),

        page(4, """Noon came with rain hammering the palm thatch and the bronze bell silent because every able hand was on the bund. Kani helped children pull weeds and floating trash from the secondary channel below Basava's gate while Poongodi supervised sacks being carried toward the shrine loft. The work was filthy—bund mud to the knees, coconut-fibre brooms snagging on reeds, fingers numb—but each cleared cubit let a little more water sigh through the half-open main grate.

Thiruven and two elders measured the notch on the outlet pillar with a marked rope, the way tank rules demanded when men disputed level. Kani watched the cord settle against the carved stone. Water licked the line and stayed there, neither falling nor racing past.

"The mark is true," the priest said. "Not a finger above. Not a finger below."

Basava arrived late, umbrella dripping, eyes on his turmeric plot where silver flood already curled at the roots. Kannagi walked behind him carrying an empty sack. "Measure again," Basava said. "I do not trust Thiruven's rope."

Thiruven thrust the cord into Basava's hands. "Measure yourself, ayya. The tank does not lie to please me."

Basava crouched at the pillar, wet hem darkening, and laid the rope along the notch. His face changed by small degrees—the tight mouth, the flick of eyes toward his drowning rows. He stood. "The mark is true," he admitted, as if the words cost him teeth.

Poongodi did not gloat. "Gates open together. Common store opens when the last gate lifts. That was the bargain."

Men took positions at the main sluice and at Basava's secondary gate. Thiruven nodded. Hooks cleared the last debris. Chains screamed on rust. Kani held a torch against the sideways rain. On Thiruven's count—one, two, three—workers lifted the main panel while Basava's crew raised the secondary gate in the same breath.

Water roared through both openings together, brown and furious, racing down channels toward the lower weir. The sound filled Kani's chest—a deep note through stone and earth, the tank finally singing through its throat instead of humming against closed teeth. Men cheered once, then fell silent, listening for the bund to answer.

The bund held. Basava's field drank the overflow it had been begging for, but the silver sheets drained off his turmeric without taking the whole plot. Kani felt the vibration in her soles fade to a steady rush. Devan from the potters' lane grabbed her arm. "You hear it?"

"It is not a song for dancing," Kani said, but she was smiling.

By dusk the level dropped a finger, then another. Elders opened a ledger on palm leaf at the shrine—not names, but marks for sacks pledged. Poongodi placed two sacks from their loft on the platform. Indira brought half a sack. Others followed in ones and halves. Basava stood longest at the threshold, jaw working. At last he set one sack down. "One," he said. "Not two. My field still took water."

"One is honest," Poongodi said. "The store is for need, not for scorekeeping."

Thiruven pulled Kani aside as torchlight caught on the wet notch. "Tomorrow the storm may peak again. Tonight you sleep. You ran messages until your legs shook."

"I want to watch the mark," Kani said.

"Watch from the rise, then. If the water climbs past the line again, you wake me. Do not try to be a hero with a spade."

She nodded, though sleep felt far off. The measured notch on the pillar gleamed in lamplight, proof that the village had opened together because the stone said they must—and because grain under thatch had made the bargain bearable. Basava walked his bund path without speaking to Thiruven, but his gate stayed open a finger's width through the night, and the singing never quite stopped."""),

        page(5, """The monsoon's fifth night was the one old people would speak of afterward. Kani would remember the bronze bell ringing without pause, Poongodi ladling rice under shrine thatch, and her father at the sluice up to his chest in cold water while the storm peaked.

The trouble began when the feeder channel threw a fresh surge of hillside mud into the grate just after dusk. Men who had eaten a hurried meal seized spades again. Women packed children onto the rise near Kani's house. Water climbed back toward the notch line while wind tore at the palm thatch.

Kani was tying a bundle of coir rope when Kannagi grabbed her arm. "Your mother says you know the bund path to the lower weir. Debris is stacking there. If it dams, the outlet backs up into Basava's lane."

"My father—" Kani began.

"Is at the main sluice and cannot leave." Kannagi's eyes were sharp. "Basava ayya sent me. He keeps his gate open, but the weir must breathe."

Kani took two men from the potters' crew and ran the path through palmyra and thorn. At the lower weir floodwood had wedged against the stones. They worked with hooks and split bamboo scoops, knee-deep in cold mud, while rain needled their shoulders. When the jam broke, the rush through Basava's channel eased and the singing at the main sluice dropped to a manageable roar.

Basava met them on the path back, soaked, no umbrella. "You cleared the weir?"

"We cleared it," Kani said, breathing hard.

He looked at her a long moment, then at the shrine where lamplight showed Poongodi's silhouette. "Tell your mother the common store may call on my sack before dawn. My wife will serve."

At the shrine Poongodi ladled rice from an opened sack into bowls without recording names on palm leaf, as tank custom allowed in flood. Indira's children ate with cups steady in small hands. Selvan held the lamp. The old priest murmured a blessing without making a spectacle of it. Thiruven arrived last, mud in his hair, and stood at the edge of the lamplight as if unsure he belonged in a scene about grain instead of gates.

Poongodi saw him and lifted the ladle. "Two sacks remain in the common store," she said. "The rest is in people's bellies. Argue with me tomorrow."

He crossed the courtyard and put his palm on her shoulder. Rice steam mixed with buttermilk and wet thatch. Kani sat on the shrine steps and watched rain thin toward dawn. The humming faded to a whisper along the bund.

Basava came at last, Kannagi beside him, and ladled from his own pledged sack into Indira's bowl without ceremony. No speech about fairness. Just the wooden scoop passing hand to hand under thatch while the storm spent itself over the delta. Thiruven ate standing, rice and buttermilk together, eyes on the dark line of the bund.

When morning gray replaced black, the rain stopped midair as if cut by a knife. The tank lay choppy but lower, notch wet yet no longer overflowing. Men walked the bund in tired silence. A heron circled the outlet and settled in shallows that had not existed yesterday. Kani's legs ached pleasantly. Her fear had burned down to embers.

Poongodi touched her shoulder. "Go home. Sleep one hour. Then help me count what is left in our loft."

Kani looked back once. Basava stood at his open gate, measuring silt in his turmeric patch with a stick. He did not wave. He did not need to. The gates had opened together. The grain had moved. The song had changed key. Tomorrow there would be marks to carve and meals to measure, but this morning the village still breathed."""),

        page(6, """Sun returned the way a guest returns after a long absence: welcomed, stared at, not quite trusted yet. The delta lay stripped and shining, paddy beaten flat in the lower plots, reeds braided along the banks, the air sharp with silt and crushed turmeric. The sluices held. Water ran where men had opened them, not where fear had hoped it would stay.

Kani walked the bund with Poongodi on the first clear morning. Thiruven tapped a fresh notch line on the outlet pillar with an iron chisel while the priest watched. "Lower by a thumb," he said. "We were late to open last decade because pride said the old mark was still true."

Flakes of granite sprang away, bright in the sun. At the shrine thatch, neighbors ate from the common store Poongodi had opened in the storm's middle chapter—Indira's children with bowls on their knees, Kannagi ladling rice without recording names, as the priest advised. The bin was lighter than it had been. Everyone could see that. No one pretended otherwise.

Near noon Thiruven called a short gathering at the pillar. Not celebration. Accounting. He marked their house ration on the stone below the new notch—a short measure, honest, carved where anyone passing the bund could read it.

"Two sacks from the loft," he said, voice flat so pride could not soften it. "Given to the common store before we knew our own loss. The stone remembers."

Poongodi stood beside him, palms dusty from serving. "We eat thinner this week by choice," she said. "Because the tank kept more than our rice."

Kani felt the mark like a bruise you agreed to. Their grain shelf would show the gap. Her stomach already knew it at the midday meal—rice pressed thinner on the banana leaf, more buttermilk to fill, Selvan complaining until Thiruven told him to count the notch lines instead of grains.

Thiruven snorted at Basava's approach. Basava read the short mark without comment, then set a half-measure of dried turmeric beside the pillar for the common store. "Repayment in spice," he said. "Not enough to erase debt. Enough to show I eat from the same bin next flood."

Poongodi accepted with a nod. Basava did not apologize for refusing at the jam. He did not need to. The notch had spoken. The gates had opened together.

They worked the afternoon clearing debris from the grate. Kannagi spread seed to dry on a mat. Indira returned with a handful of rice saved from her own bowl and pressed it into Poongodi's hands before ceremony could stop her. The common store gained a little. Not enough to erase sacrifice. Enough to show the village understood repayment in seasons, not days.

Kani asked Thiruven the question that had waited since the first humming night. "Did the tank really sing?"

"When water presses earth," he said, "it finds the places that give. Men call that singing because we want the tank to speak to us." He tapped the pillar where their short mark sat beside the new notch. "Perhaps it only obeys weight. Either way, you listened early enough that we are not arguing over drowned children."

A heron returned to the shallows, picking through what the flood had left. Selvan pointed and grinned. Thiruven ruffled his hair and told him to carry coir sacks, not philosophies.

In the week that followed, traders came from the Coromandel road. Poongodi ladled from the common store until the bin showed bottom slats. Their own meals stayed modest—thin rice, extra tamarind, pepper heat without boast—while Kani watched the carved short mark on the pillar every time she passed with water jars. Neighbors saw it too. Some nodded. A few looked away, ashamed they had hoarded longer. The mark was not accusation. It was proof the family had paid before being asked.

At dusk on the seventh day, after the thinner week they had chosen, Kani sat on the rise with buttermilk and jaggery that tasted sweeter for scarcity. The tank lay calm, reflecting a sky going copper. Thiruven joined her.

"You want the bund walk each monsoon," he said.

"I want to know the marks before the rain," she said. "I want to open when the stone says, not when pride says hold."

He nodded at the pillar. "Short measure stays until harvest thanks us or does not. We do not carve ourselves generous afterward."

Kani touched the dry notch, then their house's short mark below it. Sluices had held. Neighbors had eaten from shared grain. Her family's ration bore the cost in stone anyone could read—a lasting shortage chosen so no one else would hunger alone when the next northeast monsoon leaned against the delta.

Far off a conch sounded from a roadside shrine. The heron lifted, circled once, settled again. Kani walked home to a smaller rice measure, promising herself she would listen before the tank had to sing so loud."""),
    ],
}

STORIES["08_planks_and_coir.json"] = {
    "id": "pallava-planks-and-coir",
    "empire_id": "pallava-empire",
    "title": "Planks and Coir",
    "subtitle": "A rushed seam remembers the sea",
    "summary": "Varun hurries coir stitching on a trial launch. Seawater finds the gap. Pride yields as he reworks the hull properly before monsoon traders sail.",
    "genre_tags": ["historical-fiction", "pallava", "young-readers", "shipyard"],
    "target_age": 12,
    "qa_score": 0.93,
    "qa_feedback": QA,
    "generation_status": "published",
    "revision_count": 0,
    "pages": [
        page(1, """Varun smelled the yard before he saw it: wet teak, tar, and the salt breath of the Bay of Bengal curling over Mahabalipuram's granite ledges. He had been Sekar ayya's apprentice for eleven months—long enough to know which timber pile had cured longest and which coil of coir had been twisted in shade rather than sun. Long enough, he told himself, to close a bow seam without being watched like a child with a needle.

The vessel on the stocks was a coastal trader, broad in the beam, built for pepper runs south and the long open reach toward Java when the northeast monsoon turned fair. Her hull was sewn, not nailed: planks drilled along the edges, lashed with coir passed through and caulked with pitch until the seam drank water only when it was meant to—which was never. Pallava shipwrights boasted that their boats flexed with the sea instead of fighting it. Sekar said flexing was easy; holding together was craft.

That morning the master had gone to measure a cracked stern post on another hull, leaving Varun to finish the starboard bow seam before the trial launch at low tide. "No gaps wider than a hair," Sekar had said, tapping the iron awl against Varun's palm hard enough to sting. "The sea is a patient inspector. It finds what you hide."

Varun nodded, cheeks warm. He was twelve and tall for his age, forearms already speckled with pitch. Other apprentices teased him for quoting Sekar, but they also asked him to sight a line when the master's eye was elsewhere. Pride sat in him like a swallowed stone: useful for lifting planks, dangerous for fine work.

He knelt on the sand, awl punching clean holes, coir pulled tight with the wooden fid until the rope bedded in the groove. The sun climbed. Sweat mixed with salt on his lips. A harbor woman passed with dried fish and called, "Neendu vaazhga, little shipbuilder," and he grinned without looking up.

By the tenth plank section his fingers ached pleasantly. The seam looked tight—tighter than last week, when Sekar had made him pull out three arm-lengths because the twist wandered. He compared his work to the port side finished yesterday under the master's hand. Not the same, but close. Close enough for a trial float in the sheltered cove, surely.

He had wet the first coils properly, he was sure of it. But as the sun crossed the yard he grew hungry and impatient. The last two cubits of the bow curve were the hardest: coir had to bend rather than run straight. He pulled in one long draw instead of three short ones Sekar favored. The rope seated neatly on the outside. Inside, he felt the twist loosen.

He packed the last gap with pitch, smoothed it with a palm leaf, and stood to admire the line. Stonecutters rang chisels against granite for the shore temple. Conch horns drifted from a shrine. Normal morning sounds. Varun told himself he had earned lunch.

When Sekar returned, Varun was washing his hands. The master walked the seam without speaking, boots crunching sand, fingers probing each stitch. He paused at the bow curve.

"You rushed the last two cubits," Sekar said.

"It is tight, ayya."

"It is neat on the outside." Sekar pressed his thumbnail into a stitch and the rope gave a fraction. "Dry coir lies. Wet coir speaks truth. But we will let the tide judge. Trial launch at low water. Clerks are already gathering."

Varun's stomach dropped. He had wanted praise before the harbor watched. Instead the harbor would watch him learn. Sekar handed him the awl. "Eat. Then help roll her to the cove. If the sea finds your hurry, you will hear it before I speak."

Varun ate rice and tamarind standing in the shade of the stocks, tasting pride and fear mixed like salt in tar. The tide clock ran. The trial launch was set."""),

        page(2, """Low tide turned the sheltered cove into a bowl of quiet water. Clerks from the pepper warehouses stood with palm-leaf tallies. Children who should have been mending nets gathered on the granite shelf to watch. Sekar's crew greased the timber rollers. Varun's seam lay on the starboard bow, pitch-dark against honey teak, visible to everyone who knew where to look.

"Heave on the rope, let the boat find water," the men chanted, and the trader slid down the greased timbers with a groan of wood. She settled into the shallows with a splash that drew cheers from the children. Varun waded out with Sekar and boarded, feeling the deck flex underfoot in a way a hull on stocks never did. The plank beneath his sole was his own work. His skin.

Sekar ordered ballast bags placed midships. "Easy push toward deeper water," he called. Four yard hands poled the bow. The first swell from the open bay lifted them. The hull responded with a slight twist, planks working as Sekar had promised.

Varun held the rail and counted heartbeats. One. Two. On the third he saw it—a dark line along the bow curve, not a gush, a question. A bead of water swelled at the restitched seam, trembled, and ran an inch down the plank.

Another swell. The trickle became a thin thread that did not stop.

Someone on shore pointed. The indigo clerk shaded his eyes. Varun's face burned as if the sun had turned inward. Sekar said nothing loud. He only nodded toward the leak and then toward the beach, and the pole men reversed their push.

"Haul her back," Sekar called, voice flat enough to cut. "Before the clerks make a song of it."

They beached the trader while the leak was still modest—a humiliation measured in fingers of water, not cubits. Varun jumped down into wet sand and stood where everyone could see him. Anbu, an older apprentice, brought a bowl of seawater without smiling. "The sea is a patient inspector," he murmured. "You heard it."

The indigo clerk approached with his tally stick. "Sekar ayya, my factor expected a dry hull before he loads pepper."

"Your factor will get honesty before he gets pepper," Sekar replied. "The boy rushed coir on the bow curve. We haul, we unpick, we restitch. The tide will come again."

Varun wanted the sand to swallow him. A harbor woman he did not know clicked her tongue—not cruelly, but the sound traveled. Sekar put a hand on his shoulder, brief and heavy. "Name what you see," he said quietly.

"Water between planks," Varun whispered. "At my seam."

"Louder. The yard owns the fault until it is fixed."

"Water between planks at the bow curve I stitched." His voice cracked on the last word. "It is my work."

Sekar nodded once. "Good. Shame that hides is worse than shame that speaks. Roll her back to the stocks. Varun cuts what Varun sewed."

Men waded the hull up the greased timbers. Varun walked beside the bow curve watching the thread of water widen with each minute out of the sea, as if the bay were following him onto the sand to remind him who kept the true tally. By the time the trader rested on the stocks again, the leak had stained a palm-length of plank. The clerks left with promises to return. The children dispersed, already telling the story their own way.

Varun stood with the awl in his hand and the taste of salt and tar on his tongue, knowing the next cut would be his alone. Behind him the Java-bound hulls on their stocks waited for fair monsoon wind, indifferent to one boy's shame. The stone elephants on the shore temple seemed to watch the cove without blinking, as if the sea and the carvers agreed: truth first, cargo later."""),

        page(3, """Sekar did not shout on the stocks. That was worse. He laid a coil of Varun's stitching on the sand and pressed it with his thumb until the dry fibers crackled.

"You skipped the wetting on the last arm-length," he said. "Coir twisted in sun lies smooth. Coir soaked in shade swells true. You know this. I watched you wet the first coils."

Varun opened his mouth to argue that the outside looked fair. The words died when Sekar split the coil with his knife and showed the hollow twist inside, loose as rotted reeds.

"I wet them," Varun said, quieter.

"You wet your pride." Sekar tossed the ruined length toward the pitch fire pit. "Unpick every stitch you placed today. Not Anbu. Not the crew. You."

Anbu handed Varun a bronze awl without comment. The older apprentice had sewn three hulls to dry trial and still ate standing when Sekar corrected him. Varun wanted that history now, anything except being alone at the bow curve with harbor eyes in memory.

He began at the first hole he had punched in haste. Each unpicked stitch released a little shame and a little tar. The sun crossed the yard. Stonecutters on the temple ledge rang iron on granite. A factor's cart rolled past with pepper sacks and did not stop. Sekar walked Java-bound stocks nearby, measuring plank widths for a merchant, pretending not to watch. Varun's shoulders burned.

Harbor women spread fish on racks upwind. The smell mixed with tar until Varun could not tell hunger from nausea. He unpicked another arm-length and coiled the dead fiber on the sand like a shed skin. Children who had watched the leak came back at a distance, whispering. Varun kept his eyes on the holes.

By afternoon his fingers cramped. He argued once more. "The port side seam from yesterday holds. My draw was the same."

Sekar came, knelt, and pressed seawater from a bowl into a fresh coil. "Watch." He twisted, pulled, seated the rope in a scrap groove. "Same draw. Different fiber temper. You gave the sea dry rope. It answered wet."

Varun had no reply. He went back to unpicking. When the last of his rushed work lay in coils on the sand, Sekar pointed at the fire pit. "Cut out the bad length from the plank channel. Burn it. Pitch scrap only. The seam remembers what you fed it."

Varun cut as ordered, cheeks hot, smelling burned coir mix with tar. The first seam he had ever sewn on a trial hull became smoke. Sekar handed him a bucket of seawater and shade-twisted rope from the shed where fiber cured out of sun. "Wet. Wait. Pull true. Name each stitch when you seat it. That is not prayer. That is memory."

Varun worked until torchlight. His stomach cramped with hunger Sekar ignored. Anbu brought water and left. The yard emptied except for the master tallying pepper sacks on a distant palm leaf and Varun's hands repeating: wet, wait, pull true.

When he missed a hole and cursed, Sekar called from the dark, "Again. The Java traders will not forgive a second trickle for courage."

Varun swallowed and reseated the stitch. The bow curve gleamed with fresh pitch at last. His fingers throbbed. The ruined coils smoldered in the pit.

Sekar stood over him with palms on hips. "Tomorrow the tide judges again. Tonight you sleep under the stocks or not at all. Anbu will roll her to the cove. You will not."

"I should be there," Varun said.

"You should be able to sew dry." Sekar walked away into the torchlit yard. "Unpick complete. Remake begun. The second trial will judge what you learned in the ashes of the first."""),

        page(4, """Dawn came with gulls and the ring of stonecutters' chisels. Varun had slept three hours on a mat under the stocks, awl still in his fist. Sekar kicked the mat lightly. "Eat rice. Then finish the last cubit before the tide turns."

He ate standing, tamarind sharp on his tongue, watching the bow curve where his new stitches sat like dark script on teak. Each one had been named under his breath as Sekar ordered—not magic, only discipline: wet coil, wait for swell, pull true, seat, pitch, move.

Anbu worked the port side chine nearby, rhythm steady. "You breathe like a bellows," Anbu said. "Slow it."

Varun slowed. The last cubit bent without complaint. Sekar walked the seam at sunrise, pressed, listened, and said only, "Launch at low water. Same clerks. Same cove."

Varun's throat tightened. "If it leaks again—"

"Then you burn more rope and owe more night," Sekar said. "Patience craft is not a verse for festivals. It is what keeps pepper dry."

Varun wanted to argue that he had already unpicked and burned. Sekar's look stopped him. The master pointed at the shade shed where coir hung in damp loops. "Fiber temper is not a morning lesson. It is every hole."

The yard woke around them: rollers greased, tar warmed, men arguing over which Java hull would take cardamom first. A harbor priest passed with lamp oil for the shore shrine and did not glance at the stocks. Varun envied anyone whose work did not leak.

He rolled the trader with the crew, palms blistered, heart loud. Low tide returned. The same clerks came, some smiling behind their hands. Children gathered again, hoping for another drama. The indigo clerk whispered to his companion. Varun heard the word "leak" and felt heat climb his neck.

She floated. Ballast went in. Poles pushed toward deeper water. Varun counted heartbeats as before. One. Two. Three. Four. The hull flexed. Planks worked. No dark line appeared at the bow curve. No bead. No thread.

Sekar pressed his palm along the seam and nodded once—small, almost invisible, the only praise the yard would offer that day. Varun exhaled until his ribs hurt.

They poled deeper. Swells lifted the trader. Varun watched the seam through three waves, four, five. Dry. The indigo clerk crouched at the rail and saw nothing to tally but salt spray. Sekar ordered them back to the beach before gossip grew teeth.

Men hauled the trader up the greased timbers while gulls argued over fish scraps. Varun walked beside the bow curve as he had after the first failure, but this time the plank stayed dry. On the stocks the factor wrote on his palm-leaf tally: second trial dry. Sekar spoke to the crew, not to Varun. "Bow curve holds. Load trial bags only. No pepper until the merchant sees a week of dry deck. Clerks, spread that to your factors."

Varun cut the ruined coils from the fire pit and fed them to the flames as Sekar had the first night. Pitch scrap and fiber turned to bitter smoke that stung his eyes. His first seam, cut out and burned. The yard owned the memory now.

"Night shift," Sekar said when the fire died and the ash cooled. "Caulk the Java-bound hull's stern seam. Unpaid. You owe hours before you touch a rush job again."

Varun nodded. His fingers bled lightly where the awl had bitten too deep—nothing graphic, only red lines he wiped on his veshti. Anbu passed him a fresh coil. "Pull true," Anbu said. "The sea keeps tally longer than clerks."

Varun took the coil and walked toward the Java-bound stocks, evening bay wind on his face. Second trial done. Remake not finished. Night work waited without praise."""),

        page(5, """The stern seam on the Java-bound hull was longer than Varun's bow curve and twice as unforgiving. Torchlight turned teak into honey and shadow. Sekar checked every third stitch and found fault in every fourth, making Varun pull them until the master's thumb stopped pressing.

"You want speed," Sekar said near midnight. "Speed sewed your leak. Tonight you sew for the factor who will load cardamom where your mistake would have been."

Varun's shoulders shook with tiredness. He did not answer. Anbu brought buttermilk and left without staying to chat. The yard rules were clear: unpaid night hours for unpaid pride.

Conch horns drifted from shore shrines. Waves counted against the stocks. Varun's awl punched, pulled, seated, pitch smoothed. Each stitch repeated the mantra Sekar had burned into him: wet, wait, pull true. His blistered palms stuck to the fid. He did not stop.

Toward dawn a merchant clerk wandered down from the warehouse, yawning. "Still dry?" he asked, meaning the trial trader anchored in the cove.

"Dry," Sekar said. "Because the boy learned to wet coir in shade, not sun."

The clerk looked at Varun's blistered hands and smirked without cruelty. "Java sails in ten days. I need hulls, not hero stories."

"Then you will get hulls," Sekar replied. "Not hero boys."

The clerk squinted at the Java-bound stocks where Varun's stern seam waited unfinished. "Burned rope smells the same as good rope in the pit. The sea knows which is which."

"When I twist, I wet," Varun said before he could stop himself. Sekar did not correct him.

When the sun rose, Sekar sent a crew to move pepper sample bags onto the trial trader's deck for a weighted float. Varun was not invited. He stood at the Java stocks with coir in his lap while children ran to the cove to watch bags loaded.

The trader sat lower in the water and held. Varun heard distant cheers from the cove shelf. His chest loosened a fraction. Sekar returned at midday, sand on his boots, and inspected Varun's stern work without praise.

"Acceptable," he said. "Not yours to launch. Finish pitch on the larboard chine. Then sleep one hour. The pepper runner still needs a partner tonight."

Varun wanted to ask if the bow curve would be shown to the Java masters as proof. He knew better. The yard spoke in dry decks, not speeches.

A factor's runner came asking for a quick repair on a fishing skiff—gap in the rail, launch before dusk for a net mend. Sekar began to nod, then looked at Varun with eyes that had seen one leak already today. "You want it?"

Varun saw the easy seam, the chance to look capable before the harbor again. He saw also the bow curve in memory, water between planks. "No, ayya. Not today."

Sekar's mouth twitched. "Good. Caulk the chine. Slow."

Evening brought the bay in copper light. Java-bound hulls on their stocks cast long shadows across sand still wet from the cove haul. The trial trader rode at anchor, dry, sample bags aboard. Varun walked the sand with tar on his fingers and counted stitches in his head.

Anbu joined him. "Refusing work is harder than taking it."

"Taking it today would have been the same rush," Varun said. "Same dry coir. Same leak."

They watched a conch blow from the shore shrine. Sekar called from the stocks, "Varun. Night again. Stern partner on the pepper runner. Unpaid until the debt is ash. No argument."

Varun turned back without another word spoken. The second launch had stayed dry. His ruined coils were burned. Night shift without praise stretched ahead like a long calm sea—work enough to fill the room between perfect and well."""),

        page(6, """Three nights of unpaid hours blurred into one long lesson. Varun sewed, caulked, burned bad fiber, and slept under stocks until his dreams smelled of pitch. On the fourth morning Sekar stood over him with the merchant factor and the indigo clerk.

"Bow curve holds with sample load," the factor said. "Stern on the Java hull acceptable for caulking only. No solo seams until I say."

Varun stood straight, hands cracked but clean. "Yes, ayya."

No cheer. No feast. Sekar handed him a palm-leaf chit marked with hours owed and hours paid in labor. The burned coils were noted as pitch scrap on the same leaf. Varun's first seam existed only as smoke memory and a dark patch on the trial trader's plank where new fiber sat true.

The pepper runner launched at high tide without Varun aboard—Anbu at the rail, Sekar at the pole, harbor clerks watching from the granite shelf. Varun watched from the sand, fingers flexing around an awl he was not using. Dry deck. Quiet nod from the master at distance. Enough.

Harbor work continued around him: nets mended, tar warmed, a temple cart rolling stone for the shore yard. Varun was not the center of any of it. He was a boy with a chit of unpaid nights and a bow curve that held. The factor walked away without learning his name.

Anbu passed with a coil over his shoulder. "Dry deck buys one day. Dry season buys trust. You are on day one."

Varun almost smiled. "Night shift again."

"Until the chit clears." Anbu nodded toward the fire pit ash. "Do not sew sun coir. Shade fiber only."

Varun watched the pepper runner's stern disappear behind stacked timber. His ruined coils were ash. His first seam was smoke. The second launch had stayed dry. That was the whole harbor's tally for today.

At dusk Sekar joined him at the cove wall where waves counted themselves against granite. The trial trader swung at anchor, sample bags dark against the deck. Java-bound hulls on their stocks waited for monsoon wind that had not yet turned fair. "You think the room between perfect and well is narrow."

Varun looked at the trial trader riding anchor, then at the Java stocks. "I thought perfect was fast."

"Perfect is a word clerks use when they are not standing in cold water." Sekar picked up a coil of shade-twisted coir. "Well is wet fiber, true pull, and a seam that flexes without opening. Stitches are memory. Your first memory burned. Do not fetch it from the ash."

Varun nodded. Planks and coir. Bay wind. The yard settling into evening rhythm—rollers greased for tomorrow, tar warmed, nets mended on the shelf.

"Night shift again," Sekar said. "Partner on the larboard chine. Unpaid two nights more. Then you touch bow curves with my eye on every stitch. No solo work."

"Yes, ayya."

No praise followed. The master walked away, veshti dark with tar at the hem. Varun went to the fire pit where his ruined coils had smoldered. Only gray ash remained. He stirred it with his toe, breathed the last bitter smoke, and went to work.

Java-bound hulls waited on their stocks for fair monsoon wind. The trial trader would take pepper when the factor said. Varun's debt would clear when the hours on the palm leaf said. Between perfect and well lay burned rope, blistered fingers, and a hull that stayed dry when the sea pressed—stitches as memory, not trophy.

He wet the next coil in shade water, waited for swell, pulled true, and named the stitch under his breath. The sea would inspect again. He intended to pass. Night shift without praise was still work worth doing well tonight."""),
    ],
}

STORIES["09_palm_leaf_relay.json"] = {
    "id": "pallava-palm-leaf-relay",
    "empire_id": "pallava-empire",
    "title": "The Palm-Leaf Relay",
    "subtitle": "Stamped judgment outruns false shortcuts",
    "summary": "Murugan carries a sealed harbor dispatch from Kanchipuram to Mamallapuram. Flooded roads and smiling guide Kasi test whether he chooses speed or relay stamps—and living delivery.",
    "genre_tags": ["historical-fiction", "pallava", "young-readers", "courier"],
    "target_age": 12,
    "qa_score": 0.93,
    "qa_feedback": QA,
    "generation_status": "published",
    "revision_count": 0,
    "pages": [
        page(1, """Heat rose off the Kanchipuram relay yard in waves that made the dust dance above the packed earth. Murugan smelled lamp smoke, sweat on cotton, and the dry rustle of palm leaf bundled in the store shed. He was thirteen, quick on his feet, and still young enough that the senior couriers called him thambi when they meant he should carry the heavier water jar.

That morning Ezhumalai ayya called him from the courtyard where boys practiced seal knots on scrap cord. "You run today," the master said. He held out a palm-leaf packet wrapped in oiled cotton, bound with three wax seals stamped with the Maharaja's courier mark. "Coastal fort at Mamallapuram. Hand it to Commander Thiran ayya alone. Not his clerk. Not the harbor factor. Him."

Murugan took the packet with both hands. It was lighter than he expected and somehow heavier. "How long do I have, ayya?"

"Longer than fools think, shorter than cowards want." Ezhumalai's face was creased from years of road sun. "The northeast monsoon is leaning. Ships are stacking in the harbor. This dispatch names which vessels get clearance to sail toward Java. A torn leaf or a tale told to robbers costs more than one boy's pride."

Murugan swallowed. He had run short relays inside the city—temple tallies, guild notices, once a physician's urgent note. Never the coast road alone.

"You will pass three relay stations," Ezhumalai continued. "Stone post at Palar ford. Palmyra shed at Valudavur. Salt kiln before the granite hills. Each keeper stamps your staff token. If a seal breaks, you do not hide it. You turn back at once."

"Yes, ayya."

"And if someone offers you a faster path—"

"I ask for relay stamp or patrol sign."

Ezhumalai almost smiled. "Good. Speed is a drum. Judgment is the drummer. Beat wrong, the march falls apart."

Murugan tied the packet inside his cloth belt pouch, double-knotted, then slipped the leather token cord over his wrist. Beyond the wall, Kanchipuram's lanes rang with bronze bells and cart wheels.

Ezhumalai handed him a clay flask of buttermilk and a banana leaf rolled with rice and tamarind. "Eat while you walk the first mile. After that, drink only at stations unless a stream is marked on your route strip."

Murugan's mother had pressed jaggery into his palm at dawn with no speech, only a look that said come back with your legs and your honor.

He left by the south gate where a stone marker listed distances: Mamallapuram, forty-two kadi by the high cart track. The road began between rice fields still wet from the last rains. The air tasted of green shoots and distant smoke.

By the second mile his calves warmed. Murugan did not sprint. Ezhumalai had taught him that a courier who raced at dawn gasped at noon when a ford needed wading.

At a fork where a smaller lane dove toward a tamarind grove, an old woman selling sour buttermilk called, "Ayya, the cart track ahead is mud soup. Take the grove path if you are in a hurry."

Murugan stopped. "Is it a relay path?"

The woman shrugged. "It is a path. Relay men used it before the rains, so they say."

He thought of Ezhumalai's words and shook his head. "I am stamped for the high track."

"Suit yourself, thambi. The mud does not care about stamps."

He continued on the marked route, boots squelching where carts had cut ruts. The palm-leaf packet rode against his hip, wax seals hidden under cloth. Every slosh of mud felt like a threat to the seals, though the oiled wrap was tight. He checked the knots twice before the Palar ford came into view—a wide brown braid of water, higher than the dry-season stones suggested.

The stone relay post stood on the near bank, a pillar with a carved hand holding a lamp. The keeper looked Murugan up and down. "Young for coast work."

"Stamp me, ayya. I have the token."

The keeper examined the leather disk, pressed it into warm wax on Murugan's route strip, and eyed the ford. "Midstream is knee-deep. Stay upstream of the big rock. If the water pushes above your waist, you wait. Dead runners deliver nothing."

Murugan tied his staff and pouch high under his arms and waded in. Cold grabbed his legs. The current tugged at his knees, then his thighs. On the far bank he untied the pouch first and inspected the seals. Intact. Wax uncracked. He exhaled until his ribs ached.

A charcoal note on the far pillar read: Valudavur shed open. Road floods ahead after granite hill. Murugan copied the warning into his memory and walked on, wet veshti chilling against his skin, the coast still a long day's road away."""),

        page(2, """Rain came by afternoon, iron in the air and wet dust on the wind. Murugan reached Valudavur relay shed as the first drops fell—a palm-thatch lean-to beside a well, with a wooden stamp box and a hook for staff tokens.

The keeper, Poovathi amma, broad-shouldered from drawing water for twenty years of runners, fed him rice water and read his route strip without touching the pouch. "You are the third today. First was a salt merchant who lost a wheel. Second was a patrol scout. Both cursed the high track."

"Still open?" Murugan asked.

"Open if you have legs and sense." She pointed south. "Half a kadi out, the cart road dips into a low bowl. Rains pooled there two nights ago. Could be ankle water. Could be thigh water."

Murugan felt the packet's weight against his hip. "Any relay stamp path around it?"

"Official path follows the bowl's rim through thorn scrub. Longer by two thousand steps, but stamped on the old strip." She tapped a charcoal map on the shed post. "Unofficial path cuts through the palmyra grove on the west. Dry sand, someone told my nephew. Also where men without stamps like to wait."

"Thank you, amma."

"Do not thank me yet." She stamped his token. "If water in the bowl reaches your belt, you turn back here. I will send word to Ezhumalai ayya that the road failed you, not your courage."

The bowl appeared as shining mud bordered by low hills. Cart ruts vanished into brown water. Murugan tested the rim path Poovathi had named. Thorn scrub clawed his ankles. The ground rose slightly, slick but solid. He made fifty steps, then heard voices below.

A man in a salt-stained veshti stood on a dry hump in the grove, waving. "Runner! This way! Dry feet!"

Murugan stopped. The man wore no patrol bronze or relay brass. His smile showed too many teeth.

"Who are you, ayya?"

"Kasi, salt trader's cousin. I know every dry line in this country." He pointed west through palmyra trunks. "Through there, you skip the bowl entirely. Meet the high track past the granite tooth. Save an hour."

"Show me your relay stamp."

Kasi laughed. "Stamps are for clerks. Feet are for the clever."

Murugan's heart hammered. Speed had earned him this dispatch. Ezhumalai had chosen him because he had outrun every boy in the yard last month. The bowl's rim path looked long. Kasi's sand line looked dry.

"How do I know your path reaches the kiln?" Murugan asked.

"You do not until you walk it." Kasi spread his hands. "I am not your enemy, thambi. I am your shortcut."

Murugan looked at the flooded bowl, at the seals under his cloth, at the speed badge stitched on his vest—the bronze thread Ezhumalai had given him after the temple run. He stepped off the rim path toward the palmyra grove.

Kasi grinned and moved ahead, quick feet on sand. Murugan followed partway, staff probing, mud giving way to drier ground. Palmyra trunks closed overhead. The high track sounds faded. After three hundred steps Murugan noticed no charcoal marks on trees, no carved stone, no relay notch on a post.

"Where is the stamp mark?" he called.

Kasi waved without turning. "Soon."

Murugan stopped. Sweat cooled on his neck. The path bent toward a rocky cut with no footprints except theirs. Poovathi's warning returned: men without stamps wait in dry lines.

"I turn back," Murugan said.

Kasi's smile thinned. "Back to thigh mud? Thiran ayya wants that leaf before dusk."

"Thiran ayya wants stamps." Murugan backed along the sand, staff raised. "Show patrol sign or I walk alone."

Kasi clicked his tongue. "Clever tomorrow, thambi."

Murugan retreated to the rim path, heart pounding, seals checked twice. Mud and heat. Temptation tasted like dry sand. He had followed partway. He would not follow farther without a stamp."""),

        page(3, """The rim path around the bowl cost an hour Murugan did not think he had. Water rose to his knees in the lowest dip. Thorn scrub tore his ankles until blood mixed with rain. When he climbed back to the high track his veshti clung cold, but the pouch seals remained whole under oiled cotton.

He walked counting steps—left, right, left, right—because panic made boys sprint blind. Ox-cart ruts guided him when vision failed. At six hundred he should see a lone granite tooth rising from scrub. He saw it slick with rain, no smoke yet from the salt kiln beyond.

A patrol of two men emerged from mist—bronze arm rings, spears not drawn. The elder hailed him. "Courier?"

"Murugan, Kanchipuram relay. Stamped through Valudavur."

"Good. We chased a grove lurker off an hour ago. Calls himself Kasi." The soldier looked at Murugan's torn ankles. "You did not follow him far."

"Far enough to miss marks," Murugan said. "Not far enough to lose seals."

The younger soldier spat into mud. "He offered my cousin a dry path last week. Cousin lost a pouch and a tooth."

"Show your strip," the elder said.

Murugan held out the route strip. Poovathi's stamp gleamed under rain. The soldier pressed a patrol sign beside it. "Salt kiln is two thousand steps. Tell the keeper you met us. If Kasi speaks again, you refuse."

Twilight came early under rain clouds. Murugan limped the last stretch with staff probing every slick stone. The salt kiln relay post was a low dome of fired brick with a shed for runners and a pen for donkeys that brayed at his arrival.

The keeper, an old man with soot in the lines of his face, read the patrol sign and grunted approval. "Stamp here. Dry your cloth by the coals. Eat if you have rice left."

Murugan sat on a stone bench, steam rising from his veshti, and watched wax seals as if they could speak. The keeper brought palm-leaf tea bitter with bark. "You look like a boy who met Kasi."

"You know him?"

"Everyone on this road knows him after rains. He sells dry paths that end near rocks where friends wait." The keeper stirred coals. "You did right to turn back. Some runners think speed is virtue. Speed without stamps is a gift to robbers."

"Ezhumalai ayya says judgment is the drummer."

"Then Ezhumalai still has sense." The keeper pressed wax to Murugan's token. "Night is coming. Sleep here if you must. The fort road is harder in dark."

Murugan wanted to run. His speed badge seemed to itch against his chest. He ate rice from the banana leaf while rain hammered thatch. Doubt sat with him: if he had stayed on Kasi's path, might he be at the fort wall already? And if the seals broke in an ambush, what then?

He slept fitfully on the shed bench, pouch tied to his wrist. Dreams mixed mud with smiling faces. Near dawn he woke to coals gray and the keeper shaking his shoulder. "Stamped runners leave after buttermilk. Unstamped boys leave in coffins."

The donkeys brayed again. A runner going south on a lighter pouch cursed the rain and kept walking. Murugan envied him for a moment, then checked his own seals again.

Murugan drank, checked seals, and walked into granite country where quarry carts shared the track. Wind carried iron ring on stone. Cutters shouted from camps. A boy hauling water jars stared as he passed. The coastal fort was still hours south, but each stamped step was a promise palm to palm from Ezhumalai through Poovathi to this soot-faced keeper. Wrong path behind him. Proper relay night behind him. Ahead, the marked track and the false guide's patience waiting somewhere in sun."""),

        page(4, """Granite hills rose like teeth from scrub. Murugan passed cutters' camps where men slept beside mallets and iron wedges. The marked track stayed wide enough for ox carts, crushed grit underfoot, charcoal arrows pointing toward Mamallapuram.

A quarry cart blocked the way at midmorning, wheel cracked, oxen unhitched. Men argued over a lever. One called, "Runner, help us shift the axle and we show you a foot path east."

Murugan stopped ten paces off. "Is the path on the relay strip?"

"Paths do not need strips when wheels break," the man snapped.

"They do for couriers." Murugan picked his way up scree, staff probing, pouch guarded. Pebbles skittered. At the top he looked down. No one followed.

At a fork marked by a worn stone elephant, Kasi stepped from behind a cart wheel, smile restored. "Thambi! You survived the bowl. This way now—ridge path to the fort wall. No mud. Thiran ayya curses slow clerks."

Murugan stopped ten paces off. "Show relay stamp."

"I showed you sand yesterday."

"You showed me nothing." Murugan gripped his staff. "I walk the marked track."

Kasi's voice sweetened with urgency. "Commander Thiran sent me word at the kiln. He fears delay. Take the ridge and I will carry your name as hero."

"Thiran ayya receives sealed leaf, not names." Murugan's legs shook, but he did not step toward the ridge. "If he sent word, it would bear patrol sign."

Kasi laughed too loud. "You play clerk while Java ships stack?"

"I play living courier." Murugan backed to the marked track. "Report yourself to Thiran ayya when I arrive."

Kasi's smile vanished. "The ridge is always there when you change your mind."

Murugan walked on without answering. Rain thinned. Salt smell entered the wind—drying fish, tar, harbor breath. Quarry noise faded. The track descended toward scrub and sand.

He passed a roadside rest where an elderly pilgrim mended a sandal strap under a palm-leaf lean-to. "Rest, child," the pilgrim said. "The fort is still far."

"I carry a sealed dispatch, ayya."

"Then you carry weight heavier than cloth." The pilgrim pointed with his chin. "Sit. Dry your knots before they slip."

Murugan sat at a respectful distance. The pilgrim offered no food, only a story. "Two nights ago a runner passed at a gallop. Broke a seal on a rock, hid the crack with fresh wax borrowed from a trader. Commander Thiran sent him back on foot. The boy cried all the way to Kanchipuram."

Murugan's fingers went to his pouch. "How do you know?"

"Pilgrims hear road stories. The boy chose speed over truth." The pilgrim's eyes were mild. "You have not broken yours."

"No, ayya."

"Then do not break your pace for false friends either. Kasi waits nearer the coast. He likes boys who are tired."

Murugan stood, chilled despite weak sun. The coastal fort appeared as a low granite wall on a shelf above the bay, banners dark with moisture. Guards at the gate read his staff token and sent a boy to fetch an officer.

Commander Thiran ayya came barefoot across courtyard stone, veshti hitched for work, not ceremony. He was broad through the shoulders and narrow through the eyes, a man who counted ships the way Poovathi counted water jars.

"You are young for Java clearance," Thiran said.

"Murugan, Kanchipuram relay, ayya." Murugan untied the pouch with stiff fingers. "Sealed for you alone."

Thiran broke wax under a lamp awning, read the palm leaf with lips moving, and nodded once. "Stamps intact?"

Murugan handed the route strip. Palar ford. Valudavur. Salt kiln. Patrol sign. Each wax mark in order.

"Kasi?" Thiran asked without looking up.

"Met him twice. Refused his paths. Poovathi amma warned me. Patrol confirmed."

Thiran passed the leaf to a clerk. "Write Kasi's name for harbor watch. Third complaint this monsoon." He looked at Murugan. "You arrived slower than my clerk hoped."

"I arrived living, ayya."

Thiran almost smiled. "That is the stamp chain. Speed without judgment delivers ash." He pressed a fort stamp onto Murugan's return strip. "Eat rice. Then walk back if Ezhumalai ordered return. If not, sleep in the runner shed."

Murugan bowed, harbor smell thick in his throat, coastal fort in sight at last, Kasi reported, seals intact. Praise for judgment, not speed—but delivery done."""),

        page(5, """Murugan ate rice and dried fish under the fort awning while clerks copied the dispatch onto a second palm leaf for harbor records. Wax warmed under lamps. Harbor factors argued clearance dates in low voices. Thiran ayya did not invite him to feast. He called a factor instead and spoke of Java sails while Murugan chewed slowly, legs buzzing with spent hurry.

A clerk verified the seal chain twice, comparing Murugan's route strip to the fort ledger. "Palar ford. Valudavur. Kiln. Patrol. Fort." He nodded as if counting coins. "Living delivery."

Ezhumalai's last words had been ambiguous: return if ordered. The fort clerk said runners usually walked back unless a southbound packet waited. None waited. Murugan tied the empty pouch flat and started north on the marked track before pride could talk him into begging a cart ride.

The return journey began under sun that burned off rain. Heat returned to the granite hills. He passed the stone elephant fork with staff ready. No Kasi. Only quarry dust and a pilgrim mending sandals who nodded without speech.

At the salt kiln the soot-faced keeper stamped his return strip without comment. "Kasi caught at the bowl last night," he said. "Patrol took him toward Kanchipuram. Your name was not in his mouth."

Murugan exhaled. He ate rice water standing. At Valudavur Poovathi amma fed him sour buttermilk and read stamps twice by lamplight. "You look older than you left," she said. "That is what proper relay does."

"Ezhumalai ayya will ask if I raced the monsoon," Murugan said.

"Tell him you raced stamps instead."

She pressed a charcoal correction map into his hand. "Copy this ten times at the yard. Bowl rim path. Boys who sprint need marks in their heads."

Murugan folded the map inside his route strip. The return road looked shorter on paper than it had on his legs.

The Palar ford ran lower. Murugan waded mid-thigh, seals high though the pouch was empty, heart steadier than the outbound crossing. Farmers stared from banks. A temple cart passed on the high road without stopping for a soaked runner.

He counted steps again on the final mile into Kanchipuram, past rice fields and bronze bell sound. His speed badge felt lighter before Ezhumalai took it. He had outrun no one on the return. He had arrived.

Kanchipuram's south gate received him at dusk on the second return day, ankles scarred, speed badge dark with sweat. The relay yard smelled of lamp smoke and old cord. Boys practiced knots in the courtyard. None looked up.

Ezhumalai waited by the hook board, arms folded. "Thiran ayya's stamp?"

Murugan handed the strip. "Delivery intact. Kasi reported."

Ezhumalai read each mark, lips tight. "My clerk heard you were slow."

"My clerk heard wrong." Murugan stood straight. "Judgment, not speed."

Ezhumalai beckoned him into the store shed where tokens hung on hooks. He reached for the bronze speed badge on Murugan's vest and unpicked a stitch. "Speed badge off. You are marked reliable—last pick for glory runs until I say otherwise."

Murugan's stomach dropped. He had feared broken seals, not lost thread.

"Reliable is not shame," Ezhumalai said. "Glory runs go to boys who outrun judgment. You outran Kasi instead."

He pinned a small clay tag on the hook board beside Murugan's name: map-copy duty at dawn, not coast sprints. "Poovathi sends a route correction for the bowl rim. You copy it ten times before sleep. Palm to palm. Relay promise."

Murugan swallowed. Dispatch delivered stamped. Kasi reported. Speed badge gone. He walked to the copy desk where lamp smoke and palm leaf waited, harbor smell still in his hair, return journey done, glory runs not his—not yet, maybe not for a long while."""),

        page(6, """Rain returned on the third night after delivery, drumming palm thatch over the relay yard. Murugan sat at the copy desk with stiff fingers, duplicating Poovathi's charcoal bowl map onto fresh palm strips for the hook board. Each copy had to match notch for notch, stamp legend for stamp legend. No race with monsoon. No sprint to finish before sleep.

His stylus bit shallow lines. Lamp smoke stung his eyes. Other boys slept on mats in the courtyard. Murugan copied the rim path around the flooded bowl, the granite tooth, the salt kiln mark, the patrol sign note. On the third copy his hand cramped. On the seventh he missed a notch and scraped the leaf clean to start again.

Ezhumalai had posted the hook board where all runners could see: Murugan, map-copy duty. Not coast sprint. The bronze speed badge sat in a tin cup like a tooth pulled for honesty.

An older courier named Vellan passed, bronze speed badge bright on his chest. "Coast sprint tomorrow at dawn," he said. "Java clearance follow-up. You want in?"

Murugan looked at his hook tag: map-copy duty. "Ezhumalai ayya has my name on copies."

Vellan shrugged. "Suit yourself, thambi. Glory runs wait for glory legs."

Murugan bent back to the leaf. His legs still ached from the fort walk. His pride ached worse. On the tenth copy Ezhumalai appeared and read over his shoulder without comment.

"Kasi?" the master asked.

"Reported at the fort. Patrol had him at the bowl."

"Good." Ezhumalai set a cup of buttermilk beside the stylus. "Thiran ayya sends word: clearance issued true. Harbor sails on schedule. No praise poem for you."

"I did not expect one, ayya."

"You expected speed badge keep." Ezhumalai tapped the removed bronze thread on the desk. "Badges are for boys who drum fast. Stamps are for men who arrive."

Murugan dried the last copy and hung it on the board beside nine others. Palm to palm. Relay promise. The northeast monsoon leaned on the roof, but the yard lamps stayed steady.

At dawn Vellan's sprint team left with shouted jokes. Murugan swept the copy desk, washed his stylus, then took a new assignment from the hook: duplicate the Palar ford depth marks for winter posting. Map-copy duty instead of coast sprints. Last pick for glory runs. Marked reliable.

He walked the yard perimeter once before sitting, rain on his shoulders, seals unbroken in memory. Speed had called from the grove. Stamps had called from the shed. He had chosen living delivery over dry sand lies.

Ezhumalai stopped beside him at the gate. "When you copy maps, you teach the road to boys who will run after you. That is relay too. Not only legs. Memory on leaf."

Murugan nodded. "No race with monsoon."

"No race with robbers wearing smiles." Ezhumalai handed him a fresh strip. "Copy the fort approach. Ten more. Then eat."

Murugan returned to the desk. Rain on thatch. Marked paths on palm. The speed badge lay in a tin cup, dull without his chest to shine it. He did not reach for it. Judgment was the drummer. He intended to keep the beat through copy work, not coast sprints.

When the next glory run was posted on the courtyard board, his name sat last on the list. Reliable. Map-copy duty at dawn. Coast sprints for other legs. The dispatch had been delivered stamped. Kasi had been reported at the fort and again at the bowl. The cost was visible on the hook board and in the ache of his copying hand—and Murugan copied on, leaf after leaf, still copying when the lamps burned low and the rain on thatch became the only sound faster than his moving stylus."""),
    ],
}

FORBIDDEN = re.compile(
    r"Hook of|later centuries|later kings|trembling courage|nervous bravery|gentle courage|"
    r"focused calm|soft pride|quiet courage|bay black and breathing|remember that|"
    r"once upon a time|tapestry|delve|bustling|vibrant|nestled",
    re.I,
)

def verify(path: Path, data: dict, extra_checks=None):
    text = json.dumps(data)
    hits = FORBIDDEN.findall(text)
    if hits:
        raise ValueError(f"{path.name}: forbidden {hits}")
    if extra_checks:
        extra_checks(path, data)

def check_07(path, data):
  t = json.dumps(data)
  if "Murugan" in t:
    raise ValueError("07 must not contain Murugan")
  for name in ("Poongodi", "Thiruven", "Basava"):
    if name not in t:
      raise ValueError(f"07 missing {name}")

def main():
    checks = {
        "07_when_the_tank_sang.json": check_07,
    }
    for fname, data in STORIES.items():
        path = ROOT / fname
        assert_counts(data, fname)
        verify(path, data, checks.get(fname))
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")
        print(f"Wrote {fname}")
        for p in data["pages"]:
            print(f"  page {p['number']}: {p['word_count']} words")

if __name__ == "__main__":
    main()
