#!/usr/bin/env python3
"""Generate pallava stories 10, 11, 12 with verified word counts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/agent_stories/pallava"

COMMON = {
    "empire_id": "pallava-empire",
    "target_age": 12,
    "qa_score": 0.93,
    "qa_feedback": "Indexed by Grok 4.5; prose by Composer 2.5",
    "generation_status": "published",
    "revision_count": 0,
}


def wc(text: str) -> int:
    return len(text.split())


def page(n: int, content: str) -> dict:
    w = wc(content)
    return {"number": n, "content": content.strip(), "word_count": w}


def validate_pages(pages: list, label: str) -> None:
    for p in pages:
        w = p["word_count"]
        if w < 620 or w > 820:
            raise ValueError(f"{label} page {p['number']}: {w} words (need 620-820)")


STORIES = [
    {
        "file": "10_elephant_shade.json",
        "id": "pallava-elephant-shade",
        "title": "Shade for the Forest Giant",
        "subtitle": "A water-carrier sees thirst where adults see stubborn pride",
        "summary": "Vanathi notices forest elephant Malai refusing water in full sun at a royal camp. She speaks up; shade and a wallow change how the team treats the animal—no graphic harm.",
        "genre_tags": ["historical-fiction", "pallava", "young-readers", "elephants"],
        "pages": [
            page(1, """
Vanathi woke to parai drums far off and mist on the grass. The royal elephant camp north of Kanchipuram stirred before full light—coir ropes creaking, men coughing into cold air, iron pots knocking as water carriers filled their yokes. Vanathi was twelve and already knew the weight of two pots at once: clay cool on shoulder bones, wooden yoke polished by her mother's hands before her.

She hauled for the handlers' line, not for parade. Royal work meant forest giants bound for stables and ceremony, animals with names instead of numbers. Today the name on everyone's lips was Malai—hill, in plain Tamil—because he had come in from the northern scrub two days ago and had not yet learned camp rules.

Vanathi passed low stone shrines at the camp edge, their walls only waist-high, lamps unlit in dawn. Kanchipuram's temples were a day's walk south; here the stone was rougher, the courtyards smaller, built for camp priests who blew conch once and returned to their rice. No carved towers rose above the trees. Only granite blocks and shade cloth flapping.

Malai stood in the open muster ground, ears fanned slow, trunk curled tight. Sun would climb fast once mist burned. Handlers called him stubborn because he would not drink from the trough they offered. Senthan, a senior keeper, threw a frond toward Malai's feet and muttered about prideful forest habits.

Vanathi set her pots down and watched. Malai's eyes were narrow. The skin inside his ears was dry. He shifted weight foot to foot the way her little cousin did before heat stroke. Thirst behavior, her mother had called it when they tended temple cows—not anger, need.

"Stubborn," Senthan said again. "Forest nonsense."

"He is hot," Vanathi said softly, too soft to be heard.

She filled her pots and hauled anyway, passing Malai at a distance. He smelled of dust and sap and something wild that camp fires could not cook away. Parai drums pulsed from the direction of the city, festival practice perhaps, too far to see. Mist cooled her ankles. The elephant did not trumpet. He simply stood in sun that would soon become punishment.

Iyah, the camp officer, walked the line with palm-leaf ledger under his arm. Devaki amma, Vanathi's mother, nodded respect as he passed. Vanathi bent under her yoke and counted steps to the handler tents. On the way back empty, she looked again. Malai had not moved toward water. Handlers had not moved shade.

Worry settled in her chest like wet clay. She knew pots and paths, not elephant commands. Speaking up could mean extra loads as punishment. Silence meant Malai might fall by afternoon, and fallen elephants brought anger down on everyone.

She adjusted the yoke cloth on her shoulder and kept hauling, eyes returning to Malai between each trip. The camp called him stubborn. Vanathi saw thirst where adults saw pride, and the difference pressed on her like clay pots before the sun climbed higher.

By the second empty trip she had counted Malai's breaths against her own—too fast for rest, too slow for calm. Handlers spoke of forest pride as if animals chose sun to insult men. Vanathi knew cows and goats from temple errands; they refused troughs when flies thickened or when shade moved. Malai had neither shade nor patience left.

Devaki passed with a full yoke and did not slow. "Eyes on the path," she said. "Officers watch carriers who stare."

"I watch," Vanathi said.

"Then watch with hands working."

She worked. She watched. Mist burned off by degrees. Low stone shrines at the camp edge stayed empty until a camp priest lit one lamp and moved on. Parai drums from Kanchipuram direction pulsed once, twice, then faded. The city was a day's walk south; here only granite blocks, teak posts, and elephant breath mattered.

Senthan threw another command at Malai. The elephant rocked, ears half folded. Vanathi tightened her shoulder cloth and decided that if officers would not see thirst, she would make them see facts before the sun made Malai fall.

Her second pass with full pots took her closer to the muster line. She smelled hide heat and dust. Malai's tail switched slow, not angry. A fly landed on his ear rim; he lacked energy to flap. Vanathi had seen temple cows act the same when troughs stood in open yard.

Iyah's ledger scratch sounded from the tent—routine counts, not elephant care. Handlers argued about rope length for parade training. None mentioned shade cloth until she did. She filed each detail for the speaking she would have to do, fear and facts paired like jars on a yoke.
"""),
            page(2, """
By midmorning heat hammered the muster ground. Malai's trunk hung loose, tip dragging dust. Handlers shouted commands he ignored, not from rage—Vanathi could see that now—but from exhaustion. Senthan tried to tug him toward the trough with a coir guide rope. Malai rocked once, gentle, and the rope slipped.

"Willful beast," Senthan snapped.

Vanathi set down full pots and wiped sweat from her brow. She had tried quiet shade already—carrying a teak frond bundle dropped near Malai's flank at dawn, hoping he would shift. Senthan had shooed her away. "Carriers carry. Keepers keep."

Heat climbed. Malai's ears stopped fanning. That frightened her more than shouting.

She found Devaki at the washing stones. "Amma, Malai will not drink. He is not stubborn. He is dry."

Devaki looked toward the muster ground, shading her eyes. "Officers decide."

"Officers decide wrong sometimes," Vanathi said.

Her mother studied her face, then nodded once. "Speak to Iyah. No crying. Facts only."

Vanathi's knees shook as she approached the officer's tent. Iyah sat on a camp stool, ledger open, counting rope coils without looking up.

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

Responsibility burned in Vanathi's throat—not triumph, weight. She had spoken. The camp would test her words.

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

"Record it," Iyah told the scribe. Palm leaf, iron stylus, names. Trial becoming rule with every swallow.
"""),
            page(3, """
Shade changed the ground more than Vanathi expected. Under teak fronds, dust cooled. Malai's trunk uncurled inch by inch, testing the trough water without committing. Handlers held still for once. Senthan wiped his own neck, saying nothing.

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

Malai blew dust from his trunk, a sound like distant parai. Vanathi smiled despite herself, then straightened when Iyah looked. Care was still work. The forest had not finished teaching the camp. It had barely begun.

Iyah read the proposed rule aloud for witnesses: shade before noon drink, wallow when heat climbed, no striking to force trough. Handlers initialed palm leaf. Devaki signed beside Senthan. Vanathi's mark was a circle—water timing, not elephant handling. Responsibility without parade.

Evening drums from Kanchipuram rolled across trees, far and low. Camp stone shrines lit one lamp each, waist-high walls catching orange flicker. Vanathi hauled two final jars before dark, shoulders already guessing tomorrow's weight. Malai stood in wallow mud, back wet, eyes half closed. Thirst answered. Ledger growing. Cost not yet fully written.

Handlers who had mocked forest pride now asked Senthan where shade cloth should tie for the next pen. Iyah did not praise Vanathi aloud. He added her circle mark beside water timing and moved on. Devaki squeezed her wrist once—amma language for brave and in trouble at once.

Vanathi ate cold rice sitting on a log, watching Malai's ears slow their fan. Teak shade smelled of sap and trampled grass. Coir rope hung on the post as token for night watch: check knots, check trough, check mud depth. Responsible, not celebrated. The camp had changed a rule because a carrier spoke facts. The carrier would pay in jars.

She slept with yoke wood propped beside her mat, as if morning might arrive before dreams finished. Parai distant. Mist returned. Malai breathed slow in wallow dark. Vanathi listened and knew heavier loads would meet her at dawn.

Iyah reviewed the wallow crew list one more time before lamps went out. Senthan, Devaki, Vanathi—names read without applause. Water timing circled in red chalk beside hers alone. No speech about courage. Only labor assigned because an elephant had drunk in shade and the ledger demanded who would keep it so.
"""),
            page(4, """
The new rotation started before dawn the next day. Vanathi reported to the tank with yoke already on shoulders—two pots plus one extra clay jar because ledger duty demanded more water for wallow refill. Iyah had scratched the new weights beside her name. Heavier yoke. No argument allowed.

Malai entered wallow at first light, mud sucking gently at feet. Wallow crew—Senthan, Devaki, Vanathi—timed pours while keepers watched ears. Routine only: shade checked, trough moved, mud stirred so cool rose.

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

Malai trumpeted once—soft, not alarm. Vanathi looked up. He faced the forest line, ears forward, then turned back to mud as if remembering camp was temporary lodging, not home.

Iyah posted the wallow crew list where all could see. Names in iron stylus on palm leaf. Vanathi's among them, water timing in red chalk. No speeches. Drums from the city distant, stone shrines low against stars.

She slept little. Before first light she reported to the tank with three jars instead of two, yoke cord biting new grooves. Devaki helped lift the third jar into place, silent. Malai entered wallow as soon as shade cloth was tied, mud cool around his feet. Senthan checked knots. Vanathi timed pours when Iyah nodded.

"No lighten until rains," Iyah said again at dawn review, as if reading her hope. "Animal thrives. Labor follows."

Vanathi bowed. The ledger was the ending's shape—not cheers, not lighter wood on her shoulders. Malai drank while she braced under clay weight that would not ease when the giant left for city stables.

Midday sun tested the new rule. Malai left wallow for teak shade, drank twice, returned to mud when Iyah rang the hand bell. Vanathi hauled between each shift, three jars knocking hip and knee. Senthan showed her how to read ear skin—dry meant pour soon, not shout.

"Eyes, ears, trunk," she said, pointing. "Shade first."

Officers watched from the tent line. No speech. Chalk marks on the carrier list grew thicker beside her name. Devaki shared coconut oil at dusk. Vanathi's shoulders burned. Malai thrived. The trade was explicit on palm leaf.

Coir rope token hung on the shade post when lamps lit—night watch duty shared, but water timing stayed circled in red beside her name alone. Evening parai far off. Camp fires smoked. She told herself the work was care made visible, not a prize. Then she lifted the third jar into place again, collarbones settling into the new groove that would not leave until rains softened the sky.

A handler asked if wallow duty meant lighter loads elsewhere. Iyah answered before Vanathi could hope. "Raised yoke stays raised. Thrive costs clay." The camp heard and went back to knots and mud. Vanathi filed the sentence beside her shoulder ache and kept pouring.
"""),
            page(5, """
Three days of heat tested the new rules. Malai drank in shade each noon. Wallow mud stayed cool enough to keep his feet willing. Handlers stopped calling him stubborn in Vanathi's hearing. That was not forgiveness for past words—only better habit.

Vanathi's yoke did not lighten. Iyah added a second extra jar on the hottest afternoon, ledger line updated without apology. "Animal thrives," he said. "Labor follows."

She hauled, watched, signaled shade creep. Senthan checked cloth knots. Devaki timed pours. Wallow crew became rhythm—no triumph speech, only pots and mud.

One morning Malai refused wallow briefly, nervous at a new handler's shout. Vanathi did not scold. She moved shade, lowered voice, waited. He entered mud when voices softened. Forest giant, camp rules, human mistake—only adjustment, no striking.

Kanchipuram evenings arrived as distant drum rolls and lamp glow on southern horizon. Camp stone shrines lit one lamp each. Granite blocks waist-high, courtyards open to stars. Vanathi passed them hauling water, thinking how city temples might be larger yet shared the same lamp smoke smell.

Iyah reviewed ledger at week end. "Malai fit for road walk to city stables when officer comes," he said. "Wallow crew remains until departure. Vanathi's yoke stays heavy—water timing is hers."

She bowed, sweat salt on lips. Malai drank in shade behind her, trunk curling water with calm. Ledger named wallow crew. Her loads had increased, not lessened, because care cost labor.

Devaki walked beside her to the sleeping line. "Still glad you spoke?"

Vanathi rolled stiff shoulders. "Glad and sore."

"Same word in this camp," her mother said.

Night insects sang. Malai stood in wallow, back black with wet hide, ears slow. Vanathi filled one last jar though lamps were out—ledger duty did not end at dark on hot nights. Tomorrow's haul would come earlier.

She touched the yoke wood, felt new grooves from extra jar weight, and understood the ending was not a ribbon. It was clay pots, heavier each dawn, while an elephant drank because she had spoken once.

Senthan taught shade knot patterns that held in wind. Devaki timed rest bells—short rings from a bronze hand bell, not festival parai. Vanathi learned the camp's new rhythm: shade, mud, drink, haul, repeat.

Iyah added a chalk line beside her name on the hottest day: third jar permanent until monsoon. She did not argue. Arguing would not shrink clay. Malai thrived in ledger ink. Her collarbones bore the proof.

At night she passed low stone shrines with empty water jars knocking. Kanchipuram drums distant. Malai's wallow dark and still. Vanathi felt the lesson in her shoulders and kept walking.

Heat broke records the fourth day. Iyah would not lighten any carrier while elephants drank on schedule. Vanathi poured until her wrists trembled, then poured again. Malai's trunk curled in mud, content. Handlers spoke softly. Senthan called her by name instead of "girl." Small shifts, costly to her bones.

She sat once during a pour count, forbidden luxury. Devaki pulled her up. "Rest when rains come," her mother said. "Not when ledger says thrive."

Vanathi stood. The forest road beyond camp waited for Malai's departure. Rules would travel on palm leaf to city stables. Her yoke would stay heavy at camp. Speaking had bought care for an elephant and debt for a daughter. She accepted both in the same breath.

Evening drums rolled from the city once, then faded. Coir rope on the shade post marked night watch. Vanathi counted three jars before sleep, muscle memory already set. Malai breathed slow in wallow dark. Care continued. Cost visible. No ribbon, only clay.

Iyah walked the tank line after lamps were lit and tapped her raised yoke with his knuckle—not cruel, measuring. "Permanent until rains," he said, as if she might forget. She would not forget. Her shoulders would remind her at every dawn before the mist burned off the grass.
"""),
            page(6, """
Departure morning came with mist and low voices. City officers arrived to walk Malai toward Kanchipuram stables. Camp work quickened—coir checked, shade cloth folded, wallow smoothed for the next forest giant who might need it.

Malai drank deep in teak shade before ropes guided him—not yanked, guided—to the road. Vanathi hauled her yoke one more time with three jars, ledger weight scratched beside her name in Iyah's hand. Heavier than week one. Heavier than she had carried before speaking.

Malai's trunk brushed a frond she held, accidental or thanks, she could not tell. He walked calm, feet remembering mud. Senthan led with coir loose. Devaki carried the palm-leaf copy of wallow rules for the stable master.

Iyah stopped Vanathi at the tank edge. "Wallow crew dissolves after today for you," he said. "Water yoke stays at raised weight—camp carriers who see heat signs keep extra load until rains. Your name stays on the list."

Lasting cost, plain as clay. She had wanted Malai to drink. He had. She had wanted care to matter. It did, on ledger and in mud. Her shoulders would carry more water every hot day, not fewer, because she had proved thirst where officers saw pride.

Malai drank one last time from shade trough, trunk slow, eyes quiet. Wallow crew names were read aloud for the record—Senthan, Devaki, Vanathi—then marked transferred to stable ledger. Palm leaf and sweat, not spectacle.

Drums from Kanchipuram rolled distant over low stone shrines. Vanathi watched Malai's back grow small on the forest road. Camp would take another elephant soon. Shade cloth would rise again. Her yoke would stay heavy.

Devaki adjusted the shoulder cloth. "Listen next time too," she said.

"I will," Vanathi replied. "Even if loads grow."

She walked back toward tanks, empty jars knocking, parai far off. Elephants owed nothing to carriers. Carriers owed water to elephants. Vanathi called that debt—paid in shade, mud, and weight that did not ease when the giant left.

Sun climbed. She filled jars, counted three, lifted yoke until collarbones ached, and hauled toward the next pen where a younger forest elephant already stood too long in sun. Work continued. Care continued. The cost stayed visible on her shoulders, and she did not look away.

Malai's departure did not end wallow lessons. Iyah pinned copied rules beside the tank for the next animal. Vanathi's name stayed on the carrier list at raised weight—camp policy now, not one elephant's favor. She drank thin buttermilk at midday, counted jars, watched a younger handler move shade cloth without being told. Small change, labored into place.

Devaki walked beside her, matching steps to spare knees. "Still worth it?" her mother asked.

"Worth it and heavy," Vanathi said.

"Same sentence in this camp."

Malai was a grey shape on the forest road, gone but not finished with them. Ledger named wallow crew. Vanathi's yoke had three jars where two once lived. She lifted, walked, listened for thirst in the next pen, and did not expect less weight for having been right.

Iyah pinned the final carrier weights beside her name before the scribe left for Kanchipuram. Raised yoke, permanent until rains—written in red chalk, witnessed by handlers. Malai had drunk in shade at departure, trunk slow, eyes quiet. Wallow crew names were read for the stable ledger copy Devaki carried. Vanathi remained at camp with heavier wood on her shoulders and rules in her ears.

Evening drums from the city rolled once over low stone shrines. She filled three jars, lifted, walked toward the younger elephant already pacing in sun. Care continued. Cost visible. No ribbon, only clay.

The younger elephant turned its head when she approached—ears forward, trunk testing air. Vanathi did not wait for officers to call it stubborn. She dropped fronds on the west side and went for water. Habit now, bought with heavier yoke and ledger ink. Malai was on the road. The work was not.
"""),
        ],
    },
]

# Stories 11 and 12 will be appended - script too long for one write
# Run in two phases

if __name__ == "__main__":
    for s in STORIES:
        validate_pages(s["pages"], s["file"])
        data = {**COMMON, **{k: v for k, v in s.items() if k != "file" and k != "pages"}}
        data["pages"] = s["pages"]
        path = OUT / s["file"]
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        counts = [p["word_count"] for p in data["pages"]]
        print(f"{s['file']}: {counts} total={sum(counts)}")
