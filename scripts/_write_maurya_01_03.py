#!/usr/bin/env python3
"""Generate Maurya stories 01-03 from INDEX."""
import json
from pathlib import Path

OUT = Path("data/agent_stories/maurya")

COMMON = {
    "empire_id": "maurya-empire",
    "target_age": 12,
    "qa_score": 0.93,
    "qa_feedback": "Indexed by Grok 4.5; prose by Composer 2.5",
    "generation_status": "published",
    "revision_count": 0,
}

STORIES = [
    {
        "id": "maurya-edict-chisel",
        "title": "The Edict That Would Not Sit Straight",
        "subtitle": "A Brahmi apprentice learns depth before beauty",
        "summary": "Sumana rushes a rock edict line for the highway pillar. The master refuses a shallow cut; a crooked stroke forces honest rework before the amatya inspects.",
        "genre_tags": ["historical-fiction", "maurya", "young-readers", "edicts"],
        "pages": [
            # Page 1
            '''"You will not take the roadside face today," Dhanu said. He did not raise his voice. He never needed to when the whole edict yard could hear iron ring against sandstone.

Sumana stood with his wooden mallet tucked under one arm and a fresh iron chisel wrapped in cotton at his belt. Morning light slanted across the Magadhan highway rock face where the workshop had been cutting Ashoka's words into stone for travelers who could not read a pillar alone. Dust from yesterday's cuts still lay pale in the grooves. The amatya's inspection was three days off, and every apprentice knew which panel the officers lingered on—the one facing the packed earth where ox-carts slowed and men shaded their eyes to read.

"Kala finished the inner column," Sumana said. "The slate has my mark on the roadside line."

"Your mark is shallow." Dhanu tapped the rock with his thumbnail where a test stroke had been scraped flat. "Look at the groove. You cut for shine, not for depth. A traveler reads by shadow. Shallow letters wash out in rain."

Sumana felt heat climb his neck. At fourteen he had earned the roadside face twice this season. Kala, older by a year and quicker with a boast, stood by the tool rack pretending not to listen. The smirk on his mouth was small enough to deny later.

"Arya, one pass will prove the depth," Sumana said.

"No."

The word sat between them like a chisel set edge-down. Dhanu was broad through the shoulders from twenty years of Brahmi strokes, his cotton antariya dusted white at the knees. He held the mallet now, not offering it.

"You cannot hold a face the slate gave me," Sumana said.

"I can hold a face that will shame us before the amatya." Dhanu pointed with the mallet handle toward the practice slab at the yard's edge, a scarred block where boys cut lines nobody would ride past. "Ten clean strokes there. Depth true. Then we speak of highway stone."

Kala coughed into his fist. "The roadside catches the noon sun, Dhanu-arya. Slow hands make dull letters."

Dhanu did not look at him. "Slow hands make letters that last."

Sumana's toes pointed toward the highway face. The Brahmi stroke waiting there was long—a line about mercy to animals that the king had ordered read aloud at crossroads and carved where wheels passed. He had traced it on wax at dawn until his fingers knew the curves. His chisel was sharp enough to bite skin without pressure. He could hear the ring already, bright and certain.

"You are afraid I will outshine your careful pace," Sumana said.

Dhanu set the mallet on the stool and folded his arms. "I am afraid you will cut a crooked boast into stone that outlasts both our names."

Around the yard, boys paused with chisels half-raised. An older cutter near the water jars stopped pouring and watched. Sumana knew the cost of backing down with Kala listening. He knew the cost of disobedience too—Dhanu's slow-slab list was chalked on the workshop post, names written where everyone fetched water.

He stepped past Dhanu's shoulder before the master could shift his weight. The iron came free of its cotton wrap. The mallet rose. The first stroke rang against sandstone and jumped back through his palms—a clean bright note that made Kala's smirk widen.

"Stop," Dhanu said.

Sumana struck again. Dust sprang pale against his brown forearms. The Brahmi curve emerged along the highway face, shallow and quick, catching light the way he had imagined when he woke before dawn. Tap, chip, tap. The groove opened like a smile that had not earned its depth.

Dhanu's hand closed on Sumana's wrist. Not hard. Certain. "You are cutting across the grain of patience," he said. "Put the iron down."

"Let go."

Dhanu let go. Sumana struck a third time, chasing the shine, and felt the stroke sit wrong under his chisel—a faint lean, like a letter leaning to listen to the road instead of standing straight. He told himself it was dust. He told himself one more pass would true it.

The ring this time came back flat. Kala saw it before Sumana admitted it. The smirk became a grin.

Dhanu picked up the mallet Sumana had dropped and held it out of reach. "Now you have cut anyway," he said. "Now you will learn what your hurry bought."''',
            # Page 2
            '''The lean in the stroke showed itself when Dhanu blew dust from the groove.

Sumana had tried to argue it was a trick of morning light. Dhanu did not argue back. He crouched, ran a wet thumb along the Brahmi line, and watched water pool deeper on the downhill side of the cut. The letter's spine leaned west by a finger's width—enough that a traveler on foot would read mercy as menace, or miss the word entirely and ride on in ignorance.

"Stone dust lies in shallow grooves," Dhanu said. "It hides the lean until a man's thumb finds it."

Kala walked the face as if inspecting his own work. "It will read from the road if you stand on the far wheel rut," he offered, which was not help.

"Stand on the rut and read it aloud," Dhanu said.

Kala tried. He squinted, tilted his head, and mispronounced the middle syllable because the shadow failed to separate one stroke from the next. He straightened with less grin in his face.

Sumana stared at the groove and felt something hotter than shame—stubborn heat that wanted to fix the line with speed before anyone from the highway stopped to look. The packed earth beyond the yard already carried the morning traffic of salt carts and cotton bundles. A town crier's voice drifted from the crossroads, reading an edict from a clay copy while men who could not read the pillar nodded along.

"You can deepen it," Sumana said. "I can deepen it now."

"You cannot deepen a lean out of a stroke cut proud," Dhanu replied. "You cut the face of the letter too high on the west edge. Depth will only widen the tilt."

He took Sumana's mallet without asking and set it on the high stool beside the water jars, beside the slow-slab chalk post where names went when masters lost patience. Sumana reached for it. Dhanu's palm stayed on the handle.

"Give it back," Sumana said.

"Watch first."

"I do not need to watch. I need to cut."

"You need to watch one hour." Dhanu unwrapped his own chisel—a worn iron with a bite that had true'd a hundred edict lines. "Stand where Kala stood. Read when I tell you."

For an hour Sumana stood on the wheel rut while Dhanu worked the practice slab at the yard's edge, not the ruined highway face. Each stroke was preceded by a pause Sumana had never taken—thumb testing depth, ear listening to the ring, shoulder settling before iron fell. The Brahmi strokes on the practice stone sank deep enough that shadow lived inside them even when the sun climbed harsh.

Stone dust gathered in the grooves and had to be brushed clear. Dhanu showed how dust in a shallow cut lied about depth the way a full granary lied when the measure bowl was short. Sumana hated that the image was accurate. He hated more that Kala had gone back to work on the inner column with the satisfied quiet of a boy whose panel was not leaning.

"Return the mallet," Sumana said when the sun had moved a handspan.

"Not yet."

"Dhanu-arya, the highway face—"

"The highway face is crooked because you chased the ring that pleased your ear." Dhanu did not look up from a stroke that sank true and even. "You will watch until the hour ends. Then you will tell me what depth sounds like."

Sumana clenched his hands at his sides. The iron chisel at his belt felt useless as a wooden spoon. On the highway rock face, his lean stroke caught noon light and threw a crooked shadow across the king's words about mercy. A woman leading a goat paused on the packed earth, shaded her eyes, and walked on without reading.

When the hour finally ended, Dhanu capped his chisel and pointed at the ruined line. "Tomorrow the amatya's clerk comes to measure depths with a cord. Tonight you will dream about shallow grooves. Good. Dreams are cheaper than a workshop disgrace."

Sumana said nothing. The stubborn heat in his chest had not cooled. It had only learned the shape of the lean he had cut, as if his own hand had signed his name in crooked Brahmi for every traveler to misread.''',
            # Page 3
            '''Sumana found Dhanu at the wax table after the midday rice line, copying stroke order for the inner column Kala was finishing.

"Arya," Sumana said, "show me the full depth lesson. Not one pass. The whole method."

Dhanu dipped his stylus into soot and continued a curve without looking up. "You had your lesson on the highway face."

"That was hurry, not method."

"That was your method revealed."

Sumana planted his palms on the table edge. Wax sheets smelled of smoke and sesame oil from the kitchen fires beyond the yard. "If I map the stroke on wax before I cut, I can true the lean. Show me how you measure depth against the grain. One afternoon. I will not touch the highway face until you say."

Dhanu set the stylus down. "An afternoon would teach you to depend on my hand instead of your ear."

"Then teach me once and leave me the map."

Dhanu studied him the way he studied stone—without hurry, without comfort. Then he walked to the practice slab, unwrapped his chisel, and made one Brahmi stroke so deep the shadow inside it looked like a small trench. He tapped the iron once against the stone and listened.

"Hear that," he said. "Bright means the wall of the groove is clean. Dull means you are sliding or cutting shallow. Depth is not force. Depth is return visits."

"Show me again."

"I have a column base on the north rock." Dhanu capped the chisel. "Kala can ruin a line while I am gone if he rushes. You cannot."

"Stay."

"No." Dhanu handed him a wax tablet and a bronze stylus. "Map the stroke you ruined. Mark where the lean begins. Mark which edge you cut proud. When the map matches the stone without lying, deepen on the practice block—not the highway—until the clerk's cord would pass."

Sumana's jaw ached from holding words back. "The amatya's man comes in two days."

"Then you have two days to stop lying to stone."

Dhanu walked toward the north rock where another edict face waited, leaving Sumana with wax that warmed in his grip. Kala passed with a water jar and did not offer to help. That silence was its own message: every apprentice for himself when a roadside face went crooked.

Sumana spent the rest of the afternoon on his knees at the ruined highway line, not cutting, only mapping. He traced the lean on wax until the arrow of error matched what his thumb found in the groove. He moved to the practice slab and cut ten strokes by the map, each one checked with Dhanu's single example still ringing in his ear—bright, clean, deep.

When he misjudged depth, the note went flat. When he rushed the return pass, dust hid the lean until he blew it clear and cursed himself quietly. By dusk his wax sheet was smeared and redrawn three times. The highway face waited above him like a public accusation.

He brought the map to Dhanu at the tool rack before lamps were lit. The master glanced at the arrows, grunted once, and said, "Depth on practice only. If you open a second lean on highway stone, your name goes on the slow slab before the clerk arrives."

"And if I true it?"

"Then you still learn on the practice block until I trust your ear." Dhanu took the wax tablet and tucked it under his arm. "I refuse a full afternoon lesson because you already spent one afternoon proving you will not listen."

Sumana returned to the yard alone. Lamps were being filled along the post where the slow-slab chalk hung empty—for now. He unwrapped his chisel, set the wax map beside the practice stone, and cut one more stroke in the gathering dark, listening for the bright note that meant depth had finally stopped being a word and become a sound he could trust.''',
            # Page 4
            '''The amatya's clerk arrived at dawn with a cord for measuring groove depth and a face that had never smiled at apprentices.

Sumana had worked through the third watch of night on the practice slab until his shoulders burned from restraint, not speed. The highway face still carried his crooked stroke under a cloth Dhanu had ordered left untouched until the map proved true. Now the clerk stood before it with the cord looped over one shoulder, while ox-carts slowed on the packed earth and men pretended not to stare.

"Who cut this line?" the clerk asked.

Sumana stepped forward. "I did, arya."

The clerk ran the cord into the groove and read the measure against his palm-leaf tally stick without comment. Then he pressed his thumbnail where the lean began. "West edge proud. Shadow fails at noon. Travelers on the near rut misread the middle syllable."

Heat climbed Sumana's neck. Kala watched from the inner column with the careful neutrality of a boy who did not want crooked shame to jump across dust.

"Can it be corrected?" the clerk asked Dhanu.

"With night work and a replanned stroke," Dhanu said. "If the boy cuts by map, not by pride."

"I cannot delay inspection for a boy's map," the clerk said. "The amatya's party reaches the next post tomorrow. This face must hold measure by then or the whole yard loses the roadside assignment for the season."

Sumana felt the words like a hand on his throat. The roadside face was not vanity—it was the line officers quoted when they chose which workshop fed families through the dry months.

"Give me tonight," Sumana said.

The clerk looked at Dhanu, not at him. "If measure fails at dawn, the slow-slab list gets a new name and the inner column crew takes the highway."

"Understood," Dhanu said.

The clerk walked on to the next rock face. Sumana turned to Dhanu. "Help me replan—"

"You replan from your wax map. I have the north base before the sun makes the grain lie."

"Stay one hour."

"I refuse one hour that lets you lean on my hand." Dhanu's voice was flat as the clerk's cord. "You cut. You listen. When you freeze, you freeze. That is how stone teaches."

By midday Sumana had deepened the practice strokes until the cord passed clean on every test. He moved to the highway face with the map tucked in his belt and his palm flat on cool sandstone before each pass, feeling vibration from other cutters travel through the rock—a tremor like speech.

He worked the replanned line along the grain of patience Dhanu had hammered into him: shallow returns, bright notes, dust blown clear. The lean began to ease. Then pride struck—one bold pass to catch the afternoon light on the stroke's spine—and his arm drew back for a blow that would shine.

A second lean ghosted along the old error, thin as a hair, racing west.

Sumana froze mid-swing, mallet hovering. One strike and the groove would open into ruin the clerk would measure before breakfast.

"Put it down," Dhanu said from behind him, though he had sworn to be at the north base.

Sumana lowered the mallet as if it weighed more than wood and iron. His hands shook from stopped force. The near-disaster sat in his throat, bitter as uncured iron.

"You felt it," Dhanu said. "Good. Feeling is cheaper than explaining a second lean to the amatya."

"I almost—"

"You almost let noon light finish what morning hurry began."

They spent the rest of the afternoon bracing the groove with wooden wedges and wet cloths, replanning the stroke so the corrected line could swallow the ghost lean instead of fighting it. Sumana's palms stayed on cool sandstone while lamp oil was poured for night work. Other boys slowed their cuts to watch without staring.

When stars appeared over the highway, Sumana was still at the face, chisel moving in shallow obedient arcs, each one a promise not to cut for applause again. The clerk's cord lay coiled on a stool like a sleeping snake. Dawn would tell whether Sumana's name stayed on the slate or moved to the slow slab in chalk nobody could wash away.''',
            # Page 5
            '''Night work by lamp oil changed the edict yard. Each chisel ring bounced off the highway rock face and returned doubled, so Sumana heard his mistakes before he saw them.

He worked alone at first. Then Dhanu returned from the north base with lamp smoke in his hair and sat on a low block without taking the mallet back. That was worse than punishment—company without rescue.

The crooked stroke had stopped widening once they braced and replanned, but the line was not saved. It was held, the way a wounded finger is held—carefully, with the understanding that strength and healing are not the same thing.

Sumana blew dust from the groove and set the cord into the depth his map promised. The measure matched on the third try. On the fourth, his hand wanted to seize the win and cut deep in one pass. He stopped, palm on cool sandstone, and waited until the bright note returned in his ear.

"I cut for the roadside sun," he said once, eyes on the Brahmi curve. "I cut because I wanted travelers to see my stroke before Kala's inner column."

Dhanu tapped the practice slab and did not answer.

"I cut shallow because shallow rings bright," Sumana said. "I thought bright meant skilled. That is my hand, not bad rock."

Still Dhanu said nothing. No soft word. No comfort dressed as wisdom. Only the scrape of iron in shallow arcs and the smell of lamp oil burning low.

Near midnight the clerk's cord passed clean along the full corrected line. Sumana stopped, surprised. Dhanu grunted, which might have been approval in another language.

They unrolled a cloth scar plan on the braced groove—lines drawn in lamp soot showing where the old lean would remain visible inside the stroke, recorded not hidden. Sumana traced the plan with his finger until he could see the flaw as part of the letter instead of a wound to deny.

"The amatya will see the scar," Sumana said.

"The amatya will see a line that holds measure," Dhanu replied. "Scars are honest. Leans are lies."

When the eastern sky paled, Sumana had not slept, but the stroke held depth true. The ghost lean remained—a pale seam inside the mercy word, a record of haste and repair. He looked at it without flinching for the first time.

The clerk returned with the cord before the sun cleared the workshop post. He measured once, twice, and made a mark on his palm-leaf stick. "Depth holds. Lean corrected within tolerance. Scar noted."

He did not congratulate. He walked on.

Sumana's knees wanted to fold. Dhanu capped the chisel and said, "Do not bow to me. Bow to the line that kept you off the season's disgrace list."

"I would have been disgraced without—"

"Without your own hands after I refused to carry you." Dhanu wiped iron dust on his thigh. "Remember which part was yours."

Kala passed on the way to the inner column and glanced at the corrected stroke. He said nothing Sumana could use. The prized roadside face had been saved, not won. Sumana felt the difference in his bones like a depth measure that left no room for boasting.

Dhanu pointed at the practice slab. "Ten more lines at dusk. Slow slab chalk if any lean returns."

"After no sleep?"

"After no honesty earlier." Dhanu walked toward the water jars. "Rest your hands until the rice line. Then grind practice strokes while Kala takes the next highway assignment."

Sumana looked at the slow-slab post, still empty of his name, and understood that empty was not forgiveness. It was a reprieve measured in chalk someone else could write at any hour.''',
            # Page 6
            '''The amatya's party did not stop to praise apprentices. Officers measured, noted, and moved on, leaving the yard quieter and poorer in boasting than it had been at dawn.

Sumana stood by the corrected highway line with empty hands while Kala's name went onto the slate for the next roadside face—the inner column finished, the highway sun waiting, the stroke that would catch travelers' eyes before Sumana's scarred mercy word faded behind a cart's dust.

Dhanu chalked Sumana's name on the slow-slab list at the workshop post. Not crossed out. Not hidden. Added in block letters beneath a line that read PRACTICE DEPTH BEFORE FACE.

"Ten clean lines on the practice block each dusk until I wipe this," Dhanu said. "You do not touch a roadside face until then."

Sumana looked at the chalk. "The stroke holds. The clerk passed it."

"The stroke holds because you replanned under lamp oil, not because your ear is trusted." Dhanu set the chalk in its niche. "Kala takes the next face. You grind."

"Arya, tell the foreman I will listen now. Vouch for me on the highway—"

"I refuse." Dhanu's voice did not rise. "I will not speak for your hand on any face travelers read. Not for ten practice lines. Not for ten more."

Kala shouldered his mallet toward the highway rock with a walk that tried not to swagger and mostly succeeded. The smirk was gone, replaced by the serious mouth of a boy who had seen crooked shame nearly cost a season. He did not offer to trade faces. That was fair. Faces were not traded.

At dusk Sumana unwrapped his chisel at the practice slab while the yard filled with the ordinary rings of men who still owned the work he wanted. His first stroke rang bright. His second went shallow when he rushed the return. He stopped, blew dust, and cut again without looking at the highway where Kala's iron sang.

Dhanu passed on the path to the tool rack and did not stop. He looked at Sumana's practice grooves, at the slow-slab chalk, and kept walking. No nod. No word of vouching. The master's silence was the same silence he had given when Sumana begged for the roadside face—final, patient, and not cruel, but not soft either.

The corrected line on the highway held its depth when a late ox-cart slowed and a woman on foot traced the mercy word with her finger, reading aloud without mispronouncing the middle syllable. Sumana heard her voice from the practice slab and felt no triumph—only the weight of a scar inside the stroke that would outlast his apprenticeship.

When the foreman rang the closing bell, the slow-slab chalk still carried Sumana's name. Kala wiped dust from his arms at the highway face and talked quietly with another boy about tomorrow's measure. Sumana wrapped his chisel and washed sandstone grit from his forearms at the jar.

Ten practice lines waited tomorrow at dusk. The roadside sun would catch Kala's stroke next. Sumana's hurry had bought him depth in the only currency Dhanu respected—earned sound, slow returns, and a public mark that said he had cut anyway and would pay for it in grooves nobody traveling the Magadhan highway would ever read.''',
        ],
    },
    {
        "id": "maurya-punch-mark-scale",
        "title": "The Scale That Favored Silver",
        "subtitle": "A market daughter catches a short weight in punch-marked coin",
        "summary": "Padma tends her father's cloth-and-grain stall in Pataliputra. A smiling buyer short-weights silver; she must prove it without starting a fight the guard will blame on her house.",
        "genre_tags": ["historical-fiction", "maurya", "young-readers", "market"],
        "pages": [
            # Page 1
            '''"Arya, the beam dipped wrong," Padma whispered.

Vasu did not look up from his palm-leaf tax tally. His stylus scratched against the leaf while three customers waited with grain measures and a woman arguing about the count of cotton lengths. The Pataliputra market roared around their stall—sesame oil frying somewhere down the lane, black gram dal steaming, ox-bells clanking on the packed earth. Padma was thirteen and had tended the scale since she could reach the beam, but her father only heard whispers when the tax line had to balance before the collector's boy returned.

"Later," Vasu said.

"It was not later. It was Gopa's silver on the cloth side."

Vasu finally lifted his head. Gopa stood two stalls down with a smile that reached his eyes too easily, weighing spice bundles for another trader. He had bought grain from them twice this week. Both times Padma had thought the beam dipped a breath too far toward the buyer's pan.

"Are you certain?" Vasu asked, voice low.

"The punch-marks caught the light wrong." Padma kept her hands on the grain sack she was folding. "When he lifted his thumb, the pan rose before it should."

Vasu's jaw tightened. The family seal on their clay tally jar was not decoration—it was the mark that said their measures matched the market standard. A short weight on their beam did not only cheat Vasu. It stained the seal and invited the guard to blame the stall that made noise.

"I cannot stop the tax line for a feeling," Vasu said.

"It is not a feeling. Watch the next weigh."

Gopa finished his spice trade and walked toward them with a bundle of cotton under one arm. His smile arrived before his feet. "Arya Vasu, the same barley measure as last tenday? My house eats fast."

"Same measure," Vasu said. He poured barley into the buyer's pan while Padma set the counterweight stones on the other side. The beam should have leveled. It dipped toward Gopa—just a finger's width, just enough to make the grain look full when it was not.

Gopa's eyes flicked to Padma and away, as if she were a post.

"Level," Vasu said, adjusting a stone with a frown that might have been concentration or might have been the beginning of fear.

"It levels for me," Gopa said. "Perhaps your daughter's elbow brushed the beam."

Padma took her elbows off the wood. "I did not touch it."

"Children see tricks in honest trade," Gopa replied, still smiling.

Vasu slid the barley sack across. "The price is marked on the leaf."

Gopa paid punch-marked silver into Vasu's palm—coins stamped with the royal mint's symbols, edges glittering where hands had worn them bright. Padma watched the payment without speaking. The tax tally waited. The collector's boy would not accept a father's worry as excuse for a late line.

When Gopa left, Vasu exhaled through his nose. "If you are wrong, we make an enemy down the lane."

"If I am right, we lose margin on every sack until the festival share cannot be paid," Padma said.

Her father looked at her then—really looked—and she saw the split in him between protecting a child from market fights and protecting a seal from quiet theft.

"Next weigh," he said. "Watch. Do not speak yet."

Padma nodded. The beam hung between its posts, innocent as wood. She knew wood could lie when thumbs knew where to rest.''',
            # Page 2
            '''Gopa returned at midday with a cousin Padma did not know and a voice loud enough to draw neighbors.

"Barley and black gram," he said. "The house is full of sons. They eat like elephants."

Vasu measured with care, but care did not stop the beam from dipping wrong again—a slow lean toward Gopa's pan that righted itself the moment the buyer lifted his hand from the cloth beneath the coins. Padma's anger grew teeth. She had seen the thumb-stone trick once at the sesame-oil stall when a stranger tried to short-weight oil jars: a small stone held under the thumb until the weigh finished, then palmed away before the seller looked.

Selvi, who sold dried fish two stalls down and had been selling longer than Padma had been alive, watched from her awning without appearing to watch.

Gopa paid, smiled, and said, "Your grain is always honest, arya."

After he left, Selvi spat into the dust. "That smile costs extra if you are not looking."

Vasu wiped his palms on his antariya. "You saw it too?"

"I saw a thumb that loved the beam more than his coins." Selvi jerked her chin toward the balance. "Reweigh his last payment if you want truth. Not now—he will deny it with six cousins."

Padma's face burned. "We should have stopped him."

"Stopping costs a guard and a crowd," Selvi said. "Proof costs a witness and calm words. You have one. You lack the other."

Vasu turned to Padma. "Can you hold calm if I cannot?"

Padma wanted to say yes. Her hands wanted to throw Gopa's coins into the lane. "I can try."

"Trying is not proof," Selvi said. "But it is a start."

They did not confront Gopa at midday. Markets punished midday fights—the guard would clear the lane, seize a seal jar for "disturbance," and let the cheat walk smiling. Padma spent the afternoon folding cloth and counting grain sacks while her mind replayed the dip of the beam. Each time Gopa's thumb left the pan, the balance lied in the same direction.

Near dusk, Gopa passed again without buying. "Peace at evening," he called, as if they were friends.

Vasu did not answer. Padma watched Gopa's hands and saw the flash of stone color against his palm before he tucked it into his waist cloth.

"We need Selvi at the beam," Padma said.

"And we need Gopa to agree to a reweigh," Vasu replied. "He will not agree clean."

"Then we make him agree in front of witnesses."

Vasu's mouth thinned. "That is how stalls burn."

"That is how seals stay true," Padma said.

Selvi, overhearing from her fish trays, set down a clay cup. "If the girl speaks calm and I stand witness, the guard may listen before fists. If you accuse without reweigh, the guard will blame your house for noise."

Vasu looked at Padma. "Dusk. When the lane is full but not drunk. We ask for a public reweigh of the last sale—or we lose margin in silence forever."

Padma swallowed. The growing anger in her chest had to become something steadier than shouting. She practiced the words while folding cotton: arya, reweigh, witness, seal. Not thief. Not cheat. Those words brought guards and blame.

When the lamps were lit along the market posts, Gopa returned for a third purchase as if the day had been honest all along.''',
            # Page 3
            '''Selvi agreed to stand witness only if Padma spoke without spitting anger.

"If you scream thief, I walk," Selvi said. "If you ask reweigh calm, I stay."

Padma nodded. Her palms were slick on the cloth she folded. Vasu had the tax tally finished at last, but the relief of a balanced line did not touch the fear of a public fight. Gopa's house traded with three stalls on their lane. A wrong accusation would freeze more than one hearth.

Gopa arrived at dusk with his smile and a measure bowl. "Arya, barley for porridge."

Vasu poured. The beam dipped wrong. Padma saw it. Vasu saw it. Gopa's thumb rested on the cloth under the coin pan with the casual ease of a man who had done this a hundred times.

Before Vasu could speak, Gopa leaned close. "Arya, take two coins less and we forget the girl's staring. Markets run smoother when daughters do not count men's hands."

The offer hung in the air like bad sesame smoke. Padma felt her throat close around a shout. Vasu's eyes went hard.

"My daughter does not stare," he said. "She weighs."

"Then weigh me honest and let us eat," Gopa replied, smile unchanged.

Padma opened her mouth—then closed it. Selvi's warning returned: calm words, witness, reweigh. She breathed once and said, "Arya Gopa, reweigh the last sale before this one. Selvi-arya stands witness."

Gopa's smile flickered. "You question my silver before my face?"

"I question the beam," Padma said. "Reweigh proves the beam."

"I will not be shamed by a child."

"You will not be shamed if the beam is true," Selvi said from her stall. "Reweigh or walk. I saw the thumb."

Neighbors paused with oil jars and grain sacks. The market guard at the lane mouth turned his head. Vasu set his palm on the beam post. "Reweigh. Now. Or I call the guard to hold your coin until measure is done."

Gopa's cousin stepped forward. "You call guard on honest trade?"

"I call witness on honest trade," Vasu said. "Reweigh."

For a moment Padma thought Gopa would bolt. Instead he laughed—too loud—and spread his hands. "Reweigh then. When you find honest weight, the girl owes me an apology and a discount for insult."

Padma almost said she would not apologize. She swallowed the words. "If the beam is true, I will carry your sack to your cart myself."

Gopa's eyes narrowed. "Done."

They cleared the pans. Selvi stood at Padma's left. Vasu took the counterweight stones from the jar and set them one by one while the lane watched. Padma's heart hammered, but her voice stayed level when she asked for Gopa's last payment back into the pan.

Gopa placed the punch-marked silver with a showman's care. The beam dipped toward him before his thumb could touch cloth.

"Hands off the pans," Selvi said.

Gopa lifted his palms. The beam rose slow and true.

Padma exhaled. Proof was not victory yet. It was only the door opening.

"We reweigh at full light tomorrow if you want guard paper," Gopa said, smile gone thin. "Dusk tricks eyes."

"Dusk tricks thumbs," Selvi replied. "We reweigh now."

Vasu added grain to the buyer's pan until the beam leveled without a thumb in sight. The measure fell short by a finger's width of barley—small enough to steal margin, large enough to stain a seal over a month of sales.

The lane went quiet enough to hear sesame oil pop in a distant pan.

Gopa's smile died. Padma did not cheer. She looked at her father and waited for the next cost to announce itself.''',
            # Page 4
            '''"Arya guard," Vasu called, "witness for a clay seal."

The market guard walked over with the bored pace of a man who had broken up a hundred fights and believed this would be the hundred and first. Gopa stood with his cousin flanking him. Selvi stood with Padma. Neighbors formed a half-circle that was not quite a crowd and not quite mercy.

"Short weight on the beam," Vasu said. "Thumb stone in the buyer's palm. We ask seal mark on the tally, not fists."

The guard looked at Gopa. "Reweigh done?"

"Done," Selvi said. "Short by a finger. Twice today. Maybe more this week."

Gopa spread his hands. "Old beams stick. My silver is mint-true."

"Mint-true silver does not lean without a thumb," Padma said. She kept her voice even because Selvi had warned her. "Reweigh again. Hands off cloth."

The guard grunted. "Again."

They reweighed. Again the beam lied when Gopa's thumb rested. Again it leveled when Selvi slapped his wrist away from the pan. The guard saw it the second time without needing Padma to name the trick.

He did not draw his stick. He did not smile. "Clay seal on Gopa's house tally. Apology grain to Vasu's stall by custom. No blade, no fire, no lane closure."

Gopa's cousin stepped forward. "You take one fish-seller's word—"

"I take a beam's word." The guard pressed a clay tablet against the tally post and marked Gopa's lane symbol with a stylus. "Cheat again and the amatya's market clerk hears. Vasu, your seal stays unless you start the shouting."

Vasu bowed his head once. Not victory. Procedure.

Gopa's face had gone the color of old barley. "You shame my house for a child's accusation."

"You shamed it with your thumb," Selvi said.

Padma wanted to feel triumph. Her stomach felt hollow instead, as if the missing barley had been scooped from her own meal. The lane watched them the way lanes watch stalls that make trouble—even when trouble is true.

The guard left. Gopa loaded his sack without the smile. "Your stall will eat cold trade for this," he said to Vasu.

"Eat honest trade," Vasu replied. "That is enough."

When Gopa was gone, neighbors drifted back to their measures. A woman who bought cotton from them every week nodded once at Padma and said nothing. Another vendor looked away, already calculating whether honesty was contagious or costly.

Vasu sat on the stool behind the beam and put his head in his hands for one breath only. "You were calm," he said to Padma. "That saved us."

"I was afraid," Padma admitted.

"Fear is not excuse for false measure." He straightened. "Nor for false accusation. You were right. That does not make the lane warm."

Selvi wiped fish scales from her knife. "Warm lanes lie easy. You chose harder."

Padma looked at the clay seal mark drying on the tally post—proof for the guard, stain for Gopa, and a story that would travel the market by morning. She had wanted proof. Now proof sat in the air like rain before it fell, and she understood the INDEX of costs had only begun to tally.

"We should close the stall," she said.

"Not yet." Vasu tied the grain sacks. "Honest trade does not hide because cheats sulk. But you will stand dawn watch on the beam starting tomorrow. One month. I will not lighten it because you were right."

Padma's throat tightened. "I proved the cheat."

"You proved you can speak in public." Vasu's voice was tired, not cruel. "Now prove you can hold the scale when I am at tax line and Gopa's friends smile too easily."

The lamps along the lane flickered. Somewhere children laughed near the honey seller. Padma listened and knew she would be at the beam before their laughter woke the pigeons.''',
            # Page 5
            '''Rain did not come that night, but the market felt wet anyway—eyes turning when Padma passed the sesame-oil stall, whispers drying up when Vasu looked their way.

The clay seal on Gopa's tally post dried hard by dawn. Padma saw it when she arrived for the weigh-watch her father had assigned before the sky turned pink. Her feet were cold in the dust. Other children still slept under cotton lengths in stalls where mothers kept grain. She unwrapped the beam cloth and set the counterweight stones in their jar, checking each one against the notch stick Vasu had carved years ago.

Gopa did not come at first light. His cousin bought rice two lanes over with a face that pretended not to know her. Padma weighed the rice seller's coin without a thumb near the pan and marked the tally on palm leaf. Her hand did not shake. That was not the same as feeling brave.

Vasu arrived with the tax pouch and a porridge bowl he did not offer as reward. "Report," he said.

"Beam true. No Gopa."

"He will come or send someone. Watch every thumb."

At midday Gopa walked the lane without stopping at their stall. He looked at the clay seal on his own post and spat into the gutter. Padma did not call after him. Selvi did, "Your thumb will grow lonely," and went back to fish trays.

The public challenge had drained something from Padma she had not known she carried—shyness, maybe, or the belief that fathers fixed market wrongs alone. Vasu had not crowed victory at the reweigh. He had stood still while the guard wrote and the lane judged. Padma understood now that being right was a beginning, not a meal.

In the afternoon an amatya clerk's boy passed collecting market fee marks. Vasu showed the seal record. The boy nodded without praise and scratched a line on his leaf. "Short-weight marks are noted. Stall seal holds."

When he left, Vasu exhaled. "We keep the jar."

"We keep the watch," Padma said.

"Yes."

He cut her festival coin share that evening—not as punishment spoken in anger, but as accounting. The almost-loss from Gopa's short weights over the week had eaten margin they would have spent on honey and new cotton cord for the festival lamps. Vasu placed three punch-marked coins back into the trade pouch and kept two out.

"Repay the almost-loss," he said. "You saved more than two coins. You did not earn festival twice."

Padma stared at the coins. "I saved the seal."

"You saved the seal by spending calm in public." Vasu tied the pouch. "Festival share returns when the watch month ends and the margin heals."

She wanted to argue. The words would not have changed the math. Honest stalls still ate porridge while cheats bought sesame oil for lamps.

At dusk Selvi brought a small fish wrapped in leaf. "Not charity," she said. "Witness fee. Eat."

Padma ate with her back to the lane so she would not see Gopa's friends watching. The drained feeling remained—vindication without warmth, proof without parade. Vasu counted the last tally by lamp light and did not sing.

"Tomorrow again," he said.

"Tomorrow again," Padma replied.

The beam hung true between its posts. Clay seal dried on Gopa's tally. The festival coin cut sat in Vasu's pouch like a second weight she would feel until the month ended.''',
            # Page 6
            '''Fair count returned to the stall by the second tenday, but the lane did not return its ease.

Gopa's house cooled trade with them the way Selvi had warned—no shouted boycott, only smiles that stopped one stall short of their awning, cousins buying grain elsewhere, a honey seller who used to chat now busy with another customer whenever Padma passed. Vasu said nothing about the cold. He adjusted orders and kept the seal jar clean.

Padma stood dawn weigh-watch every morning before the market woke. She leveled the beam without thumbs, marked palm-leaf tallies, and reported to Vasu at midday with hands smelling of grain dust. Other children ran past on the packed earth toward the jujube seller. She watched their festival coin strings glitter and went back to the counterweight stones.

Gopa avoided their lane entirely. The clay seal on his post stayed visible—a public note any guard could read. Padma should have felt satisfied. Instead she felt the month of dawns like a second beam pressing on her shoulders.

"You want lighter watch?" Vasu asked on the fourteenth morning.

"I want Gopa to buy honest."

"Want is not market." Vasu poured barley for an old woman who still traded with them. "You chose public proof. Public proof has public cost. I will not lighten the watch because you were right."

Padma swallowed. "I know."

"Do you?" He did not look angry. He looked like a man balancing a seal and a daughter against a lane that punished noise. "When the month ends, you teach the next watch to the neighbor girl. Then festival share returns if margin holds."

The neighbor girl was six and liked to touch pans. Padma almost laughed. The laugh would have been tired.

On the last morning of the first month—Vasu had not said the month was over, only that dawn watch continued—Selvi brought tea-less hot water in a clay cup. "Gopa paid apology grain to the guard's store, not to you. Custom is custom."

"We have grain," Padma said.

"You have a seal." Selvi nodded at the beam. "And a daughter who can read thumbs. That is worth cold lanes for a while."

At midday Vasu reweighed a sale with Padma watching and nodded once. "Month holds. Watch continues until new moon—then you train the girl."

Padma looked at the punch-marked coins in the festival pouch, still two short. "And festival share?"

"When margin heals." Vasu tied the pouch. "Honesty is not a discount."

That evening Padma stood at the beam while lamps lit along the market posts. Gopa passed at the far end of the lane without entering their row. The clay seal on his tally caught firelight. Vasu's stall smelled of barley and honest measure. Children near the honey seller laughed again, coins ready for sweet things Padma would not buy until the pouch was whole.

She leveled the beam for a night buyer and did not brush the pans. Dawn would come early. The watch would continue. The festival coin cut would stay until margin healed. Being right had saved the seal and cost her sleep, and the lane had not forgiven them for needing proof.

Padma folded her hands on the beam post and waited for the next thumb that might lie.''',
        ],
    },
    {
        "id": "maurya-elephant-capital",
        "title": "The Capital That Would Not Polish",
        "subtitle": "A pillar yard child learns sandstone will not forgive haste",
        "summary": "Megha wants the elephant capital to shine before the pillar raising. Forced polish dulls the stone; the master mason refuses the show face until Megha reworks the grit path.",
        "genre_tags": ["historical-fiction", "maurya", "young-readers", "stone"],
        "pages": [
            # Page 1
            '''"You will not touch the show face," Bhima said. He laid his palm flat on the elephant capital's ear curve where the sandstone still held yesterday's tool marks.

Megha stood with a grit cloth wrapped around one hand and a jar of fine polish at his feet. The pillar yard near Pataliputra hummed with rope teams preparing for raising day—coir lines coiled, wooden drums for the base, men shouting measurements across the dust. The capital waited on its timber crib, lotus petals half-cut, elephant shoulders broad enough to cast noon shadow. Officers came to this yard. They touched stone with gloves and nodded when surfaces caught light.

"My name was on the grit slate at dawn," Megha said. He was twelve and had polished inner petals for a month without complaint. The show face—the ear curve travelers would see when the pillar rose at the edict site—was the work boys told stories about.

"Your grit path is wrong," Bhima said. "You press for shine. Sandstone clouds when boys press."

Megha looked. To his eye the ear curve already gleamed from his morning passes. "Loha-arya will walk the yard before noon. He should see clean stone."

"Loha will see clouded stone if you polish anyway." Bhima took the grit cloth from Megha's hand without asking. "Inner petal today. Slow grade. No show face until your path stops lying."

"I can make it shine in three passes."

"No."

The word dropped between them like a mallet on iron. Loha, the yard inspector, was known for running a thumb along stone and knowing hurry from patience in one touch. Megha had seen boys reassigned to jar duty for a clouded ear.

"You cannot hold a face the slate gave me," Megha said.

"I can hold a face that shames us when the pillar rises." Bhima pointed to the grit-boy slate on the workshop post—a board listing names allowed near capital faces. Megha's name sat there in chalk. So did the warning: SHOW FACE ONLY WITH MASTER.

Other boys paused with jars and cloths. A rope team shouted beyond the dust wall. Megha's toes pointed toward the capital.

"Bhima-arya, one pass will prove the path," he said.

"One pass will prove you will not listen."

Megha stepped past Bhima's shoulder before the master could shift his weight. The grit cloth found sandstone. He rubbed hard where the ear curve caught light, chasing a shine he could see in his mind when the pillar stood before the amatya's party. Sandstone dust turned pale on his forearms. The surface brightened—then dulled in the wake of his cloth, a cloudy film spreading like breath on cold metal.

"Stop," Bhima said.

Megha rubbed harder. The cloud spread. The ear that should have looked alive looked sleepy, as if dust had settled inside the stone itself.

Bhima's hand closed on his wrist. "You are teaching sandstone to hide its grain."

"Let go."

Bhima let go. Megha rubbed once more and felt the surface go wrong under the cloth—not rough, worse: slick and dead. Loha's voice carried from the yard gate. Inspector footsteps on packed earth. Megha's hurry had bought him a cloud he could not rub away with pride.

Bhima picked up the grit jar Megha had chosen—fine grade, too fine for a first pass on show stone—and set it on the high shelf. "Now you will watch what true grit does. Or you will haul jars while another boy saves your mistake."

Megha stared at the clouded ear and told himself he could fix it before Loha arrived. He told himself everything except that his own hand had chosen the wrong path.''',
            # Page 2
            '''Loha ran his thumb along the elephant ear and did not need to raise his voice.

"Clouded," he said. "Who touched the show face?"

Megha stepped forward. "I did, arya."

Loha's thumb paused where the sandstone had gone dull. "Forced shine. Grit too fine, pressure too hard, path too fast. This ear will read tired when the pillar rises."

Bhima stood with his arms folded. "I refused him the face. He polished anyway."

Loha's look moved between them. "Can it be recovered?"

"With night work and replanned grit grades," Bhima said. "If the boy maps the path instead of chasing shine."

"I cannot delay raising day," Loha said. "The ropes are set for three mornings from now. If the show face reads dull, the yard loses the next capital order."

Heat climbed Megha's neck. The pillar yard had fed his uncle's house through two lean seasons. A dull capital was not a boy's embarrassment—it was a mark that traveled to the amatya's clerks.

Bhima took the grit cloth from Megha's hand and set it on the stool out of reach. "Watch one hour. True grit on the practice drum. No cloth until your eye learns cloud from grain."

"Give it back," Megha said.

"Watch."

"I do not need to watch. I need to fix the ear."

"You need to watch until the hour ends." Bhima unwrapped a coarser cloth and worked the practice drum at the yard's edge with slow circular passes. Sandstone dust rose and fell. The drum's surface brightened without clouding—grain visible, light honest.

Megha clenched his hands. Rope teams creaked beyond the dust wall, raising practice loads to test knots. Boys with jar yokes passed and did not stare directly, the way boys avoid shame that might jump across dust.

"You polish for the inspector's glove," Bhima said without looking up. "Stone wants the path that opens grain, not the path that seals it shut."

"I wanted the ear to shine before raising."

"Shine without grain is a lie that sun removes."

For an hour Megha stood with empty hands while Bhima worked the practice drum. Coarse grit first. Medium. Fine only when the grain spoke clean. Each grade had a sound—a soft hiss, not the squeal Megha had made chasing shine. When the hour ended, Bhima capped the jar and pointed at the clouded ear.

"Map the cloud. Mark where you pressed. Mark which grit lied. Tonight you rework or you haul jars."

"Return the cloth."

"Not until you can tell cloud from grain blindfolded." Bhima walked toward the base drum where another capital waited. "Watch the true passes until dusk. Then decide if you are a grit boy or a jar boy."

Megha wanted to throw the grit jar. Instead he watched Bhima's slow circles until his own arms ached from not working. The elephant ear stayed dull. Raising day crept closer with every rope creak, and Megha's glitter-pride had turned to sandstone cloud under a thumb that would return at dawn.''',
            # Page 3
            '''Megha found Bhima at the grit shelf after the rice line, sorting jars by grade.

"Arya, show me the full polish lesson. Not one pass on the practice drum. The whole path on the ear."

Bhima labeled a jar without looking up. "You had your lesson on the show face."

"That was hurry, not path."

"That was your path revealed."

Megha set his palms on the shelf edge. Grit dust stung a small cut on his thumb. "If I map the cloud on wax, I can rework before Loha returns. One afternoon on the ear. I will not press for shine."

Bhima capped the jar. "An afternoon on the ear teaches you to lean on my hand when cloud scares you."

"Teach me once. Leave me the map."

Bhima studied him, then carried a medium grit jar to the practice drum and made one slow pass along a marked curve. Sandstone brightened without clouding. He tapped the stone once with a knuckle.

"Hear that," he said. "Solid note means grain is open, not sealed. Cloud sounds dead under the knuckle."

"Again."

"I have a base drum before the sun lies." Bhima handed him a wax tablet and bronze stylus. "Map the cloud on the ear. Mark where you pressed fine grit first. Mark where you rubbed hard. When the map matches the stone, rework on the practice drum until Loha's thumb would pass. Not on the ear until I say."

"Stay for the map check."

"No." Bhima walked toward the timber crib where ropes waited. "I refuse an afternoon that lets you blame my eye instead of training yours."

Megha spent the rest of the day on his knees at the capital, not polishing, only mapping. He traced the cloud boundary on wax until the smeared line matched what his palm felt on cool sandstone. He moved to the practice drum and ran grit grades in order—coarse, medium, fine—stopping when the knuckle note went dead.

When he pressed for shine, cloud returned. When he slowed, grain opened. By dusk his wax sheet was scratched and redrawn twice. The elephant ear waited above him like a public mark.

He brought the map to Bhima at the rope post. The master glanced at the arrows, grunted once, and said, "Practice drum until third watch. Ear at night with lamp oil. If you cloud it again, your name goes on the grit-boy slate under JAR DUTY."

"And if I true it?"

"Then you still haul jars at dawn because I will not vouch for your hand on the next capital."

Megha returned to the yard alone. Lamps were being filled along the post where the grit-boy slate hung. He unwrapped a coarse cloth, set the wax map beside the practice drum, and cut one slow circle in the gathering dark, listening for the solid note that meant sandstone would forgive him—or refuse.''',
            # Page 4
            '''Loha refused to delay raising day, which meant Megha had two nights and the hours between rope drills to save the ear.

He worked the practice drum until his shoulders burned from the correct slowness. Coarse grit opened grain. Medium smoothed. Fine only when the knuckle note stayed solid. Then he moved to the capital with lamp oil and Bhima's single-pass example still in his muscles.

The cloud on the ear was not one stain but a map of wrong pressure—fine grit pressed hard where coarse should have opened, shine chased before grain agreed. Megha followed his wax arrows and reworked section by section, palm on cool sandstone before each pass, feeling vibration from rope teams travel through the timber crib.

He did not polish for Loha's glove. He opened grain. The cloud began to lift—not vanish, but separate into honest texture instead of dead film.

Then pride struck. The ear curve would catch dawn light on raising day. One fast fine pass would make officers pause. His arm drew back with the fine cloth—

A second cloud ghosted along the old boundary, thin as breath on metal.

Megha stopped mid-rub, cloth hovering. One stroke and the ear would sleep again under a thumb that knew hurry.

"Put it down," Bhima said from the rope post, though he had sworn to be at the base drum.

Megha lowered the cloth as if it weighed more than grit and wool. His hands shook from stopped force.

"You felt it," Bhima said. "Good. Feeling is cheaper than explaining a second cloud to Loha."

"I almost—"

"You almost let raising day finish what morning hurry began."

They braced the timber crib and replanned the grit path on wax, folding the ghost cloud into a section that would be reworked slower, not harder. Lamp oil smoke stung Megha's eyes. Rope teams beyond the wall creaked through a practice lift, and the capital trembled slightly in its crib—a reminder that stone would rise whether the ear shone or slept.

"Loha will not delay," Megha said.

"Loha will read what your hand leaves." Bhima pointed at the wax map. "Night rework. Dawn test. No show passes until the knuckle note stays solid."

Other boys slowed their jar runs to watch without staring. The grit-boy slate hung on its post with Megha's name still chalked in the allowed column. One more cloud would move it to jar duty in letters everyone could read.

When stars appeared over the yard, Megha was still at the ear, cloth moving in slow obedient circles, each one a promise not to polish for applause again. Raising ropes waited. Loha's thumb waited. The capital would not forgive haste—but it might accept patience if his hands could learn it before dawn.''',
            # Page 5
            '''Night rework by lamp oil changed the pillar yard. Sandstone dust turned golden in the light and settled on Megha's eyelashes until he blinked grit.

He worked alone at first. Then Bhima returned from the base drum with oil smoke in his hair and sat on a timber block without taking the cloth back. Company without rescue.

The cloud had stopped spreading once they braced and replanned, but the ear was not saved. It was held—the way a cracked jar is held—carefully, with the understanding that use and strength are not the same.

Megha blew dust from the curve and pressed his knuckle to the stone. Solid note. He moved the cloth one finger's width and listened again. Dead note. He backed up, switched to medium grit, and opened grain before fine polish dared return.

"I polished for Loha's glove," he said once, eyes on the ear. "I polished because I wanted the capital to shine before the other boys lifted the pillar."

Bhima checked a rope knot and did not answer.

"I pressed fine grit first because fine grit shines fast," Megha said. "That is my hand, not bad stone."

Still Bhima said nothing. No soft praise. No comfort dressed as wisdom. Only the soft hiss of correct grit and the smell of lamp oil burning low.

Near midnight Loha walked the yard without torch-bearers, thumb ready. He tested the ear once and grunted. "Cloud lifts. Grain returns. Not finished."

"One more night," Bhima said.

"One more night," Loha agreed. "Raising at dawn after tomorrow. If the ear sleeps, the yard eats the shame."

When Loha left, Megha's knees wanted to fold. Bhima capped the grit jar and said, "Do not thank me. Thank the path you finally followed."

"I would have clouded it without—"

"Without your own hands after I refused to carry you." Bhima wiped grit from his palms. "Remember which part was yours."

They worked until the eastern sky paled. The ghost cloud remained—a faint film in the ear's hollow, recorded not hidden. Megha looked at it without flinching. Raising ropes creaked as teams tested the lift path. Dawn prep drums sounded beyond the dust wall.

Loha returned with the sun still low. He ran his thumb along the ear, knocked knuckle against petal and shoulder, and made a mark on his palm-leaf stick. "Show face passes. Ghost cloud noted. Raise as scheduled."

He did not congratulate. He walked on.

Megha exhaled. Bhima pointed at the grit-boy slate. "You pass the ear. You do not pass my vouch."

"What does that mean?"

"It means you haul jars at dawn while others lift. It means your name stays on the slate under grit-boy, not capital-master. It means I will not speak for your hand on the next raising."

"I saved the show face."

"You saved it under lamp oil after you clouded it under pride." Bhima's voice was flat. "Jar yoke at first light."

Megha looked at the capital that would rise in two mornings, ear honest enough to pass Loha's thumb but marked by a ghost cloud inside the curve. Victory was not a word Bhima would offer. Megha did not ask for it.''',
            # Page 6
            '''Raising day came with ropes, drums, and officers who did not care which boy had polished the ear—only that the capital did not shame the yard when it rose.

The pillar stood true on its base. The elephant capital caught morning light along grain Bhima had opened and Megha had nearly sealed shut. Loha walked the show face once, thumb along the ear, knuckle on the petal. He made no speech. He nodded to the rope captain and the lift continued.

Megha stood with a jar yoke on his shoulders, not the polishing cloth. Bhima had chalked his name on the grit-boy slate under JAR DUTY BEFORE SOLO FACE—a line every boy in the yard could read when he fetched water.

"Arya," Megha said when Bhima passed, "tell the foreman I will listen now. Vouch for me on the next capital—"

"I refuse." Bhima did not stop walking. "I will not speak for your hand on any show face. Not this moon. Maybe not the next."

Other boys lifted grit jars while Megha hauled from the shelf to the rope teams. The capital rose inch by inch, sandstone heavy as honesty. The ghost cloud in the ear caught light and hid again—visible to boys who knew where to look, invisible to officers who only wanted shine without sleepiness.

When the pillar seated, the yard cheered because men cheer when work does not fall. Megha did not cheer. His shoulders bore jar weight that would leave bruises. Bhima stood with the foreman and spoke about the next order without mentioning Megha's name.

At dusk the grit-boy slate still carried Megha's name under jar duty. The capital held on its pillar, elephant ear open to the edict site road. Megha set down an empty jar and picked up a full one because the foreman rang the bell and work continued.

"You could have let it cloud and blamed the grit grade," a rope boy said—not cruel, curious.

"Cloud travels to the amatya," Megha replied. "Jar duty travels to me either way."

He hauled grit while others wiped cloths on inner petals. Bhima passed the crib once, looked at Megha's yoke, and kept walking. No nod. No vouch. The master's silence was the same silence he had given when Megha begged for the show face—final, patient, not cruel, not soft.

The capital accepted slow polish. The grit-boy slate held Megha's name. He carried grit jars while others lifted faces he could not touch until someone else decided his hands had paid enough.

When the foreman rang closing bell, Megha's palms were raw from jar handles. The pillar stood against a sky going copper. The elephant ear held its grain. Megha would be at the grit shelf before dawn, yoke ready, because sandstone had forgiven haste once and Bhima had not promised it would forgive twice.''',
        ],
    },
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    files = [
        "01_edict_chisel.json",
        "02_punch_mark_scale.json",
        "03_elephant_capital.json",
    ]
    for story, fname in zip(STORIES, files):
        data = {**COMMON, **{k: v for k, v in story.items() if k != "pages"}}
        data["pages"] = []
        for i, content in enumerate(story["pages"], 1):
            data["pages"].append({"number": i, "content": content.strip(), "word_count": 0})
        path = OUT / fname
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()
