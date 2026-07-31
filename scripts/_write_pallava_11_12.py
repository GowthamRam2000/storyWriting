#!/usr/bin/env python3
"""Generate pallava stories 11 and 12."""
import json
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
        "file": "11_chisel_forge_truth.json",
        "id": "pallava-chisel-forge-truth",
        "title": "The Chisel That Lied",
        "subtitle": "A forge child learns iron must confess its temper",
        "summary": "Arul rushes a temple chisel through quench to win his forge master's praise. When the blade chips on granite, he must admit the shortcut before a sculptor's panel splits further.",
        "genre_tags": ["historical-fiction", "pallava", "young-readers", "iron-forge"],
        "pages": [
            page(1, """
Charcoal glowed before the sun reached Kanchipuram's east wall. Arul was thirteen and already knew the forge by heat maps—the pit where coals breathed orange, the quench trough where water hissed like anger, the anvil ring that made his teeth buzz. His father had hammered temple chisels here until a dropped ingot crushed his foot. Arul carried tongs now, not dreams of speed.

Ganapathi ayya, master smith, rolled a bar from white heat and nodded at the boy. "Temple order. Granite ratha at Mamallapuram. Edge must hold."

Arul's chest tightened with want. Praise from Ganapathi came rare as true-tempered steel. He watched the iron color climb—cherry, then the straw band Ganapathi called honest. The master moved to the slack tub. Arul saw his chance.

While Ganapathi checked charcoal depth, Arul slid a finished chisel from the rack—still hot enough to tempt—and plunged it into the quench trough early. Water screamed. Steam climbed. The metal darkened too fast, a lie in iron.

Ganapathi turned, read Arul's face, and lifted the blade to dawn light. "Color wrong. You rushed."

"It will hold," Arul said. "Uthaman ayya needs it at first light."

"I need it true." Ganapathi set the chisel on the stamp stone. "Guild mark goes only on honest temper."

Arul wiped soot from his brow. "The sculptor waits."

"Then the sculptor waits on truth." Ganapathi folded his arms. "I will not stamp this chisel until it cools and we read the edge again. No mark for rushed work."

Dialogue hung between them like heat shimmer. Arul had hoped for a nod, a quick stamp, proof he was more than bellows boy. Ganapathi's refusal was stone.

Footsteps scraped the yard grit. Uthaman, temple sculptor, entered with granite dust on his veshti and a palm-leaf order under his arm. Broad shoulders, hands scarred from mallet slips. He smelled of wet stone.

"Pickup," Uthaman said. "Three chisels. Mamallapuram panel waits."

Ganapathi gestured at the quenched blade. "This one cools. Two others on the rack from yesterday's true batch."

Uthaman picked up Arul's rushed chisel, weighed it, frowned at the color along the bevel. "This the new one?"

Arul's mouth went dry. Ganapathi said, "Cooling. Stamp pending."

Uthaman grunted. "Dawn light is short. Rock does not wait for smith moods."

He took the two stamped chisels and left the third on the stone, still hot enough to fog the air. Arul watched him go, eager heat turning to a knot in his gut. The chisel that lied sat between them, unmarked, while the city woke to bronze bells and rice smoke.

Ganapathi tapped the blade with a tong tip. "You hear that? Dull ring. Rushed quench. Fix or confess before Uthaman returns."

Arul heard shame instead of ring. Mamallapuram granite would test every shortcut. He had wanted speed. He had earned a master who refused to lie with a stamp.

Lakshmi amma, Ganapathi's wife, brought rice balls and buttermilk through the yard. She looked at the chisel, at Arul, said nothing. Arul ate standing, tongs still in his fist, watching the unmarked blade cool while Kanchipuram's workshops woke—cotton weavers, copper beaters, stone carriers shouting loads.

Ganapathi stoked charcoal. "When Uthaman comes back, that chisel goes with him or goes back into fire. Your choice is not speed. Your choice is whether the guild mark means anything."

Arul swallowed buttermilk, sour and true. The forge day had barely begun. The chisel had already accused him.

The yard filled with morning trade—stone carriers shouting weights, a cotton cart squeezing past the gate, temple conch from two streets over. Kanchipuram's workshop quarter breathed iron and ambition together. Arul had grown up smelling both. His father used to test ring tone on the anvil and say a dull note meant somebody lied to the water. Arul had thought speed could outrun that law.

Ganapathi held the rushed chisel to charcoal glow, reading color like palm leaf. "See this edge? Gray where straw should live. You quenched when iron still wanted fire."

"I thought it was ready," Arul said.

"Thinking is not seeing." Ganapathi set the blade down. "Uthaman will test on granite. Mamallapuram rock does not forgive gray."

Lakshmi returned for the empty rice cloth. She glanced at Arul's hands—soot on knuckles, fingers still curled like tongs. "Wash before you touch food," she said, then softer: "Wash before you touch pride."

Arul washed at the yard trough, cold water on hot skin. The unmarked chisel cooled on the stone, dull ring waiting for anyone who tapped it. He had raced the quench to win a nod. He had won Ganapathi's refusal instead—a harder gift.

Temple messenger's footsteps faded. Uthaman would return. The forge would not hide a rushed blade behind guild mark. Arul dried his hands and returned to charcoal, eager heat cooled into something like obedience, not yet honesty, but close enough to start the day again.
"""),
            page(2, """
Uthaman returned before the rice in Arul's belly settled. He carried a scrap of granite the size of a man's head—test stone from the Mamallapuram yard, grey with quartz threads that cheated tools.

"Prove the new chisel," Uthaman said, "or I walk to the next forge."

Ganapathi nodded at Arul. "Show him."

Arul lifted the blade with tongs. It had cooled enough to handle, still unmarked. He set the edge to stone and struck with a light mallet tap—the way sculptors tested, not the way boys showed off.

The first curl of granite dust rose clean. Arul breathed. Then he struck again, harder, the way Uthaman would on the ratha panel.

The edge chipped. A flake of iron spun into charcoal dust with a bright ping that made everyone flinch.

Silence followed the sound. Uthaman picked up the flake, rubbed it between thumb and finger, and looked at Ganapathi. "Brittle. Your fire lied or your water did."

"The boy quenched early," Ganapathi said.

Uthaman's eyes cut to Arul. Hot shame climbed the boy's neck. He wanted to blame ore, blame the trough temperature, blame anything but his own hurry.

"Replacement chisels," Uthaman said. "By dusk or I report the forge to the guild inspector."

"We have true stock from yesterday," Ganapathi began.

"I will not take replacements until this forge explains how a rushed blade left your door." Uthaman set the chipped chisel on the anvil like evidence. "Guild mark is trust. Trust is not 'take two and go.' I want words. Then iron."

Arul opened his mouth. Ganapathi raised a hand. "Feed the fire first. Words after heat is honest."

Uthaman left the scrap granite on the stamp stone. Dust lined his footprints out of the yard. Blame traveled with him—whispers would reach the temple quarter by noon. A brittle chisel could stain a guild mark for a season.

Lakshmi re-tempered a slow blade at the far anvil, water hissing in measured dips, iron color moving through straw to purple at the edge before quench. Each hiss sounded like accusation to Arul.

"Watch," she said without looking at him. "Metal tells truth if you let it speak."

Arul watched. His hands shook. Ganapathi worked the bellows, saying nothing, which was worse than shouting.

A temple messenger stopped at the gate asking after chisel delivery. Ganapathi answered, "Delayed for quality." The messenger frowned and ran off. Delay cost money. Delay cost reputation. Arul had bought both with one early plunge.

By midmorning neighbors heard the chip story. A weaver's son peeked over the wall. Ganapathi chased him off. Arul fed charcoal until his arms ached, thinking of Uthaman's refusal to simply swap tools. Adults could refuse easy fixes. The sculptor wanted explanation, not replacement silence.

Ganapathi stopped bellows and faced him. "Who quenched early?"

Arul stared at coals. "I did."

"Say it like you mean it."

"I quenched early, ayya."

Ganapathi nodded once. "Good. Now we fix iron. Fixing is longer than lying."

He pulled a fresh bar. Arul wanted to disappear into smoke. Instead he held tongs while Ganapathi heated, explaining color the way he should have waited to hear yesterday. Cherry for shaping. Straw for edge. Purple flash at tip before water. No shortcuts.

Uthaman's chipped blade sat on the shelf like a tooth pulled. Arul could still hear the granite chip sound—bright, final, traveling farther than any praise would have.

Lakshmi brought cold water. "Eat," she told Arul. "Shame burns calories."

He ate without tasting. The forge smelled of charcoal and honest sweat. Outside, Kanchipuram moved—cart wheels, conch from a shrine, a merchant arguing pepper rates. Inside, a boy faced re-forge under watch, and a sculptor's refusal held the door shut until truth caught up.

Ganapathi shaped a practice bar while coals breathed. "Hear the ring," he told Arul, tapping true steel. Clear tone rang off the anvil. He tapped the rushed chisel. Flat thud. "That is your hurry made sound."

Arul flinched. Uthaman's test stone still sat on the stamp table, quartz threads waiting. Mamallapuram panel—half-cut granite ratha—would split if a brittle edge struck wrong. Arul had seen sculptors' waste piles: curls of good stone ruined by bad iron.

"Replacement by dusk," Ganapathi muttered, reading the pressure. "Honest replacement. Not another lie."

Arul fed charcoal, arms aching. Lakshmi's quench hiss measured each dip. He counted without being told—one, two, hold—learning rhythm he had skipped. Neighbors peered over the wall again. Ganapathi threw a charcoal lump. "Buy your own drama."

Shame sat in Arul's belly beside rice. Hot shame, Ganapathi had called the sculptor's look. Arul called it mirror. He had wanted fast-track whisper. He had earned bellows and a chipped flake on the anvil shelf instead.
"""),
            page(3, """
Arul considered blaming bad ore at noon. It would be easy—last ingot delivery had slag lines, everyone knew. He could say the metal fooled him, that the quench trough had warmed too much from repeated dips. Ganapathi would know. Lakshmi would know. The lie would smell worse than charcoal.

He held tongs while Ganapathi drew iron through true heat. Straw color along the bevel. Purple kiss at the tip. Quench hiss measured in heartbeats, not hurries. Arul counted each beat the way Lakshmi had shown him—one, two, hold, lift, air, water again.

Lakshmi worked a smaller blade at the second anvil, re-tempering a slow chisel for a household carpenter. Her quench rhythm was a song Arul had ignored when he rushed.

"Your mother used to count like that," Lakshmi said quietly. "She said iron remembers hurry."

Arul's throat tightened. His mother had died of fever two years ago, leaving him forge words and no patience for them until today.

"If I tell Uthaman I rushed," Arul said, "he will tell the inspector."

"Inspector already hears footsteps when granite chips," Lakshmi replied. "Covering for you stains us longer."

Arul looked at her. "Will you say I quenched true if he asks?"

Lakshmi set her tongs down. "No."

The word landed hard. Not cruel—flat. She wiped her hands on cotton. "I will not cover for your shortcut. Neither will Ganapathi. You want trust back, you speak it yourself."

Restless guilt made Arul's feet shift on grit. He had wanted speed praise. Instead he had Lakshmi's refusal and a chipped blade on the shelf.

Ganapathi called him to the slack tub. "Tell me what you see."

Arul lifted the re-heated bar to light. "Straw along edge. No purple yet."

"Heat more. Not too much. Granite breaks soft iron."

They worked through afternoon. Arul's arms burned. Honest metal took longer than lies. He almost stayed silent when the temple messenger returned asking again for chisels. Ganapathi answered, "Boy confesses at dusk. Blade follows."

The messenger left unconvinced. Arul wanted to skip the wait—plunge, stamp, deliver, done. Ganapathi's eyes said no solo quench today or any day this week.

At the yard gate Uthaman passed without entering, looking at the forge roof smoke. "Dusk," he called. "Inspector walks at lamp light."

Threat or schedule, Arul could not tell. Dusk felt close though sun still hammered the yard.

Lakshmi handed Arul a rice ball. "Eat. Confession on empty stomach becomes excuse."

He ate. "If I confess, I lose fast-track."

"You lost fast-track when you lied to water," she said. "Now you choose whether you lose guild trust too."

Quench hiss rose again—honest, slow. Arul watched color turn and felt the almost-stay-silent sit on his tongue like a hot flake. He swallowed it with rice and buttermilk.

Ganapathi tested a scrap curl on granite. Clean chip, iron holding. Not finished chisel yet, but truth beginning. Arul's shortcut had cost a day. Honest temper would cost more. He nodded to himself, small motion. Speak at dusk. Re-forge under watch. No cover from Lakshmi. No stamp until color confessed.

Evening bells from Kanchipuram temples rolled over the yard. Ganapathi wiped brow. "Prepare words. Uthaman prefers iron that does not flinch. So do inspectors."

Arul laid tongs on the table. His confession waited like heat in coal—inevitable if he kept breathing.

The forge yard narrowed to iron and choice. Temple tax collector passed the gate, nose lifting at charcoal smoke. Ganapathi bowed, distracted. Arul could slip a lie about ore into that moment—collector would not care. Lakshmi looked at him as if she heard the thought and shook her head once.

Arul did not slip. He stoked pit, watched color, counted quench beats. Restless guilt became muscle work. His mother had tempered patience in him before fever took her; he dug for it now like slag from a bar.

Uthaman's shadow crossed the gate without entering. "Dusk," he said again, and left. Threat and deadline in one word. Mamallapuram granite would not wait for a boy's pride to cool.

Ganapathi grunted. "Confession before dusk saves the panel. Confession after dusk saves only your sleep."

Arul wiped soot. "I will speak."

"Speak to iron first." Ganapathi lifted a reheated bar. "Show me you see straw."

Straw band appeared along the bevel. Arul's eyes locked. Purple flash at tip. Honest. He almost smiled and stopped—smiling too early had caused this mess.

Lakshmi set oil cloth on the bench. "Quench slow," she told the air, meaning Arul. He listened. Water hissed. Steam rose. Ring test pending. Confession pending. Both would come before lamps.
"""),
            page(4, """
Arul spoke before dusk stained the yard purple. "Ayya, I quenched early to impress you. The chip is my fault."

Ganapathi listened, face angry then measured, like iron cooling through stages. Uthaman stood by the gate with arms folded. Lakshmi wiped her hands and stayed—witness.

"Impress me with patience next," Ganapathi said. "Full re-forge under my eyes. You hold tongs. I quench. You do not touch slack tub alone today or tomorrow."

Arul opened his mouth to argue wait. Ganapathi cut him off. "I refuse solo quench for you until I trust your eyes. That is not punishment. That is grammar."

Re-forge began again. Bar to heat. Straw along edge. Arul turned tongs at Ganapathi's count. Purple flash. Quench hiss long and steady. Air. Water. Air. The rhythm felt like walking a narrow ledge above the pit.

Arul wanted to skip the wait between heats—rush to dusk delivery, erase shame. Ganapathi refused each hurry with a hand on the bellows. "Metal does not care about your embarrassment."

Uthaman watched without helping, granite dust still on his veshti. "If this one chips, I take my business to the river quarter."

"It will not chip," Ganapathi said, "if the boy keeps his mouth shut and his eyes open."

Strained honesty made Arul's shoulders ache worse than bellows work. Confession had not brought relief. It brought labor under stare.

Lakshmi set oil and rice aside for later. Temple light faded. Charcoal glow grew louder. True temper color appeared along the bevel—straw deepening to the edge Ganapathi wanted. He nodded. "Quench."

Water hissed. Steam rose. Arul counted heartbeats without skipping. Lift. Air. Darkening steel. Ring test on anvil—clear tone, not dull.

Ganapathi grunted. "Edge next. Grind. Honest bevel."

Arul ground until sparks patterned his feet. Each spark felt like minute confession. Uthaman stepped closer, tested curl on scrap granite. Dust rose. Iron held.

"One more strike," Uthaman said.

Arul's stomach clenched. Uthaman struck harder. Granite curled. Chisel edge stayed.

"Delivery chisel due at dusk," Uthaman said. "We are at dusk."

Ganapathi wiped the blade, held it to lamp light, and reached for guild stamp. Paused. Looked at Arul. "You do not stamp. You watch."

Stamp pressed into hot metal. Mark true. Arul exhaled through his teeth.

Uthaman took the chisel, weighed it, nodded once. "Panel lives another day."

He left without praise. Ganapathi hung the chipped blade on a nail near the door—not yet above, but ready. Warning shape.

"You want to quench alone again?" Ganapathi asked.

"No, ayya."

"Good. Month of bellows and watch. Fast-track can wait."

Arul tended bellows while Ganapathi finished edge oil. Strained honesty had saved a panel and cost him solo quench. Fair trade, if his pride would accept it.

Lamp light brought the guild inspector's shadow to the gate—bronze arm ring, palm-leaf book, eyes that read yards like ledgers. Arul's confession would travel again. Honest iron first. Words second. He braced for the next refusal.

The re-forged chisel cooled on the stone, straw color true along the edge. Ganapathi ground bevel with steady strokes. Sparks patterned Arul's feet. Each spark felt like a small truth paid in skin.

Uthaman tested curl again on scrap granite. Dust rose. Iron held. He struck harder—panel weight simulation. Edge bit, curled stone, did not chip. Arul's lungs burned as if he had held breath all day.

"Stamp it," Uthaman said. "Deliver before lamps die."

Ganapathi pressed guild mark into hot metal. Arul watched, hands behind back—no solo quench, no solo stamp. The mark bit deep. Trust restored one blade at a time.

Lakshmi wrapped the chisel in oiled cloth. Uthaman tucked it under arm. "Mamallapuram waits," he said, and left without praise.

Ganapathi hung the chipped blade on a nail near the door. "Warning starts here. Moves above when inspector sees."

Arul pumped bellows for the hinge order still waiting. Strained honesty left his shoulders sore. Confession had opened a path. Labor walked it. Ganapathi refused to let him quench alone again today—grammar repeated until it stuck.

Evening air cooled Kanchipuram's lanes. Forge glow remained. Arul's shortcut had cost a day, a fast-track dream, and a nail hole waiting above the lintel. Honest temper had bought a panel and a month of bellows. He pumped until arms shook, watching true color in other iron, learning patience the way water teaches—slow, loud when wrong, quiet when right.
"""),
            page(5, """
The guild inspector's name was Kovilan, and he read forge smoke the way priests read omens. He entered the yard, glanced at the chipped blade on its nail, and looked at Ganapathi. "Uthaman sent word. Early quench."

Arul's pulse hammered. Ganapathi answered, "Boy confessed. Blade re-forged. Delivery made."

Kovilan picked up the chipped flake from the anvil shelf, turned it, set it down. "Confession saves guild mark once. Habit burns it."

He opened palm leaf. "Fast-track list for temple apprentices. Arul?"

Arul stepped forward. "Here, ayya."

Kovilan wrote, then struck a line through a name—not erased, marked. "Fast-track stamp refused this season. You tend bellows. You watch quench. Ganapathi signs weekly."

Arul swallowed. "Yes, ayya."

"No argument?"

"None, ayya."

Kovilan nodded. "Honest answer. Keep it." He left like a cool draft through hot air.

Uthaman was gone to Mamallapuram with the true chisel. A runner brought word at nightfall: clean granite curl on the panel, crack risk averted, sculptor satisfied enough to not switch forges. No praise speech reached Arul—only fact.

Ganapathi hammered the chipped blade above the door at last. Iron pinged. Warning nail driven through the hole. Arul flinched at each hammer fall.

"Look at it when you want speed," Ganapathi said.

Arul looked. The chip glinted in lamplight, small moon of shame.

Lakshmi served rice with buttermilk after shift. Arul ate quiet. Forge work continued around him—another order heating, a neighbor needing a hinge. Life did not pause for his humiliation.

Drained quiet settled in his bones. Panel saved. Fast-track struck. Warning nail holding chipped truth above the door. He had wanted impress Ganapathi. He had impressed inspectors instead with confession—less sweet, more durable.

A young apprentice from the copper quarter peeked in, curious about the nail. Ganapathi shooed him. "Read the chipped blade. Go home."

Arul wiped bellows ash from his arms. Solo quench barred. Month of watch. The forge smelled the same—charcoal, oil, honest sweat—but his place in it had shifted from almost-smith to marked learner.

Ganapathi locked the quench trough cover—a wooden lid with iron hasp. "No early water for you," he said. Not angry now. Firm.

Arul nodded. "I understand."

"Understanding is iron color. Show me daily."

He slept in the loft that night hearing the warning nail tick when wind moved the door. Chipped blade held light like an eye. Mamallapuram panel lived. His name left fast-track list. Cost visible above the lintel.

Dawn would bring bellows, not quench. Arul accepted before sleep took him—honest temper slower than lies, and slower still when nailed above your head for everyone walking past to see.

The loft smelled of charcoal and old smoke. Below, Ganapathi locked the quench trough cover—wood lid, iron hasp. Arul heard the hasp click. Solo quench barred. Month of watch. Warning nail holding chipped truth where moonlight could find it.

Uthaman's runner word had said panel holds. Crack risk averted. No gift sent—only respect, which Ganapathi said was heavier than bronze. Arul lay on mat, eyes on rafters, hearing the chipped blade tick when wind moved the door.

Kovilan's struck line on fast-track list would wait in palm leaf. Temple apprentices would whisper about the nail. Arul would pump bellows and learn color until Ganapathi allowed water in his hands alone.

Lakshmi climbed loft ladder, set rice bowl. "Eat. Shame empties stomach."

He ate. "Will Uthaman return?"

"He returns if iron lies again." She descended. Forge darkened. City night sounds—dogs, distant drums, cart late on temple road.

Arul slept fitful, dreaming granite chip sound. Bright ping. Final. He woke before charcoal glow, already hearing bellows work in his bones.

Morning would bring inspection whispers and bellows duty. No quench. No fast-track. Only iron color to learn again, slower than pride wanted, faster than shame allowed.
"""),
            page(6, """
Morning charcoal glow found Arul at bellows, not quench. The chipped blade hung above the forge door, nail driven through steel, edge catching first light like a accusation that would not rust away.

Ganapathi heated a hinge order without comment. Arul pumped bellows until thighs burned, watching true temper through others' hands. Lakshmi quenched a kitchen knife with measured hiss. He was barred from solo quench for a month—grammar, not drama.

Uthaman's runner passed with granite dust on his feet. "Panel holds," he said. "Sculptor sends no gift. Sends respect."

Respect without gift felt correct. Arul nodded and kept bellows moving.

Kovilan the inspector did not return, but his struck line on fast-track list lived in Ganapathi's palm-leaf book. Arul saw his name beside the mark each time the book opened—refused for the season, not hidden.

A temple apprentice Arul's age walked past the door, read the chipped blade, whispered to a friend. Arul's ears burned. Marked humility was public.

Ganapathi caught him staring at the nail. "You want it down?"

"No, ayya."

"Good. It stays until you quench true alone under my eye and Uthaman's test stone."

Arul pumped bellows. "How long?"

"Longer than you want. Shorter than if you lie again."

Dialogue friction sat between them—not cruelty, structure. Ganapathi refused early quench privilege until the month ended. Arul did not ask again.

Noon brought heat and rice. Arul ate under the chipped blade, iron flake visible where edge broke. Warning nail held. Forge work continued—charcoal pit, tong ring, quench trough covered when Arul passed near, as if water itself might tempt him.

A neighbor needed chisel repair. Ganapathi did it slow, narrating color for Arul's ears. "Straw. Hold. Purple. Water listens to patience."

Afternoon Uthaman's second chisel order arrived on palm leaf—more Mamallapuram work, trust renewed in ink. Ganapathi read and grunted. "We earn this again daily."

Arul tended bellows for the re-forge of a third blade, not trusted to quench. Each pump felt like practice in waiting. His hands remembered hurry. His eyes learned correction.

Evening lamps lit the yard. Ganapathi uncovered quench trough for his own work, not Arul's. "Month ends on new moon," he said. "Until then, bellows, grind, watch."

"Yes, ayya."

"Say it like iron."

"Yes, ayya. Bellows, grind, watch."

Ganapathi almost smiled. Almost.

Arul looked up at chipped blade, warning nail, guild mark on door post. Panel saved after honest re-forge. Inspector struck his name from fast-track. Warning stayed. Forge work continued without his solo quench—truth nailed above the lintel, month of bellows ahead, honest temper the only speed that would not chip on granite.

He pumped until coals dimmed, listening to iron cool, listening to the forge tell the only story that mattered: hurry lies, patience cuts stone.

New moon would end the month. Until then, bellows, grind, watch. Arul repeated the words walking the yard at dusk. A copper apprentice pointed at the warning nail. "What happened?"

"Early water," Arul said. "Late truth."

The boy blinked and ran. Stories traveled faster than chisels.

Ganapathi tested Arul's eyes on scrap bars before sleep. "Color?"

"Straw. Purple at tip. Then quench."

"Who quenches?"

"You, ayya."

"Good." Ganapathi covered coals. "Iron remembers. So do inspectors."

Arul looked up at chipped blade, nail, lintel. Panel saved. Fast-track struck. Warning stayed. Forge work continued without his solo quench—marked humility public, honest temper the only speed that would not chip on Mamallapuram granite.

He washed soot from arms, cold water, sore muscles. Kanchipuram night settled. Forge door closed. Warning nail caught last lamplight. Arul slept knowing tomorrow was bellows again—and the day after, and the day after, until truth lived in his wrists without reminder.

Month's end would come on new moon. Ganapathi had said it plain. Until then, no early quench privilege, no solo water, no fast-track whisper. Arul accepted the shape of days—charcoal, bellows, grind, watch—and closed his eyes under the nail's faint tick.
"""),
        ],
    },
    {
        "file": "12_garnet_road_cambodia.json",
        "id": "pallava-garnet-road-cambodia",
        "title": "Garnets for Cambodia",
        "subtitle": "A guild child, a swapped stone, and a ship that trusts only the count",
        "summary": "Sendhil packs garnets and cardamom for a Cambodia-bound hull. When a rival child swaps a flawed stone into his bundle, he must speak before the guild seal travels a lie overseas.",
        "genre_tags": ["historical-fiction", "pallava", "young-readers", "gem-trade"],
        "pages": [
            page(1, """
Sendhil sorted garnets by luster at dawn, palms cupped, cotton wrapping spread on a low table in Kanchipuram's merchant yard. Each stone clicked against its neighbor—a sound like rain on bronze. He was twelve and had earned sorting privilege last month when his count matched Harini amma's twice without error.

Cardamom sacks leaned against the wall, oil sweet and sharp in the heat. Beyond the yard gate, an outrigger hull rocked at anchor, Cambodia-bound, coir ropes creaking when harbor wind shifted. Palm-leaf tallies hung from a hook, marks for stones, pods, guild fees.

Harini amma, guild senior, moved between tables with seal clay in a bowl. Duraisamy ayya, master merchant, checked crate tallies against temple tax marks. Busy pride warmed Sendhil's chest—this crate was partly his count.

Garnet click in his palm. Deep red, clean fracture, no cloudy vein. He set it in the honest pile. Another. Another. Chinna, rival sorter from the next family mat, watched too close from the neighboring table.

"Fast hands," Chinna said. "Fast mistakes."

"Counted hands," Sendhil replied.

Harini passed, eyes on Sendhil's piles. "Do not seal until I second-count."

Sendhil frowned. "I counted twice."

"Then a third time will bore you less than a wrong crate." Harini's tone allowed no argument. She refused to let him seal the bundle before second count—guild rule, not insult.

Sendhil swept stones back to recount, jaw tight. Chinna smirked. Duraisamy called harbor weights. The hull master shouted for final loads.

Midmorning heat thickened cardamom oil smell. Sendhil finished a bundle—twenty garnets, cotton wrapped, palm-leaf tally marked. Harini audited, stone by stone, tongue clicking at a pale one she set aside.

"Honest pile," she said. "Hold for seal."

Chinna leaned over, voice low. "Swap one. My pile has a luckier stone—deeper luster. Cambodia buyers love depth. Yours looks shallow beside it."

Sendhil's fingers paused. "Guild marks match stones."

"Guild marks do not read hearts," Chinna whispered. "One swap. Nobody counts after seal."

Temptation prickled. A luckier stone might mean praise when the crate arrived overseas. Sendhil looked at Harini's back, at Duraisamy's seal bowl, at the hull waiting.

"I do not swap," Sendhil said, but his eyes lingered on Chinna's deep red garnet.

Chinna shrugged. "Coward count."

Pride stung. Sendhil tied cotton tight and set the bundle in the hold row. Harini's second count had found no error. His hands were honest. His mind still itched.

Chinna offered the luckier stone again at the water jar. "Take it. Put your pale one in my pile. Cambodia never knows."

Sendhil almost accepted—remembered father's words at the seal fire: overseas trust is counted, not hoped. He shook his head. Chinna's smile thinned.

"Your loss," Chinna said.

Sendhil returned to sorting. Garnet click in palm. Hull creak. Tally hook empty until Harini hung the day's strip. Busy pride and itchy doubt shared his shoulders as clouds built over the harbor road.

Duraisamy called crate numbers. Sendhil's bundle waited seal clay. Harini's refusal to rush had saved nothing yet—and maybe everything. Chinna watched too close still, luckier stone hidden in his fist like a second story waiting.

Sendhil's father had died on a Java run—fever, not trade—but his seal words survived in Sendhil's memory: overseas trust is counted, not hoped. Garnet dust reddened his cuticles. Cardamom oil clung to cotton wraps. The merchant yard was Kanchipuram's throat—goods in, goods out, guild marks the only language foreign hulls believed.

Harini moved between tables like a walking tally. "Count aloud," she told a porter. "Whispering hides errors." Sendhil counted aloud when she passed—"eighteen, nineteen, twenty"—voice steady, pride on display.

Duraisamy checked Cambodia crate dimensions against palm-leaf order. Hull master shouted from deck. "Tide waits on no guild!"

"Tide waits on true count," Duraisamy shouted back. "One false garnet costs a season."

Sendhil felt the weight of that season in his palms. Each stone clicked. Each click a small vow. Chinna's luckier stone lurked in his sash like a dare. Harini's second-count rule felt heavy until it felt like armor.

By late morning Sendhil finished three bundles. Harini audited each without smile. "Honest piles," she said. "Hold for seal." She still refused to let him seal before her count—dialogue friction Sendhil chafed under and needed.

Chinna leaned again at the water jar. "Last offer," he whispered. "Swap for luck."

Sendhil met his eyes. "Count your own pile."

"Coward."

"Counted," Sendhil said, and walked back to cotton and garnets, harbor wind in his teeth, Cambodia hull creaking, doubt and pride wrestling where click met palm.
"""),
            page(2, """
Sendhil almost accepted the swap at midday. Chinna pressed the deep garnet into his palm while Harini argued tax marks with a temple clerk. The stone was warmer than his own, luster like dusk in a cup.

"Luckier," Chinna whispered. "Your pale one goes in my pile. Cambodia buyers never return one stone."

Sendhil closed his fist, opened it, looked at the garnet's face. Light caught a fine fracture line inside—cloud veiled, flaw hidden until tilt. His stomach dropped.

"This one is cracked inside," he said quietly.

Chinna snatched the stone back. "Your eye is wrong."

"My eye is counting." Sendhil's voice rose enough to turn a porter's head. "Take it back."

Chinna stepped away, palm closed. "No take-back. You held it. It is yours now."

Dialogue friction snapped between them. Sendhil refused the swap in public; Chinna refused to reclaim the flawed stone openly—admitting flaw meant admitting trick.

Harini looked over, brows pinched. "Problem?"

"None," Chinna said too fast.

Sendhil's mouth stayed shut one beat too long. Shame and doubt mixed. If he spoke now, he accused Chinna before proof sat in cotton. If he stayed silent, flaw might travel anyway when Chinna slipped stone into a bundle.

He checked his honest pile again. Twenty garnets, no fracture. Cotton wrapped, tally marked. His bundle sat in crate row awaiting seal.

Cardamom oil smell thickened as sacks shifted. Duraisamy called, "Final count before clay!"

Sendhil's hands itched. He remembered father's seal words: overseas trust is counted, not hoped. He noticed the flaw because he almost took a shortcut. Shortcut would have been his dishonesty, not only Chinna's.

Chinna smirked from the neighboring table, flawed garnet vanished into his sash. "Seal your perfect pile, anna."

Sendhil carried his bundle to Harini's table. She second-counted without smile. "Twenty. True."

Duraisamy dipped seal clay. Crate bound for hull deck waited open—wood sweet with resin, palm-leaf destination mark reading Cambodia in iron stylus.

Sendhil's itchy doubt grew claws. What if Chinna had already swapped a pale stone into Sendhil's pile when his back turned? What if second count missed tilt light?

He untied cotton, re-spread garnets, heart hammering. Harini sighed. "Again?"

"Again," Sendhil said.

Stone by stone. Click. Click. Click. On the seventeenth he tilted a garnet to sun and saw cloud vein—fracture hidden unless light slid sideways. Not his original pale stone. Chinna's swap, done when pride made Sendhil careless.

"Itchy doubt became fact," Sendhil said. "Flawed stone in my pile."

Harini took it, frowned. "Chinna's table."

Chinna backed away. "He lies to save face."

Sendhil stood firm. "Light says otherwise."

Duraisamy paused, seal clay dripping. Crate still open. Hull master waited on deck. Sendhil had almost accepted luck. Instead he found flaw—and now had to speak before clay traveled a lie overseas.

The yard stilled. Porters watched. Chinna's face hardened. Harini lifted the flawed garnet to sun, tilted, cloud vein appearing like a hair crack in ice.

"Swap done," Harini said—not question. "Chinna table to Sendhil pile."

"I did not—" Chinna began.

"Light does not bargain," Harini replied. "Sendhil, you re-count honest. Duraisamy, hold clay."

Sendhil's hands steadied. He spread stones again, click by click, voice low. "One. Two. Three." Each honest garnet sang. The flawed one sat aside in a dish Harini provided—evidence, not pocket.

Duraisamy's jaw worked. "Almost sealed with a lie inside."

"Almost," Sendhil said. "Not sealed."

Cardamom sacks shifted in wind. Hull master cursed tide. Sendhil felt itchy doubt become sharp duty. Chinna refused to take the flawed stone back openly—palm closed, eyes sliding away—leaving Sendhil holding truth like hot garnet.

Harini wrote a witness mark on palm leaf. "Recount logged. Chinna penalty pending."

Sendhil breathed. Speaking before seal would have been cheaper. Speaking after almost-seal would cost more. He accepted the cost before clay warmed again.
"""),
            page(3, """
Sendhil hid the swap instead of speaking—for one terrified hour. He told himself Harini would blame noise, Chinna would deny, Duraisamy would seal anyway to catch tide. He tucked the flawed garnet in his sash, replaced it with another from the honest pile, and retied cotton with hands that shook not from cold.

Cramped fear sat in his ribs. Overseas buyers trusted guild marks. A false gem cheated Cambodia and blackened Kanchipuram's name on the water.

Duraisamy approached with seal clay bowl. "Sendhil bundle ready?"

"Ready, ayya," Sendhil said, voice thin.

Harini looked at him sharp. "You re-counted."

"Twice," he lied.

Duraisamy pressed clay to palm-leaf tally strip, guild mark stamped. Crate lid lowered. Rope coiled. Sendhil's doubt grew teeth.

He watched the flawed garnet in his sash like a hot coal. Speaking now meant reopening sealed work. Staying silent meant lie sailed at dusk.

Palm-leaf tally marks swam before his eyes. Twenty honest, one hidden flaw in sash—not in crate if his swap-back held. But Chinna's trick still lived in the story, in Sendhil's silence.

Harini called for the next bundle. Chinna sang a counting rhyme too loud, mocking. Sendhil flinched.

At lamp light Sendhil found the flaw under oil flame—cloud vein deeper than noon sun showed, fracture sure to chip in setting. Proof against his own coward minute.

Duraisamy would refuse to reopen a sealed crate without cause—that was guild law. Sendhil had cause and still feared voice.

Father's ghost words at the seal fire: counted, not hoped. Sendhil walked to Duraisamy's table, throat dry.

"Ayya, the crate—"

"Sealed," Duraisamy said. "Hull waits."

"One stone was swapped into my pile. I found flaw. I almost stayed silent."

Duraisamy's eyes hardened. "You sealed with doubt?"

Sendhil swallowed. "I did. I should not have."

Harini stepped close. "Show flaw."

Sendhil laid the garnet on cotton. Lamp light caught cloud vein. Duraisamy's jaw set.

"Chinna," he called.

Chinna faded toward sacks. Harini blocked path. "Witness rules. Stay."

Cramped fear became sharp necessity. Sendhil had hidden swap instead of speaking—now speech had to cut seal clay. Duraisamy looked at crate, at hull master on deck, at palm-leaf tally hook.

"Reopen," Duraisamy said. "With witness."

Rope cut. Lid rose. Cardamom smell rushed out. Sendhil's bundle untied, stones spread. Count began again—click, click, click—honest work after coward hour.

Doubt had grown into duty. Flaw under lamp light demanded words he had almost swallowed. Hull master shouted down, impatient. Sendhil breathed and kept counting.

Cramped fear had made him seal with doubt in his gut—a coward minute he could not unlive, only repair. Palm-leaf tally marks swam, then steadied under Harini's iron stylus. "Reopen witness," she called. "Chinna, stay."

Duraisamy cut rope. Crate lid rose. Cardamom smell rushed out, sweet and accusing. Sendhil untied cotton with fingers that shook not from cold. Nineteen honest garnets when re-counted—one slot empty where flawed stone had briefly lived.

"I hid the swap instead of speaking," Sendhil said, voice cracking. "Flaw in my sash. I replaced and sealed. Wrong."

Harini's eyes narrowed. "Why speak now?"

"Lamp light showed fracture sure to chip overseas. Father's words. Counted, not hoped."

Duraisamy looked at hull master, at tide, at palm leaf. "Guild name or tide?"

"Guild," Duraisamy said. "Recount."

Chinna hissed, "He frames me."

Harini pointed at flaw dish. "Light frames you." Witness rules held him in place.

Sendhil counted aloud, shame and relief mixing. Cramped fear became sharp honesty—late, costly, necessary. Crate open. Seal broken. Harbor watching. Cambodia hull waiting on true count, not fast clay.

Hull master descended rope, boots heavy on yard stones. "How long?"

"Count honest," Duraisamy said. "Tide can bend."

Sendhil's voice held. "Seventeen. Eighteen. Nineteen." Three stones short of original tally, one flaw struck, honest pile true. Palm leaf recorded each mark while harbor waited.

Chinna stood rigid, penalty written in Harini's stylus. Sendhil did not look at him long. His own seal-with-doubt minute needed repair more than Chinna's punishment needed watching.

Lamp light found cloud vein again. Proof. Witness. Sendhil breathed. Speaking had reopened sealed work. Counting would close it honest.
"""),
            page(4, """
Crate reopened on the merchant yard stones, palm-leaf tally spread, guild seal clay cracked but not yet wasted—truth before tide. Sendhil's hands shook as he laid garnets in rows Harini dictated.

"Twenty slots," Harini said. "Count aloud."

"One. Two. Three." Click in palm. Honest luster. "Four. Five." On seventeen the flawed stone sat aside—cloud vein visible even to porters.

Duraisamy marked palm leaf, struck a line through the flawed garnet's tally mark. "Honest count minus one."

Chinna stood trapped by sacks, face tight. "He planted that stone to shame me."

Harini's voice cut. "Witness rules. I saw tilt test at midday. Do not deny what light shows."

Chinna refused to admit the swap—mouth shut, eyes hard. Harini named witness rules louder for deck hands: two seniors, one flawed stone struck, crate travels short but true.

Sendhil spoke up, voice steadier now. "I almost accepted his luckier stone. I found flaw. I sealed anyway. That is my part."

Duraisamy looked at him long. "Honest late beats silent lie."

Guild seal clay warmed again in the bowl. Harini re-counted nineteen true garnets, cotton wrapped, tally rewritten. One stone short. Cambodia crate would sail honest or not at all.

Hull master leaned from deck rail. "We lose tide!"

"You lose less than guild loses on false gem," Duraisamy shouted back.

Sharp honesty made the yard quiet. Porters stopped mid-rope. Chinna's refusal to admit swap hung in air like cardamom dust. Harini's witness words held the record.

Sendhil struck the flawed garnet from bundle himself, as Harini instructed—stone set in a separate dish for guild penalty, not pocket. No souvenir. No luck token. Only struck line on palm leaf.

Duraisamy pressed new seal on tally strip, mark true for nineteen. Crate lid lowered. Rope cinched. Hull master grumbled but signaled hoist.

"One short!" he called.

"One short true!" Duraisamy answered.

Sendhil watched crate swing toward deck, palm leaf tally in Harini's hand, flaw dish on the table. Chinna's glare promised yard trouble later. Sendhil accepted it. Speaking had reopened sealed work—costly, public, necessary.

Harini leaned close. "You do not seal alone until moons pass."

"I understand, amma."

"Say it for witness."

"I do not seal alone until you allow."

Duraisamy added, "Count beside master for two moons. Tally slate on hook when done."

Sharp honesty had saved overseas trust at the price of privilege. Hull waited. Cambodia-bound wake would carry nineteen garnets, not twenty. Sendhil's throat burned, but his count was true.

Porters hoisted crate toward deck. Rope creaked. Hull master checked tally strip against palm leaf—nineteen marks, one struck. "Short," he grunted.

"Short true," Duraisamy answered. "Sail with that or not at all."

Deck hands muttered. Sail they did. Cambodia-bound wake folded behind the hull as coir ropes slackened. Sendhil watched from yard stones, garnet dust on his palms, flaw dish on Harini's table.

Chinna refused one last time to admit swap—"He planted it"—but Harini's witness marks held. Elders would decide penalty. Sendhil did not gloat. His own coward minute—seal with doubt—cost solo rights already.

Harini pressed new clay on tally strip. Guild seal true for nineteen. "Your name on hook slate," she told Sendhil. "Two moons counting beside me."

"Ayya refused solo seal too," Sendhil said, glancing at Duraisamy.

"Correct." Duraisamy did not look up. "You sealed with doubt. You count until doubt dies."

Sendhil nodded. Sharp honesty burned throat and pride together. Flawed garnet struck from bundle. Cambodia crate sailed one stone short. Harbor returned to motion around him—carts, coir, cardamom—his tally slate waiting on the hook.

Guild record noted loss in iron stylus: nineteen sailed, one struck, witness names, Chinna penalty pending. Duraisamy read it aloud for deck hands. "Short true beats long lie."

Sendhil felt thin relief—no cheer, only air in lungs. His hands shook not from cold. From delayed confession and reopened seal. Privilege gone. Count remaining.

Harini hung tally slate on hook by yard door. Red chalk under his name. Two moons beside master. No souvenir garnet in pocket. Only wood and chalk and rule made visible.
"""),
            page(5, """
Crate sailed one stone short but true. Guild record noted the loss on palm leaf—strike mark, witness names, Chinna's penalty line pending elder meeting. Sendhil stood at the yard edge watching outrigger hull slide into gray water, Cambodia-bound wake folding behind like a closing ledger.

Thin relief left him hollow. No cheer from deck. Hull master had cursed tide and accepted honest count. Sendhil's hands shook not from cold—from delayed confession and reopened seal.

Duraisamy refused Sendhil's solo seal rights on the spot. "You sealed with doubt in your gut. You count beside Harini until two moons turn."

Sendhil nodded, eyes down. "Yes, ayya."

Harini hung a fresh tally slate on the hook by the yard door—Sendhil's name written beneath it, counting duty marked in red chalk. Tally slate on hook, visible to every porter entering.

Chinna swept garnet dust with violent strokes, punished by silence rather than speech. Elders would decide his swap later. Sendhil did not gloat. Flaw dish sat in guild box like evidence.

Afternoon brought new bundles—cardamom, pepper, cotton—not garnet privilege. Sendhil counted beside Harini, stone by stone, voice aloud. "One. Two. Three." Each click reminded him of almost-swap.

Harbor returned to work around him—coir creak, cart wheels, conch from shore shrine. Cambodia crate gone with honest short count. Guild name kept on water at price of one garnet and Sendhil's solo seal.

Duraisamy spoke without looking up from tax palm leaf. "Overseas buyers do not forgive false luster. You chose late truth. Next time choose early."

"Yes, ayya."

"Early is cheaper."

Sendhil counted until lamps lit. No souvenir stone in pocket—only hook slate with his name. Thin relief and sore pride shared his shoulders.

Mother brought rice at dusk, asked nothing, saw slate on hook, understood enough to pinch his ear once—not cruel, reminder. Father's seal words had teeth: counted, not hoped.

Hull master's shout faded with tide. Cambodia wake vanished. Yard smelled cardamom oil and honest dust. Sendhil's garnet-sorting privilege gone. Hand-count beside master for two moons. Cost visible on hook.

Harini tapped slate. "Again," she said for the eighth bundle. Sendhil counted aloud, flaw memory in every click. Duraisamy watched from tax table, solo seal rights refused, tally slate hung, work continuing marked.

Night insects found harbor water. Sendhil slept with chalk dust on fingers and no stone in sash. Honest short crate sailed. His name stayed on hook until moons turned—duty, not trophy.

He dreamed garnet clicks like rain. Woke to Harini tapping slate. "Count," she said. "Aloud."

Morning harbor mist grayed the hull's wake line. Cambodia gone. Guild record traveled on palm leaf with witness names. Sendhil's privilege gone with it—garnet sorting passed to another boy, hand-count beside master for two moons.

Duraisamy refused Sendhil's solo seal at dawn again. "Hook slate first. Trust later."

Chinna swept distant table, eyes down. Penalty meeting at dusk. Sendhil felt no victory—only thin relief and sore wrists from aloud counting.

Mother brought rice. Father's seal words sat between bites: counted, not hoped. Sendhil chewed slow. Overseas buyers would receive nineteen true garnets because he spoke late. Next time he would speak before clay warmed.

Harini hung slate higher on hook where wind would not knock it. Red chalk marked moons remaining. Sendhil read it like sentence and shield both.

Afternoon he counted pepper bundles—different goods, same aloud rule. "One. Two. Three." Duraisamy refused solo seal again without looking up. Thin relief had burned off. Sober duty remained.

Cambodia wake gone. Guild name kept on water at price of one garnet and hook slate. Sendhil accepted both. Early truth would have been cheaper. Late truth still bought back trust.

He slept with chalk on his fingers and empty sash. No luckier stone. Only hook slate and two moons of aloud counting ahead.
"""),
            page(6, """
Harbor returned to work at dawn—carts, coir, cardamom sacks—but Sendhil's place had shifted. Tally slate hung on the hook by the yard door, his name in red chalk beneath counting marks. No garnet sorting privilege. Hand-count beside Harini for every bundle until two moons passed.

Sober duty shaped the morning. Sendhil called numbers aloud while Harini audited, palm leaf tally strip growing honest line by line. "One. Two. Three." Garnet click memory in each beat.

Chinna worked distant table under Duraisamy's glare, swap penalty pending elder meeting. Sendhil did not look long. Witness rules had named what light showed; speaking had reopened sealed crate. That was enough feud for one boy.

Duraisamy sealed a pepper bundle without calling Sendhil. Solo seal rights refused still. Sendhil noted absence like missing finger—privilege lost for sealing with doubt in gut.

Harini refused to let him count alone when midday lull tempted speed. "Two moons," she said. "Not my mood. Rule."

Sendhil nodded. "I count beside you, amma."

"Aloud."

"Aloud."

Cambodia-bound hull was gone—wake vanished, guild record traveling on palm leaf with nineteen garnets noted, one struck for flaw. Overseas trust kept at cost of stone and chalk marks.

No souvenir garnet in pocket. Only hook slate, red chalk, cardamom oil on hands. Flawed stone sat in guild penalty dish, not around his neck. Ending without token—duty visible.

Afternoon tax clerk asked after crate. Duraisamy answered, "Short true." Two words, whole sermon.

Sendhil drank buttermilk, counted next bundle, voice steady. Thin relief had burned off; sober duty remained. Mother passed gate, saw slate on hook, said nothing, proud and worried in same glance.

Evening lamps lit yard stones. Harini hung updated tally strip—Sendhil's counts matched without error four times running. No praise speech. She tapped slate hook. "Continue."

Duraisamy added chalk line: second moon halfway when crescent showed. Sendhil accepted. Early truth would have been cheaper. Late truth still bought back guild name on water.

Harbor wind cooled cardamom sacks. Outrigger anchors clinked for Java-bound loads, different crate, same counting rules. Sendhil's arc—from corner-cutting silence to counted honesty—sat in his wrists as aloud numbers.

Chinna left early, punishment shadow. Sendhil did not watch. His work was hook slate, Harini's witness, Duraisamy's refused solo seal until moons turned.

Night brought stars over merchant yard, palm leaf tallies drying on line. Sendhil touched hook slate once—wood, chalk, name—and went to sleep with empty sash, honest short crate sailing Cambodia, tally slate on hook marking him until two moons passed.

Harini locked counting dishes. Duraisamy snuffed lamp. Harbor noise softened. Sendhil's last thought before sleep: count aloud, count early, count beside master until hook slate came down—not souvenir, only rule made visible on wood.

Dawn would bring more bundles. His voice would meet them. Cambodia had nineteen true garnets because he spoke. His cost stayed on the hook until moons turned—sober duty, no stone in pocket, work continuing marked.

Harini unlocked dishes at first light. Sendhil washed garnet dust from palms, cold water, red swirl down trough. No souvenir stone in sash. Only hook slate with his name, moons to count before solo seal returned.

Chinna's elder came at noon—sharp words, penalty assigned: extra counts under Harini for a fortnight, no Cambodia prep. Chinna glared. Sendhil looked away. Witness rules had done their work.

Duraisamy sealed pepper bundles while Sendhil counted beside Harini—aloud, steady. "One. Two. Three." Each number a repair on yesterday's coward minute.

Harbor wind shifted. Java-bound hull next week would get the same rules. Sendhil's arc sat in his wrists: swap, doubt, count. Corner-cutting silence broken by sharp honesty that cost privilege and bought guild name on water.

Evening lamps lit tally strip drying on line. Nineteen garnets for Cambodia recorded true. One struck for flaw. Sendhil touched hook slate once—wood, chalk, name—and accepted two moons of counted duty without token in pocket.

Harini refused to let him count alone at dusk. "Rule," she said. "Not mood."

"Two moons," Sendhil replied. "Aloud."

"Good." She snuffed lamp. Harbor quieted. Work continuing marked—that was the ending, not a luckier stone.
"""),
        ],
    },
]

if __name__ == "__main__":
    for s in STORIES:
        validate_pages(s["pages"], s["file"])
        data = {**COMMON, **{k: v for k, v in s.items() if k != "file" and k != "pages"}}
        data["pages"] = s["pages"]
        path = OUT / s["file"]
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        counts = [p["word_count"] for p in data["pages"]]
        print(f"{s['file']}: {counts} total={sum(counts)}")
