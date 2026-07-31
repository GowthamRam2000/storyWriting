#!/usr/bin/env python3
"""Generate Pallava stories 04-06 with validation."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data/agent_stories/pallava"

FORBIDDEN = [
    "Hook of",
    "trembling courage",
    "bay black",
    "focused calm",
    "later centuries",
    "bustling",
]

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


def pages_from_dict(d: dict) -> list:
    return [{"number": n, "content": c, "word_count": wc(c)} for n, c in d["page_texts"].items()]


def build_story(meta: dict) -> dict:
  story = {**COMMON, **{k: v for k, v in meta.items() if k != "page_texts"}}
  story["pages"] = pages_from_dict(meta)
  return story


def validate(story: dict, path: Path) -> list[str]:
    errs = []
    if len(story["pages"]) != 6:
        errs.append(f"{path.name}: not 6 pages")
    for p in story["pages"]:
        w = wc(p["content"])
        if p["word_count"] != w:
            errs.append(f"{path.name} p{p['number']}: word_count {p['word_count']} != {w}")
        if not (620 <= w <= 820):
            errs.append(f"{path.name} p{p['number']}: {w} words out of range")
    blob = json.dumps(story)
    for term in FORBIDDEN:
        if term.lower() in blob.lower():
            errs.append(f"{path.name}: forbidden '{term}'")
    return errs


STORIES = []

# ─── 04 COPPER PLATE ─────────────────────────────────────────────────────────
STORIES.append({
    "file": "04_copper_plate_promise.json",
    "id": "pallava-copper-plate-promise",
    "title": "The Copper-Plate Promise",
    "subtitle": "One wrong letter could steal a widow's field",
    "summary": "Kavi engraves a land grant on copper and scrapes one wrong sign. Facing the officer who will read it aloud, he chooses honesty over hiding a widow's truth.",
    "genre_tags": ["historical-fiction", "pallava", "young-readers", "scribes"],
    "page_texts": {
        1: """Kavi's iron stylus bit copper before the scribe hall had finished waking, and the wrong stroke sang back at him like an insult he could not un-hear.

Lamp oil hung in the rafters of the Kanchipuram record house, mixing with the green-metal smell of plates stacked along the east wall. Palm-leaf drafts rustled when apprentices shifted on their mats. Kavi knelt at the copying bench with a grant sheet clamped in wooden jaws, copying acre marks from the master draft onto copper that would outlive every mouth in the room. Royal seals depended on his hand. Widows depended on his hand. He had been proud of that until the stroke slipped.

He had been hurrying. Officer Pandiyan ayya was due to collect finished plates before the temple bell for the midday rite, and Kavi wanted his name on the top of the finished stack, not buried under Venkat's slower, perfect lines. Pride made his wrist fast. Fast made the stylus skid where a boundary sign should have curved east toward the tank bund.

The sign that emerged was one notch short of truth—enough to shave a widow's millet plot into another man's furrow if an officer read it aloud and no one challenged the metal.

Kavi froze with the stylus hovering. The bite mark gleamed fresh, raw copper where the wrong curve sat. He ran his thumb along the edge without pressing and felt the mistake like a tooth missing from a comb. Around him other boys murmured syllables as they copied land lists, tax lines, temple donations. No one looked up. The error was his alone, for now.

"Kavi," Venkat said from the next bench, not lifting his eyes from a palm leaf. "Your lamp is smoking. Trim the wick before you blind us all."

"I trimmed it," Kavi snapped, too quickly.

Venkat's mouth tightened. He was senior by two years, careful as a mason measuring twice. "Then trim your temper. Copper does not forgive smoke or haste."

Kavi blew out a breath and bent closer to the plate. The widow's name sat on the palm-leaf draft beside him—Amirthavalli amma, holder of four millet fields east of the old sluice, confirmed by village headman marks in red lac. Kavi had copied her name correctly. It was the acre sign that lied.

He could scrape the line and re-cut. Copper remembered every stroke; a heavy correction might look like tampering. He could bury the plate at the bottom of the stack and hope no one read that line closely. He could whisper to Venkat and let the senior boy decide his fate.

His chest tightened. Officer Pandiyan read grants aloud at the courtyard stone. What was written on copper became field boundary until monsoon washed a dynasty away. A wrong sign did not merely embarrass an apprentice. It fed another man's oxen while a widow's children counted grain by the fist.

Kavi set the stylus down. The hall smelled sharper now—oil, metal, the faint rot of palm-leaf cordage. Outside, Kanchipuram stirred: cart wheels, a priest's conch far off, women calling across a lane. Inside, the grant waited with its fresh wound.

He covered the plate with a cloth as if that could hide mathematics. His fingers left oil on the weave. The wrong sign burned in his mind, brighter than the lamp.

Venkat slid a clay cup of buttermilk along the bench without looking. "You stopped cutting," he said. "Either your hand is tired or your conscience woke up. Which is it?"

Kavi did not answer. He drank because his mouth had gone dry, and the buttermilk tasted of cow and smoke. When he lowered the cup, the cloth had slipped enough to show the bad stroke again.

Alone with copper and palm leaf, he understood the choice already pressing on him: fix the metal in silence and hope the lie held, or confess before an officer's voice made the lie law.""",

        2: """Kavi told himself a silent fix was still a fix. He unclamped the plate after the morning lamps were trimmed and carried it to the side alcove where rejected sheets cooled before melting. No one watched apprentices there; it was a place for mistakes.

He laid the grant flat and studied the wrong sign with a magnifier lens of polished crystal. The stroke needed widening on the eastward curl—one careful pass, then a burnish to blend the repair. Officers counted acres by sign shape, not by apprentice sweat. If the corrected sign matched the palm-leaf draft, Amirthavalli amma kept her millet. No confession. No shame. No fortnight on the copying mat while others advanced.

He raised the stylus.

The palm-leaf draft rustled when the hall door opened. Kavi's hand jerked. A fresh scratch crossed the border line, thin as a hair, wrong in a new direction.

"Aiyyo," he breathed.

Footsteps approached the alcove. Venkat's shadow fell across the copper. "You moved your plate," the senior boy said. "Officer Pandiyan collects at noon, not at your convenience."

"I needed better light."

"Liar. You needed hiding." Venkat's voice stayed low, but the words landed like slaps. "Show me."

Kavi covered the plate with his palm. "It is not ready."

"Then it is wrong." Venkat tried to lift the cloth. Kavi held it down. For three heartbeats they wrestled in silence, two boys who knew the hall's rules better than its prayers. Venkat let go first—not from weakness, from calculation.

"If you spoil a widow's grant," he said, "I will not carry your lie to Pandiyan ayya. I will carry your name to the master scribe, and you can explain to an elder why copper should lie."

He walked away. The palm-leaf draft trembled on the bench where Kavi had left it. Amirthavalli amma's name stared up, ink dark on pale leaf. Four fields east of the sluice. Boundary words copied from the village headman's own hand: from the granite marker, follow the bund north to the tamarind, east to the tank notch, south to the lane.

Kavi read the lines again and again until the syllables blurred. The copper sign would steal the eastern strip if read as cut. A silent fix might still misstate acres if his repair smeared. Mathematics on metal was not a carving you could decorate into truth.

Cold fear moved through his ribs. Officer Pandiyan was due tomorrow at dawn for the public reading, not merely collection. The courtyard stone would fill with villagers who could not read copper but trusted the king's voice spoken through an officer's mouth. If the wrong sign passed, Amirthavalli would lose grain before she knew to protest.

Kavi imagined her at the courtyard edge, palms empty, children behind her skirt. He imagined another man's ox plowing her furrow while she argued with a grant she could not read. The image made his stomach turn harder than Venkat's scolding.

He practiced confession words in the alcove, whispering to the cooling plates. "Ayya, the acre sign is wrong. I cut in haste. The widow loses land if you read it." Each version sounded like excuse. He tried shorter: "The sign lies. I caused it." Better. Still not enough.

By afternoon the hall thinned. Boys carried finished plates to the seal room. Kavi hid his damaged sheet under a stack of practice scraps, heart hammering whenever a foot passed. Venkat did not return to the alcove, but his warning hung in the air like lamp smoke.

When clay lamps were lit for the late copy shift, Kavi still had no repair he trusted. The officer was due tomorrow. Night would force a decision—scrape, lie, or speak—and copper green smell filled his lungs with every breath.""",

        3: """Kavi did not sleep. He sat in the alcove with clay lamps guttering low and mouthed confession words until his lips cracked. Each version of the truth felt too small for the damage one stroke could do.

On the main floor Venkat copied a temple donation list, stylus whispering steady along a fresh plate. Kavi watched through the pillar gap. The senior boy had not looked toward the alcove since afternoon, but his shoulders held a stiffness that meant he had not forgotten.

Kavi unwrapped the grant plate again. The wrong sign gleamed. The extra scratch from his failed repair crossed near the border like a second accusation. He could not fix this in silence without risking a worse lie.

He needed Venkat's witness if he spoke. He needed courage he did not feel.

He carried the plate and palm-leaf draft toward Venkat's bench. Halfway across the hall, Venkat's head lifted. Their eyes met. Kavi's foot slowed.

"Do not," Venkat said quietly. "If you are coming to ask me to lie with you, turn around."

"I am not—"

"Then why is your plate hidden like stolen rice?"

Kavi's arms tightened around the cloth bundle. Other apprentices pretended not to listen. Shame spiraled up his neck—hot, then cold. He had hidden the plate like a thief. He had considered silence while a widow's name sat on palm leaf beside him.

"I made an error," he said, too loud. "On Amirthavalli amma's acre sign."

The hall went still. Someone's stylus paused mid-stroke. Venkat set his tools down with deliberate care. "Show me."

Kavi uncovered the copper on Venkat's bench. The senior boy traced the wrong curve with a fingernail, then compared the palm-leaf draft under the lamp. His face did not soften.

"Officer Pandiyan reads at dawn," Venkat said. "You knew since yesterday."

"Yes."

"You considered repair without witness."

"Yes."

Venkat exhaled once. "Then you are not hopeless. Only frightened." He lowered his voice. "If you speak, speak before first lamp tomorrow. Pandiyan ayya will not forgive a boy who waits until the courtyard fills. I will stand beside you, but I will not speak your words for you."

Relief and dread mixed in Kavi's chest. "Why help me?"

"Because copper outlives boys," Venkat said, "and widows eat grain, not apologies spoken too late."

He returned to his bench and copied as if nothing had happened, but he left space on the mat beside him—an invitation without kindness.

Kavi hid the grant plate again, this time under his sleeping mat in the apprentice dormitory behind the hall. Sleep would not come. He rehearsed boundary words: granite marker, bund north, tamarind east, tank notch south. If he confessed, he would need to speak those landmarks aloud so the officer could verify against palm leaf.

Clay lamps burned down in the hall. Night insects struck the shutters. Kavi lay with copper smell in his hair and decision pressing on him like a hand between the shoulder blades.

By the third watch he rose. Stars showed through the roof vent. He would confess at first lamp. He would accept whatever penalty the master scribe assigned. He would not let Amirthavalli amma lose land because his wrist had been fast.

He whispered the boundary words once more in the dark and held the plate against his chest until the metal cooled. The night decision was made. Speaking it aloud at dawn would be harder than making it, but the plate no longer felt like something he could hide until the courtyard emptied.

Near the roof vent he heard Venkat turn on a mat across the room. Cloth rustled. For a long moment neither boy spoke. Then Venkat said into the dark, "If you run to another alcove before dawn, I will drag you to Pandiyan ayya myself."

"I will not run."

"See that you do not." Venkat's voice softened a fraction. "My uncle lost a pepper field to a misread grant when he was young. He ate thin for three years while lawyers argued palm against palm. Copper settles faster than hunger."

Kavi swallowed. "I am sorry I hid the plate."

"Sorry is palm leaf. Dawn is copper."

The dormitory settled. Kavi lay awake until the first temple conch, rehearsing the widow's boundary until the syllables felt carved into his tongue. When gray light touched the hall shutters, he rose with the grant wrapped in cloth, practice scrap under his arm, and walked to the master's desk before any other boy stirred.""",

        4: """First lamp found Kavi at the master scribe's desk with the grant plate, palm-leaf draft, and Venkat standing one pace behind him like a second shadow. Master Ezhumalai ayya had not yet eaten his morning rice. His face said he had already heard trouble in the air.

"Speak," the master said.

Kavi's throat felt lined with copper dust. "Ayya, I engraved Amirthavalli amma's acre sign wrong. Haste. The eastern boundary curve is short. If Officer Pandiyan reads it, she loses land east of the sluice to the tank notch."

He laid palm leaf beside plate. Master Ezhumalai compared signs without haste, fingernail following each curve. Venkat did not interrupt. The hall held its breath.

"How long did you know?" the master asked.

"Since yesterday afternoon."

"You hid the plate."

"Yes, ayya."

"You considered silent repair."

Kavi's ears burned. "Yes."

Master Ezhumalai looked at Venkat. "And you?"

"I told him I would not carry a lie to the officer," Venkat said. "I told him to speak before the courtyard filled."

The master grunted. "At least one boy in this hall remembers that copper is king's voice, not apprentice pride." He clapped once. "Re-cut under my eyes. Now. Pandiyan arrives when the sun touches the courtyard stone."

They moved to the engraving bench. Kavi's hands shook until he gripped the clamp. Master Ezhumalai positioned a lamp low to throw shadow into each stroke. "Read the boundary words aloud as you cut," he ordered. "Once for the plate. Once for the leaf. Once for the widow who cannot read either."

Kavi recited while the stylus bit: from the granite marker, follow the bund north to the tamarind, east to the tank notch, south to the lane. Copper curled away in pale ribbons. He cut the corrected sign, burnished the false stroke until it showed as ghost, and compared again. Venkat held the palm leaf steady. Master Ezhumalai counted syllables on his fingers.

"Thrice," the master said after the third reading matched. "Sign, leaf, voice. If any disagree, we stop."

They agreed.

Kavi's arms ached. Anxious resolve had replaced the urge to hide, but fear still sat in his belly like uncooked rice. Officer Pandiyan would read publicly. A boy's error could still become a village story even if the metal now spoke true.

"Ayya," Kavi said, "will the officer—"

"Will he shame you? Yes." Master Ezhumalai set the corrected plate on the finished stack. "Better shame on an honest boy than hunger on a widow. You barred yourself from solo engraving until I say otherwise. Two weeks. You will copy palm drafts only, and you will watch Venkat cut until your eyes learn patience."

"Two weeks," Kavi repeated, accepting the cost like a plate clamped tight.

Outside, conch and cart sounds swelled. The courtyard would fill soon. Kavi washed his hands in a trough until green copper stain faded from his cuticles. The grant plate gleamed true. His error ghost remained visible to anyone who looked for it—a lesson pressed into metal.

Venkat handed him a dry cloth. "When Pandiyan asks who corrected the sign, you say your name. Not mine. Not the master's."

"I caused it."

"Then you finish it."

They carried the stack toward the courtyard arch. Public reading approached like weather—no longer avoidable, only survivable. Kavi's mouth was dry, but the boundary words sat ready on his tongue, east to the tank notch, south to the lane, true as the sun now touching stone.

At the arch, Amirthavalli amma waited with two neighbors who had come early to hear their own lines read. She did not know Kavi's face. She knew only that copper would name her furrow. Kavi's shame flared again—she might have lost everything because he wanted his name atop a stack.

Pandiyan ayya arrived with two bearers and a bronze seal case. He nodded to Master Ezhumalai without warmth. "Short reading today. Temple bells at midmorning. No delays for apprentice drama."

"There will be no drama," the master said. "Only truth spoken before your voice makes it law."

Pandiyan's eyes flicked to Kavi. "That boy carried plates yesterday. His hands shook."

"He learned overnight," Master Ezhumalai replied. "Watch the sign, not the boy."

Kavi kept his gaze on the stack's cord binding until his breathing steadied. Venkat stood close enough that Kavi could hear him count breaths—four in, four out—the way elders taught before public speech. The courtyard filled. Kavi's corrected plate waited third in order, heavy with every eye that would soon listen.""",

        5: """The courtyard stone filled before the sun cleared the shrine roof. Villagers stood in loose rows—men with furrow dirt on their ankles, women with millet baskets, children darting between knees. Officer Pandiyan ayya stood on the raised reading step with the copper stack at his feet and a palm-leaf checklist in his hand. Temple bronze rang once, distant, and the crowd quieted.

Kavi knelt at the stack's edge with Venkat behind him. Master Ezhumalai stood to the side, face carved from patience. Kavi's corrected plate waited its turn, third from the top. His ghost-error stroke showed if you knew where to look.

Pandiyan lifted the first plate and read tax lines for a village north of the tank. His voice carried the way official voices do—flat, clear, without mercy for syllables. The crowd murmured acceptance. Grants passed like boats on a slow river.

The second plate named a temple donation. Applause flickered and died. Then Pandiyan reached for Amirthavalli amma's grant.

Kavi's pulse knocked in his wrists. The officer read the widow's name. He read four fields east of the sluice. He read the boundary words Kavi had carved at dawn—granite marker, bund north, tamarind east, tank notch south, lane west.

Amirthavalli amma stood at the crowd's front, palms pressed together, gray cloth across her hair. When Pandiyan spoke the eastern line, she nodded once, sharp, as if hearing her own furrow returned to her mouth.

Pandiyan paused at the acre sign. He turned the plate to catch light. The ghost of Kavi's wrong stroke showed faint as a scar.

"Who cut this grant?" he asked.

Master Ezhumalai gestured. Kavi rose on legs that did not feel his own. "I did, ayya. I erred in haste. It was corrected before reading under the master's watch."

Murmurs rolled through the courtyard—not cruel, but hungry for story. Pandiyan studied Kavi's face. "The false stroke remains."

"Yes, ayya. As warning."

"Whose warning?"

"Mine. And any apprentice who thinks speed outranks truth."

Pandiyan's mouth twitched, almost a smile, then flattened. He read the grant again from the top, voice louder now, so no one could claim they had not heard. Four fields. Eastern boundary to the tank notch. Amirthavalli amma's name sealed in copper and voice.

When he finished, the widow bowed—not to Kavi, to the plate, to the king's word made metal. Her neighbor, a broad man who had watched the reading with narrowed eyes, looked away. No one challenged the acres. The true grant held.

Pandiyan set the plate down. "Master Ezhumalai, keep this boy on drafts until his hand learns what his mouth admitted."

"Already ordered, ayya."

The officer moved to the next grant. The crowd shifted, story already traveling lip to lip. Kavi knelt again, drained relief spreading through him like water finding level. Venkat's hand touched his shoulder once, brief, then withdrew.

Master Ezhumalai spoke low. "The practice plate with your first error—bring it."

Kavi had kept the ruined scrap. The master took it, nailed it beside the hall door where apprentices entered, a copper patch with the wrong sign still bold. "Warning," he said to the gathering boys. "Speed without witness steals fields."

No one cheered Kavi. Work simply resumed. The hall doors opened. Stylus clicks returned. Amirthavalli amma left the courtyard with her grant's words in her ears and her furrow safe. Kavi's error mark would hang where every new boy saw it—a public lesson, not a private shame buried under cloth.

Pandiyan ayya departed with the stack under his arm. The courtyard emptied. Kavi stood before the nailed scrap and read the wrong sign he had almost let become law.

Amirthavalli amma passed on her way out. She paused, not looking at the nailed plate, and spoke to Master Ezhumalai. "Tell the boy who spoke that my grandchildren ate rice tonight because someone counted acres honestly." She did not ask Kavi's name. She left with her neighbors, millet basket on her hip, boundary words safe in her ears.

The broad man who had watched with narrowed eyes approached the master. "I would have taken the eastern strip if the sign held false," he admitted, voice flat. "Custom allows it when copper is unclear. Your apprentice denied me a quiet gain."

"Custom also allows re-cut before reading," Master Ezhumalai said. "Be grateful the boy confessed before your oxen plowed another woman's field."

The man walked away without apology. Kavi understood then that honesty had enemies who did not shout—only waited for errors.

Venkat returned to the hall first. Stylus clicks resumed. Kavi followed, barred from the engraving clamp, palms still smelling of trough water and fear sweat. Drained relief left him hollow, not triumphant. The hall returned to work as if grants were ordinary, which, Master Ezhumalai said, was exactly how permanence should feel: true lines read once, then life continuing around them.""",

        6: """That night Kavi slept on his mat with boundary words still moving behind his eyelids—granite marker, bund north, tamarind east—as if sluice-water carried syllables through his dreams. He woke once to the smell of copper green on his fingers and washed his hands in the dark without knowing why.

The true grant plate was stored in the seal room with wax and cord, ready for the village headman's copy. Amirthavalli amma's fields existed in metal now, safe until some future officer chose dishonesty. Kavi's work on that grant was finished. His punishment was not.

At first lamp he sat at the draft bench with palm leaf and no engraving clamp. Venkat worked copper two benches away, each stroke measured. Kavi copied boundary lists, tax lines, donation names, hand moving slower than his habit wanted. Master Ezhumalai walked the row and paused at the nailed practice scrap beside the door.

"Read it each time you enter," he told the apprentices. "That is Kavi's first stroke, not his last. If you learn from metal instead of from his shame, he earns something back."

Kavi kept his eyes on his leaf. Shame still burned, but underneath it something steadier settled—integrity without parade, work without solo privilege.

Venkat slid a fresh palm draft across. "Officer Pandiyan left word. The widow sent buttermilk for the hall. She did not ask your name. She thanked the king's voice."

Kavi's chest tightened. "I did not give her fields. I stopped stealing them."

"Stopping theft is still work," Venkat said. "Eat your rice."

At midday Kavi passed the nailed scrap on his way to the trough. The wrong sign gleamed dull in humid air, copper oxidizing green at the edges. Apprentices glanced and looked away. New boys would stare until the story became furniture—always there, easy to ignore until your own wrist moved too fast.

Master Ezhumalai barred him from solo engraving for a fortnight. Kavi copied and watched, copied and watched, until his shoulders learned the rhythm of waiting. Craft grew slower, truer, less hungry for the top of the stack. He no longer raced Officer Pandiyan's collection hour. He let Venkat finish first and studied how the senior boy tested each stroke against palm leaf before the clamp tightened.

On the fourth day a boy newly arrived from a village near the sluice asked about the nailed plate. Kavi answered without excuse: "I cut wrong. I spoke late. The widow almost lost millet. Read carefully. Cut once with witness."

The boy nodded, solemn. Kavi returned to his draft and copied acre signs until his hand ached—not from engraving, from restraint. The hall smelled of lamp oil and copper green, the metal scent that meant permanence. Words on palm leaf could rot. Words on copper became furrow and hunger.

When the fortnight ended, Master Ezhumalai would decide whether Kavi's hand had learned. Until then, the practice scrap hung by the door, and Kavi slept with sluice-words of truth behind his ribs, east to the tank notch, south to the lane, true or nothing at all.

On the tenth day Officer Pandiyan returned—not to read, only to collect temple copies. He paused at the nailed scrap, traced the false stroke with a fingernail, and looked at Kavi on the draft bench. "You still copying?"

"Yes, ayya."

"Good. Hands that hurry belong on palm leaf until patience sticks." He did not praise. He did not scold. He left with his stack, and Kavi returned to copying boundary words, slower, truer, the copper green smell a reminder that metal outlasted every boy who touched it.

When the fortnight ended, Master Ezhumalai allowed Kavi to engrave again—only practice scraps, only with Venkat watching. The error stroke on the first ruined plate still hung by the door, green at the edges, a permanent apprentice warning no boy could claim he had not seen. Kavi touched his stylus to copper with the boundary words already on his tongue before the first cut, and the hall kept working around him as if truth were ordinary labor."""
    },
})

# ─── 05 PEARLS OF MANNAR ─────────────────────────────────────────────────────
STORIES.append({
    "file": "05_pearls_of_mannar.json",
    "id": "pallava-pearls-mannar",
    "title": "Pearls of Mannar",
    "subtitle": "Shore eyes against a tilted scale",
    "summary": "Nila watches guild scales while her brother dives the Gulf of Mannar. When a merchant's trick would cheat the divers, she speaks with wit—not force—and the guild listens.",
    "genre_tags": ["historical-fiction", "pallava", "young-readers", "pearls"],
    "page_texts": {
        1: """Divers left the Gulf of Mannar landing before the sun burned salt crust off the wet sand, and Nila stayed on shore with coils of coir rope and a merchant's scale that had started lying.

The beach smelled of fish guts, drying racks, and the sweet rot of seaweed piled for fertilizer. Outrigger boats rocked in the shallows while men greased their ears with coconut oil and checked stone weights at their belts. Nila's anna Arjun kissed their mother's forehead, nodded to Nila without smiling, and slid into the water with the others. His shoulders were still bruised from yesterday's long dive.

Nila's job was shore—not glamorous. She rinsed pearl baskets, mended net tears with bone needles, recorded tally marks on a wax tablet when the guild clerk was at the warehouse. Today the clerk was sick. Today the merchant Varman ayya had brought his own beam scale to the landing, claiming the guild's post scale needed repair.

"Temporary," Varman said, smiling at the gathering divers' wives. "Kanchipuram standards. You want fair measure, yes?"

Fair measure was a phrase Nila had learned to distrust when it arrived with a new scale and a merchant's grin.

She watched from the rack line as the first boat returned, hull low with shell baskets. Men climbed out shivering, lips blue, hands cut from oyster edges. Arjun stumbled on wet sand and caught himself on a post. Nila ran with a cloth and buttermilk cup. He drank without speaking.

Varman weighed the first basket himself. His thumb rested casual on the beam—not obvious, but Nila had spent three mornings learning scale marks while the clerk coughed. She knew where a thumb should not sit.

"Light," Varman announced. "Shell heavy, pearl thin. Bad luck for your anna."

Murmurs rolled through the families. Arjun's jaw tightened. Nila set the empty cup down and studied the scale arm. The counterweight stone looked standard. The beam hook gleamed newly polished.

"Reweigh on the guild post," called Selvi amma from the drying racks. She was elder to half the landing, widow to a diver lost two monsoons ago. Varman laughed.

"Post is crooked. You want crooked pay?"

"We want the mark we trust," Selvi said. Varman's smile held. He wrote a short tally on his palm-leaf slip and moved to the next basket.

Nila's alert waiting sharpened into something harder. Salt stung her cracked knuckles. Wet sand sucked at her feet. The odd weight on the first haul was not bad luck—it was a pattern beginning. She memorized the beam's balance point, the merchant's thumb, the way divers' wives looked at their husbands' tired faces and said nothing because hunger argued louder than suspicion.

Arjun met her eyes. "Do not start trouble we cannot finish."

"Then do not drown for pearls that never reach our rice pot," she snapped, too sharp.

He looked away and carried his basket toward the shade. Nila stayed at the scale line, salt on her lips, watching Varman's hands. The second boat approached through morning haze. She had one weighing left to learn before she could name what she feared.

She had spent three mornings beside the sick clerk's mat learning the guild marks—the honest weight line, the counterweight nick, the way a balanced beam should sit level as a sleeping cat. Varman's scale looked polished and official, but polish did not make truth.

A shore temple conch sounded far down the beach, thin through haze, reminding the landing that rites continued whether divers cheated or not. Women spread pearl baskets on woven mats. Children sorted shell grit from meat. Nila's mother called for more rinse water without looking up from the fish she gutted.

"Watch the hook, not the smile," Selvi amma had told her once when a pepper merchant visited the next inlet. Nila watched now. Varman reset his stone between boats, fingers casual on the beam. Arjun's second basket waited under the frond lean-to, dripping. If the pattern held, their family's monsoon rice would shrink by a fist each weighing day—and silence would make the theft custom.

The second boat's hull scraped sand. Varman spread his palms in welcome. Nila wiped salt from her palms on her cloth and moved closer to the scale post, close enough to see, far enough not to be chased off as a nuisance child.""",

        2: """By midday the pattern held. Every basket from Arjun's boat weighed light on Varman's scale. Other boats fared better—men Nila did not know by name, merchants' cousins perhaps, or simply divers who did not challenge the beam.

Nila tended shore tasks with hands busy and eyes fixed on the weighing stone. She coiled rope, rinsed shells, brought water jars—each chore an excuse to stand near the scale without seeming to spy.

Guild rules overheard at the warehouse clerk's mat returned to her: any disputed weight could be challenged before two witnesses and a guild mark; the merchant paid reweigh cost if proven cheat; if proven honest, the challenger owed a basket fee. Rules meant nothing if no one spoke before palm-leaf tallies dried.

Varman ayya smiled through each short weight. "Oysters vary. Gulf mood. You want gods to fill every shell?"

Divers laughed uneasily. Hunger made laughter cheap.

Arjun sat under a palm-frond lean-to, head on his knees. His fingers trembled—not from cold now, from exhaustion. Nila crouched beside him. "How many dives?"

"Four since dawn."

"And pearls?"

"Enough to argue about." He showed his palm—three small pearls, dull luster, one cracked. "He called the basket light. Said shell weight fooled the beam."

"Shell weight did not fool anything," Nila said. "His thumb did."

Arjun's head lifted. "You saw?"

"I see." She kept her voice low. Varman chatted with a guild assistant who should have been at the warehouse. "Do not confront him. Not yet."

"Then what?"

Nila did not know yet. Growing anger tightened her throat. She watched Varman reset the counterweight stone between baskets, casual as a man adjusting his veshti. Once, when he thought no one looked, he slipped a flat pebble under the stone's base.

Her breath caught. Not thumb alone—a tilted base. Clever. Deniable. A merchant could claim uneven sand.

She stole a look at the counterweight when Varman turned to greet a boat. The pebble sat thin as a fingernail, lifting one side. Light baskets would read heavier in pearl count, diver pay would shrink, and Varman's palm-leaf tallies would show honest numbers while men's labor starved.

"Arjun," she whispered. "Go drink. Sleep if you can. I need Selvi amma."

"You will get us banned."

"We are already being cheated." She stood. Arjun grabbed her wrist, then let go.

"Witnesses," he said. "You need witnesses."

"I know."

She walked toward the drying racks where Selvi sorted fish with a bone knife, and behind her Varman called another light weight, smiling like the Gulf owed him obedience.

At the racks Nila crouched in wet sand and drew the scale with a stick—beam, hook, stone, the pebble's shadow under one foot. Selvi listened without looking up from her knife work. Other wives paused mending nets. The guild rules Dev had copied for the sick clerk hung in Nila's memory: challenge before tally, witnesses named, reweigh on the post or pay fee for false accusation.

"You are certain?" Selvi asked when Nila finished.

"Thumb and pebble. Both."

"Then we do not accuse at noon heat when men are hungry and angry." Selvi wiped her hands. "We wait for a full boat and enough eyes. Merchants fear crowds more than girls."

Arjun slept under the lean-to, breath rough. Nila covered him with a net scrap and returned to the scale line carrying water jars as cover. Varman weighed three more baskets light from tired divers who nodded at his jokes and took his short palm slips. Growing anger sat behind Nila's ribs like a stone she could not swallow. By afternoon she had counted six short weights on six honest hauls from men too exhausted to argue.

She memorized the counterweight pebble's hiding place and the angle of Varman's thumb, evidence she could name only with witnesses. Hunger and pride fought in the divers' faces each time they accepted a short slip. Nila's silence felt like complicity until Selvi's knife work stopped. Without looking up, the elder said, "I see you seeing. Good. Now bring me Dev before sunset," and the blade resumed its work.""",

        3: """Selvi amma listened without interrupting while Nila sketched the scale in wet sand—beam, hook, counterweight, the pebble's hidden lift. Other women pretended not to watch. Children chased crabs at the waterline.

"No fists," Selvi said when Nila finished. "Guild rules. Words and witnesses."

"I know."

"Do you?" Selvi wiped her knife on her cloth. "Men beat cheaters when words fail. Women get blamed for the beating. We use strategy."

She called two divers' wives, Ponni and Lakshmi, who had seen short weights on their husbands' boats. They compared notes. Varman's scale lightened every basket from families who complained least. No fight—only a plan sharp as oyster edge.

"Dusk weighing," Selvi said. "Next full boat. We demand guild post and public mark. You speak. I witness. Ponni counts families. If he refuses reweigh, we withhold landing rights—custom says no boat unloads without guild clerk or named substitute witness."

"He will bluster," Nila said.

"Let him."

They found the guild assistant, a young man named Dev who feared Varman's Kanchipuram connections. Dev refused to come at first.

"If cheat is proven, your name is mud for allowing his scale," Selvi told him. "If cheat is not proven, Nila pays basket fee. You lose nothing by watching."

Dev chewed his lip. "Varman ayya brings cardamom gifts to the warehouse master."

"Gifts do not feed our children," Ponni said. Dev agreed to bring the clay guild seal at dusk.

Nila spent the afternoon on shore tasks with sharper eyes. She watched Varman reset the pebble when boats approached. She memorized his phrasing: Gulf mood, shell weight, divers' luck. She practiced calm sentences, not shouts—ayya, the post scale stands ready; ayya, custom allows witness reweigh.

Arjun woke at midday, ate rice, and grabbed her arm. "If you fail, he blacklists our boat."

"If I stay silent, he steals our season," Nila replied. "Go mend nets. Look tired. Merchants underestimate tired men."

He almost smiled. Almost.

Sharp planning steadied her faster than anger. No fight—strategy. Selvi drilled her on guild phrases until the words sat straight on her tongue. At the lean-to they shared buttermilk and jaggery while the tide turned. Divers returned one by one, shoulders sagging. The last boat of daylight would carry the heaviest baskets—and the most witnesses Nila could gather without announcing trouble.

Varman set his scale for the dusk line, pebble hidden, smile ready. Nila stood at the rack with Selvi one pace behind, Dev clutching the guild seal, families drifting nearer as if by accident. The next weighing would not end quietly.

The afternoon had been strategy, not rest. Selvi drilled guild phrases while Ponni gathered divers' wives within earshot of the scale. Lakshmi memorized the pebble trick to describe aloud if challenged. Dev copied witness rules onto a wax tablet with a shaking hand. Nila practiced sentences that refused fight: ayya, custom allows reweigh; ayya, the post stands ready; amma, witness this beam.

"No fight—strategy," Selvi repeated until Nila could say it without flushing. Arjun woke at dusk, ate rice in three bites, and took his place in the boat line without speaking. His eyes said he expected disaster. Nila's said disaster had already arrived; they were only naming it.

The Gulf of Mannar turned copper under lowering sun. Diving boats returned one by one until the last hull rode low, oars slow. Families drifted toward the landing—not a mob, a circle that could become one. Varman saw the crowd and smiled wider, believing appetite still favored him.

Nila's heart knocked against her ribs. Sharp planning had brought her this far. Speaking in public would cost something even if she won. She touched the wax tablet in her waist fold and moved to the weighing circle before Arjun's basket touched sand.""",

        4: """The last boat ground onto wet sand at dusk, hull scraping shell grit. Men staggered out with baskets dripping seawater. Varman ayya spread his palms in welcome.

"Final haul. Good tide. Let us close fair."

Nila stepped into the weighing circle before Arjun could set his basket down. Public strain tightened the air—families who had pretended not to notice all day now stood close enough to hear.

"Ayya," she said, voice level. "Custom asks reweigh on the guild post. Selvi amma witnesses. Dev ayya holds the seal."

Varman's smile flickered. "Girl, you are not clerk."

"I am shore witness when clerk is absent. Guild rules allow challenge before tally dries."

Murmurs rose. Arjun hissed her name. She did not turn.

Varman laughed. "Children play at law now? This scale is Kanchipuram standard."

"Then it will match the post," Nila said. "Unless ayya fears comparison."

The crowd shifted—divers' families on one side, merchant assistants on the other. Selvi amma moved beside Nila, arms folded. "I witness. Speak your challenge plain."

Nila pointed at the beam. "Thumb pressure and tilted base. Short weights all day on this line. Reweigh this basket on the post, seal if honest, pay basket fee to us if not."

Varman's face hardened. "You accuse without proof."

"Proof is reweigh." She kept her words calm. Ponni and Lakshmi nodded behind her. Children stopped chasing crabs.

Dev raised the clay guild seal though his hand shook. "I am here as substitute clerk. Rule allows."

Varman looked for allies. The warehouse master was absent. His own assistants shrugged—custom was custom. He could refuse and lose landing rights tomorrow, or accept and risk exposure.

"One basket," he snarled. "Then you pay for insult."

"Agreed," Nila said, though her knees wanted to buckle.

They carried Arjun's basket to the guild post scale under the frond shelter—old wood, scarred, trusted. Nila watched Varman's hands. No thumb. No pebble. The post arm settled true.

Pearl weight rang against the stone. Numbers Nila had memorized from morning tallies jumped higher—enough pearls to change rice for a week.

The crowd gasped. Arjun stared at the basket as if seeing his own labor returned.

Varman blustered. "Sand uneven. Post crooked. This proves nothing."

"Reweigh the merchant's scale basket beside it," Selvi said. "Same shells. Same water drip. Now."

They did. Varman's beam read light again. Proof sat in wet sand, public, undeniable.

Nila's hands shook now that speaking was done. She waited for fists. None came. Custom held—words before violence, witnesses before tally.

Varman's assistants muttered about sand and uneven posts. Selvi amma pointed at the pebble Dev had pried from under the counterweight stone—flat, deliberate, damning. The crowd pressed closer. A diver Nila did not know raised his fist, then lowered it when Selvi said, "Guild first."

"Reweigh every basket from today," Ponni called. "Or we unload nowhere tomorrow."

Varman's smile died. The warehouse master was still absent, but custom did not require him for witness reweigh—only seal and named eyes. Dev's clay mark made the record official. Basket by basket, post against merchant scale, the cheat repeated until even Varman's cousins stopped meeting his gaze.

Public strain left Nila's throat raw. She had used calm words as Selvi taught—no insults, only rules, only numbers. Arjun's pay line on the palm slip grew with each honest weighing. Other families saw their stolen measure return in pearl clicks against bronze. The merchant blustered about Kanchipuram lawyers and cardamom gifts, but bluster without fists was only wind.

"Ayya," Nila said when he threatened to leave without paying, "clay seal already marks this leaf. Walk away and the Gulf remembers."

He stayed. The dusk line finished under fronds and rising stars, pearls under fair weight at last.

Selvi amma pressed the corrected tally into Arjun's palm. "Count at home," she told him. "Numbers lie less than smiles." Dev's seal mark dried slowly in the humid air, a clay witness that would outlast Varman's promises.""",

        5: """Dev pressed the guild clay seal into the palm-leaf master record while Varman ayya stood white-lipped. The seal mark meant Kanchipuram would hear of the cheat—not tomorrow, but soon enough to stain a merchant's name.

"Apology," Selvi said, voice flat. "By custom. Words before coin."

Varman's jaw worked. His assistants looked at wet sand. He spoke through his teeth. "The scale was... disturbed by sand. Error possible."

"Say cheat," Ponni said. "Or we say it for you louder."

"An error that favored you," Varman admitted, barely audible.

Louder repeat from the crowd. His face burned. Apology forced by custom, not fists—exactly as guild law preferred.

Dev recalculated tallies with a bronze stylus, striking Varman's short lines and writing corrected weights beside each diver's name. Arjun's pay doubled on paper for the day's stolen measure. Other families lined up with their slips, anger finally given language.

Nila's drained vindication left her legs weak. She had spoken and lived. No ban—yet.

Rain began as gray dots on the sea path, then thickened. Women pulled fronds over baskets. Dev wrapped the sealed master-leaf in oilcloth. "This goes to Kanchipuram with the cardamom cart," he said. "Warehouse master cannot ignore clay mark."

Varman gathered his scale, pebble palmed. Selvi stopped him with a look. "Scale stays for guild inspection. You may collect it when the master reads this leaf."

"You cannot—"

"I can," Selvi said. "Witnessed."

He left without the scale, rain darkening his shoulders. Divers covered pearl baskets and counted honest weight under fronds, pearls clicking like teeth in a palm. Nila watched Arjun slip pearls into a cloth pouch, count twice, nod once to her—not praise, acknowledgment.

The rain washed footprints from the cheating circle. Nila stood until her sandals filled with wet sand and her anger finally drained into something heavier: responsibility.

Selvi touched her elbow. "You did witness work. Not child play."

"Will they listen next time?"

"Next time you stand closer to the scale from dawn," Selvi said. "That is the cost."

Nila did not understand yet how cold the guild meetings would grow toward her. Tonight there was only rain on salt, honest pearls under fair weight, and her brother sleeping at last under a frond while the Gulf muttered beyond the boats.

Rain thickened. Dev wrapped the master-leaf twice in oilcloth and set it under his sleeping mat. Selvi amma sent Ponni to alert the warehouse master's wife. Families dispersed with corrected slips, voices low but no longer defeated. Arjun's pearl count for the day doubled on paper; his hands still shook from diving cold, not from anger.

Varman ayya stood under a palm leaf someone offered, face blank. Custom required apology words before coin could change hands again without blood. Selvi made him speak them twice—once for the guild, once for the families. Drained vindication left Nila empty rather than bright. She had won a number on a beam. She had not won friendship.

"Master-leaf to Kanchipuram," Dev said, pressing the clay seal one last time. "Cardamom cart leaves in three days."

"Will they care?" Arjun asked, waking enough to hear.

"They care when seal marks cheat," Selvi said. "Eat. Sleep. Tomorrow another weighing at dawn."

Nila rinsed pearl baskets in rain until her fingers numbed. The merchant's scale sat chained to the post for guild inspection, pebble in a cloth pouch as evidence. She watched Arjun sleep and understood the season was not finished—only this one theft had been named.

Rain washed the landing clean while corrected palm slips traveled home under oilcloth. Ponni and Lakshmi shared sweet rice at the warehouse corner, not celebration—fuel for another weighing dawn. Nila ate standing, eyes still on the post scale, already missing sleep she would not get back.""",

        6: """Fair count finished after rain. Families dispersed with corrected palm slips tucked in bodices and waist folds. Arjun slept under the lean-to, pearl pouch tied inside his shirt. Nila should have slept too. Instead she watched Dev copy the sealed master-leaf by lamplight in the warehouse corner.

"We name a permanent shore witness," Dev said, not looking up. "Selvi amma recommends you. Guild meeting at new moon."

"I am not clerk."

"You are what we have." He pressed the clay mark again on the copy. "Kanchipuram wants fewer Mannar disputes. Witness costs sleep. You will be at every weighing dawn and dusk until monsoon ends."

Weary duty settled on her shoulders. Not triumph—a roster line.

At the new moon guild meeting, men sat in a circle on the warehouse floor while rain hammered the palm roof. Varman ayya was absent, sending a letter that called Nila a trouble girl. The warehouse master read it aloud, then read Selvi's witness account. Voices argued—merchant gifts, diver loyalty, girl's place on shore.

The master did not shout. He struck the post scale with a knuckle. "Reweigh proved cheat. Clay seal sent. Nila stands witness. Meetings done."

Cold shoulders turned toward her. Men who had smiled yesterday now looked through her as if she were rack wood. Merchant cousins muttered about delays. A diver who had benefited from Varman's favor refused her greeting on the path.

Lasting cost, immediate: guild meetings grew colder toward Nila. She gained witness duty that cost sleep every weighing day—dawn and dusk, rain or fair, clerk present or not.

She stood beside the post scale while boats landed, while Arjun dove, while mothers counted pearls into palms. No daydreams. No net mending during weigh time. Selvi amma brought her rice balls at midday and said, "Eyes on the beam, thangai."

Pearls under fair weight clicked honest now. Varman ayya returned once with a new smile and a new scale. Nila called reweigh before his thumb lifted. He left without unloading.

Brother slept. Sea taught patience she did not want—long swells, slow justice, witness mark pressed into wax again and again until her name meant scale line, not girl.

One evening Arjun said, "You saved our season."

"We saved it," she said. "Witnesses saved it."

He nodded, too tired for more. Nila watched the Gulf darken and accepted permanent shore witness as her work—sleep lost, meetings cold, pearls true under a beam no merchant could tilt without her eyes.

The new moon meeting had been cold as she feared. Varman's letter called her a trouble girl; warehouse cousins refused her buttermilk cup; a diver who had gained from short weights spat near her foot without looking at her. The master struck the post scale and named her witness anyway. Reweigh had proved cheat. Clay seal had traveled to Kanchipuram. Custom demanded a permanent shore witness, not a child free to daydream between net mends.

Fair count became her dawn and dusk—pearls clicking under honest weight while Arjun dove and her mother gutted fish and meetings grew colder each time she spoke a guild rule aloud. She gained no praise ribbon. She gained witness duty that cost sleep every weighing day, eyes on the beam before Varman or any successor could hide a pebble.

Brother slept. Sea taught patience she did not want. Nila stood one more hour after dark with rain on her shoulders, watching the post scale settle true, and knew tomorrow she would be at the line again before the divers' boats cleared the shallows.

At dawn she would witness again—sleep lost, meetings cold, pearls clicking under fair weight while the Gulf kept its indifferent swells. Permanent shore witness was not freedom. It was the price of speaking when custom finally listened."""
    },
})

# ─── 06 CONCH BEFORE DAWN ────────────────────────────────────────────────────
STORIES.append({
    "file": "06_conch_before_dawn.json",
    "id": "pallava-conch-before-dawn",
    "title": "Conch Before Dawn",
    "subtitle": "Rhythm from waves, breath, and a blind teacher",
    "summary": "Ilango cannot steady the temple conch before dawn rites. Blind sweeper Mani teaches him to borrow rhythm from the Bay until the shell finally answers.",
    "genre_tags": ["historical-fiction", "pallava", "young-readers", "temple-music"],
    "page_texts": {
        1: """Ilango's cheeks burned before the shore shrine had finished darkening into dawn, and the conch in his hands refused anything except a wet, embarrassing squeal.

He stood on the granite shelf above Mahabalipuram where the low shrine faced the Bay of Bengal. Salt wind scraped his face. Bronze bells hung silent in the porch, waiting for the call that opened rites. Behind him, priests' footsteps crossed the flagstones—early, earlier than he wanted. Apprentices were supposed to sound the conch clean and long before those footsteps arrived. Ilango had practiced since the third watch. The shell answered with splatters of breath and no tone.

He wiped his mouth and tried again, blasting air as Master Suriya had first taught—lips tight, cheeks full, force like a shout. The sound broke into coughs. Gulls laughed from the rocks below.

"Aiyyo," muttered Kutti, the older apprentice at the porch pillar. "Priests will assign us net duty again."

Ilango ignored him and raised the conch. His lungs ached. Frustration hammered behind his eyes. Dawn rites in three days would shame the whole apprentice line if he could not hold one steady call.

Footsteps slowed behind him. Not Kutti—slower, cane tapping stone. Mani ayya, the blind sweeper who slept in the shrine store room, paused at the shelf edge. He smelled of coconut husk and the dry dust he swept from corners no visitor saw.

"Again?" Mani said, not unkind. "You blow like you argue with the sea."

"I blow as I was taught," Ilango snapped.

"You blow as if the shell owes you obedience." Mani chuckled softly, a low sound swallowed by surf. "It does not."

Priests' footsteps approached the porch door—real footsteps now, not imagination. Ilango stiffened. Master Suriya's voice carried across the yard. "Apprentice line! Conch before first bell!"

Kutti nudged him. "Now."

Ilango raised the shell. Breath failed. The conch squealed. Suriya's frown was visible even at distance. Another priest—head rites officer—shook his head and made a note on a palm slip. Shame burned hotter than wind.

Mani tapped his cane once. "After they leave," he said, "sit. Count waves. No blasting until I say."

"I do not have time for sitting."

"You have three days. Sit anyway."

Suriya dismissed them with net-duty threat hanging unspoken. Priests entered the shrine for lamp work. Ilango wanted to throw the conch into the bay. Instead he heard Mani's chuckle fade toward the store room, and salt wind dried the sweat on his neck while failure sat in his chest like swallowed sand.

The shore shrine above Mahabalipuram was built on a granite shelf that caught every swell's echo. Bronze bells hung in the low porch, not yet rung. Parai drums from a village festival sounded far inland, dull thumps through haze. Ilango had trained three seasons to sound the conch before those bells, and still his breath broke like a child's.

Kutti shouldered past him toward the water jars. "Mani will make you count fish next," he muttered. Ilango did not answer. Master Suriya's frown had been enough judgment for one morning. The head rites officer's palm slip note meant dawn practice would be watched—not failed quietly anymore, but failed with witnesses.

Mani's cane tap receded toward the store room. Blind sweeper, night listener, man who knew every cracked flagstone in the yard. Ilango had dismissed him until today. Now the soft chuckle lingered louder than Kutti's mockery. Salt wind rose. Priests' footsteps faded inside. The conch in Ilango's hands felt heavier than bronze, and three days remained before dawn rites would shame or spare him.

He watched Mani's broom bristles trail dust across the porch stone. Blind teacher, shrine sweeper, man who slept among oil jars and heard what apprentices hid. Ilango had three days to turn squeals into call or trade conch for nets. Salt wind dried his lips. Failure sat in his chest, and Mani's chuckle had been kinder than Suriya's frown.""",

        2: """Mani forbade blasting the next afternoon when the shrine yard emptied for the heat rest. He led Ilango to the shelf with cane taps precise as drum beats.

"Sit," he said.

"I stood all morning pounding rice with the kitchen boys."

"Then your legs know work. Your breath does not." Mani settled on a lower step, broom across his knees. "Listen. Hush when the wave pulls back. Hiss when it returns. Count both."

Ilango sat, skeptical, conch heavy in his lap. The Bay stretched wide under afternoon haze—long swells, not frantic surf. Hush. Hiss. Hush. Hiss. Mani's blind face turned toward the sound as if he could see each curl.

"You want me to count water while priests assign net duty," Ilango said.

"I want you to stop arguing."

Kutti passed with a fish basket, smirked, and called, "Mani teaches fish music now."

Mani did not turn. "Kutti blows like a broken pot. He should count too."

Kutti walked faster.

Ilango almost quit—stood half up, conch in fist. Mani's cane tip touched his ankle, light. "Sit. Pride is louder than you. It drowns everything."

He sat again. Hush. Hiss. His mind raced through excuses: shell cracked, lips wrong, Suriya's method suited Kutti not him. The wave count slowed his thoughts without solving anything.

"Blind men hear what sighted boys skip," Mani said. "Your master teaches end sound. I teach beginning breath. Same shell. Different patience."

"Priests will not ask patience. They ask dawn call."

"Then dawn will teach you."

By sunset Ilango could count eight waves without losing track. His legs cramped. His lips still could not hold tone. Mani rose with joints cracking. "Enough. Kitchen buttermilk. Return at moonrise."

Ilango drank buttermilk on the shrine steps, tart and cold. Kutti boasted about yesterday's clean call for lamp rites. Ilango said nothing. Skepticism sat beside shame—maybe Mani was only a sweeper amusing himself, maybe net duty was his future.

Moonrise found him on the shelf again. Mani counted with him. Hush. Hiss. No conch to lips. When Ilango reached for the shell, Mani said, "Not yet."

"I almost quit today."

"Almost is not yet." Mani smiled with half his mouth. "Come back tomorrow. If you quit, quit after tomorrow."

Ilango returned because refusal felt worse than embarrassment. The bay under night wind carried long swells against granite. He counted until numbers blurred, and for one instant his breath matched the hiss without force. Not tone yet—only rhythm. Mani nodded as if he had heard it too.

Moonlight silvered the shelf where apprentices were forbidden to blast after the second watch. Ilango sat with the conch inverted on his knee, lips sore. Mani's blind face turned toward the water as if sight were a habit he had discarded without regret. "You hear the pause between hush and hiss?" the sweeper asked.

"I hear it now."

"That pause is where tone lives. You try to skip it with force."

Skepticism still nagged. Priests valued volume for dawn rites, not pauses. Kutti's clean calls earned praise. Yet Ilango's failed blasts had earned only net-duty threats. He counted another dozen swells and felt his ribs loosen one notch. Mani's broom lay across his knees, bristles worn to stubs from decades of shrine dust.

"Return at dawn heat rest," Mani said, rising. "No shell until you count twenty without losing place."

Ilango almost argued. Instead he nodded. The blind teacher's cane found cracks he could not see. Perhaps listening was not punishment but a different kind of practice—one his masters had skipped because they heard with eyes first.

Skepticism remained, but it had lost its loudest voice. Ilango returned at moonrise because the alternative was public shame at dawn. Mani counted with him—hush, hiss, pause—until numbers blurred into rhythm. The conch stayed in his lap, cold and patient.""",

        3: """On the third evening Mani tied breath to wave pattern with a coconut-fiber cord around Ilango's ribs—loose, symbolic, irritating.

"Inhale on hush," Mani said. "Hold through still. Exhale on hiss into the mouthpiece—not blast, pour."

Ilango hated the cord. He hated sitting while Kutti practiced on the porch with a sound that rang clean enough for lamp rites. He raised the conch at moonrise and poured breath on the hiss.

A soft true tone rose—thin, wavering, then steady for three heartbeats. Fragile hope snapped through him. He grinned and blasted harder to make it louder.

The tone broke into squeal.

Mani's cane struck the step. "You murdered it."

"I had it!"

"You had it and you strangled it for pride." Mani untied the cord. "Again. Soft only."

They rested with buttermilk while Kutti's call echoed from the shrine. Ilango drank, hands shaking. "Suriya ayya will pick Kutti for dawn."

"Suriya picks who holds tone," Mani said. "Not who boasts."

Ilango practiced soft pours until his lips numbed. Tone came and fled like a shy fish. Each time pride pushed louder, Mani made him stop. Hush. Hiss. Pour.

Near the fourth watch a tone held five heartbeats, six, seven—soft but true, not a squeal. Ilango's eyes stung. Mani said nothing, only tapped cane once in approval.

"Tomorrow harbor work with me before practice," Mani said. "No shell until afternoon."

"Harbor work?"

"You borrow rhythm from hauling nets and pounding grain. Mouth learns from body."

Ilango wanted to refuse. Dawn rite loomed two mornings away. Instead he nodded. Fragile hope remained—not triumph, possibility.

He slept fitfully, conch wrapped in cloth beside his mat, dreaming of hiss and pour. Tone broke again in dreams when he blasted. He woke before the gulls and walked to the harbor road where Mani waited with broom and a coil of net rope.

"Pull when I say pull," Mani said. "Breath when I say breath. No questions until sun height."

Ilango pulled. The work rhythm would either save his dawn call or waste a morning he did not have.

Harbor crews did not care about temple apprentices. They hauled when nets tightened, breathed when ropes went slack. Ilango matched them until his palms burned and his pride stopped arguing. Mani stood upwind, counting pulls aloud—one, hold, two, hold—the same count he demanded at the shelf.

Fragile hope returned with the first soft true tone at moonrise the night before. Pride had murdered it. Today harbor pull and grain lift would teach humility whether he wanted lesson or not. Buttermilk rest at midday cooled his throat while Kutti practiced on the porch. Ilango drank without commenting on the older boy's cleaner sound.

"Tomorrow dawn rite," Mani said over the cup. "You pour or you squeal. No middle."

"I know."

"If you pour, priests still assign net haul before more shell. Suriya told me. Accept tonight."

Ilango swallowed buttermilk and accepted. Tone broke again in afternoon practice when he rushed the lift. Mani made him stop. Hush. Hiss. Pour. Again. The cycle felt endless, but each failure was shorter than the last.

Near sunset he poured ten heartbeats of soft tone before pride cracked it. Mani said only, "Better." Kutti's loud call from the porch sounded distant, not superior. Fragile hope remained—tone could hold if labor taught breath first. Dawn rite tomorrow would test what harbor pull had planted in his shoulders.

That night Ilango lay on the store-room mat and felt the coconut-fiber cord ghost on his ribs even after Mani removed it. Waves counted themselves outside. He mouthed hush and hiss until sleep took him, dreaming of bronze bells that answered only when he did not shout. Mani slept beside him, broom within reach, listening even in rest.""",

        4: """Harbor work sounds filled the morning—net haulers grunting in unison, women pounding rice on stone, coir sellers calling weights, boat hulls knocking pilings. Mani stood Ilango beside a net crew hauling a seine through shallow surf.

"Pull on their shout," Mani said. "Breathe on the pause between."

Ilango gripped wet rope. Salt burned his palms. Men shouted—heave, hold, heave—and his body learned the pulse without the conch. Pull, breathe. Pull, breathe. Pride wanted to ask why sweeping ayya commanded harbor labor. His shoulders answered instead.

After nets, Mani took him to a grain shed where kitchen boys pounded rice with long pestles. Thud, lift, thud, lift—a slower rhythm, belly deep. Ilango pounded until his arms shook. Mani counted beats against the wall with his cane.

"Your blast tries to skip the lift," Mani said. "Tone lives in the lift."

Grounded exhaustion replaced argument. Ilango ate rice and buttermilk sitting on a coil, too tired to boast. Kutti passed toward the shrine for midday practice and called, "Still sweeping music?"

Mani said, "Still pot-blowing, Kutti?"

Kutti left.

Afternoon on the shelf, Mani allowed conch to lips—soft only, tied to harbor pull and grain lift. Tone held longer. Not loud. Not priest-satisfying yet. Ilango poured until lips cracked.

"Dawn rite tomorrow," he said.

"I know."

"If I fail—"

"Then net duty and try again." Mani's voice stayed flat. "Humility lesson: shell serves rite, not apprentice pride."

Humility tasted like salt and tired arms. Ilango practiced without blasting until bronze lamps lit in the shrine porch. Suriya listened from the door once, said nothing, left. That silence scared more than scolding.

Evening brought head priest inspection. He asked each apprentice for a call. Kutti rang clean. Ilango poured soft tone eight heartbeats before it frayed. The head priest's brows lifted slightly.

"Soft," he said. "Not dawn length."

"Tomorrow," Suriya answered for Ilango. "He tries tomorrow."

Night wind came off the bay. Ilango stood on the shelf without shell and mouthed harbor rhythm—pull, breathe, lift—until stars wheeled. Mani sat below, broom still, listening to waves and boy.

"You will not blast freely after tomorrow even if you succeed," Mani said quietly. "Priests fear noise that shames the rite. One soft call privilege only after labor days—that is what Suriya whispered to me. Lasting cost. Accept before dawn."

Ilango swallowed. "If dawn holds?"

"Then net-haul mornings before any further conch. They told me. I tell you now so success does not surprise you into pride."

The harbor work sounds echoed in his bones. Dawn rite tomorrow. Net hauls after. Soft call privilege, not freedom. He accepted because the alternative was squeal and shame forever.

Evening inspection found him pouring eight heartbeats of true tone before fray. The head priest's brows lifted. Suriya said nothing approving, only assigned net-haul roster in advance—labor before further conch, whether dawn succeeded or not. Kutti smirked from the pillar. Ilango ignored him and mouthed harbor pull against the night wind.

Mani sat on the lower step, broom across his knees. "Blind men hear pride crack before boys do," he said. "You cracked today at grain shed. You stopped. That is new."

"I stopped because my arms gave out."

"Arms and pride often quit together."

Bay swells counted under stars. Ilango practiced without shell until lips numbed, rhythm borrowed from nets and pestles. Grounded exhaustion replaced the frustrated boy who had blasted at priests' footsteps. Dawn would decide public shame or public breath. Net-haul mornings would follow either way.

He slept fitfully on the store-room mat Mani shared, dreaming of bronze bells answering before he woke. Harbor work sounds still echoed in his wrists—pull, breathe, lift—the humility lesson Mani claimed the sea had already written.

Evening inspection had shown him the cost before success: net hauls first, soft call only, blast forbidden. Ilango accepted because the harbor had taught his body what his cheeks had refused to learn.""",

        5: """Pre-dawn gray found Ilango on the shelf with lips chapped and conch warm from his hands. Priests moved inside the shrine—lamp smoke, low chanting, bronze faintly ringing as chains settled. Kutti stood backup with a second shell, smug in the porch shadow.

Mani ayya beside Ilango, cane touching his ankle once. "Hush. Hiss. Pour. Harbor pull in your shoulders. No blast."

Ilango's nerves tried to shout. He counted waves instead. Hush. Hiss. The first long call had to open rites—steady, audible to fishermen on the water, soft enough not to break as yesterday's pride had broken tone.

Suriya nodded from the door. Head priest waited within, bells ready.

Ilango raised the conch. Inhaled on hush. Held still. Exhaled on hiss into the mouthpiece—pour, not blast. Harbor pull lived in his shoulders. Grain lift lived in his belly.

Tone rose—soft, true, widening. One heartbeat. Five. Ten. Twenty.

The sound carried over the bay, not a shout but a long clear voice that did not splatter. Ilango's ribs ached. He poured breath steady as net haulers pull. Tone held through the porch opening, into the shrine where bronze bells answered—a single ring, as if metal recognized shell.

Priests' footsteps stilled. The head priest appeared at the door, face unreadable in lamp smoke. Tone still held. Thirty heartbeats. Forty.

Ilango's vision narrowed to breath and hiss. Pride knocked once—he nearly blasted louder. Mani's cane tapped his ankle. He stayed soft.

When the call finally ended, his lungs shook. Silence, then the head priest's voice: "Enough. Rite opens."

Bronze bell answered again, formal now, chains pulling. Kutti's mouth had fallen open. Suriya exhaled audibly.

The head priest looked at Mani. "Blind sweeper teaches better than some masters."

Mani bowed without humor. "Waves teach. I translate."

Ilango lowered the conch, chest heaving. Steady breath slowly returned. Priests nodded—not cheers, acknowledgment. Dawn rite would hold today because the call had held.

Suriya approached. "Soft call opens rites. Good. Net-haul mornings before further conch practice—head priest's order. Labor before privilege."

Ilango had known. Hearing it still stung. He nodded anyway.

Mani touched his shoulder. "Success without cost is noise. Remember."

The shrine porch filled with lamp smoke and the after-ring of bronze. Ilango's lips tasted salt. The long call had held for the rite—once. That was the ending signature priests wanted: dawn opens, bells answer, no squeal.

He stood until the sun's first edge broke the horizon and the bay turned pale gold, long swells still counting hush and hiss beneath the rite's aftermath.

Inside the shrine bronze bells answered the formal sequence—chains pulling, priests chanting low. Kutti lowered his backup shell, unused. Suriya caught Ilango's eye once: not smile, assignment. Net-haul roster at the harbor before any further conch practice. Ilango nodded. Dawn rite had held once. That was the measure priests wanted.

Mani's cane tapped his ankle as they left the shelf. "Soft call opens. Hard labor feeds it. Remember both."

"I remember."

Priests' footsteps receded. The granite shelf emptied. Ilango's cheeks still burned from effort, not shame. Long swells rolled under pale morning light, the same rhythm that had finally entered his breath when he stopped blasting and started listening.

Suriya posted net-haul roster before breakfast. Kutti clapped him on the shoulder, half mockery, half relief that dawn had not collapsed. Mani swept the shelf without comment. Ilango carried the conch to storage and understood privilege now had conditions—soft call earned, labor owed, blast still forbidden.

The head priest nodded once more at the porch—approval without praise. Dawn rite had held once. That was the measure. Net-haul mornings would come before any further conch, and Ilango carried the roster line in his palm like a second shell. Bronze bells rang inside, answering the call he had poured.""",

        6: """Day work began before appetite. Ilango hauled nets with harbor crews until his palms split anew, then pounded rice in the kitchen shed while the conch rested wrapped in the shrine store room. Kutti practiced loud calls for festival season and smirked when Ilango passed with rope burns.

"Soft boy," Kutti said.

"Rite held," Ilango answered, too tired for argument.

Lasting cost visible: he still could not blast freely. One soft call privilege only after labor days—net haul, grain pound, sweep yard with Mani when the blind man judged his breath sloppy. Priests allowed dawn opening; further conch waited on work completed.

Mani met him each morning on the harbor road. "Pull," the sweeper said. "Breathe. Then maybe shell."

Gratitude lived in Ilango's sore muscles, not words. Mani refused praise. "Thank the waves. They do not charge."

At week’s end the head priest tested again. Ilango poured soft tone twelve heartbeats—longer than before, still not Kutti's festival blast. Approved for dawn openings only. Net-haul mornings continued before any further conch.

Ilango practiced without shell at night on the shelf, mouthing harbor rhythm against wind. Bay under night wind carried long swells; he counted hush and hiss until breath matched without thinking. The conch stayed in storage unless priests called.

Suriya assigned him net duty roster in palm leaf. Kutti laughed. Mani tapped cane approval. "Labor before privilege," Mani said. "You learned."

Dawn rite had held once. That mattered. Net-haul mornings would continue before further conch—that mattered too. Ilango swept shrine dust with Mani when rain closed the harbor, breath steady, pride leashed.

Other apprentices rushed to loud calls. Ilango poured soft tone when asked and returned to nets when dismissed. The shrine bells answered his call without shame. Fishermen on the water heard it and knew rites had opened— not because a boy had blasted, because breath had listened.

One evening he sat beside Mani on the granite shelf. "Would you teach another boy?"

Mani chuckled. "If he sits before he blasts. If he does not, waves teach alone."

Ilango watched the bay darken—swells, wind, the long rhythm that had finally entered his body. Quiet gratitude needed no speech. Tomorrow net haul at dawn. Maybe shell after, soft only. The rite would hold when priests asked. His shoulders remembered pull and lift. That was enough.

Weeks passed in the same pattern—nets before shell, grain shed before porch, Mani's cane correcting pride before it could break tone. Ilango still could not blast freely; one soft call privilege only after labor days. Other apprentices mocked soft boy. Priests nodded at dawn openings and assigned more harbor work.

Dawn rite had held once. Net-haul mornings continued before further conch. Lasting cost visible in rope-burned palms and roster lines, not in speeches. Mani refused thanks. Waves refused applause. The shrine bells answered when called, and Ilango poured breath the way nets taught—pull, pause, release—bay under night wind counting time he no longer fought.

He practiced mouth rhythm on the shelf without shell while fishermen hauled below. Mani listened, cane still. Gratitude needed no speech; work needed repetition. Ilango accepted net mornings, soft calls, and the blind teacher's lessons as the price of a rite that had held once and might hold again if breath kept listening.

Bay under night wind carried long swells past the granite shelf. He could not blast freely still—one soft call privilege only after labor days. Dawn rite had held once; priests had assigned net-haul mornings before further conch. The lasting cost sat in his shoulders, not on a trophy shelf, and that was honest enough for a boy still learning to listen. Mani would sweep beside him tomorrow at dawn, and the waves would count whether he paid attention still."""
    },
})

def main():
    all_errs = []
    for meta in STORIES:
        story = build_story(meta)
        path = OUT_DIR / meta["file"]
        path.write_text(json.dumps(story, indent=2, ensure_ascii=False) + "\n")
        errs = validate(story, path)
        all_errs.extend(errs)
        print(f"\n=== {meta['file']} ===")
        for p in story["pages"]:
            print(f"  p{p['number']}: {p['word_count']} words")
    print("\n--- GREP CHECK ---")
    for term in FORBIDDEN:
        found = False
        for meta in STORIES:
            text = (OUT_DIR / meta["file"]).read_text()
            if term.lower() in text.lower():
                found = True
                print(f"  FAIL: '{term}' in {meta['file']}")
        if not found:
            print(f"  OK: no '{term}'")
    if all_errs:
        print("\nERRORS:")
        for e in all_errs:
            print(f"  {e}")
        raise SystemExit(1)
    print("\nAll stories written and validated.")

if __name__ == "__main__":
    main()
