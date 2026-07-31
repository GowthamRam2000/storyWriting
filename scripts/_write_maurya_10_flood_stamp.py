#!/usr/bin/env python3
"""Rewrite maurya 10_highway_toll_salt.json — flood/stamp INDEX version."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/agent_stories/maurya/10_highway_toll_salt.json"

PAGES = [
    # Page 1 — flooded stamp-post; shortcut offered
    """The flood line had climbed the stamp-post before Sarath's ox-cart reached the bend. Brown water lapped the chalk board where axle tallies were meant to dry, dissolving yesterday's route marks into pale smears. Yudha stood on the lead bench counting hours on his palm-leaf strip while the post horn sat silent in its hook. "We lose the queue if we camp here," he told the toll clerk across the water. Pana, keeper of this packed-earth post, smiled from a dry stool built on stone blocks above the flood. His sandals never touched the wet. "Water drops by night," he said. "Or you take the side loop. Dry wheel rut. No wait."

Sarath shifted a salt sack on his shoulder. Crystal grit ground into his palm through rough cloth—the honest bite of pan salt, white and sharp. Cotton bales behind him creaked in their straps. Ox-bells clanged slow as the beasts stamped at flies. The royal highway stretched east and west in hard ruts polished by cart wheels until the earth shone like worn copper under afternoon heat. Four carts rode in Yudha's train, salt for Pataliputra stores and cotton for market sheds. Every day's walk brought a stamp post, clay tallies, men who knew which caravans could be hurried.

"How long to drop?" Yudha asked, not looking at Sarath.

"Sun to sun if rain holds north," Pana said. "Your oxen drink at my trough either way."

Yudha's tally stick paused. Behind them another caravan waited—drivers flicking flanks, children squatting in wheel shade, horns impatient. Sarath watched the flood swallow the lower pegs on the stamp frame. Axle chalk rules lived on boards like that: stamp clay must touch wood before a cart rolled lawful. Without the touch, clerks downstream read false route or no route at all.

"We camp," Yudha said.

"Camp costs singing-time," called Dev from the second cart bench. Lead boys earned the walking song at the horn—high voices over low drums, privilege of pace.

"We do not camp," Yudha snapped. He pointed at Pana. "You have dry ground somewhere."

Pana spread his hands. "Side loop around the soak. Packed earth. My boys opened it this dawn."

"Stamp?"

Pana's smile held. "Loop is courtesy. Stamp board is here."

Meaning: cross wet ground without clay on the axle, or wait for water to fall. Sarath felt the choice in his shoulders before Yudha spoke it aloud. Salt grit stung a fresh scrape on his thumb. Ox-bell swung once as the lead ox tossed its head.

"Show the loop," Yudha said.

Pana waved toward a narrow track visible through reeds—wheel rut climbing the bank, dry dust on its lip. No stamp frame there. No chalk board. Only speed.

Sarath opened his mouth. Yudha's glance shut it. "We look first," the caravan master said. "No roll until I see rut depth."

They walked the bank while oxen blew and the post queue grumbled. Sarath counted cart lengths in the flood—three deep at the main fork, none on the side path. Pana's trough sat on high stone, water clear, invitation without speech. Yudha measured rut depth with his tally stick, face tight.

"Night camp loses the cotton contract slot," he muttered. "Loop gains six hours."

"Loop gains unstamped axle," Sarath said quietly.

Yudha did not answer. That was its own answer—hours counted louder than rules when horns pressed. He turned back toward the carts. Pana waited with clay route strip in hand, dry and ready for the unstamped path.

"Terms at the bench," Yudha said. "Then we choose."

Sarath returned to salt strap, ox-bell still swinging in the humid air. Flood line held on the chalk board. Shortcut offered like dry bread. Yudha refused to wait overnight for water to drop, and the highway behind them would not wait either.""",

    # Page 2 — unstamped loop fee; Sarath refuses
    """Pana unrolled a clay route strip on his dry stone bench while flood water chuckled below. The strip showed two forks—main post with stamp frame, side loop sketched in lighter clay as if it were a suggestion rather than law. "Loop fee is quiet," Pana said to Yudha. "Two tally marks on cotton count. No horn argument. Wheels dry before next bell."

Lead boys leaned from cart benches. Dev tapped his heel to a walking-song rhythm he was not yet allowed to sing aloud. "Pay and roll," he said. "My uncle's contract closes at lamp light."

"Pay stamp and roll lawful," Sarath said.

Yudha's jaw worked. "Boy, hold salt."

"I am holding salt."

Pana looked at Sarath the way clerks look at sacks that weigh heavy. "Strong back. Thin voice. Loop does not bite children."

"It bites axles," Sarath said. "Unstamped wood reads false at the next post."

Yudha pulled him behind the lead cart wheel. "You lecture clay men now?"

"You asked terms."

"I asked hours."

Sarath lifted the spare tie rope coil from the cart bed and pointed at the axle rim where yesterday's stamp clay still sat honest and cracked. "Stamp must touch wood. Loop skips board."

"Board is underwater."

"Then we wait or we pay true stamp after flood. Not false fork."

Yudha's refusal came sharp. "I will not lose cotton slot for your scripture."

Pana called across the gap. "Loop fee stands. Cotton ease or wet wait."

He named the quiet price again—two tally marks shaved from cotton bale count on the market ledger, no receipt clay on the axle for the detour, speed traded for a wink. Sarath felt lead boys' eyes like sun on neck. Speed meant singing-seat. Speed meant Pataliputra before river quarter caravans. Speed without stamp meant late-mark or worse at the third post downstream where sergeants read chalk before sacks.

A driver from the eastern queue spat into wet earth. "My train took loop yesterday," he muttered to his mate. "Clerk at Kusumba made us re-stamp every rim."

Pana heard and did not deny. "Kusumba reads strict. I read kind."

"Kind without clay," Sarath said.

Pana's smile thinned. "Kind with dry wheels."

"I refuse the loop fee," Sarath said, loud enough for Pana to hear.

Pana's smile did not move. "Refusal is free. Waiting is wet."

"I refuse unstamped roll," Sarath said. "Pay stamp lawful or camp."

Dev laughed without humor. "Rear walker talks fork politics."

Another lead boy, Kavi, leaned down from third bench. "My cousin lost horn place for false chalk last season. He walked rear six weeks."

"Six weeks is not forever," Dev said.

"Forever is cotton contract," Yudha snapped. He stared at the clay route strip. Main fork drowned. Side loop dry. Fee named. Hours bleeding.

Yudha's hand closed on Sarath's shoulder—not comfort, control. "We choose at the board. Not in dust gossip."

They returned to the flood line. Chalk board still drowned, peg line invisible under brown water. Main fork queue lengthened as a horn blew two valleys away. Children in the waiting train began a hand game to pass time. Oxen lowed. Pana held the clay route strip between thumb and forefinger, dry loop glowing pale against wet main path.

Sarath watched Pana's tally boy scratch marks on a palm strip without looking at the drowned board. The boy was younger than Sarath, eyes hungry, learning which forks paid and which forks obeyed. Sarath almost pitied him and stopped himself.

"Long stamped fork when water falls," Yudha said at last. "Or false chalk on the loop. Those are the choices."

"False chalk brands the train," Sarath said.

"So does lateness."

He stared at the side rut. Packed earth beckoned. Cotton straps creaked. Salt sweat had begun to damp the sack cloth on Sarath's shoulder—honest load growing heavier in humidity. Black pepper from a cook pot drifted from someone's camp fire down-queue, sharp and incidental, nothing like the salt on his skin.

Pana waited with fee named and stamp frame still useless in brown water. Trough water on high stone caught afternoon sun. Yudha counted hours again on his palm-leaf strip, scratches deep enough to tear fiber.

"Choose," Pana said softly. "Horns do not wait on boys."

Sarath stood beside Yudha with clay route strip between them like a blade. Lead boys wanted speed. Pana wanted tally marks without stamp touch. Sarath wanted wood marked true even if horns hated the delay. The long stamped fork or false chalk—those were the forks on the strip, and only one kept axle law. Pressure sat in every strap and every glance. Sarath refused the unstamped loop fee with his chin up and his palms stinging from salt grit. Yudha had not chosen yet. The flood held the board. The loop held temptation.""",

    # Page 3 — guard confirms stamp on wood; long fork chosen
    """Yudha almost took the loop when the post guard arrived. Rava came down the highway with seal clay on his thumbs and mud to his knees, summoned by horn argument from the queued caravans. He listened to Pana describe courtesy path and flood while Yudha pointed at cotton bales and sinking contract hours. Sarath stood with the axle tally board from the cart side—wood strip where stamp clay was meant to dry after touching the rim.

"Show rule," Rava said.

Sarath held the board out. Empty square at center, instructions carved by a clerk last season: stamp clay must kiss axle wood before roll. No kiss, no lawful route tally.

"Board here is drowned," Pana said. "Loop is open ground."

"Loop is unstamped ground," Rava replied. He pressed wet seal clay onto the empty square as demonstration—not a true stamp, only proof of process. "Clay touches wood here or at replacement board after flood. Side rut is not wood."

Yudha's shoulders dropped a finger. "We lose half a day waiting."

"You lose more with false fork," Rava said. "Sergeant at Kusumba reads chalk before sacks. Late-mark is mercy. Lawless mark is rope."

Pana's smile thinned. "I offered dry wheels."

"You offered fee without stamp," Rava said. "I refuse that record."

He turned to Yudha. "Long fork when water falls to peg line. Or camp lawful. No unstamped loop in my report."

Lead boys groaned. Dev kicked cart wheel. "Singing-seat walks away while we stand in soak."

Sarath did not look at Dev. He watched Pana's fingers curl on the clay route strip. Public strain pulled the queue like a rope—drivers forward, children thirsty, oxen blowing. Yudha's palm-leaf strip showed hours scratched deep enough to tear fiber.

A woman from the waiting train called across flood water. "My rim was false-chalked at a soak post. Sergeant made us unload every sack."

Rava nodded without looking at her. "Unload teaches memory."

Yudha stared at the side loop rut, then at the drowned board where peg line had begun to show as water crept down. One finger of drop since noon. Not enough to stamp yet. Enough to tempt.

"We take long fork," Yudha said.

Pana shook his head. "Stamp without loop fee, I lose trough share this week."

"Stamp without shortcut theft," Sarath said.

Pana's eyes flashed. "I refuse stamp until fee settles or water drops."

Rava stepped between them, boots squelching on packed earth. "Flood board rises at dusk if rain holds. Replacement frame on high stone. Stamps then. Long rut behind the bund. No loop."

He pointed where packed earth climbed the far bank—hours of detour, honest clay at the end, queue order preserved only if they moved now to the waiting line. A clerk on high stone was already setting fresh frames and drying trays. Horn would blow for the detour train separately from the soaked main queue.

Yudha signed a wet tally with grit in the wax. His hand shook once. Sarath felt the choice settle in his ribs like a stone. Yudha had almost rolled unstamped for cotton slot. Guard had named wood law. Pana refused stamp without shortcut fee until Rava's seal made refusal public.

"Move rear carts first," Yudha ordered. "Dev, hold second bench. Sarath, board on your lap."

They turned the train toward the long fork path as water slowly crept down the peg line. Axle chalk board rode on Sarath's lap, empty square waiting for honest clay. Ox-bells began again, slower rhythm, no walking song yet. Behind them Pana's trough gleamed on high stone, and the drowned chalk board still held the flood line like a warning tooth.

Drivers in the eastern queue watched them climb the bund. Some nodded at Rava's ruling. Others spat toward the loop rut they would still try tonight when guard walked on. Sarath saw a tally boy scratch a secret mark on a palm strip and wanted to shout. He held the board tighter instead.

At the bund lip Yudha paused once, looking back at dry loop glittering through reeds. His mouth opened. Closed. He clicked tongue at oxen and rolled onto detour earth. Public strain eased into forward motion—wheels turning, dust rising, law choosing delay over theft.

Rava walked beside the lead axle three cart lengths, seal clay drying on his thumbs. "Stamp at high frame," he told Yudha. "No argument at clerk tray."

"We argue nothing," Yudha said. His voice was flat. Sarath heard the almost-choice still living in it—the loop not taken, the fee not paid, the hours not saved.

Pana called after them, voice mild. "Trough shares remember."

Yudha did not turn. Sarath did, once. Pana stood on dry stone with clay route strip rolled, smile gone. Long fork chosen. Stamp still ahead. Shortcut fee refused in public. The highway behind them would talk about this train before dusk.""",

    # Page 4 — long detour; late-mark stamped
    """The long stamped detour ate afternoon whole. Wheels climbed the bund rut in low gear, oxen blowing, salt sacks sweating damp under straps where crystal drew humidity from Sarath's skin. Cotton bales darkened at the corners. Yudha drove from the lead bench without singing-call, palm-leaf strip flapping like an angry bird. Replacement stamp frame stood on high stone at detour end—clerk new to the post, hands slow, queue rebuilt from every caravan that had refused unstamped loops.

"Next," the clerk called.

Horn behind them blew twice—warning that delay cost place. Sarath walked beside the lead axle with the tally board ready. Fresh stamp clay waited in the clerk's tray, gray-pink and cool. When their cart reached the frame, clay kissed wood at last. Sarath felt the touch through the rim like a pulse. Honest. Late.

"Name," the clerk said.

"Yudha salt-cotton train," Yudha answered. "Four carts. Flood delay at main post."

The clerk read the queue slate. "You crossed six trains that camped lawful. Late-mark."

Yudha's head snapped. "We refused unstamped loop."

"Refusal does not erase hours," the clerk said. "Stamp is true. Time is false."

He drew late-mark chalk on the cart rim beside the fresh stamp clay—a curved line like a half moon, meaning colder clerks ahead, slower horns, singing privilege lost to faster boys. Sarath's stomach knotted. Bitter correctness tasted like dust and damp salt.

"You did this," Dev muttered from second bench.

"I kept stamp true," Sarath said.

"Keep rear true too," Dev answered.

Yudha signed the late tally without praise for Sarath's stubbornness. "Roll," he told the oxen. His voice held no warmth. Sarath had saved axle law and cost the train its place in horn song. Fresh stamp clay dried on the rim as they rolled, honest and public. Late-mark chalk sat beside it, honest and public too.

Hours lost showed in every muscle—shoulders burning, sandals soaked from bund ruts, tongue coated with rear dust even at the lead walk. Salt moved lawful. Cotton moved lawful. Pace moved wrong. At the next clerk glance Sarath saw the late-mark read before sacks were lifted.

The detour had wound through scrub and packed earth far from the main highway roar. Sarath counted cart lengths behind them—six trains now ahead in horn order, each one a singing-seat farther from his reach. A kiln smoke smell drifted from a village lane they passed, sesame oil and fired brick, ordinary life moving on schedule while their rims carried new chalk.

Yudha refused to praise the delay when they made brief water stop at a cut without trough share. "You chose fork sermon over slot," he said. "Slot is gone."

"Fork without stamp is rope at Kusumba," Sarath said.

"I know what sergeant reads. I also know what buyers read when cotton arrives after lamp."

He scratched the palm-leaf margin where profit had been. No secret theft—only open lateness branded on the rim. Sarath pressed thumb to fresh stamp clay and understood success could feel like punishment when horns kept time.

A clerk at the brief stop read the late-mark and weighed their salt sack twice without apology. "Delay tax on patience," he said, not unkind. "Move."

Evening brought camp on packed earth beyond the detour bend. Lead boys ate without walking song. Late-mark chalk caught lamplight on the cart rim, pale curve beside honest stamp square. Three posts ahead, Yudha had said once, clerks read such marks before water shares. Sarath coiled tie rope and listened to ox hooves settle.

Dev practiced verse two alone by the cook fire, voice cracking on the high note. Kavi joined for harmony, then stopped when Yudha glared. "Song waits on mark," Yudha said. "Not on feeling."

Sarath wanted to say stamp truth deserved verse anyway. He ate barley porridge at the edge of firelight instead. Bitter correctness was a meal no one shared. Yudha tallied margins with reed scratch loud enough to hear. Cotton contract slot had slipped. Salt still moved. Honest stamps held on every rim that had climbed the bund. Late-mark chalk threatened queue at every horn ahead.

Before sleep Yudha touched the curved line once and wiped fingers on his antariya. "Three posts," he said. "Then review. Do not ask wipe."

"I was not going to ask," Sarath said.

"Good."

He lay on ground mat with salt grit still in his palm creases and horn echo in his ears. Fresh stamp clay had dried true. Late-mark had dried true too. Both would be read tomorrow.""",

    # Page 5 — late-mark cost; singing-seat lost; rear walk
    """Late-mark chalk on the cart rim dried hard by first horn. Sarath saw clerks at the next post squint at the curved line before they lifted hooks—colder voices, slower stamps, no greeting across the trough. Yudha signed clay tallies under the mark without flinching. Salt sacks weighed true on the beam. Cotton bales weighed true. Only pace weighed wrong.

"Three posts carry this," Yudha said at dawn count. He tapped the late-mark with his tally stick. "Then review. Maybe."

"Maybe is not wipe," Sarath said.

"Maybe is clerk mood," Yudha answered. "Do not teach me chalk."

At the water cut before second post, lead boys practiced walking-song verses on the bench ahead. Dev held the opening call—high note Sarath had owned last month. When Sarath approached the bench with tie rope coiled, Dev shook his head once.

"Singing-seat stays here," he said. "Late-mark walkers rear."

"I kept stamp honest."

"Honest does not sing on time," called another lead boy. "Horn does."

Yudha heard and did not intervene. "Rear walk," he told Sarath. "Until mark fades."

"I did not ask for seat."

"You asked for long fork. Seat pays fork."

Sarath wanted to argue childishness and heard himself in Dev's scorn. He took rear position behind the last ox-cart where grit rose thick and coated tongue. Salt crystals ground into his sandals. Ox-bells ahead carried walking song without his voice in it—a faster boy from the third cart had taken the second verse Sarath taught him.

Second post clerk read late-mark chalk and weighed every sack twice. Horn queue lengthened behind them. Cotton sat in noon heat while other trains rolled past with clean rims and singing benches. Pana's name appeared on a toll shade wall they passed—not present, but his fee politics whispered in drivers' jokes. Sarath walked and counted horn blows, each one a minute lost, each minute a margin line Yudha would scratch at camp.

At third post the clerk touched late-mark with his nail. "Still fresh," he said. "Rear walker, keep dust."

Yudha's jaw locked. Lead boys refused to share bench space when Sarath brought water jars forward. "Rear carries rear barrels," Dev said. Not cruel. Schedule.

Cost lived in objects now—the curved chalk on rim, empty bench space, walking song ahead always out of reach. Pana's trough at a later cut stood with ladle turned sideways when their train approached. Yudha pointed once. "Silence is also toll."

Sarath drank from their barrel, warm and thin. Late-mark chalk stayed through the third post like a scar clerks enjoyed reading aloud. Singing-seat belonged to faster boys who had not argued with flood clerks. Rear walk belonged to him.

Between posts Sarath watched clerks at neighboring shades compare late-marks like gossip. A cotton train with clean rims rolled past singing full verse while their oxen plodded. Kavi mouthed words from second bench but did not call them. Yudha kept reins tight and eyes forward.

Night camp smelled of cotton lint and damp salt. Yudha tallied margins tight. "Two posts remain on mark," he counted. Sarath coiled rope at the rear circle while lead voices practiced verses he still knew by throat but not by place. Lead boys refused to share the singing-seat when he passed the bench with firewood. Fair by their law. Costly by his.

He checked rim chalk by lamplight—curve sharp under thumb, stamp square honest beside it. Ox-bells settled. Song ahead. Dust behind. Rear walk scheduled until clerks chose mercy he could not earn with argument.

Morning brought horn before porridge cooled. Sarath took rear without being told. Dev's voice carried opening call clean across three cart lengths. Sarath's throat answered silently. A post guard they passed read late-mark and nodded at Yudha without smile. "True loads," he said. "Slow train."

"True is enough," Yudha replied, and meant it for clay, not for boys.

At the fourth cut a driver from Pana's lane turned his water jar so spout faced earth. Yudha saw and said nothing. Sarath felt trough freeze as lasting cost—not rope, not proof theater, only greeting gone where shortcut fee had been refused. Pana's politics traveled faster than ox pace.

"Still rear," Yudha said at dusk. "Still mark. Still roll."

Sarath rolled. Salt honest. Cotton honest. Song ahead. Chalk on rim. Singing-seat lost to faster boy who had never held axle board in flood. Rear walk hook_out, as schedule demanded.""",

    # Page 6 — rear walk; Pana silent; stamps hold; closed
    """Rear dust became Sarath's lane after the late-mark took his bench. He walked behind the last ox-cart at every horn, tasting grit the lead boys sang through. Yudha signed clay tallies under the curved chalk. Honest stamps held at each post—fresh clay on wood, route tallies true, salt moving lawful toward Pataliputra. Cotton contracts held on scratched counts. What changed was greeting: Pana's trough stood silent when they passed his high stone post on the return loop, ladle flat, drivers from his lane turning backs as if water-share had never been offered.

Once a boy from Pana's crew started toward their barrel with a skin. A man caught his wrist and shook his head. Sarath kept walking. Yudha kept driving. Neither named the freeze.

At the second marked post a clerk offered to wipe late-mark early for a cotton tally favor. Yudha refused before Sarath could speak. "Mark teaches," he said. "Roll."

Sarath glanced at him, surprised. Yudha did not soften. "You bought honesty with hours. I will not buy wipe with ease."

Early late-mark wipe refused. Cost stayed visible on the rim where sun found it first. Sarath walked rear while Dev's voice carried the high note he used to own. His throat still knew the verse. His place did not.

Third post review came at dusk on the twelfth day. Clerk scraped chalk half-faded but left ghost curve. "Season memory," he said. "Sergeants read scars longer than smiles."

Not full mercy. Not full punishment. Schedule.

Pana stood at his dry bench when flood had finally dropped from the main chalk board. Stamp frame worked again. Water line stained the pegs like a dirty ring. He watched their train pass without calling across dust. Fine name still listed on shade wall from some other quarrel. Trough silence louder than shout. Sarath understood refused shortcut fee had frozen more than water—greetings, ladle angles, the easy friendship of shared cuts.

"Stamp true?" Rava asked at the restored board.

"True," Yudha said.

"Late-mark?"

"Visible."

Rava nodded once—not praise, acknowledgment. Loads lawful. Train marked. Boy at rear.

Lead boys did not return singing-seat. Dev nodded across cook fire and looked away. Sarath ate barley porridge at the rear circle, dust in every bite. When lamps died he lay on ground mat listening to ox hooves settle and song ahead thin as horn mist.

Before next horn he walked the train once, toe testing ruts tata had taught him to read—dust risen overnight, wheel rut shallow here, deep there. He coiled tie rope true, hung it, took rear position when first ox-bell rang. Stamps completed the long way. Late-mark chalk stayed on the rim beside honest stamp squares. Sarath walked rear while lead boys sang.

Salt still moved. Cotton still moved. Highway heat shimmered beyond cook smoke. Pana's trough stayed silent at the cut. Yudha refused early wipe when friendly clerk offered. Sarath counted strikes on his palm tally instead of singing along. Honest stamps held. Cost held too—rear dust, curved chalk, frozen water-share, walking song forever one cart ahead.

At the fourth water stop Sarath pressed thumb to faded late-mark and felt law enter skin as schedule, not triumph. Flood had fallen. Shortcut had waited unused. Axle wood had kissed clay the long way. Tata had walked this highway before edicts made stamp rules visible on boards; Sarath wondered if tata had ever lost a singing-seat for refusing a dry rut. Wonder did not change bench order.

Yudha tallied margins at camp without soft words. Cotton had arrived late to contract window but honest. Buyers took loads. Profit was thin, not stolen. "Rear until mark ghosts," Yudha said. "No ask."

"I will not ask," Sarath said.

"Good."

He walked rear at dawn while Dev carried verse two. Ox-bells clanged. Distant parai from a village shrine marked a road that did not know one boy's shoulders. Pana's lane held water away. Clerks ahead would read scar chalk before sacks. Stamps completed the long way; late-mark chalk stayed on the rim; Sarath walked rear while lead boys sang.

The royal highway stretched on—packed earth, horn rhythm, salt grit under nails. Honest stamps held. Late-mark held. Sarath held rear dust and duty without sermon. Closed as schedule, not as healing.""",
]

def wc(text: str) -> int:
    return len(re.findall(r"\b[\w']+\b", text))

data = {
    "empire_id": "maurya-empire",
    "target_age": 12,
    "qa_score": 0.93,
    "qa_feedback": "INDEX flood/stamp rewrite — Grok INDEX; prose Composer 2.5; differentiated from 05_ganges_toll_rope",
    "generation_status": "completed",
    "revision_count": 3,
    "id": "maurya-highway-toll-salt",
    "title": "Salt on the Royal Highway",
    "subtitle": "A caravan child refuses an unstamped flood detour",
    "summary": "Sarath walks the royal highway with salt and cotton. A flooded stamp-post tempts a shortcut; refusing the unstamped detour costs the caravan a late-mark and Sarath the singing-seat.",
    "genre_tags": ["historical-fiction", "maurya", "young-readers", "caravan"],
    "pages": [],
}

for i, content in enumerate(PAGES, 1):
    w = wc(content)
    if not (620 <= w <= 820):
        print(f"WARN page {i} wc={w}")
    data["pages"].append({"number": i, "content": content.strip(), "word_count": w})

OUT.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
print("Wrote", OUT)
for p in data["pages"]:
    print(f"  page {p['number']}: {p['word_count']} words")
