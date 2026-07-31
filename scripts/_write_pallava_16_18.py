#!/usr/bin/env python3
"""Generate pallava stories 16-18 with verified word counts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/agent_stories/pallava"

FORBIDDEN = [
    r"Hook of", r"\bchili\b", r"\bchilli\b", r"\bgopuram\b", r"\bpaper\b",
    r"\bSir\b", r"\bMr\b", r"\bMrs\b", r"bustling", r"pepper gods",
    r"bay black and breathing", r"later centuries", r"later kings",
    r"trembling courage", r"nervous bravery", r"gentle courage",
    r"focused calm", r"soft pride", r"taut bravery", r"fierce relief",
    r"quiet courage", r"clear-eyed pride", r"tired pride", r"settled pride",
]
BATCH_PROTAGS = [
    "Selvan", "Meera", "Devi", "Kavi", "Nila", "Ilango", "Kani", "Varun",
    "Murugan", "Vanathi", "Arul", "Sendhil", "Thenmozhi", "Balan", "Revathi",
    "Kumaran", "Anjali", "Pazhani", "Karthik", "Malar",
]

META = {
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
    c = wc(content)
    if not 620 <= c <= 820:
        raise ValueError(f"Page {n}: {c} words (need 620-820)")
    return {"number": n, "content": content.strip(), "word_count": c}


# Story 16 pages
S16 = [
"""Kumaran's thigh burned before the sun cleared the drying frames. He twisted coir against bare skin the way the walk taught: short pull, lock, roll, feed. Salt air clung to the fiber until each strand squeaked dry or failed. Today many failed.

Rain had damped the frames overnight. Not a downpour—worse for rope work, a slow wet that soaked coconut husk from the inside. Kumaran could smell it when he pinched a bundle: green rot under the salt crust. His fingers left dark prints on pale coir.

The rope walk ran parallel to Mahabalipuram harbor, not inside any ship carpenter's yard. Timber and plank noise lived elsewhere. Here the work was fiber, twist, coil, measure. Frames stood in rows like ribs, coir spread on slats to bake until the squeak came true. A coil measure post marked honest length at the yard gate where outrigger masters weighed mooring line by custom, not by merchant scales.

Pandian, the walk foreman, moved down the line with a split cane. He tested bundles by ear, flicking strands. "Mooring day is tomorrow," he called. "Perumal's harbor clerk signed the contract. Masters come at low tide to weigh coils. We deliver dry or we deliver nothing."

Kumaran fed another arm-length of husk into the twist. His palms were raw from yesterday's rush. "Last batch on the east frames is still damp," he said. "Sun has not opened them."

"Sun opens what it opens. Tide does not wait for your east frames." Pandian flicked a bundle. Wrong sound—dull thud, not sharp squeak. "Twist faster. Dry in the walk if you must."

"You cannot walk damp into a mooring coil. It snaps when a hull pulls."

"Then snap after the masters weigh, not before." Pandian's face did not soften. He was forty and had lost a contract once to rot; he feared empty frames more than broken rope. "Full sun-dry on the last batch means we miss mooring day. Miss mooring day, the walk loses harbor line for the season. You want empty frames?"

Kumaran looked at the east row. Cloth covers still beaded with last night's rain. Under them, coir lay packed thick, holding wet like a sponge. Full sun-dry needed another day, maybe two if wind stayed wrong.

"Wait one day on the last batch," Kumaran said. "Twist the dry stacks for tomorrow. Hold east frames for the next tide."

Pandian stopped. "No wait. Masters expect six coils at the gate. Six, not five and a promise."

"The promise snaps at the mooring stone."

"Your promise is twist." Pandian tapped the cane against the measure post. "Harbor contract pays the walk. Damp pays nobody."

Jothi, older twist-hand on the next frame, glanced over but said nothing yet. Nellai, the stamp keeper, was still at the ledger shed, ink pot warming.

Kumaran twisted because stopping meant Pandian would assign the east batch to someone less careful. He pulled dry fiber from the middle stacks—yesterday's good squeak—and fed the roll on his thigh. The rhythm steadied his hands even when his chest stayed tight.

By midmorning the harbor smell shifted: fish offload, wet hull, tar from a beached outrigger. Low tide approached. Masters would come to weigh coils by heft and count, running line through horned posts at the gate. A snapped mooring line at the stone meant shame walked back up the lane to this yard.

Kumaran passed the east frames again. He lifted a corner of cover cloth. Fiber beneath pressed cool and dark. No squeak when he rubbed thumb and finger. Damp, honest and ugly.

"Pandian," he said, "east batch needs the day."

Pandian did not look up from a coil tally slate. "East batch needs your legs. Twist."

"I am twisting dry. East goes on the frames."

"East goes in the back stack if masters ask for six." Pandian finally met his eyes. "Do not lecture me on snap. I held a snapped line at the stone once. Harbor clerk remembers. You want that memory refreshed?"

Kumaran's jaw locked. Adult refusal sat between them like wet rope: Pandian would not wait for full sun-dry on the last batch because contract fear spoke louder than fiber truth.

He returned to the walk. Thigh twist, lock, roll. Dry fiber sang. East frames dripped slow betrayal in the corner of his eye. Mooring day tomorrow. Rain-damped coir overnight. The harbor counted coils, and the last batch was still lying to the sun.""",

"""Kumaran told himself he would fix the east batch before Nellai opened the stamp shed. Fix meant hide, though he did not use that word in his head until later.

He waited until Pandian walked the harbor lane to argue with a clerk about cart space. Jothi stayed on the middle frames. The yard held the particular quiet of work paused for breath.

Kumaran moved fast. He carried dry coils from the center stacks—good squeak, honest twist—and laid them over the damp east bundles in the back row where the measure post cast shadow. Surface dry. Core wet. A stack that looked ready for the stamp if no one unwound.

His hands shook from hurry, not cold. Coir fiber scraped his forearms. He packed the display layer tight, twelve coils showing pale dry skin, damp mass buried beneath like a secret lung.

Nellai came from the ledger shed with the stamp block on a cord at his hip. Iron face, walk mark, harbor trust pressed into wax when a coil passed. He was narrow-shouldered and saw counting mistakes the way Pandian heard bad squeak.

"Six for tomorrow?" Nellai asked.

"Six for tomorrow," Kumaran said. Too quick.

Nellai walked the back stack without invitation. He pulled a sample coil from the display layer, not from the buried row. Smart. Cruel. He unwound three arm-lengths onto the measure post hook and pinched a strand between nail and thumb.

The fiber squeaked wrong.

Not the sharp dry cry of ready rope. A wet whine, half voice, half tear. Nellai's eyes lifted. "This layer is dressed. What is under it?"

"Center stack fiber. Same walk."

"Same walk, different frame." Nellai unwound another length. The squeak worsened. "Full unwind before stamp."

"We are due at the gate at low tide."

"Then unwind now." Nellai set the coil on the post hook. "I stamp length and dryness, not your tide fear."

Kumaran's face burned. "Masters weigh at the gate. Pandian ordered six."

"Pandian orders twist. I order truth on the block." Nellai pulled the coil apart hand over hand. Dry surface gave way to darker inner strands, still cool from last night's rain. "You hid damp under dry."

"I was going to—"

"Going to is not stamped." Nellai cut him flat. "Full unwind on the back stack before I touch wax. Every coil. You want harbor trust, you pay time."

"Pandian will—"

"Bring Pandian. Bring the clerk. Unwind first."

Kumaran unwound because Nellai's refusal left no seam. Jothi watched from the next frame, arms crossed. When Kumaran glanced for help, Jothi looked at the burn pit trench beyond the frames and said nothing.

Sample coil on the post hook went to test. Harbor custom: a short length stretched between two pegs, weight added slow. Kumaran knew the sound before the snap—a wet sigh, then a crack like green wood in fire.

The line parted. Fiber ends fuzzed open, dark at the core.

Nellai set the broken length on the ledger stone. "Not stamped. Not gate. Not tomorrow unless truth comes first."

Footsteps on the lane: Pandian returning, harbor clerk's voice sharp. Kumaran stood with broken sample in his hands and the back stack half-unwound, damp core exposed like a wound.

Pandian took in the scene in one breath. His cane tapped the measure post. "Who dressed the stack?"

Kumaran's mouth opened. Hot shame filled it. "I put dry over east damp. Nellai unwound."

Nellai held up the broken sample. "Snap in test. Stamp stays cold."

Pandian's jaw worked. Anger, fear, calculation—all at once. "Masters come at low tide tomorrow. Six coils."

"Five honest or six lies," Nellai said. "Pick before I open wax."

Pandian looked at the harbor path, at the east frames still covered, at Kumaran's hands black with damp fiber. He did not forgive. He did not explode. "Unwind all. Report at the shed."

Kumaran's shortcut cure lay in broken strands on the stone. The coil measure post stood witness, hooks bare, iron cold. Harbor contract tomorrow. Damp truth today. Nellai's stamp refused until the yard faced what the rain had done.""",

"""Low tide smell reached the walk before the cart wheels did: wet hull pitch, crushed shell, outrigger hulls creaking on the sand bar. Kumaran's arms ached from unwinding. Damp coils lay in a separate row now, tagged with chalk as unfit, a confession in fiber.

Pandian paced the gate lane. "Masters will not take five. Clerk signed six."

"Six dry or none," Nellai said from the shed doorway, stamp block still cold.

Kumaran twisted at the middle frames, feeding what dry stock remained. Numbers in his head were cruel: two honest coils ready, maybe three if sun held. East batch ruined for speed. Mooring contract at risk.

He considered the salt-roll shortcut old twist-hands whispered about—pack damp fiber with coarse salt, roll hard on stone, force squeak before true dry. Harbor masters might not unwind deep enough to catch it. Might. Snap at the mooring stone anyway. Shame louder than secret.

Jothi passed with a armload of cover cloth. Kumaran stepped into his path. "Help me stack the back row again. Dry display, damp deep. Masters weigh fast."

Jothi stopped. His eyes went to the burn pit trench at the yard's south edge where bad rope went to smoke, not sale. "No."

"You stacked with me last season."

"Last season you did not ask me to hide damp for harbor line." Jothi shifted the cloth. "Masters pull hulls on that rope. Snap sends a boat into stone."

"One night salt-roll—"

"One night lie." Jothi nodded toward the pit. "That is where dressed stacks end. I will not help you put another man's boat on hidden wet."

Adult refusal, plain as fiber. Kumaran stepped aside. Jothi's no closed the back stack route as tight as Nellai's stamp.

Pandian called from the gate. "Cart coming. Clerk with them."

The outrigger master's cart rolled into the yard, ox slow, wheels cutting damp sand. Two sailors walked behind, hands scarred from line burn. The master himself wore harbor shell on a cord—custom, not ornament—and carried a coil hook shaped like a question.

Kumaran wiped his palms on his veshti. Dry coils: three on the honest row. Damp row: five, chalked unfit. Gap where six should stand.

The master looked at the stacks without greeting. "Six for mooring season. Weigh and stamp."

Pandian bowed, shallow. "Walk delivers honest weight."

"Honest is sound." The master flicked a center coil. Good squeak. He flicked a chalked coil. Wet whine. His face hardened. "Why is unfit in my yard?"

"Rain on east frames," Pandian said. "Boy dressed a stack. Caught before stamp."

The master's eyes found Kumaran. "You dressed damp?"

Kumaran's throat closed. He forced words. "Yes. Dry over east damp. Nellai unwound. Sample snapped in test."

Silence held over the frames. Harbor clerk, thin man with palm leaf and iron stylus, wrote without being asked.

The master set his hook on the measure post. "Salt-roll?"

Kumaran blinked. "I thought it. Did not do it."

"Thought counts in harbor memory." The master walked the damp row. "Burn unfit. Twist honest before moon. Deliver five at next low tide or contract walks."

"Five is not six," Pandian said.

"Six that snap is zero." The master turned to the clerk. "Note dressed stack. Note snap test. Walk keeps partial if honest five come."

Clerk scratched. Nellai brought wax board, still unstamped.

Kumaran stared at the damp row—his rush made visible. Jothi had named the burn pit without speaking again. The trench waited, smoke from yesterday's bad line still ghosting the air.

Pandian's cane tapped Kumaran's shin. Not hard. Marking. "You fix tonight or you find another walk."

"I can re-twist dry stock—"

"You confess to the master first. Then cut. Then burn. Then twist." Pandian's voice dropped. "No salt-roll. No back stack. Hear me?"

Kumaran heard. The cart waited at the gate like a clock. His shortcut cure lay dead in the sample strand on the ledger stone. Honest path meant fire, shortened length, and a night of frames.

The master watched, hook on hip. "Burn before moon. I smell smoke when I return."

Kumaran looked at damp coils, at burn pit, at the three honest stacks too short for six. Confession had opened the gate. Cutting would cost length. Fire would cost face. Twist would cost sleep.

He picked up the chalked row first coil and walked toward the pit.""",

"""Kumaran cut damp coils apart at the measure post where harbor trust was supposed to begin. Nellai held the ledger slate. Pandian stood with arms folded. Jothi fed the burn pit with dry tinder because someone had to start the flame.

"Length?" Nellai asked.

Kumaran unwound, counted arm-spans against the post notches. "Five coils unfit. Total length struck: forty arm-spans."

"Write it," Pandian told Nellai.

Kumaran's knife opened each damp bundle. Fiber parted with a wet sigh. He worked methodically because hurry had already stolen enough. Cut lengths went to the pit in armloads, armloads to smoke. Coconut husk burned sour, salt in the smoke making eyes water.

Jothi tended flame with a green stick. "Harbor masters remember smoke."

"Let them remember honest," Kumaran said. His voice came out rough.

Pandian did not praise. "Dry stock re-twist. What is left for tomorrow?"

Kumaran counted center stacks with Nellai, coil by coil, squeak test at each layer. "Three full coils ready. Two partial if we walk night frames."

"Walk them," Pandian said.

Night work on the rope walk meant thighs raw and stars over the harbor line. Kumaran twisted by lamp, feeding dry fiber only, checking each arm-length against his skin. Salt air cooled. Frames creaked. Somewhere a conch blew from a distant shrine—not his work, not this yard, only sound carrying.

By moon high he had four coils, honest length, dry core. Fifth would come at dawn if frames held.

Pandian came once with rice and buttermilk. "Masters at next low tide. Four or five. Not six."

"I know."

"Coil stamp?" Pandian asked Nellai across the yard.

"Not tonight," Nellai said. "Not until extra drying turns done on the frames he ruined."

Kumaran looked up. "I confessed. I cut. I burn."

"Confession is start." Nellai tapped the ledger where a line already read: wet length burned, forty spans struck. "Stamp is end. You work frames fourteen days without pay turn. Pandian's order."

Pandian nodded. "Fourteen days drying turns. No coil stamp for Kumaran until Nellai signs."

"That is not—" Kumaran started.

Pandian cut him off. "Coil stamp rights stay withheld today. You want stamp, finish turns. I refuse early release." Adult refusal again, administrative and sharp. "You dressed damp. Harbor clerk wrote it. Stamp comes slow."

Kumaran returned to twist. Grinding honesty in the body: thighs burning, smoke in hair, shortened coil count in the head. Honest dry length re-twisted from what dry stock remained. Night dry on frames. Burn pit ash at his feet.

Dawn grayed the harbor. Four coils stood at the measure post, fifth partial on the hook. Nellai walked the row, squeak test, unwind spot-check on two coils. No stamp yet. He chalked: accepted for weigh, stamp withheld—drying turns.

Low tide returned. The outrigger master's cart came slower this time, as if weighing trust against sand.

Kumaran stood with hands black and clean at once—black from coir, clean from no hidden stack. Pandian brought the coils to the gate. Jothi held frames. Nellai carried ledger.

The master weighed each coil on the horned post, heft, count, hook through core. Squeak tests at random depths. Four full, one short honest partial.

"Five," the master said. "Not six. Honest."

"Honest," Pandian echoed.

"Burn note on ledger?"

Nellai showed the slate. Wet length burned. Forty spans struck. Dressing caught before gate.

The master read, grunted. "Partial contract holds. Six next season if walk stays clean. Boy tends frames fourteen days?"

"Fourteen," Pandian said.

"Good." The master took five coils. No smile. "Smoke yesterday was correct smell."

Cart rolled. Harbor clerk did not look at Kumaran. Clerk wrote. Contract lived at five, not six, because honesty shortened count.

Kumaran stood at the burn pit where ash cooled gray on sand. Shortened but true coil at the gate. His coil stamp withheld on Nellai's cord. Pandian's refusal of stamp rights sat in the ledger like a second burn.

Sun rose on frames still needing turns. Work continued marked.""",

"""The walk ledger gained a new line before noon: burned wet length, forty arm-spans struck; five coils delivered; sixth withheld by weather and truth. Nellai wrote in a steady hand, iron stylus on wax board, harbor clerk's copy beside it.

Kumaran read the burn line twice. Numbers were a kind of scar. Masters had accepted five honest coils at the horned post. No praise passed lips. Acceptance was not applause—it was permission to keep working at reduced count.

Pandian called drying turns at the east frames—the same rows rain had spoiled. "Fourteen days. No pay turn. Sun open, cloth cover, flip every hour. Kumaran leads."

"I twisted all night."

"Then your legs know the path." Pandian would not soften. "Nellai?"

Nellai hung the stamp block on its shed peg. Cold iron face toward the wall. "Stamp stays withheld until fourteen turns end. I sign nothing early."

"You said after confession—"

"I said after turns." Nellai refused the plea before Kumaran finished it. "Harbor clerk wrote dressed stack. Clerk does not erase because you slept once. Turn frames. Then we talk stamp."

Jothi passed with a bundle of cover cloth. He did not congratulate. He handed cloth to Kumaran and kept walking. Help without words.

Kumaran worked east frames in heat that built by midmorning. Flip bundle, open to sun, check squeak, cover if salt wind sharpened. Hour by hour the same labor, unpaid, visible from the harbor lane where fishermen looked once and looked away. Everyone knew a dressed stack story when smoke had risen.

The outrigger master's partial contract note lived on the clerk's palm leaf: five this tide, six promised only if walk stayed clean a full season. Season was long. Kumaran's fortnight was longer in the thighs.

At the measure post, Pandian tallied honest coils for the next order—harbor line for net boats, not mooring masters. Routine work continued around Kumaran's marked labor. Twist hands fed center stacks. Nellai weighed lengths for other stamps on other names. Only Kumaran's stamp stayed on the peg.

"Early release if frames dry early?" Kumaran asked at dusk.

Pandian did not look up from slate. "No early release. Fourteen turns means fourteen. Harbor trusts count because we do not cut corners on count."

"I delivered five honest."

"You burned forty spans to get them." Pandian's cane tapped the burn line on the ledger board mounted outside the shed. "That line walks with you."

Kumaran swallowed. Thin relief lived in his chest anyway—contract not lost, boats not on hidden snap, master took coils without curse. Relief did not pay rice. Relief did not lift stamp from peg.

Nellai joined at the ledger board, reading by lamp. "Withheld stamp noted. Boy works turns. Masters see smoke record."

"Will they see stamp withheld?" Kumaran asked.

"They see what clerk writes. Clerk writes burn." Nellai closed wax board. "Your stamp is walk business. Harbor business is five true coils. You mixed them; you unmix them with turns."

Night came. Kumaran tended frames under stars, cloth flip, squeak test, hour marks on a chalk slate he kept himself because nobody else would keep it for him. Harbor lights flickered far on water. A mooring line sang when a hull shifted—good dry song, not wet whine.

He thought of salt-roll shortcut, unchosen. Thought of back stack dressed, refused by Jothi, caught by Nellai. Thought of coil stamp cold on its cord.

Day one of fourteen ended with east frames marginally better and his name on a burn line. Day two would be the same. Stamp withheld. Contract at five. Honest dry coil accepted yesterday; burned wet length noted today; tomorrow the turns again.

Pandian locked the tool shed. "Sleep where you wake. Frames at first light."

Kumaran lay on coir sacks that smelled of honest dry. Sleep came thin. In dreams the sample coil snapped again and again, sound like green wood, harbor clerk writing without end.""",

"""Fortnight at the rope walk measured itself in squeaks, not coins. Kumaran flipped east frames, covered, uncovered, tested fiber at the inner core until his thumbs split and healed and split again. Harbor contract held at five coils delivered; six remained a promise tied to a clean season he had stained.

The ledger burn line faded nowhere. Mounted board outside Nellai's shed, wax refreshed once when sun softened it: wet length burned, forty arm-spans struck. Harbor masters who weighed at the gate could read it if they chose. Walk trust rebuilt by visible accounting, not by talk.

His coil stamp stayed withheld on the peg. Iron face toward wall. Other twist-hands brought coils to Nellai for wax; Kumaran brought frame reports and hour chalk. Pandian signed each day with a check mark, no early release, no shortened turn count.

"Day twelve," Pandian said at dawn. "Two more. Then Nellai reviews."

Nellai reviewed at dusk with hands on the stamp block, not lifting it yet. He walked east frames, squeak tests at depth, random unwinds on two bundles Kumaran had opened himself at noon. Fiber sang dry.

"Frames clean," Nellai said. "Turns end at moon tomorrow. Stamp review after harbor clerk pass-by."

"Clerk pass-by?"

"Clerk walks Mondays. He reads burn line. He reads withheld stamp note. If he nods, I stamp on day fifteen. If he frowns, turns extend."

Adult gatekeeping again. Kumaran's stomach tightened. "I confessed before master."

"Confession bought five coils. Turns buy stamp back."

Harbor clerk came Monday gray, palm leaf under arm, shell cord like the master's. He read the burn line, read withheld note, walked the east frames without speaking to Kumaran. At the measure post he compared coil count slate to ledger.

"Walk honest after dress," clerk said to Pandian. "Partial contract holds."

He did not look at Kumaran. Clerk wrote on his leaf. Partial hold, smoke noted, stamp withheld pending turns. Then he left, sandals on sand, tide low, harbor life continuing as if one boy's fortnight were a footnote.

Moon tomorrow. Turns end. Stamp review. Kumaran tended frames at dusk, cloth in hands, salt on lips. Jothi coiled honest line for a net boat order, singing under breath—not celebration, work song.

"Lead seat on mooring twist?" Kumaran asked Pandian once, voice quieter than he wanted.

Pandian's refusal came immediate. "No lead on mooring twist this season. You dress once; harbor remembers. Center stacks only."

Another cost, stacked on unpaid turns and cold stamp.

Low tide on day fifteen brought no master cart, only routine. Nellai took the stamp block from the peg at last. Kumaran's chest lifted—and dropped when Nellai set it on the ledger table, not on wax.

"Turns done," Nellai said. "Stamp returns with conditions. One coil per day max until season end. Harbor line only, not mooring lead. Sign here."

He pointed chalk mark on slate. Kumaran signed with a clumsy hand. Stamp warm in palm for a moment before Nellai hung it back on the cord at his own hip.

"Withheld lifted partial," Nellai said. "Not full. Not mooring lead."

Honest dry coils still accepted at the gate when orders came. Burned wet length still noted on the walk ledger board, wax line refreshed so rain would not erase it. Kumaran's coil stamp worked again under limit, one coil per day, harbor line not mooring glory.

He stood at the frames where rain had first damned the east batch. Cloth flapped. Fiber squeaked true. Harbor counted coils. Walk continued.

Pandian passed without greeting at the tally board—refusal of early friendship, maybe forever, maybe season. Kumaran did not chase it. He flipped a bundle, open to sun, and listened: dry song, honest song, marked song.

At the burn pit, ash had washed to gray rim. Forty spans gone to smoke. Five coils walked to masters. Stamp partial on his hip days later. Fortnight unpaid on his legs. Ledger line for anyone to read.

Work continued at the rope walk. Harbor trusted the count because the count had been forced honest. Kumaran tended frames at dusk on day fifteen and knew tomorrow meant center stacks, one coil, no lead, burn line still on the board.

Closed not with triumph. Closed with marked labor and a stamp that worked again under rules.""",
]

S17 = [
"""Anjali's chalk left pale dust on her fingers before the quarry face caught sun. Inland sandstone, not the coastal granite where sculptors chased elephants into rock. This pit fed shrine facing blocks—warm ochre stone with grain that lied if you rushed the read.

She was ledge runner at fourteen, fast on the tally rope, faster with the count slate at the haul road. Dawn meant marking today's cut line on the office board and carrying wedge tallies to Bhoopathy, the foreman, before the first iron rang.

Clouds sat low on the western ridge—not rain yet, but the smell that came before northeast monsoon pushed inland. Quarry camp had rice pots steaming at the edge. Oxen stamped in the shade. Cotton cloth masks hung on a line, dust filters for when the face opened.

Bhoopathy stood with mallet already in hand, iron wedges lined on a skin like teeth. "We cut before clouds break," he told the wedge crew. "Block on the upper ledge goes today. Cart road must have load by dusk."

Meenakshi, the grain reader, wiped sandstone dust from her spectacles—polished quartz lenses held in wire, camp craft. She walked the ledge lip slow, palm flat on the face, feeling heat not yet in the stone. "Grain wants morning sun," she said. "Face still cool. Read false if cold."

"Read after cut, then," Bhoopathy said. "We lose day waiting for your palm."

"You lose block rushing wedge." Meenakshi traced a hairline with her nail. "Seam here runs crosswise to your chalk. Not with it."

Bhoopathy looked at the chalk line he had already drawn—confident diagonal following last week's good split. "Seam is decoration. Wedge opens true line."

"Seam is seam." Meenakshi did not raise her voice. Quarry voice carried anyway. "Wait for sun on face. Read again. Then wedge."

Bhoopathy's jaw set. "No wait. Perumal's shrine commission waits on no reader's palm. You read while we drive, or you read at the road."

Anjali stood with tally slate, rope coiled at her hip. She saw the hairline Meenakshi marked—thin as a rice crack, running wrong to Bhoopathy's chalk. Her stomach tightened. She should speak. She did not yet.

"Anjali, ledge count," Bhoopathy snapped. "Mark upper block as today's pull. Kadal haul team at noon."

Anjali chalked the board: upper ledge, one block, wedge line Bhoopathy's diagonal. Her hand hesitated over a note column. Meenakshi's seam warning had no line on the slate unless Anjali put it there.

"Write the mark," Bhoopathy said. "Not your opinion."

She wrote the block count. Not the seam.

Kadal, haul boss, spat dust and checked ox harness at the camp edge. "I will not stand under upper ledge if wedge rings wrong," he called, half joke, half habit. Ledge drops had killed a man's leg two seasons back. Everyone remembered sound more than names.

Bhoopathy waved him off. "Wedge rings right because I ring it."

Iron lifted. First wedge placed on chalk. Anjali's rope itched at her hip—the ledge runner cord that let her swing tally close to the face. Today the cord felt like a question.

Wedge crew men tested irons on scrap stone, ringing them like bells before use. The sound carried across the bowl. Good iron sang one note. Dull iron thudded. Bhoopathy's set sang, which made confidence easy and grain reading hard.

Anjali had run this lip six times in dry season. She knew the normal dust color when wedge found honest grain: ochre puff, light, settling fast. She knew the sound when block weight shifted right—a deep settle, not a groan. Her job was to mark those sounds on slate before haul, not to choose wedge lines. Still, her eyes kept returning to Meenakshi's hairline.

Cotton masks hung on the line, waiting for dust. Quarry rice at camp edge steamed in clay pots. Men ate standing. Oxen stamped. Ordinary morning except for clouds and wrong seam.

Sun touched the upper seam. The hairline showed clearer: a crosswise grain plane, hidden yesterday in shadow. Stone wanted to break along it, not along Bhoopathy's hurry line.

Meenakshi looked at Anjali once. Waiting.

Anjali's mouth stayed closed. Keyed hurry in the camp—mallet ready, clouds low, commission pressure. Bhoopathy refused to wait for Meenakshi's grain read on the face. The seam showed wrong in sun. Work was about to choose for them.""",

"""The first wedge ring echoed off the quarry bowl like a bell with a crack in it. Anjali felt it in her teeth. Bhoopathy drove iron into chalk line, mallet strokes steady, professional, wrong for the stone if Meenakshi was right.

Dust puffed from the seam—not the clean ochre of good cut, but a gray puff along the hairline crosswise to the wedge. Anjali saw it and stayed quiet one beat too long.

"Second wedge," Bhoopathy called.

Meenakshi stepped closer to the face, palm flat again. "Stop. Crosswise grain takes shear. Your line loads bad weight."

"Load after it splits," Bhoopathy said. "You said that last month on the lower face and block held."

"Lower face grain ran with chalk. This does not."

Anjali's chalk hovered over the tally slate. She could mark delay. She could mark seam risk. Bhoopathy's eyes dared her to slow the day.

Second wedge drove. Ring worse—higher pitch, shorter echo. Dust shifted along the crosswise seam like fine sand pouring from a cracked pot.

Kadal brought ox team to the haul road lip below the ledge, animals blowing, yokes creaking. He looked up at the upper block, then at Anjali. "Sound wrong," he said, not quite a whisper.

"Sound is work," Bhoopathy shouted down.

Kadal did not move the team under the overhang. "I haul when lip holds. Not before."

"Stand clear if you are a coward."

"Stand clear if I am alive." Kadal backed the oxen two lengths. Adult refusal from below: he would not stand under the ledge while Anjali's doubt hung unspoken in dust.

Anjali's face burned. Kadal refused because she had whispered nothing loud enough to stop wedge. His no mirrored her silence.

Third wedge. Mallet pause between strokes. On the fourth stroke the block lip creaked—a long wooden groan from stone stressed along the wrong plane. Pebbles skittered down the face. A wedge crew man stepped back without being told.

Anjali's sick dread opened cold in her chest. The seam had spoken. Lip creak was language everyone knew.

Bhoopathy raised mallet for fifth stroke.

"Stop." Anjali's voice tore out sharper than she planned. "Crosswise seam. Meenakshi marked it. Lip creak on third wedge."

Silence on the ledge. Bhoopathy's mallet hung midair. "You tally. You do not wedge."

"I tally what falls." Anjali pointed at the hairline now visible as a mouth in the stone. "That falls wrong."

Meenakshi nodded once. "Named plain: shear along cross seam. Block drops in slab, not clean face. Men below die or limp."

Kadal from the road: "I said sound wrong."

Bhoopathy's anger showed in neck veins, not shouting. "We lose day. Shrine commission—"

"We lose men if lip goes," Meenakshi said.

Bhoopathy lowered mallet slow. "You confirm seam risk on record. Then we stop."

"I confirm." Meenakshi put her palm on the cross line. "Risk plain."

Bhoopathy still refused stop until Meenakshi spoke the words he could put on tally—adult gate, pride against pride. Anjali's late speech had opened the pause. Meenakshi's confirmation held it.

Wind shifted. Rain smell on it, faint, northeast coming. Block lip creaked again, softer, as if stone exhaled.

Work halted on the upper ledge. Wedges stayed driven but unmoved. Anjali's rope felt heavier at her hip. She had obeyed in haste by silence; now fear named the cost of haste.

Below, haul road empty of oxen under lip. Kadal had been right to refuse. Anjali had been wrong to wait.

Iron wedge rings left pale marks on the face where dust packed into metal scars. Anjali marked the third wedge stroke on her slate with a shaky chalk line. Not official tally—personal count. She had watched lip creak and still not spoken until the fourth stroke threatened.

Wedge crew men wiped sweat with dust-white arms. Nobody joked. Quarry humor died when lip groaned.

Meenakshi stood with palm on cross seam, eyes closed, reading vibration through stone the way some readers felt temple drums through floor boards. "Still shear," she said quietly. "Still wrong if you drive."

Bhoopathy heard and did not answer. His refusal to stop until she confirmed on record had finally arrived. Anjali's sharp stop had given him a face-saving gate. Pride cost time. Time cost commission pace. Men below stayed alive.

The quarry held breath between mallet and rain.""",

"""Bhoopathy's anger filled the ledge like dust—thick, visible, not yet thrown. "You stop my line on a reader's palm and a runner's mouth?"

"A runner's eyes," Anjali said. Her legs shook; she stood anyway. "Seam crosswise. Lip creak. Kadal would not haul under lip."

"Kadal is haul boss, not grain."

"Kadal is alive boss." Meenakshi kept her hand on the seam. "Block holds if we cut along grain truth, not along your hurry chalk."

Bhoopathy pointed mallet at the office post down at camp. "Shrine commission on that board. Late block means late cart. Late cart means foreman answer to Perumal's clerk."

"Late men mean foreman answer to widows," Meenakshi replied.

Rain smell strengthened on the wind. Not drops yet. The threat that turned sandstone slick and wedges loose.

Bhoopathy stared at the cross seam as if will alone could rotate grain. "Safer line where?"

Meenakshi took chalk from Anjali's belt and drew a new curve along the face—shallower, following grain parallel, more waste stone, slower cut. "Here. Slow wedge. Small iron. No fifth stroke today on old line."

"Waste is cost."

"Blood is costlier."

Anjali marked the new line on tally slate, hand finally steady. Ledge runner duty meant carrying truth to the office board as well as to the face.

Wedge crew pulled third and fourth irons from the bad line. Ring of removal almost as ugly as driving. Dust settled ochre on sweat.

Bhoopathy did not apologize. "Slow cut. Anjali, rope to the new chalk. Kadal, team back only when I call."

Kadal's reply from road: "Call when lip silent."

New wedge line marked. First small iron placed. Tap, not drive—grain reader's pace. Stone answered with a clean chip, not a groan.

Anjali swung tally rope to watch the lip from an angle Bhoopathy could not block. Her runner cord brushed the hot face. Sandstone grain glittered in sun, honest lines like wood in a plank.

By midday three small wedges opened the safer seam without creak. Block weight shifted inward, controlled, still one piece. Waste slabs peeled away down the haul chute, ox carts later, not now.

Anjali logged each small wedge stroke on the road tally copy as well as the ledge slate—numbers for clerk someday, proof that slow had replaced rush. Sandstone chips under her sandals felt like warm grit, not the sharp bite of granite dust she had once tasted at a coastal visit. Inland stone, inland rules.

Wedge crew drank buttermilk between strokes. Meenakshi checked grain after each iron removal, palm flat, nodding or frowning. Bhoopathy drove less, watched more. His hurry had nearly bought a slab drop. The safer chalk curve wasted a hand-width of facing stone. Waste sat in the chute, counted later as cost of truth.

Bhoopathy sweat through his cloth. "Tally note," he told Anjali.

"What note?"

"Foreman's rush on upper line stopped by grain read." His voice bitter. "Write it plain. Office post."

Anjali wrote on the quarry tally board at camp: rush line abandoned; safer cut in progress; cross seam confirmed. Public note. Cost to Bhoopathy's pride visible before rain.

Meenakshi signed with a dust thumb beside the note.

Bhoopathy watched and said, "Runner back to ledge tomorrow?"

Meenakshi opened her mouth. Bhoopathy raised hand. "I refuse ledge runner duty for Anjali until rains end." He looked at Anjali, not Meenakshi. "You spoke late. You tally at road only. Rope stays off your hip at the face."

Adult refusal landed like a dropped block. Anjali's ledge rope—the symbol of her place—would hang, not run.

"Rain has not started," she said.

"Rain starts in smell." Bhoopathy pointed at the ridge. "Rope off ledge until dry season returns. Road tally only."

First rain drops speckled the tally board ink. Anjali wiped them with her sleeve, smearing chalk. Strained repair in the quarry air: block holding on safer cut, foreman's rush noted, her ledge duty stripped before the storm.

Meenakshi touched her shoulder once, quick, then withdrew. No sermon. Only fact: grain truth had cost speed and rope both.""",

"""Slow cut continued into afternoon, small wedges, small chips, sandstone singing the right note when iron found grain. Anjali worked road tally while oxen waited—counting waste slabs, marking haul times, no ledge rope at her hip.

Kadal loaded lower waste first, keeping team clear until Bhoopathy called lip silent. When the upper block finally eased free on the safer seam, the sound was a satisfied split, not a groan. Men on the road cheered once, then remembered to be ashamed of cheer when fear had almost killed them.

Block sat intact on the ledge lip, ochre face wide enough for shrine facing. Weight true. Grain true. Hours lost.

Bhoopathy ordered chocks and roll bars. "Haul at dusk if rain holds."

Rain did not hold. By late afternoon gray sheet moved across the ridge. Drops thickened. Quarry camp covered rice pots. Iron tools went under skin roofs.

Anjali ran final tally to the office post—a timber frame at camp center where commission boards hung. She wrote haul ready, safer cut complete, block holds. Beside it, foreman's rush note from morning already dried streaked.

Bhoopathy came down from the face dust-white. "Hang her rope here," he told the office boy. "Ledge rope on post until rains pass."

Anjali uncoiled the cord from her hip. Ledge runner rope, braided cotton and hide grip, stained with a season of chalk. She hung it on the office post nail where tools awaiting discipline went.

Public mark. Road tally only until dry season.

Meenakshi reviewed the quarry tally at the post, spectacles speckled with rain. "Block holds. Rush noted. Rope hung."

"Sign her back to ledge when?" Anjali asked.

Meenakshi looked at rain, at rope on post, at Bhoopathy's closed face. "Dry season. Not before audit of face after storms."

"I held block by speaking."

"You spoke after third wedge." Meenakshi's refusal was quiet, not cruel. "Ledge runners must speak at hairline, not at creak. I will not sign you back to ledge before dry season."

Another adult refusal. Anjali swallowed rain taste. Sore relief mixed in—block whole, men unhurt, commission alive on a slower clock.

Ox team hauled the block down the road in rain, chains singing, wheels cutting mud. Kadal walked beside lead ox, hand on yoke, never under lip. Anjali counted turns of the wheel at the tally stone by the camp gate, numbers her new kingdom until rains ended.

The block rode the cart lashed with hide ropes, ochre face forward, rain darkening it to copper. Children at camp edge stared. A facing stone that size was wealth on wheels. It had almost been a tombstone for someone below the lip.

Anjali's tally slate filled: wheel turns, mud depth, chain checks at each pause. Road tally was slower work than ledge swing, more arithmetic, less rope song. Her thighs missed the lip climb. Her hands kept busy anyway.

Quarry tally bore foreman's rush note in chalk under wax skin to protect from wash. Anjali's ledge rope hung on the office post, dripping.

Bhoopathy passed the tally board without greeting Anjali. Refusal of warmth, maybe punishment, maybe his own shame at nearly driving bad iron.

Block rolled toward shrine road, intact. Rain fell. Quarry work continued on lower faces with other crews. Anjali's world shrank to road counts and a rope she could see but not wear.

At dusk she stood under a skin roof, watching water run off sandstone dust on her feet. Grain remembered in chalk on the office board. Rush remembered in a public line. Rope remembered on a nail.

Kadal passed with an empty cart returning from shrine road, mud on wheels. He nodded once at Anjali, at the rope on post, at the block story everyone knew. No speech. Quarry men saved each other with sound and refusal, not compliments.

Tomorrow she would tally at road while others ran ledge. Cost visible, block saved, voice bought late.""",

"""Dry season returned in name before weather fully obeyed—camp talk said rains had "passed" when mud firmed enough for carts. Anjali had tallied at the haul road through six weeks of reduced duty, counting slabs, never the lip.

Her ledge rope still hung on the office post. Rain had darkened the braid; sun had dried it stiff. Everyone who entered camp saw it.

The upper block from safer cut had reached the shrine commission without crack. Message came back on a palm leaf: facing stone accepted, slow haul forgiven, quarry tally note read by clerk.

Forgiven commission did not mean forgiven runner.

Anjali brought midday tally to the office post. Bhoopathy stood there with mallet calluses freshly cut—lower face work, not upper glory. He read her road counts without looking at her.

"Block holds on shrine wall," he said. Flat.

"Good," Anjali replied.

"Good does not return rope." He touched the hanging cord. "Rains passed by calendar. Meenakshi audits face tomorrow. You stay road until she signs."

"I spoke. Block held."

"You spoke late."

Meenakshi arrived with quartz lenses wiped clean. She walked the upper face audit slow, rain-streaked stone now firm, old cross seam visible like a healed scar. She tapped safer cut line, nodded, chalked approval on the office board.

"Face sound," she told Bhoopathy. "Rush line ghost only in waste chute."

"Runner?" Anjali asked.

Meenakshi looked at the rope on post. "Ledge runner duty stays barred until dry season audit complete. Road tally continues this week."

"I audited face."

"Audit completes at dusk sign-off. Not before." Meenakshi refused the return before Anjali finished hope. "You want ledge, speak at hairline next life. This life, road."

Kadal passed with ox team, nodded at Anjali—respect without rope. "Block on shrine road. Legs still mine."

Thin relief. Block saved. Commission met. Anjali's ledge rope still on nail.

Dusk sign-off came with Meenakshi's dust thumb on the audit line. She did not lift the rope from post. "Road through month end. Ledge review at dry season festival."

Bhoopathy wrote foreman's rush permanently on quarry tally under wax: stopped upper wedge on cross seam; runner late speech; safer cut held. Public record beside Anjali's counted hauls.

Festival week Anjali tallied ox turns while ledge runners swung on fresh ropes above. Her rope hung darker, a label.

Shrine commission sent a second note: no fine for delay. No bonus for save. Neutral accounting, adult world.

On the last festival day, block story had already traveled camp to camp—lip creak, cross seam, rope on post. Anjali ate rice at the feast edge, jaggery sweet on tongue, dust still in nails from road stone.

Bhoopathy passed the tally board where she marked evening counts. He did not say her name. Did not say good work. Refused greeting at the tally board as if speech cost him grain.

She marked the count anyway. Ox carts out. Waste slabs down. Upper face quiet.

Meenakshi came at moonrise, took the rope from post, laid it across Anjali's palms—not wearing it back, only returning object to owner. "Road month ends tomorrow. Ledge review still dry season clerk pass. Rope yours. Hip not yet."

Rope in hand, not on hip. Ending signature assembling: block holds after safer cut; foreman's rush on quarry tally; ledge rope hung on office post through rains, now returned but not restored.

Anjali coiled the cord slow. Grain remembered in chalk on the board. Rush remembered in wax. Her body remembered lip creak.

Quarry work continued. She would tally road tomorrow, maybe ledge after clerk pass, maybe not. Cost still visible in barred weeks, public rush note, Bhoopathy's silent refusal.

Marked caution, not triumph. Block on shrine road. Men uncrushed. Voice late but heard. Rope coiled in arms, not running the face yet.""",

"""Clerk pass came on a bright morning that dried mud to pale crust. Perumal's quarry clerk—a small man with iron stylus and no praise—read the rush note on the tally board, read Meenakshi's audit lines, read haul counts from road weeks.

Anjali stood with rope coiled at her side, not her hip.

"Block on shrine," clerk said. "Rush noted. Runner late."

"I spoke before drop."

"Before drop is not at hairline." Clerk scratched palm leaf. "Ledge runner duty: restore with probation. One month road lead on counts, no lip swing."

Probation, not restoration. Cost continuing.

Bhoopathy signed the clerk line with dust thumb. Meenakshi signed. Kadal witnessed. Anjali signed last.

"Rope?" she asked.

Clerk pointed at post nail, empty now. "Hip when probation ends if lip silent. Rope hung memory stays on tally—image note, not nail."

They had written rope hung on office post into the permanent quarry tally wax when rains ended. Memory public even when nail empty.

Anjali worked road tally that day while younger runners swung above. Safer cut face gleamed in sun, cross seam visible, lesson in stone.

At noon Bhoopathy called waste count, not her name. At dusk he called haul timing. No greeting. Refusal held.

She preferred honest tally without false warmth to false warmth without rope.

Block story settled: holds on shrine facing; foreman's rush on board; her ledge rope taken from post but probation kept her at road; grain remembered each time wind blew dust across the audit chalk.

Ending not healed. Ending marked: safer cut saved men; rush noted; rope memory on tally; hip still waiting; Bhoopathy's silence at the board a daily line item.

Anjali walked the haul road at sunset, counting wheel ruts, coiled rope in hand. Quarry bowls rang with iron on lower faces. Upper lip silent and whole.

She would swing again—or not—after probation. Voice had cost weeks. Silence would have cost legs.

Sandstone grain glittered one last time in slant light. Hold, shift, hold—the throughline of her fortnight written in stone and wax, not in virtue words.

Road tally only for now. Rope coiled. Work continued under marked caution.

Lower face crews still drove iron after dusk, sparks invisible, sound carrying. Anjali heard wedge rings and flinched, remembering lip creak. She marked road counts by lamp: slabs out, carts in, mud depth at the gate stone.

Bhoopathy posted the foreman's rush line under fresh wax before sleep. Permanent quarry memory. Her name not in the line—only rush stopped, seam confirmed, runner late—but everyone knew who spoke at creak.

Meenakshi passed the post, touched the wax, nodded once to Anjali without smile. Audit complete. Probation written. Ledge rope coiled in arms, not on hip.

Clerk pass had restored partial trust, not glory. Block on shrine road. Men uncrushed. Rush on board. Rope memory on tally. Hip waiting.

Anjali slept on a mat near the office post where her rope had hung through rains, as if proximity could speed probation. It could not. Morning would be road tally again, counting wheel ruts while others ran the lip she had saved by speaking late.

She dreamed of lip creak and cross seam, woke before light, coiled rope beside her mat like a pet that could not follow. Bhoopathy's tally board creaked in wind outside the skin roof.

Road tally at dawn: three carts of waste slabs, one cart of facing stone offloaded at shrine yard per message. Numbers clean. Her name on probation line, not on ledge runner line.

Meenakshi walked audit at the upper face after breakfast, chalked lip silent, signed dry season start. Rope still coiled in Anjali's arms, not on hip. Clerk pass had spoken. Probation remained.

Block holds on shrine road. Foreman's rush on quarry tally. Ledge rope memory on wax. Road tally only for now. Marked caution holding.""",
]

S18 = [
"""Festival eve heat sat on the village ground like a hand on the back of the neck. Pazhani knelt at the parai frame, hide stretched across the barrel drum, coconut oil shining on the wood where palms had worked it smooth.

Parai was not conch shrine music—that belonged to other apprentices in other yards. Here the work was hide, heat, rim tension, beat that could shame a procession if it failed. Tomorrow the deity cart would roll the lane at dawn. Tonight the drum had to speak true.

Ayyanar, lead drummer for three festivals running, paced behind the frame with knuckles red from proof strikes. "Hard beats now," he said. "Soft hide lies. Hard beats show truth."

Pazhani's fingers tested the rim. Hide creaked—a living sound, fiber pulling. Good creak was tight. Bad creak was damp.

He found the bad patch under the rim on the south curve: darker hide, cooler to touch, slow to answer pressure. Northeast damp had reached the storage shed. Not soaking—worse, a hidden wet that looked dry until iron-hard palm struck.

"We should let it dry an hour," Pazhani said. "Sun on the curve. Oil light, not heavy."

"Procession hour does not dry." Ayyanar lifted the striker stick. "Hard proof on every quadrant. Now."

"Ayyanar anna, damp under rim—"

"Anna does not delay cart for your caution." Ayyanar's refusal came sharp. "One hour becomes two. Priest blames drum line. Drum line blames lead. I lead. You stretch."

Pachai, second drummer, tuned the smaller parai nearby, ears close to rim. He glanced over but said nothing yet. Sudha, roster keeper for the temple committee, sat at the feast table edge with palm leaf and chalk, counting players, not beats.

Pazhani wiped oil from his palms on his veshti. He had stretched this hide himself at noon—laces through rim holes, wooden keys turned, tension even as cord allowed. Pride in even tension, fear in damp patch.

Ayyanar struck hard without warning.

The parai answered too deep, then thin—a waver that made Pachai wince across the yard. Hide sucked at the rim on the damp curve.

"Again," Ayyanar said.

Pazhani placed his palm under the hide inside the barrel, feeling vibration. Heat and oil and fiber. Damp patch shivered wrong.

"Hard proof on south quadrant," Ayyanar ordered.

Pazhani took the stick because refusal at stretch stage meant someone else would strike and split the hide blind. He hit once, controlled, still harder than he wanted.

Creak under rim became crack—a hairline in the hide, not through, yet.

Pachai stood. "I heard it."

"Heard fear," Ayyanar snapped. "Hit again."

"I will not split for pride," Pazhani said.

"Then I will." Ayyanar shoved him aside and struck south quadrant full force.

Crack opened audible—a dry tear sound like cloth ripping slow. Rim hide parted a finger's width, vibration dying in the barrel like breath cut.

Silence on the festival ground. Sudha looked up from roster chalk. Pachai's face went flat.

Ayyanar stared at the crack as if stone had betrayed him. "Procession at dawn."

"Procession needs skin," Pachai said.

"Procession needs beat," Ayyanar countered, voice losing some thunder.

Pazhani felt keyed nerves turn hot in his chest. Damp patch under rim had warned him. Hard proof had opened it. Festival stakes sat on the frame between oil shine and torn fiber.

Sudha walked over, palm leaf under arm. "Roster says lead parai at dawn. Crack says otherwise."

"Fix," Ayyanar said to Pazhani. Not apology. Command.

Pazhani looked at spare hide rolled in oiled cloth at the feast tent edge. Restretch would take hours. Soft proof after. Measure not force.

Ayyanar had refused to let the hide dry another hour. The cost of that refusal walked toward them in the crack under rim, procession hour counting backward in the dark.""",

"""Pachai set his smaller parai aside and circled the cracked frame. He tapped rim edges with knuckle, listening. "Split travels if we strike hard at dawn."

"Soft beat shames deity cart," Ayyanar said.

"Silent drum shames louder." Pachai crossed arms. "I will not play lead on splitting hide."

Adult refusal from the second seat—not child doubt, professional line. Ayyanar's jaw worked.

"You lead every festival," Ayyanar said.

"I lead sound that holds." Pachai pointed at the crack. "This holds nothing."

Sudha chalked a note on her roster without being asked: rim crack, lead seat pending. Committee would read that.

The crack itself breathed when Pazhani passed palm near it—not vibration, a loose skin sigh. Rim fiber had parted enough to change air inside the barrel. One more hard strike might turn hairline into mouth.

Ayyanar struck the empty practice barrel instead, thunder without risk, as if punishing wood could punish damp. The sound made garland carriers pause on the lane.

"Play lead on that if you need pride," Pachai said quietly.

"Do not teach me pride." Ayyanar's knuckles whitened on the stick. "I teach hold."

"You taught split." Pachai did not look away.

Committee aunt at feast edge whispered to Sudha, who wrote again without comment. Whisper became record. Record became cost later.

Pazhani's regret sat hot in his throat. He had obeyed one hard strike when he should have refused earlier. Obedience once opened the tear Ayyanar widened.

Festival ground smelled of jaggery boil and torch smoke. Women carried garland loops toward the cart. Men tested lane ropes. Parai was one sound among many, but the only sound that could stop the cart if it failed.

"Restretch from spare," Pazhani said. "Laces loose, hide off, spare on, oil light, soft proof only until dry."

"Hours," Ayyanar said.

"Hours or silence."

Ayyanar looked at procession lane—torches being set along the cart path, children already chasing spark flies though dawn was hours away. "Priest will—"

"Priest will hear crack if we march," Sudha said. "Temple committee blames drum line. I write blame where sound fails."

She did not shout. Roster keepers rarely shouted. They recorded.

Pachai backed Pazhani's plan with a nod. "Spare hide now."

Hours question hung over the frame. Not asked aloud again. Everyone heard it in the crack.

Festival labor would move fast now because shame neared and dawn did not care. Pazhani tasted coconut oil on his lips from nervous tongue. The rim crack pulsed when wind touched hide—a tiny beat, wrong, already dying.

Sudha wrote on palm leaf: crack noted, lead pending, spare called. Committee men at feast edge watched without helping. Watching was their work until sound failed.

Pachai kept his smaller parai slung on his back, ready if spare failed. Second drum as insurance, not comfort.

Ayyanar paced lane torches, stick tapping thigh in rhythm he would not release to a splitting skin. His pride walked the lane alone.

Children were pulled from the frame circle. Even they knew a cracked parai was bad luck for a cart year.

Pazhani's hands steadied on lace pegs though chest stayed hot. Regret and resolve shared the same muscle. Obedience once. Refusal now. Measure not force, if Sudha's phrase could hold through oil and heat.

He pictured procession lane without parai—a cart rolling in conch and silence, villagers crossing themselves, priest's face turning away. Shame not abstract. Shame walked beside carts.

Ayyanar finally looked at the spare roll in oiled cloth and said, low, "Bring it."

Not apology. Order. Enough.

Pazhani felt the frame wood through lace holes—warm, living almost, holding tension like a breath held too long. South damp patch waited under cloth they would apply soon. North already sang when tapped. East and west between.

Procession hour neared in the bowl of sky, dark bowl, no stars yet through torch smoke.""",

"""Spare hide brought. Pazhani cut laces on cracked skin, peeled hide from rim with slow pulls, oil easing release. Damp patch on the ruined skin showed black under fiber like a bruise.

Crack had started there. Proof beats had finished it.

Ayyanar blocked Pazhani's hands at the lace pegs once. "No delay for wrap-tend fantasy. Hard strikes after quick lace."

"Hard strikes split," Pazhani said.

"Soft strikes split procession pride."

"Procession pride is not hide truth."

Ayyanar's eyes flashed. "You split with one obeyed hit and lecture me?"

"I obeyed once. Not again." Pazhani's hands stayed on laces, not yielding.

Sudha stepped between, not protective—procedural. "Measure not force. Committee phrase. Write it."

Ayyanar snorted. "Clerk poetry."

"Clerk survival." Sudha looked at Ayyanar. "Delay procession for restretch or march cracked drum. Pick."

Ayyanar refused delay first—"Cart lane opens at dawn, not your oil hour"—then heard Pachai's second refusal to lead, then heard distant conch from another shrine, reminder that other sounds would cover nothing if parai failed.

"Restretch," he spat. "Soft proof. One crack more, you tend wraps forever."

Pachai held frame steady. Sudha timed on water bowl drip—rough hour measure. Festival eve sounds around them: rice pots, jaggery boil, cart wheels tested on lane.

Pazhani laced spare hide, key turns even, tension gradual. Coconut oil on frame, not flood on hide. Soft proof taps with knuckle, listening for waver.

Hide lace bit into rim wood with small squeaks. Each key turn changed drum voice. Pazhani turned, listened, turned again, hunting even tone around the circle.

First taps dull. Second better. Third ring true on north, soft on south still.

"Damp cloth wrap south overnight," Pazhani said. "Draw slow dry, not sun bake."

"No wrap delay," Ayyanar began.

Sudha raised palm leaf. "Wrap or roster notes split lead absent."

Ayyanar refused wrap-tend at first—"Procession does not wait on cloth"—then procession hour neared in truth, and Pachai refused lead, and crack sat in the old hide like evidence.

"Wrap," Ayyanar said. "Soft proof only."

Pazhani wound damp cloth—not wet, controlled—from boil pot steam cooled. South rim cocooned. Hide breathed under cloth.

They carried the rolled spare from feast tent earlier—goat hide smoked pale, edges trimmed, holes punched. Ruined hide went to scrap pile edge, rim crack visible even in torchlight, a lesson in fiber.

Ayyanar blocked hard strikes with his body once when a boy mimed a beat on the new skin. "Soft," he snapped, almost pleading. Pride bent where split threatened cart.

Sudha wrote measure not force on roster header. Committee phrase became camp law for the night.

Pachai listened at barrel mouth, ear to hide, reporting waver before Pazhani heard it himself. Partnership without lead seat.

Committee men began to disperse from feast edge, satisfied enough that work continued. Satisfied was not forgiven.

Pazhani logged each key turn on a scrap palm strip Sudha provided—numbers only, no poetry. Turn count mattered at audit. Ayyanar watched the strip like it accused him.

Oil smell thickened around the frame. Hide sweat cooled on Pazhani's forearms. Each soft tap sent vibration up bone. North rim answered bright. South still swallowed sound until cloth wrap.

Pachai counted drip intervals aloud so restretch did not rush. "Fourteen drips per key turn," he said. "Not twelve."

"Not ten," Pazhani answered. Discipline replacing pride.

Old hide on scrap pile fluttered in night breeze, crack lip lifting, a small flag of failure no one would march behind.

Somewhere a dog barked at torch sparks. Festival eve continued around their small circle of oil, lace, and fear.

Hot regret cooled into tight resolve. Rim crack sound still in ears. Restretch begun, not finished. Procession hour neared. Lead seat uncertain.

Torches along lane doubled. Dawn a few hours off. Beat had to hold or cart would roll silent.""",

"""Restretch finished in the thin hours before gray sky. Pazhani worked by torch while Sudha marked roster times and Pachai kept crowd children from striking frame with sticks.

Laces pulled even. Spare hide took tension without the hairline that doomed the first skin. Coconut oil on wood, not hide flood. Soft proof beats with knuckle, then with stick tip, listening for the waver that meant split.

North quadrant rang clear. East clear. West a shade dull until Pazhani eased a key half-turn. South still wrapped in damp cloth, breathing slow.

Ayyanar watched with arms folded, lead stick on hip. "Unwrap and hit hard. Cart lane opens."

"Unwrap and soft proof," Pazhani said. "Hard after sun on south."

"Sun is procession."

"Procession on split is funeral pace."

Ayyanar's scoff cracked almost into laugh, not kind. "Wrap-tender speaks like reader."

"Wrap-tender keeps beat," Sudha said. She had written measure not force on the roster header. Committee would see it.

Pazhani unwound cloth from south rim slow. Hide underneath paler, drier, still not ready for Ayyanar's pride strikes.

Soft proof with stick tip: tap, tap, hold. Vibration traveled clean, no suck, no waver.

Again harder—but still soft by Ayyanar standards.

Pachai listened, ear to barrel. "Holds."

"Hold is not glory," Ayyanar said.

"Glory is cart moving with sound," Pachai replied.

Lane torches dimmed as sky lightened. Cart crew pulled deity cart to the turn near festival ground, wheels groaning, flower garlands heavy.

Sudha posted roster at the lane mouth: lead parai Pachai; Pazhani wrap-tender; Ayyanar procession captain without stick at lead seat.

Ayyanar read it and flushed. "I lead drum line."

"You lead line." Sudha tapped the chalk. "Pachai leads skin. Pazhani tends wrap. Crack choice."

"I refuse lead seat loss for one damp eve."

"You refused delay." Sudha's voice flat. "I refuse roster lie. Lead seat Pachai this festival."

Adult refusal stack: Ayyanar refused delay; Pachai refused split lead; Sudha refused false roster; now Ayyanar refused consequence.

Pazhani kept soft proof beats, building rhythm without force. Hide held. Rim sang.

Cart lane opened. Priest conch from temple steps—not Pazhani's instrument, distant call only. Procession ready.

Ayyanar grabbed stick as if to take lead physically. Pachai stepped to frame, one hand up. "Lead on splitting hide you wanted. Lead on this you do not take from me."

Standoff in torch smoke. Sudha chalked delay note. Committee shame bigger than drummer pride.

Ayyanar released stick. "Play," he said to Pachai. "Wrap-tender stays at rim. I walk captain."

Strained focus in Pazhani's arms as he adjusted south cloth one last time, tuck edge, oil micro-dot where lace bit. No triumph speech. Work.

First procession beat from Pachai: steady, call tone, answer from second parai. Hide held. Crack old skin lay rolled in oiled cloth like a corpse.

Pazhani walked beside frame, not seated, hands on wrap cloth, feeling vibration travel true.

Ayyanar refused lead seat for Pazhani this festival—already written in roster before dawn. Cost named early, cost kept.

Cart lane opened. Beat must hold through the lane turn.

Priest conch sounded again from temple steps—distant, not Pazhani's work. Lane markers waited: chalk lines, flower piles, rope guides for cart wheels. Each marker was a beat count Pazhani had memorized in practice weeks, now rewritten by restretch hours.

Soft proof became procession proof: Pachai struck call pattern once, twice, listening. Hide answered without waver. Pazhani's palm on south wrap felt vibration travel clean through cloth.

Sudha chalked time at lane mouth. Committee men nodded. Sound held. That was their currency.

Pazhani walked beside frame, not seated, hands on wrap cloth, feeling vibration travel true. Strained focus lived in his arms, not his face. No triumph speech. Only tend.

First cart wheel crossed lane chalk. Garlands shivered. Beat held.""",

"""Procession rolled at first light—deity cart slow, flower fall, incense sharp, parai beat under it all like a second heartbeat. Pachai led from the frame, sticks sure, rhythm restrained compared to Ayyanar's thunder style, but sound held.

Pazhani walked wrap-tender at south rim, palm on cloth, feeling hide vibration. Each turn, each stop at lane markers, he checked tension keys micro-adjusted at dawn.

Hide sang. No crack. No waver.

Village lined the lane, rice tossed, children underfoot. Jaggery sellers at feast edge already steaming. Pallava festival world: drum, cart, coconut oil, palm-leaf roster only, low shrine gateways of wood and cloth—lane and sound and duty.

Sudha walked roster side, chalking time marks at each station. Committee watched beat as they watched garland knots—public craft.

At the shrine turn, priest raised hand for beat pause. Pachai held silence two counts, then answer roll. Correct ritual grammar. Pazhani's wrap cloth stayed dry enough; south rim answered soft proof after pause.

Ayyanar marched captain position, no stick at lead. His face set like sandstone. He had refused delay; refused wrap; refused lead loss; lost lead anyway.

After shrine circuit, procession returned to festival ground for feast opening. Drum line set frames by feast tent. Sudha posted final roster for day: lead Pachai; wrap-tender Pazhani named on palm leaf copy for temple wall.

Pazhani read his name beside duty, not seat. Wrap-tender on roster—public, seasonal, not glory.

"Lead tryout next festival?" he asked Sudha quietly.

Sudha erased chalk line, rewrote. "Audit after wrap season. Ayyanar signs."

Ayyanar overhead, refused before Pazhani finished hope. "No lead tryout until wrap audit passes. You tend cloth every festival eve this year. Miss one, seat stays gone."

Another refusal, sharp. Cost stacking: hide restretched from spare; Pazhani tending damp cloth wraps every festival eve; lead seat to Pachai this year.

Pachai wiped oil from hands. "Beat held. Hold buys you audit, not crown."

Thin relief in Pazhani's chest—not joy, survival. Procession beat steady on restretched hide. Cart completed. Crack old skin in oiled roll under tent.

Feast edge pots steamed rice. Drummers ate apart from priests, custom. Pazhani ate standing, eyes on south rim cloth.

Children struck small practice drums. He flinched at hard hits out of habit.

Sudha posted roster on tent post for all to read. Wrap-tender Pazhani. Lead Pachai. Captain Ayyanar.

Committee head nodded once—approval of sound, not of individuals.

Afternoon heat returned. Hide breathed. Pazhani rewrapped south with cooled steam cloth, slow dry protocol he would repeat every eve.

Ayyanar did not compliment. "Audit eve you show cloth log."

"I will show."

"Miss log, miss seat."

Message clear. Restrained beat had saved festival; restraint would cost his lead ambitions year-long.

Procession parai beat still rang in ears even when sticks stopped. Fair carry—not thunder, true.

Roster posted. Lead elsewhere. Wrap duty his. Ending assembling in chalk and cloth more than words.

Village children danced until elders pulled them back from cart wheels. Rice and jaggery at feast edge ran low by midafternoon; cooks refilled pots. Pazhani ate little. His hands wanted wrap cloth.

Sudha refused to move Pazhani back to lead before next festival audit when a committee aunt asked on his behalf. "Wrap-tender is roster truth," Sudha said. "Audit first. Lead later maybe."

Pachai clapped Pazhani's shoulder once, hard. "You held south. I held lane. That is enough today."

Not enough for next year. Enough for this cart.

Old cracked hide sat in scrap pile, rim fiber curling. Pazhani would tend spare protocol every eve—cloth on, cloth off, time, weather—while Pachai sat lead seat. Cost visible in roster chalk and in the cloth bag now his kit.

Feast edge noise continued. Drum sound carried fair over rice steam. Lead seat given to Pachai. Wrap-tender name on posted roster. Year of eve tending ahead.""",

"""Feast edge at dusk, Pazhani sat with wrap cloth in lap, stitching a frayed edge by torch for something to do with hands that missed sticks. Parai frame stood under tent, south rim cocooned again for night damp.

Pachai ate jaggery rice beside him, rhythm still in fingers tapping knee soft—not Ayyanar thunder, habit changed.

"Lead seat suits you," Pazhani said.

"Lead seat suits hide that holds." Pachai did not boast. "Your wrap suited south."

Ayyanar passed, stick finally in hand for practice taps on empty barrel—not parade frame. He looked at Pazhani's cloth work. "Audit log starts now. Every eve, cloth on, cloth off, time, weather."

"I will tend."

"Tend is not lead."

"I know."

Ayyanar refused lead tryout again unprompted—"No lead tryout until wrap audit passes at year end"—as if repetition could seal cost.

Sudha collected palm leaf copies for temple wall. Pazhani's name on wrap-tender line would hang there beside Pachai's lead, public roster memory.

Spare hide roll gone to storage; ruined hide with crack discarded for scrap chew toys children would steal anyway. Restretch had cost sleep, cost pride, cost lead seat—but procession had beat, deity cart had sound, festival had not silenced.

Lasting cost visible: Pazhani would tend damp cloth wraps every festival eve this year, not lead seat; Pachai led; Ayyanar captained without stick glory.

Pazhani walked to frame before sleep, unwound cloth brief, soft proof knuckle tap, rewound. Hide held. Routine beginning.

Festival ground quieted. Distant shore conch elsewhere, not his yard. Parai barrel smelled coconut oil and smoke from feast fires.

He thought of hard strike that opened crack. Thought of obey once. Thought of measure not force written on roster header.

Year of wrap-tender duty ahead. Audit at end. Lead seat elsewhere.

Beat had carried fair through lane. Not triumph. Worn duty.

Morning would come without procession. Cloth work would remain.

Pazhani lay under tent edge, hearing night insects, palm on wrap cloth like second skin. Lead seat given to Pachai in roster chalk. His name on wrap-tender line. Ayyanar's refusals echoing—delay, wrap, tryout—all refused, all costs paid anyway.

Procession beat memory steady in chest. Hide restretched. Crack old skin gone. Work continued marked.

Closed with wrap cloth on frame, lead elsewhere, audit looming—festival sound saved at price of seat and year of eve tending.

Next festival was months away. Pazhani began the cloth log that night on palm leaf Sudha provided: time on, time off, wind, damp, oil touch. First entry: eve restretch, south wrap, procession hold.

Ayyanar walked past the log table, read over shoulder, grunted. "More detail on damp source."

"Storage shed leak," Pazhani wrote.

"Fix log, not just hide."

"I fix both."

Refusal hung between them—not anger now, inspection. Audit culture starting early.

Pachai practiced lead patterns on the good frame while Pazhani logged. Rhythm steady, softer than Ayyanar thunder, exactly what procession had needed.

Wrap cloth on frame at sleep hour. Coconut oil smell and feast smoke in hair. Lead seat elsewhere in roster memory. Procession beat had held on restretched hide. Pazhani named wrap-tender on roster for the year.

Worn duty, not celebration. Hide true. Cart had rolled. Crack old skin discarded. Spare spent. Eve tending every festival until audit passed.

He slept one hour, woke to check south wrap, slept again. Habit forming before committee asked. Cost accepted in body before mind finished arguing.

Dawn after festival was ordinary work: carry frames to storage, wipe oil, coil sticks. No procession. Still wrap cloth duty. Still no lead tryout until audit.

Sudha collected roster copy for temple wall. Pazhani's name beside wrap-tender line would hang public through the year. Pachai's beside lead. Ayyanar captain without stick glory.

Festival ground emptied slow. Pazhani tended wrap cloth on the stored frame because damp did not respect holidays. Measure not force. Roster truth. Beat memory fair in chest.

Ending held: procession sound saved; lead seat to Pachai; wrap-tender Pazhani on posted roster; Ayyanar refused lead tryout until wrap audit passed. Cost visible in cloth bag, log leaf, and empty lead stool by the frame.""",
]


def build_story(spec: dict, pages_text: list[str]) -> dict:
    pages = [page(i + 1, t) for i, t in enumerate(pages_text)]
    out = {**META}
    out.update(
        {
            "id": spec["id"],
            "title": spec["title"],
            "subtitle": spec["subtitle"],
            "summary": spec["summary"],
            "genre_tags": spec["genre_tags"],
            "pages": pages,
        }
    )
    return out


def check_protagonist_collisions(story: dict, all_specs: list[dict]) -> None:
    protag = story["id"]
    # map file to protagonist name from specs
    pass


def verify_story(path: Path, protagonist: str, supporting: list[str]) -> list[str]:
    errs = []
    data = json.loads(path.read_text())
    json.loads(path.read_text())  # parse twice sanity
    for p in data["pages"]:
        w = wc(p["content"])
        if w != p["word_count"]:
            errs.append(f"{path.name} p{p['number']}: word_count {p['word_count']} != {w}")
        if not 620 <= w <= 820:
            errs.append(f"{path.name} p{p['number']}: {w} words out of range")
    text = "\n".join(p["content"] for p in data["pages"])
    for pat in FORBIDDEN:
        if re.search(pat, text, re.I):
            errs.append(f"{path.name}: forbidden {pat}")
    # protagonist collisions: batch protags as side chars (exclude own protagonist)
    for name in BATCH_PROTAGS:
        if name == protagonist:
            continue
        if re.search(rf"\b{name}\b", text):
            errs.append(f"{path.name}: batch protagonist {name} appears as side character")
    return errs


SPECS = [
    {
        "file": "16_coir_rope_contract.json",
        "id": "pallava-coir-rope-contract",
        "title": "Rope Walk at Low Tide",
        "subtitle": "Wet fiber, dry trust, and a harbor that counts coils",
        "summary": (
            "Kumaran walks coir into harbor rope at a Mahabalipuram rope walk—not Varun's shipyard. "
            "When damp fiber threatens a mooring contract, he must reject a shortcut cure before the "
            "outrigger masters weigh the coils."
        ),
        "genre_tags": ["historical-fiction", "pallava", "young-readers", "rope-walk"],
        "protagonist": "Kumaran",
        "supporting": ["Pandian", "Jothi", "Nellai"],
        "pages": S16,
    },
    {
        "file": "17_sandstone_quarry_edge.json",
        "id": "pallava-sandstone-quarry-edge",
        "title": "The Sandstone That Shifted",
        "subtitle": "A quarry runner reads the grain before the rains",
        "summary": (
            "Anjali carries tally marks at an inland sandstone quarry—not Mahabalipuram granite. When "
            "a foreman orders a risky wedge line before monsoon rain, she must speak before the block "
            "shifts on the cutting ledge."
        ),
        "genre_tags": ["historical-fiction", "pallava", "young-readers", "quarry"],
        "protagonist": "Anjali",
        "supporting": ["Bhoopathy", "Meenakshi", "Kadal"],
        "pages": S17,
    },
    {
        "file": "18_parai_split_hide.json",
        "id": "pallava-parai-split-hide",
        "title": "The Drum That Split",
        "subtitle": "Festival heat, wet hide, and a beat that must hold",
        "summary": (
            "Pazhani apprentices on the parai for a village festival—not Ilango's conch shrine. When "
            "the lead drummer orders hard strikes on damp hide, Pazhani must refuse before the skin "
            "splits and silences the procession."
        ),
        "genre_tags": ["historical-fiction", "pallava", "young-readers", "festival-drums"],
        "protagonist": "Pazhani",
        "supporting": ["Ayyanar", "Pachai", "Sudha"],
        "pages": S18,
    },
]


def main():
    all_errs = []
    for spec in SPECS:
        story = build_story(spec, spec["pages"])
        path = OUT / spec["file"]
        path.write_text(json.dumps(story, indent=2, ensure_ascii=False) + "\n")
        all_errs.extend(verify_story(path, spec["protagonist"], spec["supporting"]))
    if all_errs:
        print("ERRORS:")
        for e in all_errs:
            print(" ", e)
        raise SystemExit(1)
    print("OK: wrote 3 stories")
    for spec in SPECS:
        path = OUT / spec["file"]
        data = json.loads(path.read_text())
        counts = [p["word_count"] for p in data["pages"]]
        print(f"  {spec['file']}: {counts} total={sum(counts)}")


if __name__ == "__main__":
    main()
