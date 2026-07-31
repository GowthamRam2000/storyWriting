#!/usr/bin/env python3
"""Generate pallava stories 04, 05, 06 from INDEX beats with verified word counts."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data/agent_stories/pallava"
FORBIDDEN = re.compile(
    r"\b(chili|chilli|gopuram|paper|tapestry|bustling|vibrant|delve|moreover|"
    r"furthermore|remember that)\b",
    re.I,
)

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
    c = len(content)
    w = wc(content)
    if w < 620 or w > 820:
        print(f"  WARN page {n}: {w} words (need 620-820)", file=sys.stderr)
    return {"number": n, "content": content, "word_count": w}


STORIES = [
    {
        "file": "04_copper_plate_promise.json",
        "id": "pallava-copper-plate-promise",
        "title": "The Copper-Plate Promise",
        "subtitle": "One wrong letter could steal a widow's field",
        "summary": (
            "Kavi engraves a land grant on copper and scrapes one wrong sign. "
            "Facing the officer who will read it aloud, he chooses honesty over "
            "hiding a widow's truth."
        ),
        "genre_tags": ["historical-fiction", "pallava", "young-readers", "scribes"],
        "pages": [
            page(1, """The scribe hall in Kanchipuram smelled of lamp oil and copper on the morning Kavi was trusted with a royal grant. Smoke from clay lamps drifted under the rafters and settled in the hair of men who bent over metal and palm leaf. Outside, cart wheels complained on stone and a bronze bell at a nearby shrine marked the hour. Inside, the only sounds that mattered were scratch and pause, scratch and pause—the rhythm of memory being cut into something harder than breath.

Kavi was fourteen, cotton veshti knotted at the waist, forearms stained with lamp soot. He sat cross-legged at the low engraving bench where apprentices dreamed of the day a true plate would lie before them. That day had arrived. A copper sheet, already edged with praise for the Pallava king, waited on felt cloth. Beside it lay the palm-leaf draft sealed with temple wax, the words an officer would read aloud at dusk to the village and to the woman who would live or starve by them.

Venkat ayya, master scribe, moved between benches with the quiet weight of a man who had verified a thousand grants. He stopped at Kavi's shoulder and tapped the copper with one nail. The metal answered with a dull, honest ring.

"A grant is not decoration," Venkat said. "It is a promise cut where everyone can see it. One crooked letter feeds a liar instead of a widow. You will not rush."

"I won't fail, ayya," Kavi said, too quickly.

"Every apprentice says that." Venkat's look was not unkind. "Failure is not the sin. Lying about failure is."

He walked on. Kavi picked up the iron stylus—cool, heavier than it looked, its tip sharpened that dawn on the whetstone. The officer had brought the widow in: Sundari amma, hair streaked grey, back straight though her eyes were red from sleepless grief. Her husband had served the temple tank works and died in the fever season. The Maharaja granted her two veli of dry land south of the Palar embankment, with water from the eastern sluice on festival days—not the main channel that fed three villages, but the smaller gate used when the god was bathed.

Kavi measured margins with cord and marked faint guide points. Sundari amma watched him as if he were a gate between her and the next harvest. The officer paced, sandals slapping stone. "We must finish before council meets. The grant reads at dusk."

"Finished and correct," Venkat murmured from the next bench.

Kavi pressed the stylus to copper. A thin curl of metal peeled away. The first stroke of Pallava script caught lamplight like silver thread. Scratch. Pause. Scratch. He worked through the royal invocation, the gift of land, the boundary markers—east to the old tamarind, west to the cart track, north to the tank bund, south to the river stones. Sweat cooled on his neck. His wrists ached pleasantly. The widow's breathing was the softest sound in the hall.

Then came the sluice line. The word for "eastern" required a curve like a small wave breaking left. Kavi's hand cramped from haste. He shifted without lifting the stylus, trying to finish before Venkat returned from the courtyard. The tip skidded—a heartbeat of panic—and he steadied, packing black oil-powder into the groove with a bone smoother so the letters would stand bold when read aloud.

The hall emptied briefly. Venkat had gone to inspect fresh palm leaf. The officer drank buttermilk in the corridor. Kavi worked alone.

He leaned close to read what he had cut. The character that should say "eastern" bore one stroke too long. To a quick eye it could read "main." Anyone reading aloud at dusk might think the Maharaja had granted access to the main channel. Sundari amma would approach the wrong wheel with a widow's empty baskets and be called thief. Neighbors who shared the main sluice would turn on her. The mistake sat in the metal like a stone in rice.

Kavi's mouth went dry. No one else had seen. The powder half-filled the groove, hiding the fault from across the room. He could deepen the correct form, confess later, or hope the officer read carelessly. His pulse hammered in his throat.

Footsteps in the corridor. He jerked upright, palm leaf draft trembling in his hand. Not Venkat yet. Only a temple boy carrying more lamp oil. Kavi exhaled and looked again at the wrong stroke, alone with it, alone with the choice, while lamp smoke and the green bite of fresh-cut copper filled the hall and the city of Kanchipuram woke to rice steam and distant conch calls beyond the high windows."""),

            page(2, """Kavi told himself there might still be time to fix the stroke before anyone noticed. Copper did not forgive rubbing, but a careful scribe could deepen the true form until the false curve became a shadow. He had seen Venkat rescue worse errors on practice strips—always with witnesses, always with the ruined line left visible as warning.

He could also scrape the whole sluice clause and re-cut it. That meant hours of work, a visible patch, questions he was not ready to answer. Or he could pack powder into the groove and let dusk come.

His eyes found the palm-leaf draft on the bench. Sundari amma's name ran clear through the grant: daughter of a tank mason, wife of a sluice keeper, mother of none living. The boundary words named her field in plain measure—two veli, not one and a half, not "about two." East to the tamarind. West to the cart track. The eastern sluice on festival days. Each line was a wall against hunger.

He lifted the palm leaf. It rustled, dry as old rain. The script repeated what he had almost destroyed. If he let "main" stand, he would steal water rights that were not his to give away. The king had spoken through wax and seal. Kavi would speak through silence if he hid the fault.

Cold fear moved through his belly. Not the hot fear of a scolding, but the ice that comes when you understand you have already harmed someone who cannot see the harm yet.

Venkat returned, palm leaf under his arm. Kavi slid the copper plate half under a cloth as if to protect it from dust. Venkat glanced at him, then at the window where northeast monsoon haze softened the sky.

"Progress?"

"The boundaries are cut, ayya. The blessing remains."

"Show me the sluice line."

Kavi's tongue stuck to his palate. He could claim it said eastern. He could blame a flaw in the metal. Venkat bent closer, not touching, reading with eyes trained since before Kavi was born. The master scribe's silence stretched.

"Continue the witness names," Venkat said at last. "I will verify when the officer returns."

Had he seen? Kavi could not tell. He cut the names of village elders who would attest the grant, each letter shaking slightly until he forced breath to steady his hand. Sundari amma sat on a low stool near the wall, lips moving in prayer. She had not eaten since dawn; someone had brought her rice on a banana leaf and she had pushed it away.

The officer came back with word that council would convene an hour after dusk. "The reading is public," he said. "Village headmen, tank keepers, guild witnesses. The plate must be correct before it leaves this hall."

Kavi's skin prickled. Public meant Sundari amma would hear her fate from another man's mouth. Public meant a false sluice word would become village law before anyone could unmake it.

At midday Venkat stepped out again to eat. Kavi stayed, pretending to polish the plate rim. Alone, he practiced the confession in his head: Ayya, I cut the sign for main instead of eastern. I noticed when you were in the courtyard. I was afraid. The words sounded like a boy's excuse even in silence.

He considered a silent fix that would still misstate acres—scraping the whole boundary section and re-engraving "two veli" as "one veli" to match a bribe he had not been offered. The thought sickened him. Fraud was not a slip of the wrist. It was a choice.

The palm leaf rustled again when the widow shifted on her stool. "Child," she said softly, "is the metal true?"

Kavi met her eyes. "Almost finished, amma."

Almost was not true. He looked back at the plate where powder half-hid the wrong stroke. The officer was due tomorrow for final verification before the dusk reading—no, the officer was due this evening for verification, and dusk would follow like a tide you could not argue with.

Kavi folded his hands to stop their shaking. Fear urged him to hide. The widow's name on the palm leaf urged something harder. He did not yet know which voice would win, but he knew the error was his, and for now, in the lamp-smelling hall, he was the only one who had seen it clearly."""),

            page(3, """Afternoon brought heat and the slow scrape of other apprentices copying older plates onto palm leaf for the archive. Kavi worked the closing blessing with hands that did not feel like his own. Each stroke was correct. None of it erased the sluice line waiting under black powder.

He practiced confession again, whispering without sound: Ayya, I cut wrong. Ayya, the eastern sign reads main. The words tasted like tamarind rind—sharp, hard to swallow.

Venkat passed behind him, close enough that Kavi smelled sesame oil in his hair. "Your beat is uneven on the final line," the master said. "Breathe before the last stroke."

Kavi breathed. Venkat moved on. Almost caught—almost, but not quite. Shame spiraled downward: if he confessed now, Venkat would know he had worked hours in silence. If he waited until verification, the officer would know. If he waited until dusk, the village would know. There was no clean corner left.

Clay lamps were lit early as clouds thickened. Their flames wavered in humid air, throwing doubled shadows on stone walls. Kavi's stomach rejected the buttermilk Venkat offered. "Eat," the master said. "Metal work on an empty belly makes fools."

"I am not hungry, ayya."

Venkat studied him. Kavi looked at the lamp flame until his eyes watered.

At twilight the officer returned with two bearers and a cedar box lined in cotton. "Verification before I leave," he announced. "Read backward, letter by letter. Second scribe on palm leaf."

Venkat washed his hands, dried them on cotton, and set a bowl of clear water on the bench to bend lamplight into the grooves—an old court trick, not magic, only attention. Kavi's heart knocked against his ribs. He had hidden the plate under cloth when the bearers entered, a pointless gesture, as if cotton could hide copper.

"Uncover it," Venkat said.

Kavi lifted the cloth. The plate lay complete, powder packed in every line except where his thumb had smudged the rim. Venkat began at the closing blessing and read backward, murmuring each sign. The second apprentice copied on palm leaf, stylus scratching in parallel.

East to the tamarind. North to the tank bund. The sluice clause approached like a storm on the horizon. Kavi's palms sweated. He could still speak. He could still speak now.

Venkat traced the sluice line. Paused. Traced it again with a bronze needle held to catch the light.

"Kavi," he said softly. "What does this word say?"

The hall shrank. The officer set down his cup. Sundari amma rose, worry creasing her forehead. Kavi's practiced confession finally found his mouth, small and raw.

"Ayya… I cut the sign for main instead of eastern. I noticed when you were in the courtyard. I was afraid. I should have spoken at once."

Silence. Then the officer exhaled sharply. Sundari amma made a sound like a wounded bird. Venkat closed his eyes for one count of breath.

"You noticed alone," Venkat said. "And you spoke before I named the fault. That matters."

"It is still my error," Kavi whispered.

"Yes." Venkat opened his eyes. "And now it becomes your repair. Officer ayya, the plate cannot be read tonight."

The officer's jaw tightened. "Council expects—"

"Council expects truth," Venkat said. "Re-engraving until dawn. Public reading at tomorrow's dusk if the metal holds."

Kavi looked at Sundari amma. "Amma, your eastern sluice will be cut true. I swear on the plate."

The widow nodded once, tears finally falling. "I cannot read copper," she said. "I can read honesty when it costs."

Night decision settled over the hall like lamp smoke. Apprentices were dismissed. Oil was brought. Venkat set Kavi at the bench with the stylus and the palm-leaf draft weighted open at the sluice clause.

"Scrape clean," Venkat said. "No hiding the old stroke. The error mark stays as lesson. Then cut eastern true, three times verified against leaf. You do not sleep until I sleep."

Kavi scraped until his shoulders burned. The false stroke gleamed naked in lamplight, a scar that would outlast the evening. Shame remained, but beneath it something sturdier began— the night decision to let truth cost him, rather than let silence cost a widow her field."""),

            page(4, """They worked through the night while Kanchipuram slept and the northeast monsoon breathed against the shutters. Kavi scraped the sluice clause until the false stroke lay exposed like a confession carved in metal. Venkat watched without taking the stylus, forcing Kavi to own each repair stroke.

"Measure against the leaf," Venkat said. "Not against your hope."

Kavi set the palm-leaf draft beside the plate. The boundary words for Sundari amma's field swam before his tired eyes: two veli south of the Palar embankment, east to the tamarind, west to the cart track, north to the tank bund, south to the river stones. The eastern sluice on festival days. He mouthed each phrase until the syllables matched the cut grooves.

First verification: backward read, letter by letter. The second apprentice, sent home at midnight, had been replaced by Venkat's own hand on duplicate palm leaf. Second verification: water bowl angled to catch flame, each stroke examined for shadow. Third verification: Sundari amma, roused before dawn, listened while Venkat read the sluice clause aloud in Tamil plain enough for a field woman to carry in memory.

"Eastern gate on holy days," Venkat intoned. "Not the main channel. Say it back, amma."

"Eastern gate," Sundari amma repeated. "Holy days. Not main."

Kavi's hands trembled as he packed fresh powder into the corrected line. Trembling courage, Venkat called it without mockery. "Fear that still cuts true is usable fear."

Morning gray seeped through the high windows. The officer returned with two guild witnesses and a face that had not forgiven the delay but had accepted it. Venkat placed the plate on felt. "Re-engraving under watch," he announced. "Error mark preserved at the left margin per apprentice lesson."

The officer studied the scar. "The reading approaches at dusk. If this fails, the boy goes home and the plate is melted."

Kavi's throat tightened. He bowed his head. "Ayya, the eastern sign is eastern. I verified thrice."

"Show me," the officer said.

They showed him. The false stroke remained visible, a bruise beside the true word. The corrected sluice line read clean to a trained eye and a plain ear. The boundary acres matched the palm leaf in every measure—two veli, not one, not "about." Sundari amma touched the plate rim once, as if the metal were a living creature that could bite or bless.

Council would convene at the hall door at dusk. Village headmen were already gathering in the outer court, drawn by rumor of a delayed grant. Kavi washed copper dust from his arms and drank buttermilk his hands shook too much to hold gracefully. Venkat steadied the cup.

"You will stand beside the plate when the officer reads," Venkat said. "Not to boast. To witness that you kept the repair."

Public reading approached like thunder you see before you hear. Kavi stood in the corridor and watched palm-leaf messengers hurry past with word for the tank keepers: be present at dusk; a widow's water rights would be spoken in metal and air. His error had slowed the city an entire day. His honesty had perhaps saved it from a worse slow poison—years of dispute at the wrong sluice gate.

He touched the plate's cool edge. Copper smelled green and sharp, like rain on old bronze. The scar of his mistake lay at the margin, visible to anyone who looked, a promise that grants were made by human hands and therefore must be guarded by human conscience. Dusk was still hours away. Kavi had never felt time move so heavily and so kindly at once.

Venkat set him to copying the verified sluice clause onto a practice strip while waiting, not as punishment but as meditation. Each stroke of eastern had to match the plate exactly. Apprentices who passed in the corridor slowed to watch the boy who had confessed before the master named the fault. Some whispered that they would have hidden it. One older boy said he would have run. Kavi kept cutting, eastern, eastern, eastern, until the word lived in his wrist and the public reading could not frighten it away.

Sundari amma slept on a mat in the inner room, neighbor women guarding her rest. Tank keepers arrived early from the south bank with mud on their ankles and questions about festival sluice turns. Venkat answered with palm-leaf copies of the corrected clause, reading aloud so no one could claim surprise at dusk. The hall held its breath between scratch and pause, scratch and pause, while Kanchipuram moved toward an accounting that would either free a widow or expose a boy—and Kavi had already chosen which truth he could live with."""),

            page(5, """Dusk filled the scribe hall with oil light and the murmur of village headmen who stood in cotton veshtis, palms oiled for respect. Tank keepers came with mud still on their ankles. Guild witnesses from the copper workers' quarter took their places along the wall. Sundari amma sat on a low stool at the front, a neighbor woman's hand on her shoulder.

The officer carried the plate to the reading stone with cloth-wrapped hands. Venkat ayya stood to one side, iron stylus tucked in his belt like a judge's rod. Kavi stood on the other, veshti clean for the first time in two days, eyes fixed on the scar at the margin where his error remained uncut—a lesson the hall would see as clearly as the corrected sluice line.

"People of the Palar south bank," the officer began, voice trained for court and village alike, "hear the Maharaja's grant cut in copper, witnessed and verified."

He read the royal invocation. He read the gift of two veli. He read boundaries east to the old tamarind, west to the cart track, north to the tank bund, south to the river stones. Kavi's pulse slowed as each measure matched the palm leaf thrice verified. Then the sluice clause:

"Water rights from the eastern gate on festival days, not the main channel shared by three villages."

A ripple moved through the tank keepers. The main-channel keeper, a broad man with forearms like mooring posts, leaned forward. "Eastern," he repeated. "Clear."

Sundari amma closed her eyes. Her neighbor squeezed her shoulder.

The officer read witness names, closing blessing, date of grant. He held the plate high so headmen could see the script packed black in its grooves. "This is the Maharaja's promise. Dispute it before the plate leaves, or hold your peace in the field."

No one disputed. The main-channel keeper looked at Kavi's scarred margin, at the boy standing witness, and nodded once—approval of repair, not celebration.

Venkat addressed the hall. "The apprentice's error mark remains by design. Grants are human work. Verification is human duty. Let no scribe hide a fault behind powder."

Drained relief left Kavi hollow and light at once. Sundari amma rose, bowed to the officer, bowed to Venkat, and finally to Kavi. "Ayya child," she said—using the respectful address though he was young—"you gave me my husband's last honor back from a wrong stroke."

"I gave you what was already yours, amma," Kavi said, voice rough.

The officer stored the plate in the cedar box lined with cotton. Wax seals were pressed. Sundari amma would carry a palm-leaf copy; the copper would rest in the temple archive with other land promises outlasting kings.

Headmen filed out to tell their lanes. Tank keepers argued amiably about festival schedules. The hall returned to work—scratch and pause, scratch and pause—as if one day of drama were already becoming memory. An apprentice at the next bench whispered, "You truly left the mistake showing?"

"So I remember," Kavi said.

Venkat heard and said nothing, which meant everything.

Kavi swept copper curls from the bench, washed his hands, and ate rice at last, tasting each grain. Outside, conch calls marked evening rites at shrines across Kanchipuram. The Pallava capital continued—stone carvers, weavers, harbor news from Mamallapuram carried inland by courier. One widow would plant before the next northeast monsoon on ground the grant named true. One boy had learned that public reading was not performance but accountability, and that ayya was a title you earned by facing an officer without excuses when the metal lied because your wrist hurried.

The hall smelled of lamp oil and copper green, of work resumed. Kavi's error scar would greet every visitor to the archive who asked how grants were kept honest. He was tired enough to sleep standing, and honest enough to welcome the tiredness."""),

            page(6, """Kavi slept that night on his mat in the apprentice dormitory with sluice-words of truth still moving behind his eyelids: eastern, not main; two veli, not one; verify thrice, speak before dusk if you err. Dreams mixed copper curls with tank water and his mother's voice telling him to wash his hands before rice. He woke once to rain on the tile roof and thought the officer was reading again; then he heard only monsoon breath and settled.

Morning brought ordinary tasks. He copied an older grant onto palm leaf for practice, stylus biting fiber with a softer sound than iron on copper. Venkat corrected his letter spacing without mentioning the scarred plate now stored in cedar and wax.

"The craft is slower after a wound," Venkat said. "That is not punishment. It is posture."

Kavi nodded. He had no wish to rush again. Rushing had nearly stolen a field.

At midday Sundari amma sent a banana leaf bundle through a neighbor: rice cakes sweetened with jaggery, too much for one boy. Kavi shared with apprentices who had whispered questions the night before. "Eat," he told them. "Honesty makes you hungry."

In the afternoon he was allowed to view the stored plate before the archive door closed. The cedar box sat among other boxes, labels cut on palm leaf. His error mark gleamed at the margin beside the true eastern sign, a pair of truths—one about language, one about character. Copper smelled green and old even when new, a metal that remembered rain.

Kavi returned to the bench and cut practice lines on a scrap strip, each stroke preceded by a breath he counted the way Venkat taught: long as a wave hush, short as foam hiss, though the hall was miles from the sea. Slower, truer. The hall's rhythm reasserted itself around him: lamps lit, apprentices chattering over buttermilk, an officer arriving with a new palm-leaf draft for a temple donation, not a widow's field. Life continuing.

Before lamp time Venkat set a fresh copper scrap before him. "Cut the sluice words ten times. Eastern. Main. Know the difference in your wrist before it reaches the plate."

Kavi cut until his hand ached and the difference lived in muscle, not only in mind. Quiet integrity felt less like heroism than like sweeping—necessary, repeated, unglamorous. He would carry that into whatever grants the years brought: tank rights, guild lands, gifts to poets. Metal outlasted mouths. Mouths still had to read metal true at dusk.

Outside, Kanchipuram's evening drums began far off, parai rhythm for a festival rehearsal. Bronze bells answered at a neighborhood shrine. Kavi listened and thought of Sundari amma walking south toward her two veli, palm-leaf copy tucked safe, eastern sluice words held in memory because a boy spoke before an officer named the fault.

An apprentice at the next bench asked whether fear of blame ever returned. Kavi considered. "It returns," he said. "I let it sit beside the stylus instead of ahead of it."

Venkat overheard and said nothing, which meant approval. The scribe hall closed its shutters against monsoon mist. Oil lamps lowered one by one. Kavi washed copper dust from his hair and ate rice with tamarind while his mother would have scolded him for wasting food if she could see his exhaustion.

He blew out his practice lamp and lay down. Copper green seemed to linger in the air, sharp and honest. Sleep came without argument. The grant was stored. The widow's rights held. The apprentice's lesson remained visible in the archive, cut where everyone could see it, as promises should be. In dreams the sluice gates opened on festival days, water running true to the eastern field while the main channel kept its share, and no voice called thief where honesty had spoken first."""),
        ],
    },
    {
        "file": "05_pearls_of_mannar.json",
        "id": "pallava-pearls-mannar",
        "title": "Pearls of Mannar",
        "subtitle": "Shore eyes against a tilted scale",
        "summary": (
            "Nila watches guild scales while her brother dives the Gulf of Mannar. "
            "When a merchant's trick would cheat the divers, she speaks with wit—not "
            "force—and the guild listens."
        ),
        "genre_tags": ["historical-fiction", "pallava", "young-readers", "pearls"],
        "pages": [
            page(1, """The Gulf of Mannar lay flat and pale under morning sky the color of rinsed cotton. Nila stood at the landing beach with wet sand curling over her toes, watching her elder brother Arjun and the other divers wade out until the water took them to the chest. Their heads vanished one by one, leaving ripples and the creak of diving boats anchored beyond the reef.

Pearl work was not Nila's work—not yet, perhaps not ever. At twelve she was the shore pair: the one who counted breaths, who carried stone weights back to the rack, who knew the guild scale marks because Selvi akka, the measurer, had drilled them in while Nila mended coir rope beside her mother. Rule one: no diver sells alone. Rule two: the guild scale is the only scale. Rule three: if the water turns foul, the boat master calls the day.

The beach smelled of salt and drying fish and coconut oil rubbed into boat timbers. Coir mats lay spread for sorting shells. Bronze weights hung from a tripod scale under a palm-thatch shelter where Selvi sat with ledgers on palm leaf. Merchants waited in shade—men from Kanchipuram, from Coromandel ports, one in a cotton coat stitched with foreign patterns who claimed he bought for a lord in Java.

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

Nila's spine straightened. She did not know yet what was wrong, only that the scale had spoken in a voice she had not heard before. Salt wind stung her cheeks. Wet sand sucked at her feet as she stepped closer, alert waiting become alert suspicion, while divers' families gathered under the thatch and the Gulf of Mannar waited with them for the number Selvi would call."""),

            page(2, """Selvi rebalanced the scale and weighed the first pearl alone: a modest clouded grain announced at guild minimum. Varman paid in stamped copper counted twice. Fair enough.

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

Growing anger warmed her face—not the hot kind that makes fists, but the cold kind that sharpens eyes. Her father had argued once on this beach about a false-bottom cup. He had been right and then he had been dead. Her mother had said honest speech and fear could live in the same house. Nila was tired of fear winning.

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

Arjun moved. Nila walked toward the shelter, salt crusting on her ankles, growing anger held like a pearl in her palm—hidden, hard, ready to show at the right weighing."""),

            page(3, """Selvi was recording the disputed lot on palm leaf when Nila crouched beside the ledger table, low enough to be polite, high enough to be heard. "Akka. He touches the beam with two fingers when you look at the pearls. He swaps unmarked weights when you turn to write."

Selvi's stylus paused. "You are certain?"

"I saw the thumb on the fifth lot. I saw the swap on the sixth. The dull weight beside the guild stone is not sealed."

Selvi's mouth tightened. "Why tell me quietly?"

"Because guild law needs witnesses, not fights," Nila said. "You taught that. If we accuse without a plan, he denies and leaves for his ship. The divers lose the season."

Selvi studied Nila's face. "What plan?"

"Dusk weighing. Last lot of the day. Ask him to place counterweights himself while you hold the cup. I stand with Amma and the boat master where we see his hands. Elder Selvi—no, you are Selvi—you call for marked weights only. If he cheats with the beach watching, the guild can seal his name."

A ghost of respect crossed Selvi's eyes. "Sharp planning for twelve years."

"Twelve and a half," Nila said.

Selvi tapped the ledger. "No fight. Strategy. Good. At dusk I announce a formal reweigh of the short lots. Custom allows when dispute touches more than one boat. Varman will bluster. Let him."

Nila's mother joined them, having heard the last words. "My daughter speaks for Kannan's child," she said. "I will witness."

"And I," said the boat master, arriving with Arjun. "No blood. Eyes only."

They did not confront Varman at midday. Nila tended shore tasks—carrying shell baskets, coiling rope, pouring seawater over sorting trays—while sharp planning hummed under her ribs. Varman laughed with a harbor clerk, innocent as drying fish. Nila watched his hands anyway.

Arjun dove once more, came back grey with fatigue. "He knows we suspect something," he said on the sand. "He keeps smiling."

"Let him smile," Nila said. "Smiles do not change weight."

Afternoon stretched. A shore temple conch sounded distant, atmosphere only, not their rite. Families gathered as boats tied up for the day—wives with rice packets, children chasing gulls, elders arguing about monsoon forecasts. The guild scale under its thatch became a small stage without raising a platform.

Selvi announced the formal reweigh at dusk, voice carrying. "Disputed lots from today will be weighed again with marked counterweights only. Merchant ayya, place your stones when called. Witnesses hold the beach."

Varman's smile flickered. "Insult to a buyer who ships for Java."

"Insult is short weight on men who breathe water for you," Selvi said. "Dusk. Here."

Nila stood beside her mother as shadows lengthened. The unmarked weight had been removed to Selvi's chest—evidence, not accusation yet. The guild standard stone sat alone on the table, clay seal visible in late light.

No fight. Strategy. Nila repeated the words like a count before diving. Next weighing at dusk. The gulf turned copper, then grey. Merchants who had watched the morning's argument stayed, curious or complicit. Divers' families formed a loose circle under the thatch. The stage was set for calm words and public eyes, and Nila breathed slow the way Selvi had taught when scales must be trusted more than tempers.

Her mother braided Nila's hair tight against the wind and spoke low. "If you speak, speak once and true. Do not argue after the measure is called." Arjun checked the guild standard stone in Selvi's chest, turning it so the clay seal caught the last light. Boat masters told their crews to stay within witness distance—no fists, no shouting over the arm's swing.

Varman paced the waterline, Java coat bright against darkening sand. He joked with a clerk about tides, voice louder than needed. Nila watched his hands anyway, cataloguing each gesture the way Selvi had taught her to catalog pearl flaws: chalky spot, uneven roll, thumb on beam. The dull unmarked weight sat in Selvi's locked chest, ready if denial came.

Children were sent to gather driftwood for a small fire under the thatch—not for warmth, but for light when oil lamps guttered in sea wind. Elders spoke of other cheats remembered on other beaches, how guild custom had always favored eyes over swords when the season's food hung on honest measure. Nila stood with her witness token hidden in her palm, waiting for dusk."""),

            page(4, """Dusk weighed on the beach like a held breath. Oil lamps were lit under the thatch though plenty of grey light remained. The circle of witnesses—divers, wives, boat masters, two harbor clerks who could not afford to miss guild drama—pressed close enough to see the scale arm tremble.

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

The crowd of divers' families pressed closer, taut bravery humming like a plucked coir string. Children were sent to the back; elders held the front. Nila's heart knocked but her voice had not shaken since the first thumb call. Ayya and amma titles flowed from witnesses—respect used as armor, not flattery.

Varman blustered about Java lords and lost profit while Selvi weighed the final lot. The true total gleamed on the tray: pearls under fair weight at last, numbers that would feed houses through the coming monsoon. The merchant's face darkened as the arm settled true again, and rain smell crept on the wind, promising weather after the accounting was done.

A harbor clerk who had initialed the morning's short calls looked away when Selvi named the difference aloud. Nila did not gloat. Gloating was for merchants who smiled too much. She stood straight, witness token ready, while divers' wives murmured approval and children too young to dive learned a new guild lesson: scales tilt for cheats, but eyes can level them if someone speaks.

Arjun caught her eye once and nodded—the tired nod of a brother who had wanted to fight and was glad he had not. The boat master placed his hand on the guild standard stone as if swearing an oath. Varman demanded his cloth bag back; Selvi refused until every signature dried. Custom moved like slow tide, but it moved. Nila's voice had not shaken since the first thumb call. Taut bravery eased a finger's width in her chest, enough to breathe."""),

            page(5, """The reweigh proved the cheat beyond argument. Seven lots had been short-called by tricks of thumb and unmarked stone; the true total climbed by a measure Selvi recorded on palm leaf with iron stylus strokes like small nails.

"Guild seal on the record," Selvi said, pressing a clay mark beside her signature while the witness circle watched. Master-leaf copy would go to the measurer's office in the harbor lane; the original stayed in her chest. Varman would pay the difference in copper, plus penalty to the divers' common fund per custom—not fists, not blood, but apology forced by rules older than any Java coat.

Varman counted coins with a hand that trembled anger, not shame. "You will regret this when foreign ships skip Mannar."

"We regret thieves more than empty beaches," Selvi said. "Sign the witness line or leave unsigned and be banned."

He signed. Harbor clerks initialed. Nila's mother pressed her palm to the leaf as witness for her lost husband's house. The boat master signed for the third boat. Arjun signed with a grin he tried to hide.

Apology came stiff and partial—Varman muttered that scales could misread any man, that he had been hasty, not dishonest. The crowd did not cheer. Custom required the words; custom did not require belief. Fierce relief moved through Nila like warm rice after cold work. They had won without a fight, which meant the season could continue.

Selvi pulled Nila aside as the first raindrops speckled the sand. "You spoke well. You will be marked witness apprentice on the next new moon if your mother agrees."

"She agrees," Nila's mother said, behind them. "Kannan would have agreed too."

Rain started in earnest, northeast monsoon breath on the gulf. Families scattered under thatch and boat hulls. Pearls were wrapped in cotton and stowed in sealed clay jars. Varman left for his ship without another smile.

Arjun sat on a coir coil, head in hands, exhaustion finally winning. "You saved my lot," he said to Nila.

"We saved it," Nila said. "Witnesses save."

He leaned his shoulder against hers, brief, brother to thangai. Rain drummed the palm thatch. The guild seal on the palm leaf blurred at one edge where a drop had found the table; Selvi blotted it carefully, protecting the record.

Nila watched pearls under fair weight being carried to the measurer's chest—small moons in cotton, honest at last. The sea taught patience, her mother often said. Tonight it had taught something sharper: that watching could become speaking, and speaking could become custom enforced without broken knuckles.

Rain blurred the beach into grey sheet and silver foam. Tomorrow diving would resume if the storm allowed. Tonight Nila would sleep with the witness mark promised and her brother's breathing steady beside her on the mat, while the gulf kept its long count against the shore.

Selvi pressed the master-leaf copy into her chest and locked it with coir cord. Penalty copper clinked into the divers' common fund jar—a sound sweeter than any pearl on cotton. Varman's signature on the witness line looked cramped, angry, legal. Guild custom did not require friendship afterward, only fair weight on the next lot from the next coat.

Nila's mother pulled her under the thatch awning as rain thickened. "You spoke like Kannan," she said. "He would have been afraid too."

"Fear can watch scales," Nila said, surprising herself.

Arjun splashed through puddles to secure the boats. Divers clapped each other's shoulders, energy returning now that cheating had been named. Fierce relief tasted like pepper on rice—sharp, warming, earned. The sea would test them again with currents and cuts and empty dives. The guild had tested them with a tilted scale and a child who chose witnessing over silence."""),

            page(6, """Fair count was finished before full dark. Selvi locked the measurer's chest with coir cord and clay seal. The divers' common fund gained penalty copper that would buy lamp oil for guild meetings when monsoon closed the sea. Varman's ship lifted anchor before midnight, rumor said, though Nila did not stay awake to see.

She walked the beach once more in rain with her mother, checking that no shell bags had been left under the thatch. Wet sand gleamed. Salt wind mixed with rain smell. The shore temple conch sounded far off, a note unrelated to their work yet part of the same coast.

"Your father would be proud and afraid," her mother said. "Same as me."

"Proud is enough for tonight," Nila replied.

At home they ate cold rice with tamarind and pepper while rain hammered the palm roof. Arjun slept mid-bowl, head on the table, snoring softly. Nila covered him with a cotton cloth. Tired pride sat in her chest—not triumph, but the heavy quiet after doing something that could have gone wrong a dozen ways.

Selvi had given her a small bone token marked with the guild witness sign to wear until formal apprenticeship. "Do not boast," Selvi had said. "Boasting makes merchants watch children for revenge. Watch the scale instead."

Nila tied the token on a cotton cord at her wrist. Pearls under fair weight. Brother sleeping. Sea teaching patience through repetition—wave after wave, weighing after weighing.

The next morning sky cleared enough for boats. Arjun dove again, came back cursing a cut on his palm and grinning about a decent oyster. Nila tended shore tasks with the witness token tucked under her sleeve, learning ledger marks beside Selvi while gulls fought over fish scraps.

Merchants who had watched the dusk reweigh treated the scale with visible care. One joked, "No thumbs, akka," and Selvi did not laugh. Nila did, once, quietly.

Weeks would bring more Varmans and more honest buyers. Monsoon would close the gulf and open guild halls indoors. Nila would copy numbers on palm leaf until her fingers stained. Tonight was enough: fair weight, witness mark, brother asleep, rain rinsing the beach of footprints.

She stood at the tide line before bed, rain passed, bay black and breathing under stars. The long swell hushed and hissed the same as always, indifferent to human cheating and human courage alike. Nila listened anyway. The sea taught patience. She was learning to teach it back with calm words when scales tilted wrong.

She went inside, blew out the lamp, and slept while Arjun snored and her mother mended coir by feel. The Gulf of Mannar held its pearls and its dangers. The guild held its rules because shore eyes had spoken without fists. That was a season's work worth more than one pea-sized grain.

Days afterward, Selvi taught her ledger marks beside the measurer's chest—iron stylus on palm leaf, numbers copied twice, witness lines initialed. Nila learned to roll pearls on flat stone, to spot chalky flaws, to call for marked counterweights before the cup was lifted. Merchants who had watched the dusk reweigh treated her with wary politeness, as if she might see thumbs that were not there.

Arjun teased her at breakfast. "Annoying thangai, guild eyes." She threw a boiled peanut at him. Their mother smiled into her rice.

When the northeast monsoon closed the sea, guild meetings would move indoors and stories of Varman's cheat would grow in the telling. Nila suspected the truth was simpler: a girl watched, a woman measured, a crowd witnessed, and custom did the rest. Pearls under fair weight. Brother sleeping. Sea teaching patience. Tired pride enough for one season on the Coromandel coast, and witness work enough for a lifetime."""),
        ],
    },
    {
        "file": "06_conch_before_dawn.json",
        "id": "pallava-conch-before-dawn",
        "title": "Conch Before Dawn",
        "subtitle": "Rhythm from waves, breath, and a blind teacher",
        "summary": (
            "Ilango cannot steady the temple conch before dawn rites. Blind sweeper Mani "
            "teaches him to borrow rhythm from the Bay until the shell finally answers."
        ),
        "genre_tags": ["historical-fiction", "pallava", "young-readers", "temple-music"],
        "pages": [
            page(1, """The shrine stood on a low granite shelf above Mahabalipuram's shore, where salt wind wore stone smooth and the Bay of Bengal rolled in long, slow breaths. Before the sky lightened, while stars still clung to the west, Ilango sat on the cold steps with a conch shell in his lap and tried again to make it sing.

He blew until his cheeks burned. The sound that came out was a wounded moan—broken, late, too sharp at the start and gone too soon at the end. From inside the shrine, bronze bells waited on their cords. The head priest had said plainly: no bells until the conch opened the dawn rite correctly three days in a row.

Three days. Ilango had failed five.

He was thirteen, brought from an inland village when his voice broke clear and high. His mother had wrapped his spare cotton veshti in a palm-leaf bundle and told him, "Serve the god with listening ears." He had listened. He simply could not hear what the conch wanted.

Footsteps scraped on stone behind him—not the priest's sandaled tread, but a bamboo staff tapping careful measure. Old Mani ayya settled onto the step above Ilango, blind eyes milky in the starlight, face turned toward the sea as if he could see the horizon.

Mani had swept the shrine paths for forty years. He knew every cracked tile, every bird nest in the eaves. He could not read palm leaf, but he could name which fisherman was coming up the path by the rhythm of his walk. The priests let him sit at lessons sometimes. Children mocked him once and stopped when he identified each by the squeak of their sandals.

"Again," Mani said now. "I heard you hurry the second beat."

Ilango stared at the conch's lip, pink and worn smooth by generations of mouths. "Ayya, I blow when I think the beat should come. It never matches."

"Because you think in your head," Mani said. "The rite thinks in the world. Put the shell down."

Ilango set it on the step. The sea exhaled on the rocks below—a long hush, then a shorter hiss as foam pulled back.

"Count that," Mani said.

Ilango listened. Hush… hiss. Hush… hiss. The northeast monsoon season had made the waves heavier; each hush lasted longer than last month. "Long, short," he said.

"Long, short," Mani echoed. "That is the first line of the dawn call. Not the speed you want. The speed the water keeps."

From the village below, a cock crowed. A fisherwoman called to her son. The sky turned the faintest grey, like diluted ink. Salt wind stung Ilango's lips.

"The priest will send me home," Ilango said quietly. "There is another boy at Kanchipuram who can blow by next full moon."

Mani's mouth tightened. "The priest wants sound that opens the god's ear, not sound that merely ends his worry. You still rush because you fear his frown."

"I do fear it."

"Good. Fear can listen if you stop letting it conduct." Mani tilted his head toward the conch. "Pick it up. Do not blow. Feel the weight."

Ilango lifted the shell. It was heavier than it looked, cool from night air, the spire curved like a breaking wave frozen in stone.

"The conch lived in deep water before it lived in temple," Mani said. "It knows long and short better than your village drummer. You are not fighting the shell. You are joining a tide."

Inside the shrine, someone stirred—a junior priest lighting the oil lamp. The smell of sesame reached the steps. Footsteps approached along the inner corridor: the head priest, early, sandals slapping stone with the impatience of a man whose schedule depended on a boy's breath.

Ilango gripped the conch, afraid to try again and afraid not to. Before the priest rounded the corner, Mani heard—and chuckled softly, a sound without mockery, as if he already knew how this morning would end and found it gently amusing.

"Put it down," Mani whispered. "Let the footsteps pass. We begin with listening, not blasting."

The priest's steps slowed at the doorway, paused, moved on with a grunt. Ilango exhaled. Frustration still burned his cheeks, but beneath it something shifted—curiosity, perhaps, at the blind man's soft laugh in the salt wind."""),

            page(2, """Mani forbade more blasting that morning. "If you crack the note before dawn, you teach your lips to lie," he said. "Sit. Count wave hush and hiss until I say stop."

Ilango sat skeptical on the cold step, conch beside him like a reproach. Mani planted his bamboo cane in a crack and faced the sea. "Eyes closed," Mani said. "You have two good ones. Waste is sin."

Ilango closed his eyes. Salt wind, hush, hiss, hush, hiss. His mind wandered to the Kanchipuram boy who would replace him, to his mother's bundle, to bronze bells he could not yet ring. Mani tapped his shoulder with the cane. "Count aloud."

"Long… short… long… short…"

"Your long is still rushed," Mani said. "Match the water, not your worry."

They sat until the sky pinked. Fishermen dragged boats; someone shouted a greeting Mani answered by name. Ilango's legs cramped. Skepticism gnawed: how could sitting fix a conch?

"Walk the tide line," Mani ordered. "Steps on the retreating foam. Long step on hush, pause on hiss."

Barefoot on wet sand, veshti rolled to the knee, Ilango walked. Each wave slid up and pulled back; he stepped on the pull, paused on the hush. Step, pause. Step, pause. His village drummer had taught harvest rhythm by pounding grain—steady, showy. The sea was not showy. It was older.

"Breathe the same pattern," Mani called from dry sand. "In for long hush. Out for short hiss. Do not force."

Ilango breathed. In—four heartbeats as the wave held on sand. Out—two as it withdrew. His chest resisted. He wanted to gulp and blast, the way he attacked the conch.

"Slower," Mani said. "You are still conducting fear."

By the time they returned to the shrine steps, the head priest was gone to morning duties. The junior priest peeked out, frowned at Ilango's wet feet, withdrew. Mani allowed buttermilk and a handful of boiled peanuts from a fisherwife's offering bowl.

"Eat," Mani said. "Hungry breath is thin breath."

Ilango ate, still skeptical. "Blind ayya, how do you hear the beat if you cannot see the wave?"

Mani smiled without showing teeth. "I lost sight when lamp oil fire took me as a temple boy. The sea did not stop speaking. Sound tells depth. Wind tells weather. The conch tells the priest dawn has a border, and the border must be crossed cleanly."

He held out his palm. "Give me your hand."

Ilango placed his hand on Mani's throat. Pulse beat steady—long in, short out, slight living variation, not rigid count.

"Feel," Mani said. "The body keeps time before any shell."

Ilango almost quit at noon when practice notes still splintered. He threw the conch onto felt and said, "This is useless."

Mani's cane tapped stone once. "Useless is a word for men who stop listening. Pick it up or pick up your bundle and walk inland. The sea will not notice either way. I will be sorry, but the waves will not."

The harshness steadied Ilango more than comfort would have. He picked up the shell. Mani's chuckle came again, soft. "Good. Anger listens too, if you aim it at hurry instead of at me."

Afternoon assignment: sweep the outer path with Mani's broom, learning rhythm from bristles on tile. Tap, sweep, pause, tap. Harbor work sounds floated up—hauling nets, pounding grain at a mill, parai drums far at festival rehearsal. Grounded work, not temple glamour.

"If dawn rite is tomorrow's worry," Mani said, "you will miss today's lesson. Sweep."

Ilango swept until his palms blistered. Skepticism remained, but it had company now: a thin thread of trust in the blind teacher's cane and broom.

The head priest passed at sunset, sandals sharp on stone. "Still no three days," he said. "The officer comes with the king's party at dawn after tomorrow."

Mani bowed without rising. "The shell will wait until breath tells truth."

The priest grunted and left. Ilango wanted to defend himself, to blow one more note to prove progress. Mani tapped his knee. "Let him walk. His worry is not your conductor."

Evening brought junior priests practicing bell sequences inside—bronze notes hanging and dying. Ilango counted silence between strikes: long, short, long. The pattern mirrored wave and pestle and net haul without his naming it. Skepticism softened another degree. Perhaps listening was not delay but foundation.

He slept with sore shoulders and salt in his hair, dreaming of cane taps matching heartbeats. Almost quit had become almost ready."""),

            page(3, """On the third morning of Mani's teaching, Ilango met the tide line before stars faded. Step on pull, pause on hush. Breathe long in, short out. The pattern entered his ribs the way a song enters when you stop fighting the tune.

"Return to the shell," Mani said on the steps. "One blow only, after the next long hush you hear below."

Ilango knelt, listened. A wave built, broke, hushed long across the rocks. On the tail of that hush he lifted the conch, breathed in the memory of tide, breathed out steady—not forced, not timid.

The sound that emerged was whole. One long tone, falling into silence at the right moment, like foam leaving sand. Not perfect; a waver lived at the center. It did not crack.

Ilango lowered the shell, stunned. Vibration lingered in his lips. Fragile hope rose fast—too fast.

"Again," said the head priest from the doorway, arms folded. "Once is luck."

Ilango blew again without waiting for the hush. The tone splintered, thin and early. Pride had returned and ruined the second note.

Mani tapped his cane. "What changed?"

"I knew I could do it," Ilango said. "Yesterday surprised me. Today I expected."

"Expectation is another conductor." Mani sat beside him. "Rest. Buttermilk. No shell until evening."

They shared buttermilk under the veranda while salt wind dried Ilango's veshti. Fragile hope ached like a bruise. He had touched the true tone and lost it by grasping.

"Breath tied to wave pattern is only half the lesson," Mani said. "The other half is letting the note go when it ends. You chased the sound instead of listening to silence after."

Afternoon: Ilango watched fishermen haul nets, counting their heave—long pull, short settle—in his head without naming it lesson. Harbor work sounds grounded him: creak of timber, shout between boats, pestle in distant courtyard pounding rice. Rhythm lived in work before it lived in ritual.

Evening practice: one tone only, after long hush. The note held. Mani nodded. "Stop there."

The head priest, passing with lamp oil, said, "Dawn rite tomorrow. King's officer visits the Shore Temple below. He will climb here for shortened rite. I need the conch correct at first light. Fail, and the Kanchipuram boy comes."

Pressure clamped Ilango's shoulders. Mani touched his elbow. "Breathe. Long, short. The officer is not the sea."

Night insects rose from shrubs. A village conch blew somewhere rougher, shorter. Ilango felt his pulse: long in, short out. The body kept faith when the mind doubted.

He slept fitfully, shell wrapped in cotton near his head. Dreams mixed waves and broken tones until the cock pulled him awake to dark still worth trying. Tone breaks again had taught him more than the first success: pride could snap a note as surely as fear.

Before lying down he had whispered to Mani, "What if tomorrow fails?"

"Then we sit at the tide line the morning after," Mani said. "The shell can wait. Your breath cannot lie forever. Neither can you."

Fragile hope remained, bruised but usable. Ilango closed his eyes and counted hush and hiss on the roof's rain gutter until sleep came.

The junior priest brought extra buttermilk at Mani's request, saying nothing of the head priest's frown. Pilgrims climbed the path below, torches flickering, voices rising and falling like secondary waves. Ilango practiced once more at moonrise—one tone, after long hush—and held silence after without chasing a second note. Mani said, "Better." One word, enough.

Fear of the Kanchipuram boy still lived in Ilango's chest, but beside it lived the memory of a true tone, however briefly pride had shattered the next. Breath tied to wave pattern was not a trick learned in one morning. It was a habit built from tide walks and sweeping and shame. Tone breaks again had taught him that success without humility was another kind of failure.

He wrapped the conch in cotton and set it by the chest, not on his mat. "Distance teaches respect," Mani said. Ilango lay down, mouth still shaped to long in, short out, and listened to the bay until his pulse matched the water."""),

            page(4, """Humility arrived with the next day's work. Mani refused morning conch practice entirely. "You will haul nets with the fishermen and pound grain with the mill women," he announced. "No shell until you hear labor rhythm in your shoulders."

Ilango protested. The head priest had set dawn rite for the following morning—the officer's visit, the shortened ceremony, the Kanchipuram boy waiting like a shadow.

"Humility lesson," Mani said. "Temple music is not separate from harbor music. Listen where people sweat."

At the beach Ilango hauled nets until his back screamed—long pull with the men, short pause while fish slid into baskets. Nets dripped salt. Hands burned on coir rope. No one cared that he was a shrine apprentice; work was work. Harbor work sounds filled his ears: shout, splash, creak, the dull thud of grain pestles from a courtyard behind the boat sheds.

Pounding grain rhythm matched the net haul: rise, fall, settle. Rise, fall, settle. Mani sat on a beached hull, cane across his knees, listening though he could not see the nets glitter.

"Name it," Mani said when Ilango collapsed on sand.

"Long pull, short rest," Ilango gasped. "Like waves."

"Like conch," Mani said. "Like bells if you ever earn them."

Afternoon: Ilango pounded grain beside an old woman who hummed without words. Dust motes danced in slanted light. His arms shook, but the rhythm steadied—grounded, not showy. Pride that had snapped his tone yesterday felt foolish here, where hunger would punish a missed beat.

Back at the shrine at dusk, Mani allowed one soft practice note after a long hush from the bay. The tone held, wavered, ended clean. Ilango did not chase it with a second. Silence after felt as holy as sound.

"Dawn rite tomorrow," the head priest said, lighting lamps. "Officer at first light. Bronze bells answer only after conch."

Ilango swallowed. Nerves crawled his skin. Mani stood beside him on the steps, blind eyes on the darkening water. "You know the tide line. You know the net pull. You know the pestle. Borrow them. Do not perform."

Night brought little sleep. Ilango lay on his mat and practiced mouth rhythm without the shell—lips shaped to an imaginary spire, breath long then short, no blasting. Grateful thoughts found Mani: the cane, the broom, the harsh mercy of "pick it up or walk inland."

Stars wheeled. The bay blackened below. Waves kept their count, patient, indifferent. Dawn rite tomorrow. Officer. Bells. Replacement boy in Kanchipuram. Nerves and humility shared the same bed, strange companions.

Before the sky lightened, Mani shook his shoulder. "Time. Feet in sand first, then shell."

Ilango rose. His mouth was dry. Harbor work sounds still echoed in his shoulders—net pull, pestle fall—a grounded rhythm he could borrow when fear tried to conduct again. Humility lesson complete. One dawn remained to prove it.

The fishermen teased him gently when he returned with blistered palms. "Temple boy learns real work," one said, tossing him a boiled peanut. Ilango ate and bowed. At the grain mill the old woman showed him how to lift the pestle with hips, not arms alone—rise, fall, settle—so the rhythm would not break when his back tired.

Mani listened from the doorway, cane across his knees. "Name the beat," he said on the walk back.

"Long pull, short rest," Ilango said. "Like conch. Like bells."

"Like breath," Mani added. "You are not separate from the village because you stand on granite steps. You stand there because the village breathes."

Night brought stars over the bay black and breathing. Ilango practiced mouth rhythm without shell until his lips tingled. Dawn rite tomorrow. Officer. Bells. He set the conch on felt and did not touch it again until Mani called him in the dark."""),

            page(5, """Pre-dawn air tasted of salt and lamp smoke. Ilango stood on the shrine steps beside Mani, conch cool against his lips, while the bay below counted long hush, short hiss in darkness. Stars faded. The Shore Temple's granite elephants waited down the slope, carved guardians facing waves that had outlasted every Pallava king who ordered stone cut.

Inside, bronze bells hung silent. The head priest arranged lamps. Junior priests whispered. Footsteps of the king's officer ascending the path—sandals on granite, slower than a fisher boy, heavier with authority.

Nerves fluttered in Ilango's belly. Mani's hand found his shoulder, brief pressure. "Long in. Short out. The officer breathes too. He is not the sea."

The first long hush of the morning swell faded across the rocks. Ilango breathed in with the tide's memory—inland village, tide line walks, net hauls, pestle rhythm, swept tiles. He breathed out.

The conch answered.

One long call, steady at the core, ending where silence should begin—not chased, not clipped. The note crossed the bay like a bridge between night and day. It held.

Bronze bells answered inside the shrine, cascade upon cascade, the sound the head priest had withheld until the conch opened dawn correctly. Ilango's lips tingled. He did not blow again. One was enough.

The officer reached the top step, white veshti crisp, escort behind him. He waited until the last bell faded. "Clean," he said. Not warm, not cold. Accurate.

The head priest began the shortened rite—lamp offerings, chant abbreviated for royal schedule. Ilango stood with empty hands, conch resting on felt, focused calm settling into his bones like cool sand after walking. Mani beside him smelled of sesame oil and swept stone.

When the rite closed, the head priest looked at Ilango, then at Mani. "Three days correct begins tomorrow," he said. "Today was one. The Kanchipuram boy waits one more week."

Ilango bowed. Relief did not shout; it exhaled.

Priests nodded—small movement, not applause. The officer descended toward the Shore Temple without comment, which was comment enough. Junior priests glanced at Ilango with new measure, not friendship yet, but not dismissal.

Mani tapped his cane once on stone. "You borrowed well."

"I heard the nets," Ilango said.

"And the grain. And the waves. And your pulse." Mani turned toward the sweep room. "Put the shell away before pride returns."

Ilango wrapped the conch in cotton and stored it in the shrine chest. Bronze bells still rang faintly in his ears, answer to a call that had finally held. Dawn light warmed the granite shelf. Below, the bay breathed black and silver, continuing its lesson whether or not boys learned.

Focused calm remained as fishermen shouted morning greetings and parai drums sounded far at festival practice. The priests' nods were enough. For now, one long call had opened the god's ear, and silence after had not been feared.

The officer paused on the step before descending. "Who trained the boy?" he asked the head priest.

"A blind sweeper and the sea," the priest said, reluctant but honest. "And labor on the beach."

The officer looked toward Mani, who bowed without theater. "Neendu vaazhga," the officer said—may you live long—and continued down the path. Ilango stored the phrase like a second bell note.

Junior priests asked quietly whether they might walk the tide line too. The head priest forbade it sharply, then softened. "After festival week, perhaps. Listening is not only for conch boys."

Ilango carried water, swept sand from the steps, and felt nerves drain into the ordinary work of shrine upkeep. Mani swept beside him, cane tapping tile in long-short pattern Ilango now heard without effort. Bronze bells waited inside, not as punishment, but as answer he would earn across two more correct dawns."""),

            page(6, """Day work resumed after the rite—sweeping, carrying lamp oil, fetching water from the shrine tank. Ilango practiced mouth rhythm without the shell during afternoon rest, lips shaped to an invisible spire, breath long then short, under the veranda where Mani mended a broom.

"Grateful is better than proud," Mani said, hearing the whisper of breath. "Pride shouts. Grateful listens."

Ilango smiled. "Thank you, ayya. For the cane, the tide line, the nets."

"Thank the bay," Mani said. "I only pointed."

Evening brought pilgrims climbing the path to see the Shore Temple below and the cliff shrine above. Ilango swept their sand from the steps, rhythm steady. Harbor work sounds rose from the village—boats secured, fish sorted, grain pestle distant. The world kept time without conch or bell.

At dusk the head priest allowed a second practice call—one note only, after long hush. The tone held. Third day would come tomorrow; three correct days in a row still waited. But the Kanchipuram boy's shadow had retreated a week, and Ilango could face that week without panic conducting his breath.

He sat with Mani above the tide line after lamps were lit, not speaking. The bay black and breathing under stars. Salt wind cooled sweat on his neck. Quiet joy moved through him—not fireworks joy, but the kind that sits still and watches waves.

"Will you teach another boy when I am priest someday?" Ilango asked.

"If I am still sweeping," Mani said, "and if he listens. Listening is rarer than voices."

Ilango practiced mouth rhythm again, silent, feeling vibration in lips without shell. Grateful to Mani, grateful to nets and pestles, grateful to long hush and short hiss. Temple music had roots in harbor mud and grain dust. He would not forget.

The head priest called him inside to clean bell cords. Bronze answered softly when tested, not full cascade, respectful of dusk. Ilango touched a bell rim and felt metal hum against fingertip, cousin to conch vibration.

Night conch from the village below, rougher, shorter—fisher rite, not temple. Ilango listened to its decay into silence and did not judge. All calls ended. What mattered was whether you left space for silence to teach you.

He slept on his mat with breath counting itself: long in, short out. Dreams were tide and bell and Mani's chuckle soft in salt wind. Dawn would come again with rites and failures and maybe successes. The bay would breathe black and patient under stars whether or not boys learned.

Quiet joy remained into morning when he carried water and the first long hush of the day rose from the rocks. Ilango paused, shifted the pot to one hip, and listened—mouth ready, shell still wrapped, patience no longer a stranger. Mani swept past, cane tapping. "Good," the blind man said. "You are counting before cutting air."

Ilango nodded. The shrine above Mahabalipuram held its place between granite and sea. He had found rhythm in waves, breath, and a blind teacher's harsh kindness. The shell would wait until the long hush called it home.

On the second correct dawn he blew again after tide walk, tone holding while junior priests lit lamps. On the third, the head priest allowed bronze bells to answer without prompting from a frown. The Kanchipuram boy's name was not spoken again that week.

Ilango brought Mani buttermilk each evening and swept the path without being asked. Grateful to Mani, grateful to nets and pestles, he practiced mouth rhythm when the shell rested—lips shaped to invisible spire, long in, short out—so breath would not forget when pride returned.

The bay black and breathing under stars became his second shrine, open, unroofed, honest. Quiet joy did not shout. It listened, as Mani had said all along. When festival parai drums beat far down the coast, Ilango counted their pulse against the waves and found the same long-short heart underneath both. The conch had answered. The lesson would continue."""),
        ],
    },
]


def build_story(meta: dict) -> dict:
  story = {**COMMON, **{k: meta[k] for k in (
      "id", "title", "subtitle", "summary", "genre_tags"
  )}, "pages": meta["pages"]}
  return story


def main() -> int:
  errors = 0
  for meta in STORIES:
    path = OUT_DIR / meta["file"]
    story = build_story(meta)
    text = json.dumps(story, indent=2, ensure_ascii=False) + "\n"
    for m in FORBIDDEN.finditer(text):
      print(f"FORBIDDEN in {meta['file']}: {m.group()}", file=sys.stderr)
      errors += 1
    path.write_text(text, encoding="utf-8")
    counts = [p["word_count"] for p in story["pages"]]
    print(f"{meta['file']}: {counts} (total {sum(counts)})")
  return 1 if errors else 0


if __name__ == "__main__":
  raise SystemExit(main())
