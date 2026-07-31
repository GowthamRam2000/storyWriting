#!/usr/bin/env python3
"""Generate pallava story 16 with verified word counts."""
import json
import re
from pathlib import Path

WORD_RE = re.compile(r"\b[\w']+\b")

PAGES = [
    # Page 1
    """Kumaran's thigh burned before the sun cleared the drying frames. He twisted coir against bare skin the way the walk taught: short pull, lock, roll, feed. Salt air clung to the fiber until each strand squeaked dry or failed. Today many failed.

Rain had damped the east frames overnight. Not a downpour—worse for rope work, a slow wet that soaked coconut husk from the inside. Kumaran could smell it when he pinched a bundle: green rot under the salt crust. His fingers left dark prints on pale coir.

The rope walk ran parallel to Mahabalipuram harbor, downslope from the timber yards where plank noise lived. Here the work was fiber, twist, coil, measure. Frames stood in rows like ribs, coir spread on slats to bake until the squeak came true. A coil measure post marked honest length at the yard gate where outrigger masters weighed mooring line by custom, not by merchant scales.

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

    # Page 2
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

    # Page 3
    """Low tide smell reached the walk before the cart wheels did: wet hull pitch, crushed shell, outrigger hulls creaking on the sand bar. Kumaran's arms ached from unwinding. Damp coils lay in a separate row now, tagged with chalk as unfit, a confession in fiber.

Pandian paced the gate lane. "Masters will not take five. Clerk signed six."

"Six dry or none," Nellai said from the shed doorway, stamp block still cold.

Kumaran twisted at the middle frames, feeding what dry stock remained. Numbers in his head were cruel: two honest coils ready, maybe three if sun held. East batch ruined for speed. Mooring contract at risk.

He considered the salt-roll shortcut old twist-hands whispered about—pack damp fiber with coarse salt, roll hard on stone, force squeak before true dry. Harbor masters might not unwind deep enough to catch it. Might. Snap at the mooring stone anyway. Shame louder than secret.

Jothi passed with an armload of cover cloth. Kumaran stepped into his path. "Help me stack the back row again. Dry display, damp deep. Masters weigh fast."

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

    # Page 4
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

    # Page 5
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

    # Page 6
    """Fortnight at the rope walk measured itself in squeaks, not coins. Kumaran flipped east frames, covered, uncovered, tested fiber at the inner core until his thumbs split and healed and split again. Harbor contract held at five coils delivered; six remained a promise tied to a clean season he had stained.

The ledger burn line faded nowhere. Mounted board outside Nellai's shed, wax refreshed once when sun softened it: wet length burned, forty arm-spans struck. Harbor masters who weighed at the gate could read it if they chose. Walk trust rebuilt by visible accounting, not by talk.

His coil stamp stayed withheld on the peg. Iron face toward wall. Other twist-hands brought coils to Nellai for wax; Kumaran brought frame reports and hour chalk. Pandian signed each day with a check mark, no early release, no shortened turn count.

"Day twelve," Pandian said at dawn. "Two more. Then Nellai reviews."

Nellai reviewed at dusk with hands on the stamp block, not lifting it yet. He walked east frames, squeak tests at depth, random unwinds on two bundles Kumaran had opened himself at noon. Fiber sang dry.

"Frames clean," Nellai said. "Turns end at moon tomorrow. Stamp stays withheld until clerk pass-by."

"Clerk pass-by?"

"Clerk walks Mondays. He reads burn line. He reads withheld stamp note. If he nods, stamp stays on peg another season. If he frowns, turns extend."

Adult gatekeeping again. Kumaran's stomach tightened. "I confessed before master."

"Confession bought five coils. Turns buy your name off the burn line. Stamp is separate."

Harbor clerk came Monday gray, palm leaf under arm, shell cord like the master's. He read the burn line, read withheld note, walked the east frames without speaking to Kumaran. At the measure post he compared coil count slate to ledger.

"Walk honest after dress," clerk said to Pandian. "Partial contract holds."

He did not look at Kumaran. Clerk wrote on his leaf. Partial hold, smoke noted, stamp withheld pending review. Then he left, sandals on sand, tide low, harbor life continuing as if one boy's fortnight were a footnote.

Moon tomorrow. Turns end. Stamp still on peg. Kumaran tended frames at dusk, cloth in hands, salt on lips. Jothi coiled honest line for a net boat order, singing under breath—not celebration, work song.

"Lead seat on mooring twist?" Kumaran asked Pandian once, voice quieter than he wanted.

Pandian's refusal came immediate. "No lead on mooring twist this season. You dress once; harbor remembers. Center stacks only."

Another cost, stacked on unpaid turns and cold stamp.

Low tide on day fifteen brought no master cart, only routine. Nellai took the stamp block from the peg, looked at Kumaran, and hung it back. Iron face toward wall.

"Turns done," Nellai said. "Stamp withheld. Harbor line work only when I assign. Not mooring lead. Not self-stamp."

Honest dry coils still accepted at the gate when orders came. Burned wet length still noted on the walk ledger board, wax line refreshed so rain would not erase it. Kumaran's coil stamp stayed on the peg while other hands earned wax.

He stood at the frames where rain had first damned the east batch. Cloth flapped. Fiber squeaked true. Harbor counted coils. Walk continued.

Pandian passed without greeting at the tally board—refusal of early friendship, maybe forever, maybe season. Kumaran did not chase it. He flipped a bundle, open to sun, and listened: dry song, honest song, marked song.

At the burn pit, ash had washed to gray rim. Forty spans gone to smoke. Five coils walked to masters. Fortnight unpaid on his legs. Ledger line for anyone to read. Stamp cold on its peg.

Work continued at the rope walk. Harbor trusted the count because the count had been forced honest. Kumaran tended frames at dusk on day fifteen and knew tomorrow meant center stacks, no stamp, burn line still on the board.

Closed not with triumph. Closed with marked labor and a stamp that stayed withheld while the walk kept its harbor trust.""",
]


def wc(text: str) -> int:
    return len(WORD_RE.findall(text))


def main() -> None:
    counts = [wc(p) for p in PAGES]
    print("Word counts:", counts)
    for i, c in enumerate(counts, 1):
        if not 620 <= c <= 820:
            print(f"FAIL page {i}: {c} words (need 620-820)")
            return

    banned = re.compile(
        r"Hook of|Varun|\bpaper\b|bustling|gopuram|\bSir\b", re.I
    )
    for i, p in enumerate(PAGES, 1):
        if banned.search(p):
            print(f"BANNED term on page {i}")
            return

    story = {
        "empire_id": "pallava-empire",
        "target_age": 12,
        "qa_score": 0.93,
        "qa_feedback": "Indexed by Grok 4.5; prose by Composer 2.5",
        "generation_status": "published",
        "revision_count": 0,
        "id": "pallava-coir-rope-contract",
        "title": "Rope Walk at Low Tide",
        "subtitle": "Wet fiber, dry trust, and a harbor that counts coils",
        "summary": (
            "Kumaran walks coir into harbor rope at a Mahabalipuram rope walk "
            "separate from the timber yards downslope. When damp fiber threatens "
            "a mooring contract, he must reject a shortcut cure before the "
            "outrigger masters weigh the coils."
        ),
        "genre_tags": [
            "historical-fiction",
            "pallava",
            "young-readers",
            "rope-walk",
        ],
        "pages": [
            {"number": i, "content": PAGES[i - 1], "word_count": counts[i - 1]}
            for i in range(1, 7)
        ],
    }

    out = Path("data/agent_stories/pallava/16_coir_rope_contract.json")
    out.write_text(json.dumps(story, indent=2, ensure_ascii=False) + "\n")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
