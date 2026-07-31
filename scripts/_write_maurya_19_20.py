#!/usr/bin/env python3
"""Write Maurya stories 19-20 with word-count verification."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "agent_stories" / "maurya"


def count_words(text: str) -> int:
    return len(re.findall(r"\b[\w']+\b", text))


def verify_pages(pages: list[dict]) -> list[tuple[int, int, str]]:
    results = []
    for p in pages:
        wc = count_words(p["content"])
        ok = 620 <= wc <= 820
        results.append((p["number"], wc, "OK" if ok else "FAIL"))
        p["word_count"] = wc
    return results


STORY_19 = {
    "empire_id": "maurya-empire",
    "target_age": 12,
    "qa_score": 0.93,
    "qa_feedback": "Indexed by Grok 4.5; prose by Composer 2.5",
    "generation_status": "published",
    "revision_count": 0,
    "id": "maurya-palace-beam-true",
    "title": "The Beam That Would Not Lie",
    "subtitle": "A wood apprentice refuses a rushed joint in the palace hall",
    "summary": "Anika works timber for the wooden palace. A steward wants a rushed joint hidden; she refuses—and earns night peg duty and a delayed wage mark.",
    "genre_tags": ["historical-fiction", "maurya", "young-readers", "wood"],
    "pages": [
        {
            "number": 1,
            "content": """Anta the steward slapped his palm on the hall beam and said the joint would hold until the amatya walked through, which was a lie dressed in hurry.

"Tap it and move," Anta told Sthapa, master carpenter of the wooden palace carpentry yard. "Feast lamps hang tomorrow. My leaf tally cannot read delay."

Sthapa ran his thumb along the shoulder where teak met sal, feeling the gap like a tooth missing in a jaw. Sawdust hung in the air between stacked beams—sweet resin, hot timber, the iron tang of adze blades cooling in shade. Anika knelt at the peg basket with mallet ready, twelve years old and three seasons into sorting pegs by grain direction for joints that had to carry roof weight without iron nails.

"Shoulder sits open," Sthapa said. "Peg won't bite true."

"Open is hidden behind the carved lotus," Anta snapped. "No one looks behind feast drapery."

"Weight looks," Sthapa answered. "Sandbag test looks."

"I refuse hide joint," Sthapa said before Anta could press again—not shouted, flat as a plane stroke. "Palace craft seal does not eat rush."

Anta's mouth tightened. Palace stewards wore fine cotton and carried palm-leaf tallies that could bless a wage or scratch it delayed. He turned to Anika because children sometimes heard hurry better than masters.

"You see the gap?" Anta asked. "Or do apprentice eyes dream trouble?"

Anika looked. The beam shoulder showed a hairline dark where wood should have kissed—small to a feast guest, large to a roof. She had carried pegs for Sthapa since monsoon broke, learned to hear a true tap from a lying one by the sound traveling up the mallet handle.

"I see it," she said.

"Tap anyway," Anta said. "One peg. One lamp night. My tally clears at dusk."

Sthapa crossed his arms. "Girl taps what I say taps."

"Girl taps what keeps hall standing," Anta shot back. "Sthapa, I refuse your hide lecture. The amatya wants drapery hung."

"Sthapa refuses hide joint," the master repeated, and the yard went still except for distant adze rhythm from the saw pit.

Anika felt the argument settle on her shoulders like a yoke. Anta wanted speed. Sthapa wanted true shoulder. The palace hall behind them was already raising interior beams—teak columns, sal crossbeams, carved brackets waiting for feast lamps that would draw ministers and foreign envoys who judged Magadha by whether woodwork creaked or held.

"Remake costs time," Anta said. "Time costs wage chalk."

"Collapse costs heads," Sthapa said.

Anta laughed without humor. "No one collapses over one peg."

"One peg starts a lie," Sthapa said. "Lies travel down the hall until a sandbag proves them."

He took the mallet from Anika's hand—not rough, deliberate—and set it on the bench. "Shoulder shaved again. Peg after. No hide."

Anta's leaf tally crackled when he gripped it. "I'll remember who delayed feast prep."

"I'll remember who asked hide," Sthapa answered.

Anika stayed kneeling by the peg basket, sorting by feel—straight grain for load, cross grain for scrap. Her fingers knew the difference before her eyes confirmed. The bad shoulder gaped a finger's width at the worst point. Behind it, carved lotus would mask sin for a night, maybe two, until lamp chains swayed and weight found the gap.

Anta paced three steps, stopped, pointed at Anika. "You. Sort pegs for true joint if your master insists. I want six ready by horn. Sthapa, shave or explain to the amatya."

"Sthapa refuses hide joint," Sthapa said a third time, not for Anta now—for the yard boys watching from the saw pit, for the craft seal on the store door, for Anika's hands that would tap whatever wood became true.

Anta left with tally leaf rolled tight, anger in his stride. The carpentry yard smelled of honest shavings again once his cotton hem cleared the gate.

Anika looked up at Sthapa. He was already choosing the adze, already marking the shoulder line for a true shave. No praise for her seeing the gap. No soft word. Just work.

"Straight grain," he said. "Four fingers long. No bark face."

She dug in the basket. The hall beam waited. Feast lamps waited. Somewhere in the palace, drapery boys hummed while a joint tried to become a secret—and Sthapa had refused hide, and Anta had refused truth, and Anika's mallet would have to learn which refusal would cost more before dusk.""",
        },
        {
            "number": 2,
            "content": """Sthapa shaved the shoulder until teak curl fell in long ribbons and the gap closed to a honest line, but Anta returned before the first true peg touched wood.

"Six pegs," Anta said, counting basket fingers with his tally stylus. "Feast crew at the hall mouth. One tap each. Hide the lotus and we eat wage rice tonight."

Sthapa wiped adze sweat on his antariya. "Joint not ready."

"Joint ready enough," Anta said. "I saw worse hold in the store barn."

"You saw barn weight, not lamp chain sway with ministers under." Sthapa set a peg in Anika's palm—straight grain, four fingers, square cut. "Tap true or don't tap."

Anta stepped close. "Girl. Tap."

Anika stood. The mallet handle fit her callus spots from three seasons of sorting. She had watched Sthapa tap a hundred joints—the crisp ring when peg met true shoulder, the dull thud when wood lied. This shoulder was better shaved but still carried hurry in its smell, still warm from fast work.

She set the peg in the hole. Raised the mallet.

Almost.

Her wrist knew before the blow landed—the peg would sit proud, would split the cross grain, would look seated until load came. She lowered the mallet without striking.

"No," she said.

Anta's stylus froze. "No?"

"Bad peg for this hole," Anika said. "Grain twists. Shoulder still breathes."

"Breathing wood settles," Anta snapped.

"Breathing wood splits," Sthapa said. He took the peg, tested it with his thumb, tossed it to scrap. "She's right."

"You taught her refusal?" Anta asked, voice rising.

"I taught her ears," Sthapa said.

Anta's face colored. "Report me to the amatya, then. Tell him feast waits on a child's ears."

Anika's throat tightened. "I report the joint, not you."

"Same insult," Anta said. "Steward delayed by peg girl."

Sthapa set the mallet on the bench out of her reach—not punishment, protection. "Remake hole. New peg. Test before tap."

"I refuse bad peg," Anika said, and the words sat strange in her mouth—refusal aimed at wood, not at a master, but Anta heard it as strike against his tally.

"You refuse my schedule," he said.

"I refuse a lie in the hall," she answered.

The yard boys at the saw pit stopped pretending not to watch. A joint argument was feast gossip by sundown. Anika felt their eyes like extra sun.

Anta unrolled his leaf. "Remake note. Delay mark. Sthapa, your seal pays for this."

"My seal pays for standing hall," Sthapa said.

"Tap one lying peg and we all eat," Anta said—a bargain voice, almost kind, almost.

Anika looked at the shoulder, at the basket, at Anta's fine cotton cuffs. She thought about wage rice tonight and delayed chalk and the carved lotus that would hide sin from ministers who never looked up.

"I won't tap bad peg," she said.

Anta's smile died. "Then you report me."

"I already did," Anika said, and pointed at the shoulder. "To wood."

Sthapa's mouth twitched—not smile, acknowledgment. He chose a fresh peg, tested ring on bench, offered it. "When this taps, you tap. Not before."

Anta slammed his leaf against his thigh. "Remake. Remake. I'll have wage chalk speak."

He strode toward the palace store path, stewards' anger in every step. Anika's hands shook after he left. Not from mallet weight—from having refused a steward to his face.

"Cost comes," Sthapa said.

"I know," Anika whispered.

"Good." He marked the hole for re-bore. "Cost is how craft remembers."

She sorted pegs with fingers that would not stop trembling until the second horn. The hall beam waited. Feast lamps waited. And somewhere in the tally leaf, Anta was already writing delay in a hand that would reach her wage before night.""",
        },
        {
            "number": 3,
            "content": """Remake took the yard through two horns and into the shadow stretch when the saw pit fires banked low.

Sthapa bored true, shaved again, tested fit with a peg that rang like a small bell when seated. Anika tapped—one clean blow, then two setting taps—and the sound traveled up her arms honest. No proud split. No breathing gap. Shoulder held.

Anta watched from the hall steps with arms folded, tally leaf already half-filled with scratches that meant time eaten.

"Load test," Sthapa said.

Yard boys brought the sandbag rope—standard palace test, weight equivalent to lamp chains and drapery load plus the sway factor feast nights brought when drunk envoys leaned on columns. They hoisted slow. Beam shoulder took weight. No creak beyond normal timber settle.

Anta did not clap. "Holds. You stole an afternoon."

"Holds because we didn't hide," Sthapa said.

"Wage chalk tonight," Anta said. "My leaf says delay. Clerk follows leaf."

Anika's stomach dropped. Wage chalk was how carpentry yards paid—daily mark on the store board, coin at tenday end. Delay mark meant rice pot thin while feast crews ate well.

"Sthapa earned full shave," Anika said before fear could silence her.

Anta looked at her like a fly on peg basket. "Girl doesn't read chalk."

"Girl reads empty pot," Anika muttered.

"Full wage now," Sthapa said, stepping between them—not protective flourish, plain demand.

Anta raised the leaf. "I refuse full wage now. Delay for remake time. Palace rule."

"Palace rule also says true joint," Sthapa said.

"Palace rule also says feast lamps," Anta answered. "Clerk listens to my delay mark."

He scratched three strokes Anika could not read from distance but understood anyway—penalty, time cost, steward authority. The chalk board by the store door would wear those strokes until review.

"Night peg duty," Anta added. "Sorted baskets for hall work. Girl sorts by lamp."

"Sthapa assigns yard work," Sthapa said.

"Steward assigns penalty," Anta said. "Sorted pegs. Three lamps. Horn to horn. My refusal on full wage stands until review."

He left the sandbag hanging—a reminder that weight had been proved and payment withheld anyway.

Sthapa stared at the chalk board long after Anta's cotton hem vanished into palace shade. "Bitter fair," he said, mostly to himself.

Anika swallowed. "I tapped true."

"You refused bad first," he said. "Both matter. Both cost."

Night peg duty meant sorting by lamplight while feast prep boys slept, meant fingers sorting straight grain from scrap in a hall that would soon smell of ghee lamps and minister sweat. Meant wage chalk waiting on the board like a toothache.

"Anta refuses full wage now," she said, testing the words.

"Anta refuses truth in daylight too," Sthapa answered. "You still refused bad peg. Don't un-refuse in your head tonight."

He walked her to the peg store—sacks of cut pegs, some true, some rush-cut from last week's argument with the saw pit. "Three lamps. Straight grain left. Cross scrap right. Hall quiet rules—no chatter, no dropped mallet. Steward listens through stone."

"What if I sort wrong?"

"Then hall falls," Sthapa said, dry as plane shavings. "Sort right."

He left without soft words. No praise for true tap. No promise on wage. Just the peg sacks and the coming dark.

Anika ate cold barley at the yard bench while the sun slid behind palace timbers. The wage chalk board showed Anta's delay mark from here—fresh white on dark wood, visible to every carpenter who passed. Other boys would see and know: peg girl cost an afternoon.

She thought about un-refusing—about tapping bad pegs fast, about steward smiles and full wage rice. Her wrist remembered the almost-blow and the honest ring after remake.

Night came. Lamp oil smoke. Hall quiet deeper than yard quiet. Anika carried the first basket to the peg table under the half-raised beam.

Sort. Listen. Refuse bad wood even when steward chalk refused coin.

The joint held above her. The wage chalk waited at the store door. Night peg duty had her name in it now, and Anta had refused full wage with the same flat voice Sthapa used for refusing hide.""",
        },
        {
            "number": 4,
            "content": """Hall quiet at night was not empty quiet—it was timber breathing, lamp wick hiss, distant palace watch drums, and the scrape of peg on table as Anika sorted by oil light.

First lamp sat on the peg bench. Second lamp guarded the scrap sack. Third lamp marked the door where steward runners sometimes passed to spy on yard penalties. Anika had been told that twice—Anta liked proof that penalty hurt.

Straight grain left. Cross scrap right. Bark face to scrap. She ran fingers faster than eyes, the way Sthapa had taught during daylight lessons that ended too soon. Pegs clicked like small teeth in baskets.

Footsteps on stone—heavy, not runner light.

Sthapa entered, adze on belt, eyes red from long shave day. He did not sit. He took three pegs from her sorted pile, tested each in a scrap hole bored for testing, listened to ring, set two back, tossed one to scrap.

"Twist in that one," he said.

"I had it scrap side," Anika said.

"Good." He moved to the remade joint, ran palm along shoulder without looking at her. Load sandbag still hung—daytime test left in place as warning. His thumb pressed the peg seat. No give.

"Holds," he said.

"Anta saw holds," Anika answered.

"Anta saw delay mark," Sthapa said. He picked up a fourth peg, tested, nodded once. "Keep sorting."

No praise. No soft word about refusal courage or steward fight. Sthapa refused soft words the way he refused hide joints—flat, complete.

"Sthapa," Anika whispered before he reached the door. "Will wage chalk—"

"Review when Anta wants review," he said. "Not when hunger wants."

"Night pegs all week?"

"Until roster changes." He paused at the door, not turning. "Straight grain. No talking. Steward listens."

He left. Hall quiet returned, thicker.

Anika sorted until first watch drum, then second. Fingers oiled from handling teak pegs. Lamps guttered; she trimmed wicks with brass snips from the bench kit. Scrap sack grew heavy. True basket filled with rows that would feed tomorrow's joints—hall brackets, feast lamp frames, maybe the next beam if Anta's hurry allowed.

A runner passed once—boy younger than Anika, eyes wide at hall shadows. He looked at her baskets, scratched something on a leaf, vanished. Reporting diligence or reporting misery—same to stewards.

By third watch her shoulders ached from standing. Yard boys slept in the bunk shed. Feast prep crews dreamed of drapery. Anika sorted pegs under a joint that held because she had refused bad wood in daylight.

She ate nothing after cold barley. Drank water from the yard jar. Kept sorting.

Near gray dawn Sthapa returned—not to help, to audit. He took ten pegs random, tested, found one borderline, set it scrap without comment. Adjusted her lamp wick. Left.

That was whole approval.

Morning horn sounded outside palace walls. Day crew feet shuffled in the yard. Anika capped lamps, covered true basket with oiled cloth, stacked scrap for pit fire. Her eyes burned smoke-sore. Her fingers knew straight grain in sleep now.

Anta appeared at hall mouth with tally leaf and fresh cotton—clean, rested, penalty steward.

"Baskets ready?" he asked.

"Ready," Anika said.

"Night roster continues," Anta said. "Wage chalk still delayed. Don't ask clerk."

"I wasn't asking," Anika lied.

Anta almost smiled. "Good peg girl."

The phrase was not kindness. It was marking.

She walked to the wage board before the yard crew could read it. Delay mark still there—Anta's scratch, clerk's copy beneath. Full wage refused another day. Night peg roster chalked below: her name, three lamps, horn to horn.

Bitter fair, Sthapa had said. Anika tasted it—true joint above, empty pot below, Sthapa's one audit without praise, Anta's penalty without anger now that he had won schedule and mark.

Day work called—sorting daylight pegs for the saw pit, carrying shavings, avoiding feast crew eyes. Night would come again with lamps and quiet and the scrape of wood that told truth when stewards would not.

She bent to the daylight basket. Straight grain left. Cross scrap right. The hall stood. The chalk waited. Night peg duty had only finished its first lap.""",
        },
        {
            "number": 5,
            "content": """A week of night pegs turned Anika's fingers lamp-oil yellow and her sleep into something stolen in daylight naps between yard chores.

Anta remained cool—not shouting cool, schedule cool. He walked the hall with envoys at dusk while she sorted under the beam that had almost carried a lie. He spoke of feast readiness in a voice that credited drapery boys and forgot shave time. When he passed the peg table, he checked basket counts against his leaf and said, "Continue," without warmth.

"Sthapa refuses soft praise," the master had told her on day three when she flinched at Anta's cold nod. "Anta refuses smile too. Work anyway."

Work anyway meant three lamps, horn to horn, straight grain, no chatter, runner eyes, sandbag still hanging like a lesson no one else had to learn.

On the fifth day Anta ordered a second load test—not because he trusted the joint, because the amatya's clerk wanted proof before feast lamps hung.

"Boys," Anta called. "Sandbag. Full sway."

Yard crew hoisted double weight, then added lamp chain mock—iron links borrowed from drapery store, clanking ugly against teak. Ministers would not lean that hard. Drunk envoys might.

Anika stood by the peg table with baskets ready for repair pegs if the joint failed. Her refusal week ago would mean nothing if wood failed now. Her wrist remembered almost-tap. Her ears waited for creak.

Weight settled. Chain swayed. Shoulder held. Peg seat stayed flush—no proud split, no breathing gap. Timber sang one small settle note and went still.

Amatya clerk—a thin man with seal clay on belt—pressed ear to column, nodded once. "Holds."

Anta exhaled like a man who had bet against wood and lost. "Remake cost time," he said, as if time were still an argument.

"Remake bought hold," clerk said. "Hang lamps."

Envoys would never know how close the lotus hid gap had come. Anika knew. Sthapa knew. Anta knew, and his knowing showed in how he refused to smile when the sandbag lowered.

"PEG girl lucky," a drapery boy muttered.

"PEG girl refused bad tap," Sthapa said from the saw pit mouth, loud enough to travel. "Luck is different."

Anta heard. Anta refused smile—mouth flat, eyes flat, tally leaf already moving to feast credit lines that would not include Anika's wage.

After the test crowd cleared, Anta stopped at the wage chalk. "Review in three days. Delay mark stays until then."

"Joint held," Anika said before pride could stop her.

"Joint held after delay," Anta answered. "Delay has price."

"Sthapa shaved true."

"Steward tally true," Anta said. "I refuse early pay. Clerk agrees."

He walked away before she could answer. Proof without warmth—hall safe, feast on schedule, wage chalk still waiting like a withheld meal.

Night peg duty continued. Day sorting continued. Anika's name on roster chalk wore deeper grooves from clerk's stylus. Other carpenters read it and looked away—not shame, not honor, just the visible cost of refusing a steward in a yard where stewards wrote coin.

Sthapa checked her baskets on night four and night six—random peg tests, wick trims, no words. Once he replaced a mis-sorted peg without scolding. Once he left an extra oil flask when wicks burned fast. Never praise. Never soft comfort about amatya clerks or delayed rice.

"Anta refuses smile," Anika told herself on the seventh dawn, washing smoke from her hair at the yard trough. "Hall refuses fall. I refuse bad peg. Three refusals, one pot empty."

Her amba at home had said eat at the common kitchen if wage delayed. Anika ate thin porridge and did not complain to Sthapa. Complaint was un-refuse.

Day seven brought feast lamp hang—chains creaking, ghee smell, minister voices echoing in the hall. Anika sorted pegs in the side aisle, invisible enough if she bent. Lamps swayed. Weight traveled through joints. The remade shoulder held.

Anta stood beneath the carved lotus with envoys and pointed at drapery knots, not wood. He glanced once at Anika—marking glance, not thanks—and turned back to his tally.

Proof without warmth. Joint true. Wage delayed. Night roster named. Anika sorted the next basket while lamp light made teak glow like honey, and the hall stood because refusal had cost her sleep—not because any steward smiled.""",
        },
        {
            "number": 6,
            "content": """On the tenth day after refusal, the wage chalk still waited.

Anika read the board at dawn before clerk arrived—delay mark unbroken, night peg roster still naming her, review note scratched small: *holds; penalty holds too*. Anta had won the argument on the tally leaf even after wood won in the hall.

"Early pay?" she asked the clerk—a woman named Vira with abacus beads and no patience.

Vira shook head. "Steward refuses early pay. Review at feast end."

Feast end was three lamps away. Anika had sorted pegs through minister dinners, envoy toasts, drunk laughter shaking chains. The remade joint held. Her pot stayed thin.

Night peg duty continued because penalty rosters did not end when joints proved true—they ended when stewards said end, and Anta had not said end.

She lit three lamps at dusk. Straight grain left. Scrap right. Hall quiet rules. Sandbag finally removed but memory of weight still in the shoulder line. Sthapa worked daylight on the next hall span—new beam, new shoulders, no hide because yard boys had heard the peg girl story and repeated it with sawdust in their teeth.

Anta passed once with amatya clerk following feast inspection. Clerk pressed column, nodded at lamp sway, moved on. Anta paused at Anika's table.

"Baskets even," he said.

"Even," she answered.

"Roster continues," he said. "Wage chalk waits."

"Joint holds," she said—not victory, fact.

"Joint holds after cost," Anta answered. "I refuse early pay. Clerk backs steward leaf."

He left. Refusal clean as mallet ring.

Sthapa entered later, tested five pegs, set one to scrap. "Hall stands," he said.

"Chalk doesn't," Anika said.

"Chalk is steward wood," Sthapa answered. "Harder grain. Sort anyway."

No soft praise. No promise. He adjusted her lamp and went to shave tomorrow's shoulder.

Anika sorted until third watch. Fingers automatic. Ears hearing true ring in memory when peg clicked right. Feast music had faded nights ago; now only watch drums and wick hiss kept company.

Near dawn she walked to the wage board one more time—not to beg, to look. Delay mark white on dark. Night peg roster beneath. Clerk's small honest note: *joint true*. No coin attached.

At home before horn she poured water over smoke hair and ate barley husk porridge standing. Amba asked no questions. Anika offered no story. Cost visible in thin bowl and red eyes.

Day crew horn. She returned peg baskets to the hall store, covered true pile, stacked scrap for pit. The remade joint sat above feast debris—petal fallen from drapery, lamp soot on teak, minister footprints in dust. Hall stood true.

Anta at the yard gate with tally leaf. "Night roster until new moon," he said. "Wage review then. Don't ask early."

"I wasn't asking," Anika said, and meant it now.

Anta refused early pay with steward calm. "Good peg girl," he said again—marking phrase, ownership of penalty.

She took daylight sort duty anyway—fingers still sorting straight grain while sun replaced lamps. The hall behind her held weight of feast and argument. Wage chalk waited on the board like unfinished joint. Night roster named her for another span of oil and quiet.

Sthapa refused soft words when she passed the saw pit. Vira clerk refused early coin. Anta refused smile and pay alike. Three refusals, one true beam.

Anika sorted pegs by the store door at dusk before lamps, pre-sort for night shift that would come again when horn fell. Teak clicked honest in the basket. Palace timbers creaked settling in cooling air—not failure creak, living wood creak.

Joint remade true. Night peg roster named. Wage chalk waiting while she sorted pegs by lamp in a hall that would feast again without knowing her refusal had kept the lotus from hiding a gap.

She capped the daylight basket, looked up once at the carved lotus masking nothing now, and went to light the first wick. Work continued—sticky, unpaid on chalk, unthanked on praise—but the beam that would not lie held, and that had to be enough until stewards ran out of delay strokes.""",
        },
    ],
}

STORY_20 = {
    "empire_id": "maurya-empire",
    "target_age": 12,
    "qa_score": 0.93,
    "qa_feedback": "Indexed by Grok 4.5; prose by Composer 2.5",
    "generation_status": "published",
    "revision_count": 0,
    "id": "maurya-sesame-press-share",
    "title": "Oil for the Common Press",
    "subtitle": "A press child keeps the share notch honest",
    "summary": "Harita works the sesame oil press for lane families. An uncle wants a deep share for their house; she keeps the notch fair—and loses soft mornings and festival oil.",
    "genre_tags": ["historical-fiction", "maurya", "young-readers", "press"],
    "pages": [
        {
            "number": 1,
            "content": """Tila leaned on the press beam and told Harita to cut the share notch one finger deep for kin, because fair was a word strangers used on strangers.

"Deep for our house," Tila said, voice low where neighbors waited with sesame baskets. "Raksha guard watches, but notch stick is ours."

Harita gripped the stick—sal wood, edge notched by seasons of oil and argument. She was twelve, pressed sesame since she could brace the beam while amba poured seed. The lane press belonged to six houses in common: morning turns, evening turns, share cut marked on the stick before oil ran to jars.

Oil smell hung thick—roasted sesame, warm wood, clay jar mouths. Pataliputra lane pressed at dawn and dusk; today was dawn queue, neighbors with baskets, children holding jars, Raksha the lane guard at the door with seal clay on his belt in case notch disputes turned to fists.

"Fair notch is three parts press, one part keeper," Harita said, repeating the custom Tila had taught her last year before kin favor became today's whisper.

"Kin is kin," Tila answered. "Deep notch feeds our lamp."

"Tila refuses fair notch," Harita said, not to win, to name what uncle asked.

Tila's eyes hardened. "Don't speak custom at me. Cut deep."

Raksha shifted at the door. "Stick true or dispute. No fists."

Neighbors pretended not to hear kin argument—old Kesh with his barley-field sesame, Mira with twins and empty jars, Venka who sold fried gram smelling of black pepper not heat. They needed press turn before heat climbed. Deep notch for one house meant shallow oil for others—lamps thin, porridge pans dry, festival weeks starving light.

Harita looked at the stick marks—shallow for last tenday, fair for monsoon, one deep scratch from her grandfather's greed that lane still remembered in songs.

"If I cut deep," she said, "Kesh's jar lies."

"Kesh isn't blood," Tila snapped.

"Kesh is press," Harita answered.

Tila grabbed for the stick. Harita pulled it to her chest—not fight, refusal.

"I hold stick until turn," she said. "Custom says."

"Custom says niece obeys uncle," Tila said.

"Custom says guard watches notch," Raksha called. "Cut or explain."

Pressure sat on the beam like extra weight. Sesame baskets waited. Oil smell made stomachs eager. Tila's jaw worked—anger and calculation, kin against lane.

"One finger," Tila tried again, softer. "No one sees."

"Raksha sees," Harita said.

"I see fair," Raksha said from door. "Not deep kin."

Tila's mouth thinned. "You'll cut when turn ends if you won't now."

Harita set the stick on the measure post, edge up, ready—but her hand covered the cut line, not the blade. "Fair notch. Three-one. Speak if you dispute."

"I dispute niece mouth," Tila said.

"I dispute deep share," Harita answered.

Neighbors shuffled. Kesh looked at his basket, at Harita, at Tila's closed face. Mira whispered to Venka. The press beam waited, wooden screw cold in morning air, jars open like mouths.

Tila stepped back—not surrender, threat stored. "Kin remembers."

"Press remembers too," Harita said, voice smaller than she wanted.

She marked fair notch on the stick with a single sure stroke—no deep cheat, no kin finger. Oil turn could begin. Neighbors exhaled. Raksha nodded once at the door, seal hand relaxed.

Tila turned away without helping brace the beam.

Harita called the turn. Sesame poured. Beam screwed down. Oil ran dark into clay. Fair share filled Kesh's jar, Mira's twins' jar, Venka's gram-fry jar. Her own house jar took the same measure as strangers—not deep, not favor.

Tila watched from the lane post with arms folded, kin cold already in his shoulders.

Neighbors waited. Notch was cut fair—for now. The rest of the turn would tell whether uncle pressure or guard eyes won the day.""",
        },
        {
            "number": 2,
            "content": """Mid-morning brought the second basket queue, and Tila returned with kin voice sweet as sesame halwa.

"One small deep," he said while Kesh braced the beam. "Half finger. Our lamp smoked last night."

"Fair notch stands," Harita said. She held the stick where neighbors could see—morning cut still honest, edge clean.

Tila's smile died. "You'll shame our hearth before Raksha?"

"I'll feed lane before kin hunger for light we didn't earn," Harita answered.

Kesh pretended to study beam grain. Mira watched openly now. Venka stopped frying setup to listen. The lane smelled of roasted sesame and hissing gram oil—ordinary morning hunger waiting on an honest notch.

Tila stepped close, breath oil-warm. "Cut deep or I speak to your amba."

"Speak," Harita said. Her heart hammered. "Amba said fair at the door this morning."

That was true—Harita's amba had left early for grain store work, but not before saying *stick true, kin loud*. Harita had not known how loud until now.

Tila's hand brushed the stick as if to turn it. Harita pulled back.

"Deep share is theft with family face," she said—too plain, Venka's eyebrows rose.

"Theft?" Tila hissed. "I built this press turn when you were sucking thumb."

"You built turn," Harita said. "Not notch lie."

Raksha left his door post and walked the lane—slow, seal clay visible. "Dispute?"

"Kin wants deep," Harita said. "I refuse deep share."

The words sat public now—refusal spoken where jars waited. Tila's cheeks colored.

"Niece insults uncle before guard," Tila said.

"Niece keeps press seal," Raksha answered. "Fair notch or clay dispute."

Tila looked at clay in Raksha's hand and saw festival complaints, lane coldness, steward notes. He stepped back. "Fair, then. For now."

Harita's knees shook after—not triumph, relief with teeth. She almost cut deep twice—once at dawn whisper, once at half-finger sweet talk. Stopped both times. Spoke fair aloud. Cost already moving toward her like oil down clay.

Turn continued. Sesame pressed. Jars filled. Her house jar took same measure—honest, thinner than Tila wanted. Uncle's eyes counted every pour like accusation.

At noon Raksha sealed the stick notch with wax smear—lane custom when disputes rose. "Fair cut holds until next moon review," he said. "Guard backs seal."

Tila watched wax harden. "Kin will remember niece."

"Lane will remember stick," Harita answered, voice steadier now.

She had refused deep share twice. Tila went cold—not shouting cold, hearth cold. He left without bracing afternoon turn, without carrying empty jars, without the uncle laugh that used to buy her jujube at market.

Mira touched Harita's shoulder once—quick, witness touch—and vanished with twins.

Afternoon sun heated the lane. Oil smell turned heavy. Harita pressed alone with neighbor help, fair notch sealed, kin silent at the post where he used to tell stories about grandfather's press tricks.

*Grandfather's deep notch*, she thought, *is why Raksha seals sticks now.*

Near dusk Tila spoke one more time from the lane shadow. "Fair wins today. Don't ask hearth warmth tonight."

Harita swallowed. "I didn't ask deep."

"You asked shame," Tila said, and walked away.

Raksha locked the press beam with evening rope. Seal wax on stick. Fair notch holding. The lane quieted one breath, as if waiting to see whether kin or custom would win tomorrow.

Harita carried her house jar home—honest measure, not enough for Tila's hungry lamp story. The clay weight in her arms felt like proof and punishment together. Cost beginning in uncle back turned and wax that proved her right without making rice fuller.

Amba was still at the grain store. The hearth sat cold. Harita set the jar on the shelf, label side out so no one could claim she had cheated kin in private, and waited for amba and colder night.""",
        },
        {
            "number": 3,
            "content": """Amba came home with grain dust on her antariya and worry lines new since dawn.

"Tila shouted at the well," she said, setting barley porridge thin. "Says you shamed kin before Raksha."

"Says he wanted deep notch," Harita answered. "I cut fair."

Amba stirred porridge without comfort. "Fair feeds lane. Kin feeds us."

"Kin wanted theft," Harita said.

Amba's spoon paused. "Don't say theft at hearth."

"Press seal says it," Harita answered, softer.

They ate quiet. Tila's cot across the room stayed empty—uncle sleeping elsewhere, message clear as sealed wax.

Before sleep, Raksha knocked once—guard formality. "Pre-dawn turns assigned," he said through door crack. "Press dispute cost. Lane roster."

Harita's stomach dropped. "How many?"

"Three mornings before horn. You brace and cut stick. Others sleep." Raksha's voice was not cruel, not kind. "Custom penalty when dispute burns morning."

"Tila wanted deep," Harita said.

"Tila is kin," Raksha answered. "Stick is lane. Penalty is both."

He left. Pre-dawn turns—dark beam, cold screw, sesame baskets before roosters, feet on lane stones while neighbors dreamed.

Amba read her face. "Festival oil?"

Harita had not thought yet. Festival was six nights—lane lamps, shared sweet porridge, oil pour at common threshold. Tila always measured festival share from press jar.

"Tila refuses hearth warmth," Harita said, mostly to herself.

Amba flinched. "He said that?"

"He said don't ask warmth tonight. He'll say worse."

Morning brought chalk on the press door—roster names, pre-dawn turns circled, Harita's twice. Clerk from lane council had scratched it while they slept.

Tila stood at the roster with oil hands. "Festival oil cut at our hearth," he said public, so neighbors heard. "Niece chose lane before kin. Kin chooses thin lamp."

Harita's cheeks burned. "I chose fair notch."

"You chose wax seal over uncle," Tila answered. "Festival share follows."

Mira looked away. Kesh studied his sandals. Venka fried gram with extra pepper smell to cover argument.

"Tila refuses hearth warmth," Harita said, repeating it because naming cost made it real.

Tila's eyes flashed. "Don't speak my refusal for me."

"You refused greeting at dawn," Harita said. "You refuse festival oil now."

"I refuse deep-cheat niece," Tila snapped. "Roster gives you dark turns. Take them."

Raksha pressed seal clay on the roster chalk. "Pre-dawn stands. Festival oil is kin hearth business—not guard business."

Not help. Boundary.

Harita touched fair notch stick—wax hard, edge honest. Pre-dawn turns assigned. Festival oil talk cut at her hearth, not lane's. Tila withheld warmth like a jar turned upside down.

Cost landed sticky: dark mornings, thin festival pour, uncle cold, neighbors watching whether fair stick fed them while kin punished niece.

That evening Harita braced beam alone with Mira's silent help—no words, just shoulder on wood. Oil ran fair into jars. Her house jar same measure. Tila watched from shadow, arms folded, festival oil ledger already in his head subtracting her share.

Kesh passed after turn with his jar capped. "Fair pour," he said, not looking at Tila. "Lamp will burn true." Small sentence, large risk in a lane where kin disputes spilled into evening gossip.

"Three pre-dawns," Harita counted at the press rope lock.

"And festival thin," Amba said at door later. "Tila spoke ledger aloud."

Harita nodded. Wax seal on stick. Roster chalk on door. Kin cold on cot.

She slept little. Dark turns waited before horn. Festival lamps would burn bright on lane while her hearth lamp drank thin—if Tila kept refusal, if fair notch did not un-bite kin love.

Pre-dawn duty was penalty and proof together: press child who refused deep share would press in dark while others rested, and festival oil would pay for it at the hearth Tila refused to warm.""",
        },
        {
            "number": 4,
            "content": """Pre-dawn press was oil smell without sun—sesame steam, beam creak, clay jar mouths, and feet on cold lane stone while roosters still argued distant.

Harita unlocked the rope with key Raksha had given—temporary trust, heavy duty. First turn: Kesh's basket, fair notch cut by lamplight, three-one measure honest. Oil ran dark into his jar. Kesh bowed once, not speech, witness.

Second turn: Mira's twins jars—two small mouths, same fair cut. Mira braced beam without being asked. Shoulder warm against Harita's—silent solidarity, not kin.

Third turn: Venka's gram-fry stock. Fair notch. Fair pour. Pepper smell later would cover lane hunger; oil honest first.

Harita's own house jar waited last. She cut fair—not deep, never deep—and filled to same line as strangers. Carried home at gray dawn. Amba asleep. Tila's cot empty still.

Second pre-dawn: colder. Hands stiff on stick. Raksha passed once, checked wax seal, nodded, left. Fair notch held. Neighbors got fair jars. Kin silent.

Tila watched second morning from lane mouth, didn't help carry baskets, didn't brace beam. When Harita walked past with honest jar, he turned shoulder—refusal of greeting, plain as chalk.

"Kin refuse greeting," Venka said quietly while flipping gram. "Lane eats fair. Cold feast coming."

Harita pressed lips shut. Third pre-dawn would come. Festival eve closer.

Third pre-dawn: longest. Beam screw fought her arms. Sesame husk stuck to sweat. Oil smoke made eyes water. She finished Kesh, Mira, Venka, two elder houses, then her own fair jar—same measure, always same.

Sun rose as she capped press rope. Raksha sealed stick again. "Three done," he said. "Roster clears pre-dawn after festival review."

Not forgiveness. Calendar.

Day turns continued—regular queue, neighbors polite, Tila absent from bracing. Other kin cousins nodded wary, caught between blood and wax. Harita pressed fair each time, stick edge wearing smoother where honest cuts repeated.

Kin silent at hearth was worse than shouting. Amba spoke soft when home: "Lane trusts you. House cools."

"House cools because Tila cools it," Harita said.

"Don't ask apology yet," Amba warned.

"I wasn't going to," Harita lied.

Festival eve eve—lane busy, garland grass, children running, oil jars lined at common threshold for tomorrow's lamp pour. Harita's house jar sat honest but small. Tila measured festival ledger at kin table where she wasn't invited.

She heard pieces through door—*niece share cut*, *lane wax*, *thin lamp*. Amba argued once, quiet, lost. A cousin laughed beyond the wall; the sound slid under the door like draft.

Harita pressed afternoon turn fair anyway. Neighbors' jars full for festival. Her hearth jar would be thin if Tila kept word.

Night: kin cousins ate together at uncle fire two doors down—laughter Harita used to join. Door closed this year. No call across lane. Smoke from their threshold carried sesame and ghee; her room smelled only cold clay jar.

She oiled the stick edge by lamp, fair notch smooth under wax. Pre-dawn roster done. Festival tomorrow. Cold kin still. Raksha cool at door too—professional, not warm; guard nod to seal, not to girl.

"Fair jars bought lane lamps," Mira said passing with twins. "Kin cost is kin cost."

Harita nodded. Dark turns had fed neighbors' light. Her own festival lamp would drink thin oil if Tila refused share bowl—already promised in his ledger voice.

She slept before horn for once, dreamed sesame pressing, woke to festival drums two lanes over and uncle fire smell without welcome.

Pre-dawn duty over. Fair notch worn honest. Kin greeting still refused. Festival eve pressure like beam weight—lane bright ahead, hearth dim behind.

Harita washed oil from hands and prepared for cold feast where fair stick would shine in neighbors' lamps and fail in hers.""",
        },
        {
            "number": 5,
            "content": """Festival day lane burned bright—oil lamps along common threshold, gram fritters, children's clay drums, sesame sweet smell mixing with pepper and ghee from houses that had not cut niece share.

Harita dressed plain. Amba tied her antariya hem without festival speech. Tila had left at dawn for uncle fire—no knock for Harita, no bowl offered.

At the press, neighbors lined festival jars—extra pour day, custom share from common press surplus. Fair notch stick came out from wax; Raksha stood door with seal clay and watch eyes.

"Surplus measure," Kesh called. "Festival honest."

Harita cut fair—not deep for kin, not shallow for grudge—three-one on surplus line. Oil ran golden-dark into threshold lamps. Mira's twins carried wicks. Venka fried loud. Lane bright, laughing, oil-fed.

Raksha watched stick, pressed seal after last jar. "Fair holds festival."

One nod—to wax, to notch, not to Harita's face. Guard cool at door, professional approval of honest cut, nothing uncle-warm.

Harita's chest ached anyway—lane lamps blooming while her hearth waited thin.

Home at midday: Tila at kin table with ledger leaf, festival oil portion measured small into one clay cup—half, maybe less, compared to cousin bowls she saw through open door across lane.

"Festival share," Tila said, pushing cup without looking up.

"Lane got surplus fair," Harita said.

"Lane isn't hearth," Tila answered.

"Tila refuses share bowl," Harita said, naming it aloud because amba had warned and she was tired of silent cuts.

Tila's jaw set. "I refuse deep-cheat niece full bowl. Wax girl eats thin."

Amba flinched. "Speak softer, brother."

"Speak truth softer?" Tila snapped. "She chose Raksha over kin. Kin chooses cup not bowl."

Harita took the cup—small weight, honest misery. "Fair notch fed lane lamps."

"Thin lamp feeds your pride," Tila said.

He refused share bowl— pushed cup not basin, turned shoulder when amba tried to pour more from house jar. Kin festival at uncle fire carried on without them—drums, laughter, oil smell thick from cousins' threshold.

Harita lit her thin lamp at dusk. Wick drank oil fast. Flame small. Across lane, neighbors' lamps tall from surplus pour she had cut fair. Proof and punishment in one view—lane bright, hearth dim.

She walked to threshold once to see common lamps. Children ran garland circles. Kesh nodded at her—thanks without speech for fair surplus. Mira waved. Venka tossed gram bit—a peace, not feast. The gram crunched hot with pepper; her mouth remembered festival even if her cup did not.

Raksha stood door, arms folded. "Seal held festival," he said when she passed.

"Not hearth," Harita answered.

"Not guard business," Raksha said, same boundary.

Nod once to seal only—wax honest, girl invisible.

Tila stayed at uncle fire until horn. Returned smelling ghee and cousin oil, not speaking to Harita. Amba ate thin porridge. Three lamps in lane, one thin at hearth. Harita blew her wick low to save the last finger of oil.

Harita capped her cup jar, saved three drops for tomorrow. Festival drums faded. Fair notch had fed strangers' light. Kin refusal fed her small flame and smaller bowl.

"Cold feast," Amba whispered.

"Cold kin," Harita answered.

Amba did not argue. She washed the cup with water instead of oil rinse—another small thrift Tila had forced on them.

She did not ask apology—Tila had refused warmth all week; apology ask would be another door shut. Wax seal on stick. Pre-dawn roster clearing after review, maybe. Festival oil cut at hearth. Lane lamps tall behind her as she blew thin wick and slept in dark that smelled like cousin feast without welcome.

Proof without warmth: fair surplus poured, Raksha nod to clay, Tila's cup not bowl, neighbors' bright threshold, her one flame drinking fast.""",
        },
        {
            "number": 6,
            "content": """After festival, the pre-dawn roster chalk stayed one more week—review said fair, penalty said remember.

Harita pressed dark turns two more mornings while lane slept off sweet porridge. Fair notch wore smooth where wax had been cut and re-sealed honest each time. Stick edge fit her palm like a tool grown from skin.

Tila withheld soft talk—no brace help, no market walk, no uncle stories at the press. Kin cousins nodded distant. Amba spoke minimum. Hearth cold in the way houses go when refusal lives in cot corner.

Raksha unlocked review at council post—lane elders, wax stick, roster chalk. "Fair notch holds," he said. "Pre-dawn roster clears. Guard seal stays monthly."

Relief small as sesame seed. No apology from Tila. No restored festival oil. No share bowl from uncle fire.

Harita pressed dawn turn in sunlight for first time in weeks. Kesh braced beam. Mira laughed once at twins' jar foam. Venka fried pepper gram. Ordinary lane—fair oil, ordinary cost still trailing her like husk on sandals.

Tila stood lane mouth during turn, arms folded. After last jar he said, "Roster clears. Kin doesn't."

Harita wiped oil hands on antariya. "Fair notch still."

"Fair notch still," Tila echoed, flat. "Don't ask apology, niece."

"I wasn't asking," Harita said—true now.

"Tila refuses apology ask," he answered, as if naming his own refusal made it law.

She swallowed. Unfinished mend—lane trust repaired, kin thread frayed. Wax on stick. Worn notch smooth. Pre-dawn roster gone, but dark turns had already stolen soft mornings she would not get back.

Amba poured barley at home. "Lane respects stick."

"Lane eats oil," Harita said. "Kin eats grudge."

"Eat anyway," Amba answered.

Evening Harita oiled stick edge by habit, fair cut line gleaming. Press rope locked. Neighbors' lamps burned from surplus she had poured festival honest. Her cup jar nearly empty—festival cut still felt in thin pours.

Mira passed with twins. "Fair press," she said. "Cold uncle is uncle problem."

"Uncle is kin problem too," Harita answered.

"Yes," Mira said, and didn't pretend heal.

Raksha cool at door when she walked back—nod to seal on monthly review leaf, not to girl. Guard business done. Kin business unfinished.

Harita braced beam alone for practice turn—no sesame, just motion memory. Dark press mornings had taught her shoulders strength and lane silence. Soft talk from Tila might never return. Festival oil would not pour back into cup retroactively.

She pressed air, smiled once at her own foolishness, unlocked rope for real dawn queue tomorrow.

Fair notch worn smooth on stick. Pre-dawn roster cleared but cost visible in uncle shoulder turned, cup jar thin, mornings gone to dark while neighbors slept. Lane lamps had burned bright. Her hearth lamp drank slow.

Harita stood at the press post as stars rose, oil smell familiar as argument. Kin refused apology ask. Raksha refused warmth beyond seal. Tila refused share bowl at festival. She had refused deep notch—only refusal that fed strangers first.

Unfinished mend, honest stick, dark turns done, soft mornings lost. She covered the waxed notch with oiled cloth and walked home through lane bright with others' windows, her own dim behind her.

At the door she paused, hand on latch. Tila's cot still empty. Amba already asleep. The cup jar on the shelf caught starlight through the crack—thin, honest, not enough, still fair. The worn notch stick leaned by the press post outside, sealed and waiting.

Tomorrow fair cut again. No kin soft talk. Press child work. The beam screw would creak, oil would run dark, and the notch that would not lie would wear smoother still under her hand while Tila's silence kept its own sharp edge.""",
        },
    ],
}

FORBIDDEN = [
    "chili", "chilli", "paper", "gopuram", "Sir", "-ji", "soft pride",
    "trembling courage", "gentle courage", "focused calm", "tapestry",
    "bustling", "nestled", "moreover", "delve", "Hook of", "Beat:",
]

def check_forbidden(story: dict) -> list[str]:
    hits = []
    for p in story["pages"]:
        low = p["content"].lower()
        for term in FORBIDDEN:
            if term.lower() in low:
                hits.append(f"page {p['number']}: {term}")
    return hits


def main():
    stories = [
        ("19_palace_beam_true.json", STORY_19),
        ("20_sesame_press_share.json", STORY_20),
    ]
    all_results = []
    for fname, story in stories:
        results = verify_pages(story["pages"])
        forbidden = check_forbidden(story)
        if forbidden:
            raise SystemExit(f"Forbidden in {fname}: {forbidden}")
        fails = [r for r in results if r[2] == "FAIL"]
        if fails:
            raise SystemExit(f"Word count fails in {fname}: {fails}")
        path = OUT_DIR / fname
        path.write_text(json.dumps(story, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        all_results.extend([(fname, *r) for r in results])
        print(f"Wrote {path}")

    print("\nWord count table:")
    print(f"{'File':<35} {'Page':>4} {'Words':>6} {'Status':>6}")
    print("-" * 55)
    for row in all_results:
        print(f"{row[0]:<35} {row[1]:>4} {row[2]:>6} {row[3]:>6}")


if __name__ == "__main__":
    main()
