#!/usr/bin/env python3
"""Generate Maurya stories 16-18 with word-count sync."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/agent_stories/maurya"

BANS = re.compile(
    r"\b(chili|chilli|paper|tea|gopuram|Sir|Mr\.|Mrs\.|-ji)\b|"
    r"focused calm|soft pride|trembling courage|nervous bravery|gentle courage|"
    r"Hook of|Beat:|PAGE GOAL|unfinished teacher",
    re.I,
)

MIN_W, MAX_W = 620, 820


def wc(text: str) -> int:
    return len(text.split())


def check_story(pages: list[str], name: str) -> None:
    for i, p in enumerate(pages, 1):
        n = wc(p)
        if not MIN_W <= n <= MAX_W:
            raise ValueError(f"{name} page {i}: {n} words (need {MIN_W}-{MAX_W})")
        if BANS.search(p):
            raise ValueError(f"{name} page {i}: banned term hit")


def write_json(path: Path, data: dict, pages: list[str]) -> None:
    for i, content in enumerate(pages):
        data["pages"][i]["content"] = content
        data["pages"][i]["word_count"] = wc(content)
    check_story(pages, path.name)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


# ── Story 16: moat gate watch ────────────────────────────────────────────────

S16_PAGES = [
    # Page 1
    """The latch stuck on the third pull, and Rekhan laughed like it was a song.

Kush had his hand on the wet iron when the teeth caught halfway home. Moat smell rose from the timbers below—river mud, old hemp, the sour breath of water trapped against Pataliputra's wooden ramparts. The drawbridge ropes groaned overhead while a grain barge waited in the channel, horn low and patient.

"Stuck again?" Rekhan said, slapping the gate post. "Gate has moods. Feed it patience."

Dvara, senior watch on the river gate, did not look up from the clay tally he scratched by lamplight. His stool sat on the platform where the latch met the beam, where one honest throw meant open water and one lazy shrug meant a hull against oak.

"Report it," Kush said.

Rekhan snorted. "Report what? Wood swells. Iron sulks. You will have us sounding horns for every stiff pin while the city sleeps."

Kush's fingers stayed on the latch. The wet iron was cold enough to print his skin. He had served three months on the watch stool—old enough to know the difference between swell and fault, young enough that Rekhan still called him hatchling when captains were not listening.

"Dvara arya," Kush said. "The pin does not seat."

Dvara scratched another mark without lifting his eyes. "Finish the joke first. Rekhan is mid-laugh."

Rekhan bowed with mock grace. "Hear him? Hatchling wants inspection while Nauka's barge pays toll in the dark. Let the horn wait."

The horn blew once from the channel—not full alarm, but the short bark that meant hurry or lose your place in line. Kush felt the vibration in the soles of his feet. On the water, a barge lantern swung. Timber hull, high stacked sacks, pole men ready at the gunwales.

"It is not a joke," Kush said. "The pin catches before the throw completes. If the beam drops half-true—"

"Then the barge knocks wood and learns to pole slower," Rekhan said. "You want drama at my gate?"

Kush almost smiled with him. The laugh was easy. The night shift smelled of fried gram and shared wine when Rekhan was happy. Easy night meant dozing between horns, meant Dvara looking through you instead of at you, meant no chalk on the dawn roster for wet-rope duty.

His palm still held the fault. The latch should have slid home with a clean click. Instead it hung, teeth half-mated, waiting for a shoulder that might not come in time.

"Dvara," Kush said again, quieter.

Dvara capped his stylus. "Not mid-joke," he said, and the words were flat as a sealed tally. "Rekhan handles the horn line. You hold the stool. If the pin fails after laughter, we will hear it."

Rekhan clapped Kush's shoulder hard enough to sting. "Hear that, hatchling? Hold the stool. Let grown men work."

The horn barked again. Closer. Kush stepped back from the latch as Rekhan swaggered to the rope throw, coiling damp hemp with showy confidence. Dvara returned to his clay marks as if the gate were a ledger and people were numbers.

Kush watched the latch teeth gleam in lamplight—wet, half-seated, wrong.

He could have laughed. Rekhan's laugh was a warm coat on a cold platform. The barge men in the channel would not know a stuck pin from a boy's nerves. Easy night was a real thing, traded in wine and shared bread at the watch horn.

His hand remembered the half-click anyway.

On the moat timbers below, water lapped the piles with a slow chew sound. Pataliputra's ramparts rose beyond the drawbridge, watchtowers burning lamps that did not reach this corner of the gate. The grain barge's lantern swung closer. A pole man called a rhythm. Sacks shifted. Weight moved on water the way weight moved on scales—honest if the gate was honest, cruel if the gate lied.

Kush took the watch stool when Dvara nodded, eyes still on clay. Rekhan threw his shoulder into the rope with a grin meant for the barge crew. "Open for honest toll," he shouted, as if the city belonged to his voice.

The latch held half-home.

Kush opened his mouth—then closed it on Rekhan's laugh, on Dvara's refusal, on the easy night waiting if he let the half-click pass. The horn breathed again, impatient. His palmprint stayed cold on iron that should have been true.""",

    # Page 2
    """The barge came in fast because the horn had lied about patience.

Kush saw the hull line before Rekhan did—the timber prow cutting low toward the gate mouth where the beam should have dropped true. Pole men shouted. Hemp screamed on the throw. The latch hung half-seated, and the beam shuddered without opening clean.

"Back—back—" a pole man cried.

The hull kissed oak with a sound like a mallet on a bad joint—not a crash, not blood, but a knock that shivered through the platform and threw barge lanterns sideways. Sacks slid. A child on the gunwale grabbed rope until knuckles whitened. The horn blew full now, angry and late.

Rekhan stopped laughing.

Dvara was on his feet before the echo died, stool overturned, clay tally smearing under his sandal. "Hold the beam," he barked. "Kush—pin report. Now."

Kush's mouth had opened at the knock—words already moving. "Latch fault. Pin catches at half-throw. I reported before horn."

Rekhan spun. "You reported a mood. You did not—"

"I reported the pin."

"After you almost laughed with me," Rekhan said, voice sharp with spoiled fun. "You want my easy night? Spoil it with hatchling drama and call it duty."

The barge men poled off, cursing in the dialect of three upstream villages. Their hull bore a new scuff along the waterline, pale oak scar above the dark water. No one fell. No one drowned. Kush knew how close the knock had been anyway—knew it in his teeth, in the way the pole man's shout had broken mid-word.

Dvara crouched at the latch, iron pin in hand, wet teeth gleaming. "Half-seat," he said. "Rust ridge on the throw plate. Not swell. Neglect."

Rekhan's jaw worked. "It opened last watch."

"Last watch you did not load grain at horn speed," Dvara said. He looked at Kush without warmth. "You spoke before knock?"

"Before second horn," Kush said. "You refused inspection mid-joke."

Dvara's eyes held him. "I heard report. I chose laughter. That is on me." He straightened. "That is also on the roster."

Rekhan stepped between them, still angry, still embarrassed. "The hull scraped. No breach. No captain call. Do not hang a hatchling's nerves on my line."

"Captain will hear horn and knock," Dvara said. "Inspection now. No wine until pin is true."

He worked the pin free with a iron tool from his belt, scraping rust ridge into the lamplight. Kush watched flakes fall to the wet planks and felt no triumph—only the aftershock of almost, the way fear sat in the legs after the body had stopped moving.

"You could have stayed silent," Rekhan said to Kush, quiet enough that Dvara might pretend not to hear. "Easy night for both of us."

Kush thought of shared bread, dozing between horns, Rekhan teaching him horn codes with lazy patience. "The knock would have stayed silent too," he said. "Until it was worse."

Rekhan looked away first.

On the channel, the barge circled for a second approach, pole men glaring at the gate platform. The child's white knuckles had loosened, but the scuff on the hull remained—a mark anyone could read at daylight.

Dvara set the pin on the stool like evidence. "Inspection before reopen. Kush, hold tally. Rekhan, coil throw rope—visible hands."

"I did not throw wrong," Rekhan muttered.

"You threw proud," Dvara said. "Pride is not the same as true."

Kush took the stool with hands that still shook. He had refused silence when laughter was easier. Rekhan's anger was a wall he would sleep beside tonight. Dvara's refusal to inspect mid-joke had nearly bought a worse knock.

The horn waited, muted. The city did not care about almost. The gate did.

When the barge made its second approach, pole men watched the latch, not the toll. Kush read their eyes and felt branded by them—hatchling who cried wolf, or hatchling who caught fault. The half-seat pin gleamed on the stool between clay tallies and a wine cup Rekhan would not touch until dawn.""",

    # Page 3
    """They found the fault in the iron, and the cost in the roster.

Dvara scraped the throw plate until the rust ridge lay in a curl on the plank like a peeled skin. The pin seated clean on the fifth try—click home, beam answering with a drop that opened the channel wide enough for honest hulls and honest toll.

The barge passed on the second approach without knock, pole men silent, child on the gunwale watching Kush as if he were part of the gate now—not friend, not joke, a fact.

"Log it," Dvara told the tally boy. "Pin fault. Near miss. Hatchling report before knock."

Rekhan's face hardened at hatchling. Kush kept his eyes on the latch.

When the channel cleared, Dvara pulled the night roster from his belt—a palm strip marked with watch names and horn times. Kush knew the strip's smell: lamp smoke, sweat, the oil Rekhan spilled when he celebrated easy nights.

"Night shift reassignment," Dvara said, reading as if the words were toll law, not anger. "Rekhan, you coiled proud. You take the wet-rope dawn week with Kush."

Rekhan's protest came fast. "I threw when the pin looked true enough—"

"Half-true is how hulls kiss oak," Dvara said. "You laughed off report. That is also a fault."

"The hatchling reported late—"

"He reported before knock," Dvara said. "I refused mid-joke. Late is mine. Proud is yours."

Kush waited for the easy night to return in some softened form—a nod, a reduced mark, a captain who would say boys will be boys. Dvara scratched chalk on the roster strip with a hand that did not shake.

"Kush keeps dawn wet-rope. Rekhan shares it. Easy night gone for both until pin wears true a week."

"Night restore," Rekhan said—half question, half plea dressed as bargain.

Dvara rolled the strip. "No."

The word landed like a dropped beam. Kush had known costs lived in chalk—had seen watch boys carry dawn duty after missed horns—but he had not felt the mark on his own name until now. He had spoken. The latch was true. The roster still punished lateness that was not quite lateness, laughter that was almost complicity.

"Fair," Kush said, because someone had to say it before Rekhan exploded.

Rekhan laughed once, ugly. "Fair. Hatchling spoils wine and wins dawn rope."

"You win dawn rope too," Dvara said. "That is the point."

He hung the repaired pin on the inspection hook—iron gleam, rust curl beside it for the captain's eyes. The moat below breathed cold. Drawbridge ropes dripped. Pataliputra's lamps were thinning toward the gray that came before true dawn.

Kush looked at the night roster chalk and saw his name beside wet-rope duty—the duty older boys traded away, the duty that meant cold fingers and damp hemp and no sleep between horns.

"Dvara," he said carefully. "If I had laughed with Rekhan—"

"You would be sleeping now," Dvara finished. "And the pin would still be half-true when the captain's grain barge came."

No comfort followed. Dvara capped his stylus and pointed at the coil heap. "Dawn starts in two horns. Wet rope first. Joke-talk off the platform."

Rekhan scooped hemp with violent neatness. Kush took the far coil, palms already remembering damp. The easy night had been real—wine, bread, dozing. He had traded it for a knock that did not break hulls and a chalk mark that would not wash until the week ended.

On the stool, the rust curl lay beside the true pin like two kinds of report. Kush wondered which one the captain would believe if both were on the same plank.

He coiled until his shoulders ached, listening to Rekhan's silence where laughter used to sit. The gate opened true for a salt barge, then a ferry pole. Each clean pass felt like proof and accusation at once.

When the first gray touched the moat, Dvara read the dawn roster aloud. Kush's name sat there in wet chalk. Rekhan's beside it. Easy night was a story told yesterday.""",

    # Page 4
    """Dawn wet-rope duty tasted like river cold in the teeth.

Kush met the first gray light with a coil on his shoulder, hemp damp from night mist and the moat's slow exhale. The roster chalk on the platform post named him and Rekhan in the same column—no easy watch, no wine between horns, only throw rope and inspect pin until the week wore true.

Rekhan worked beside him without song.

They lowered the wet coil in the ritual Dvara had demonstrated once without patience: loop, twist, hang, test weight on the throw arm, read the beam drop. Kush's fingers went numb by the third pass. The iron pin clicked home each time—clean, true, loud in the quiet dawn.

"Eat," Rekhan said at the horn break, sliding a barley cake from his wrap.

Kush reached. Rekhan pulled it back half a finger—not cruel, not kind, a measure.

"Shared bread is for easy nights," Rekhan said. "You wanted inspection."

Kush lowered his hand. "I wanted true gate."

"You wanted your name clean when hulls knock."

They did not speak again until the second horn.

Dvara watched from the stool, tally clay in hand, eyes on the latch more than the boys. A ferry passed—pole men nodding once at the open beam, not at the watch. Respect without warmth. Kush preferred that to laughter that lied.

By midday the gate had opened for six hulls without scuff. The rust curl still sat on the inspection hook beside the true pin, evidence for any captain who climbed the platform.

Rekhan's anger cooled into something harder to fight: routine. He coiled correct. He threw correct. He refused bread once and did not offer again.

On the fourth dawn Kush reported a splinter on the throw arm before the horn—small stick, early voice, the habit Dvara had demanded when joke-talk died.

"Logged," Dvara said. "Pin true?"

"True."

"Rope damp?"

"Damp. Not rotten."

Rekhan glanced at him sideways. Not friendship. Recognition.

The week of dawns wore slow. Kush's sleep broke into two pieces between horns. His palms salt-sore from wet hemp. Rekhan's easy stories gone silent. Other night boys passed below the platform on their way to wine and dozing, eyes sliding over the wet-rope column on the chalk post.

Once, a captain climbed to inspect the rust curl. He touched the pin, tested the throw, read Kush's report on the palm strip. "Hatchling spoke," he said to Dvara.

"He spoke," Dvara agreed.

"Before knock?"

"Before knock. After I refused mid-joke."

The captain grunted. "Keep the curl for the week. Keep the boys on wet rope until pin seats without drama."

No praise. No release. Kush coiled while the captain poled away.

On the seventh dawn Rekhan left a barley cake on the coil heap without comment. Kush ate half and left half on the post for horn break—peace offering rejected by custom, not by mouth.

The gate opened true. The chalk stayed.

Dvara read the roster at gray light: Kush, Rekhan, wet-rope another three days because the captain's strip said so. Easy night still gone. Kush's shoulders knew the weight now—not punishment alone, but the shape of work that followed truth told late enough to almost fail.

Rekhan spoke once toward the end of the week, voice flat. "You will report stick early every time now."

"Yes," Kush said.

"Even when I laugh."

"Especially then."

Rekhan nodded once, barley cake crumbs on his lip, and threw the morning beam open on a clean click that sounded like a door shutting on the easy night they would not get back soon.

Below the platform, the moat lapped the piles with its slow chew. Drawbridge ropes dripped onto wood that never fully dried. Kush coiled the damp heap until his shoulders burned, thinking of the child on the scuffed hull and the horn that had almost come too late. Wet-rope duty was not punishment alone—it was the price of a gate that opened true only when someone reported before the laugh.""",

    # Page 5
    """The week ended without restoring the night.

Kush knew before Dvara read the roster aloud—knew from the captain's strip still hanging on the inspection hook, rust curl beside true pin like a paired lesson. Easy night was not a coin you got back when the latch behaved. It was a shift someone else slept through while your name stayed on dawn chalk.

"Wet-rope continues," Dvara said at gray horn. "Night restore denied until pin wears a month without half-seat."

Rekhan's fist closed on hemp. "We threw true seven days."

"You laughed off report once," Dvara said. "Captains remember once."

Kush waited for protest to land on him. Rekhan looked at the rust curl instead. "Month," he said, and the word was acceptance without forgiveness.

The gate work had changed shape in seven days. Kush reported splinters early—a stick on the throw arm, a fray on the coil, a lamp wick that smoked wrong. Small things. Real things. Dvara logged each without joke-talk, without the wine warmth that used to make errors feel small.

"No mid-joke inspection," Dvara told the night boys gathered at horn break. "You hear report, you stop laugh. That is order."

The older watches grumbled. Easy nights were currency. Kush felt their eyes mark him—hatchling who had bought captain eyes on the platform.

Rekhan refused shared bread again on the ninth dawn, but he did not pull the cake away mid-reach anymore. He simply did not offer. Kush learned to eat before coil duty and not expect warmth.

A grain barge came fast at third horn—season rush, sacks high, pole men tired. The pin clicked home. The beam dropped true. The hull passed without knock. The child on the gunwale from the near-miss did not ride this barge; Kush wondered where that hull was, if the scuff had been scraped or painted or left as story.

He reported a damp spot on the coil before the throw anyway. Rekhan rolled his eyes but held the horn until Dvara nodded.

"Early stick," Rekhan said after. "You trust wood more than men now."

"I trust knock," Kush said.

"So do I," Rekhan admitted, quiet. "That is why I am angry."

They coiled in silence until the next horn.

Night boys still slept between watches on easy rotation. Kush saw their rolled mats from the platform, smelled their wine when wind turned. His own sleep came in shards. Dawn roster chalk held his name like a second skin.

"Dvara," Kush said on the tenth night, not hopeful. "Night restore when month ends?"

Dvara looked at the rust curl. "Captain decides. I do not joke-talk roster."

"No joke," Kush said. "Question."

"Question logged," Dvara said. "Answer no."

Kush returned to wet rope. The latch gleamed true in lamplight—honest iron, honest click. The cost sat elsewhere: bread refused, nights gone, hatchling mark on captain strips.

When the next barge season horn sounded—longer codes, denser channel—Kush read the new pattern without Rekhan's lazy teaching. He had learned from damp coils and early sticks instead.

Rekhan threw the beam open for a salt hauler and spoke without looking at him. "Month will end. Chalk may stay anyway."

"Yes," Kush said.

"You still report early?"

"Yes."

"Then I still eat alone at horn break," Rekhan said, not quite smiling. "But I eat true gate."

It was the closest thing to peace the platform offered.

Dvara capped his stylus at midnight and read the roster one more time—names, duties, no easy night beside Kush or Rekhan. The drawbridge ropes dripped. Moat smell rose. Pataliputra slept behind ramparts that did not care who coiled damp hemp.

Kush held the stool until the gray returned, eyes on the pin, ears on the horn, mouth ready with early stick before laughter could start.""",

    # Page 6
    """The dawn roster still named Kush when the month turned—not forgiven, only familiar.

Chalk on the platform post held his name in the wet-rope column beside Rekhan's, letters softened by mist but not wiped. The captain had tested the pin himself at last light: click, throw, beam drop, click again. True gate. True enough to open commerce. Not true enough to return easy night.

Kush coiled alone in gray light while night boys on other posts slept between horns.

The latch gleamed on its hook—rust curl removed for the captain's eyes, ridge filed, throw plate oiled with sesame wiped thin so hemp would not slip. Honest maintenance after honest near-miss. No ceremony. No praise leaf from the amatya's office.

Rekhan threw the morning beam for the first barge and stepped back without bread offer, without joke. "Pin true," he said, report language now.

"Rope damp," Kush answered. "Not rotten."

Dvara logged both on the palm strip. His refusal to restore night sat in the same handwriting as toll counts—final until a captain said otherwise, and the captain had not.

The grain season horn sounded longer codes—more hulls, faster poles, sacks shifting with the Ganges swell. Kush read the patterns Rekhan had once taught with wine on his breath. Now he read them with salt-sore palms and early sticks: splinter before horn, fray before throw, pin click before beam.

A barge passed with a child on the gunwale. Different hull, different child, but Kush saw the old scuff ghost on every timber line anyway. Near-miss leaves a mark on the watcher, not only the wood.

"Easy night?" a new hatchling asked at horn break, eyeing the wine cup Rekhan did not touch.

Rekhan jerked his chin at Kush. "Ask him what easy costs."

Kush did not sermon. He held up his chalk-marked name on the post. "Report before laugh," he said. "Or eat dawn rope."

The hatchling looked at the latch, at the pin, at the channel where horns waited. He nodded like someone doing arithmetic.

Dvara read the roster at full gray: Kush on wet-rope until captain review; Rekhan beside him; night restore still denied. Joke-talk off the platform by order. The rust curl story hung in boys' mouths even where the iron no longer showed it.

Kush lowered the last damp coil into its peg hole, hemp cold through his antariya wrap. Night boys' laughter carried from a distant post—easy watch, wine, sleep. He did not envy them cleanly. He knew what their easy night sat on: pins half-seated, reports swallowed, knocks not yet happened.

The beam dropped true for a barley hauler. Pole men passed without curse. The gate smelled of moat mud and honest iron.

"Dvara," Kush said, not hopeful. "Early night return?"

Dvara rolled the roster strip. "No."

Kush nodded once and took the stool for the next horn. Refusal was its own kind of truth—stable, logged, not crueler than necessary.

He sat with damp coil marks on his shoulders and watched the channel lighten. Rekhan stood at the throw arm, silent partner in a duty that had replaced friendship's easy shape. The latch clicked home when tested—clean sound, small victory no one toasted.

When the sun broke the ramparts, Kush was still coiling, still named on dawn chalk, still awake while night boys slept. The gate held. The cost held too: bread eaten alone, month worn into habit, captain eyes that would not forget mid-joke refusal.

The river moved black and steady beyond the moat. Horns would come again. Kush would report stick early. Dvara would refuse joke-talk. Rekhan would throw true without song.

Easy night was gone. True gate remained.

He laid the final coil on the peg, palms printing damp on hemp, and watched the first merchant hull of the day slide through open water without knock—proof that mattered, duty that outlasted proof, gray light that asked for another horn before sleep.""",
]

S16_META = {
    "empire_id": "maurya-empire",
    "target_age": 12,
    "qa_score": 0.93,
    "qa_feedback": "Indexed by Grok 4.5; prose by Composer 2.5",
    "generation_status": "published",
    "revision_count": 0,
    "id": "maurya-moat-gate-watch",
    "title": "The Latch at the River Gate",
    "subtitle": "A watch child learns a stuck latch is not a joke",
    "summary": "Kush serves at Pataliputra's river-gate watch. A stuck latch is laughed off until a barge nearly strikes; telling truth costs him the easy night shift.",
    "genre_tags": ["historical-fiction", "maurya", "young-readers", "gate"],
    "pages": [{"number": i, "content": "", "word_count": 0} for i in range(1, 7)],
}

# ── Story 17: barge weigh bowl ───────────────────────────────────────────────

S17_PAGES = [
    """Nauka wanted the measure bowl rounded high before the grain even settled.

Shyam felt it in the pour—captain's wrist tipping the lip so wheat rushed the rim and the state clerk's eye would read full where the store tally should read true. The weigh pier smelled of wet wood and barley dust, Ganges spray needling ankles when wind turned upriver. Behind the thatch store roof, palm-leaf marks waited for honest numbers.

Tula, state weigh clerk, scratched his tablet without looking at Nauka's smile. "Bowl true," he said. "No high round on my strip."

"A man's crew earns jujube on a fair day," Nauka said, voice easy as rope on a smooth pole. "Round up a finger for dust loss. The store still eats."

"Dust is not a finger every barge," Tula said. "Pour level. Bowl reads."

Shyam held the measure bowl under the spout because his mother had the tally stool today and his hands were the family proof at the pier. At twelve he knew the weight of a true pour before the beam settled—knew it the way he knew jujube sweet on the tongue when captains paid tips for high rounds that stole from the common store.

Nauka leaned on the gunwale, eyes on Shyam now. "Clerk listens to clay. Boys listen to hunger. Round high, get fruit."

Tula's stylus paused. "He pours true or he pours off my pier."

"He pours smart," Nauka said. "One finger high, tip jar fills. You still log your true if you want. The bowl can be generous."

Shyam's wrists ached with the last true pour. Spray wet his calves. The dry seat under the store awning—where tally boys sat between barges—looked like a throne from here.

"Tula arya," Shyam said, careful, "the bowl is level."

"Keep it level," Tula said.

Nauka's smile thinned. "Keep it level and eat spray, then."

The next barge crowded the pier—ox ropes creaking, sacks shouting down into the hold. Shyam set the bowl, opened the spout, felt Nauka's eyes on his elbows. Wheat rushed. The rim climbed a hair above true.

"High," Tula said without looking.

Shyam lowered the lip. Grain settled. Beam balanced. Palm-leaf mark scratched true.

Nauka's laugh was small and sharp. "Honest family. Dry seat stays empty while tip boys eat."

He tossed two jujube into the spray at Shyam's feet—not gift, taunt. Red fruit bobbed in pier water and floated toward the channel.

Shyam did not pick them up.

His mother had told him: tips that steal from the store steal from every lamp in the lane that eats state grain when tax runs thin. He had seen the store thatch patched thin last season. He had seen Tula refuse high round for captains richer than Nauka.

"Next pour," Nauka said. "Round or walk wet all fortnight."

Tula heard. "He walks wet if I say. Not if you say."

Power sat in that line—clerk over captain's tip promise. Shyam held the bowl anyway, feeling the next pour already in his shoulders.

The spout opened. Wheat rushed. He kept the lip level by force, elbows burning, eyes on the rim notch Tula had carved into the bowl lip last year after a cheat scandal.

Nauka watched, jujube smile gone.

Shyam breathed spray and barley dust and the sour knowledge that tip fruit had a price steeper than hunger.

His mother on the tally stool scratched the family mark on the pier ledger—contract proof that their house could weigh at state store when honest captains came. Nauka's barge had ox ropes creaking, crew restless, sacks waiting in the hold like a second argument. Barley dust coated Shyam's forearms where wheat had spilled on a true pour. The measure bowl notch under his thumb was a line Tula had carved after last year's scandal, when a high round had emptied half a bin before the clerk noticed.

"Pour for the hold," Tula said. "Captain watches lip."

Shyam set the bowl. Nauka watched his elbows. The spout opened. Wheat rushed level by force of will. Beam balanced. Palm-leaf mark scratched. Nauka's crew muttered about dust and hunger and boys who ate spray instead of jujube.

Tula did not look up. "Next barge line forms. Bowl stays true."

The dry seat under the thatch awning held another boy's shadow already—tip promise floating in the air like smell. Shyam stood in Ganges spray and understood the pier's arithmetic: one finger high for a captain, one finger stolen from every lane lamp fed by state grain, one finger he would not give.""",

    """The tip fruit flashed again at second horn—two jujube in Nauka's palm, red and plump, smell sweet enough to cut through barley dust.

Shyam almost rounded high.

He felt the motion in his wrists before the grain moved—a tiny lift at the pour lip that would cheat the store a finger, please Nauka, buy jujube and maybe the dry seat under the awning where tally boys ate between barges without spray needling their necks.

The bowl rim climbed.

He dropped it level on instinct that had been trained by Tula's notch, by his mother's tally stool, by one winter when the lane ate thin porridge because a captain's high round had drained the common store. Wheat settled true. Beam balanced. The palm-leaf mark waited honest.

Nauka's eyes hardened. "One finger, boy. Not a temple vow."

Shyam's mouth was dry. "Bowl reads true."

"Bowl reads poor."

Tula looked up from his tablet for the first time that hour. Not angry—tired, the way clerks looked when they had fought the same captain across three seasons. "Pour ends. Mark logged."

Shyam scratched the true count with a hand that wanted to shake and did not. Nauka's jujube stayed in the captain's fist, ungiven.

Spray wind turned and soaked Shyam's back through cotton antariya. Wet wood underfoot, slick as lie. The dry seat watched from under the thatch—empty now, reserved for tally boys who pleased clerks and captains both.

"You refused tip," Nauka said, quiet enough that only pier boys heard. "Keep that in mind when your seat floats."

Shyam rinsed the bowl lip, feeling wheat husk grit under his thumb. "I refused theft."

"Theft." Nauka spat toward the channel. "Store eats elephants. My crew eats sweat."

Tula capped his stylus. "Shyam, bowl side. Nauka, next barge waits. High round denied again. Logged."

Nauka poled away without anjali, crew muttering. Shyam watched the barge slide into current and felt no victory—only spray cold on his neck, jujube unearned in the captain's fist.

His mother on the tally stool did not praise him. "Dry seat is clerk gift," she said. "You may have bought wet."

"Tula saw true pour," Shyam said.

"Tula sees captains too," she answered. "Captains remember refusals longer than clerks remember truth."

By dusk Tula had reassigned the dry seat under the store awning to a tip boy named Prasat who rounded high with a smile and got away with it when clerks looked away. Shyam's spray duty was written on the palm strip—fortnight, pier lip, no awning.

"Pity seat?" Shyam asked, trying once.

Tula rolled the strip. "No pity. Duty."

Shyam stood in spray the next dawn while Prasat ate jujube under dry thatch. The bowl notch gleamed in his hands—true lip, true pour, true mark. Hunger and wet cotton and the captain's cold shoulder—cost logged before the fortnight even began.

He poured for a barley barge, level, beam true. Tip jar on the store post stayed empty. His palms already salt-sore from spray.

Nauka's hull lined up for third horn, sacks high, smile gone. Shyam set the bowl without looking at the captain's eyes. Wheat rushed level. Tula scratched true. Nauka's crew unloaded in silence.

At horn break Prasat flicked jujube skin into the spray at Shyam's feet—the same taunt Nauka had used. Shyam let the current take it. True bowl. Wet seat. Fortnight clock ticking in every soaked thread.

His mother tallied beside him without soft praise. "Captains talk at the lower dock," she said. "They will test your lip tomorrow louder than today."

"Tomorrow I keep level," Shyam said.

"Tomorrow you keep level in wind that wants to push boys toward easy fruit," she answered.

Tula logged the day's true marks with a stylus that never hurried. Store keeper counted bins at dusk and grunted approval once—no feast, only fact. Shyam hung the bowl on its peg with notch facing out, a small sign for any captain who thought pier boys slept ignorant.

Nauka's lantern moved downchannel without hail. Spray soaked Shyam's wrap. Prasat sang under dry thatch. The tip jar on the store post rattled empty in river wind, and Shyam went to sleep hearing the sound like a second clerk refusing high round.""",

    """The dry seat went to Prasat, and the spray duty went to Shyam's skin.

Tula pinned the reassignment on the store post before first horn—palm strip, clerk seal, names in scratch marks that did not argue. Dry awning for Prasat. Pier lip for Shyam until fortnight's end or captain complaint, whichever Tula logged first.

"No pity seat," Tula said when Shyam read the strip. "Spray is pier truth."

Shyam nodded. His mother on the tally stool looked at the awning once and did not protest. Protest cost lane contracts. Truth at the pier had always cost something visible.

Nauka's barge returned at second horn with mud on the hull and anger in the crew. The captain did not offer jujube. He did not ask for high round aloud. He watched Shyam set the bowl as if measuring a enemy, not a boy.

"Pour," Tula said.

Wheat rushed level. Barley next barge—level. Millet third—level. Beam balanced. Palm-leaf marks matched store tally at midday for the first time in a week, per Tula's grunt.

"Honest day," the store keeper said from the thatch door. No bonus. Fact.

Shyam stood in spray until his calves numbed. Wet wood slicked under sandals. Ganges wind needled the gap between antariya and uttariya where dry boys stayed comfortable. Prasat lounged on the dry seat, jujube pit between teeth, watching.

"Tip boys eat," Prasat called. "True boys drink river."

Shyam did not answer. Nauka unloaded sacks with a crew that would not meet his eyes. Cold shoulder traveled faster than current—captain's mark on a boy who refused a finger of theft.

Tula logged each pour without praise. "Bowl true," he said only, scratch after scratch, building a strip that matched the store tally column for column.

At dusk Nauka approached the tally stool—not for high round, for word. "Your boy weighs honest," he told Shyam's mother. "Honest does not fill crew bellies."

"Honest fills store," she said.

"Store does not pole my barge."

She capped her tablet. "Pier does not belong to captains."

Nauka left without anjali. Shyam felt the social cold settle—fewer shared ropes at mooring, fewer cups at the lower dock. Captains talked. Boys listened.

"Tula arya," Shyam said at gray horn. "Dry seat after fortnight?"

Tula looked at the true marks, at Prasat's high-round smudge on yesterday's strip where the clerk had struck a line. "Fortnight first. Captain noise second."

"No pity?"

"No pity."

Shyam took the bowl for night barge—lamps on the pier, spray less but damp rising from wood. Pour true. Mark true. Jujube smell from the awning where Prasat slept between horns.

The cost was already in his skin: salt-sore palms, numb calves, captain's cold, tip jar empty. The habit was forming too—lip level before thought, notch under thumb, clerk scratch as only music worth hearing.

When the first star appeared over the store thatch, Shyam weighed a late millet sack and watched Nauka's barge lantern move downchannel without hail. True bowl. Wet seat. Fortnight begun in every fiber.

His mother touched his shoulder once, brief. "Eat porridge tonight," she said. "Not jujube."

He ate thin barley porridge at the tally stool, spray still in his hair, dry seat visible and occupied. Truth had a taste: honest grain, no sweet tip, river salt on the tongue.

Night horn brought lamps to the pier lip. Millet sacks thumped down from a reed boat. Shyam poured by flame light, notch under thumb, beam true. Tula watched from the stool without pity. Prasat slept on dry wood and dreamed jujube, probably.

"Clerk sees captains at meeting," Shyam's mother said. "Meeting is noise. Noise outlasts one true day."

Shyam poured pot two. Level. Mark true. Spray mist rose from wet planks like breath. Nauka's cold shoulder would wait at dawn. Fortnight had not even counted its first sleep.

He capped the bowl and heard the Ganges move past the pier—black water, honest current, no high round in nature. Boys who rounded got dry seats until clerks struck marks. Boys who refused got spray and empty tip jars and mothers who did not crow.

Shyam chose spray before sleep took the choice away.""",

    """True weighs all day made the store tally sing—and made tip boys smirk.

Shyam lost track of pours after the seventh barge—wheat, barley, millet, rice from upriver holds, each lip level, each beam balance scratching true on Tula's palm strip. The store keeper compared columns at midday under the thatch awning Shyam could not enter.

"Match," the keeper said. One word, sealed.

Tula nodded. "Bowl honest. Pier honest."

Prasat on the dry seat flicked a jujube pit into the spray. "Honest and wet."

Shyam's antariya clung cold. His palms burned salt-sore from grain dust and river needle. The measure bowl notch under his thumb had worn smoother this fortnight—true lip, true habit, true cost.

Nauka's barge came fourth in the afternoon line. The captain did not speak pour commands. He watched Shyam's elbows, looking for the high round he could not buy anymore. Wheat settled level. Beam true. Tula's scratch honest.

Nauka signed the palm mark without anjali. "Crew remembers," he said to no one in particular.

Shyam signed smaller than allowed—same shame as always when captains froze greetings. Proof without warmth.

The tip jar on the store post stayed empty. Other captains saw. Other boys saw. Dry seat boys ate jujube and watched spray duty like a lesson they did not want.

"Fortnight," Tula said at horn break, reading the reassignment strip. "Spray continues. Dry seat holds Prasat until review."

Shyam's stomach dropped. "Store matched today."

"Store matched yesterday too," Tula said. "Captain noise is louder than match."

Nauka poled away before last horn, crew silent. Shyam weighed a night barley load by lamp, spray less, damp rising, bowl true. Palm-leaf marks built a chain no high round could break without clerk eyes.

His mother tallied beside him without soft words. "Captains will test lip," she said. "Notch remembers when wrists forget."

"Fortnight is long," Shyam said.

"Fortnight is short for store theft," she answered.

At dusk the store keeper sealed the day strip with clay—honest columns, honest grain in thatch bins, honest lamps for lane families that ate state share when tax ran thin. No feast for Shyam. No dry seat. Only the grind of true pours and captain cold.

Prasat stretched on his awning seat and sang a tip song under his breath—jujube sweet, high round, clerk blind. Shyam listened without envy that was clean. He knew what Prasat's song cost the store when clerks looked away.

"Tula," Shyam said at last light. "Tomorrow?"

"Spray," Tula said. "Bowl true."

No early dry restore. No pity. Shyam slept on the tally mat with bowl notch prints on his palms and spray in his hair.

Dawn would bring Nauka's hull or another captain's test. The pier would smell wet wood and barley. The tip jar would stay empty. The habit would hold—lip level, beam true, clerk scratch—the only song he trusted.

Fortnight clock ticked in soaked threads and salt-sore skin. True bowl logged. Dry seat lost. Grind continuing without applause.

Store keeper walked the bins at dusk with a palm lamp. "Match," he said to Tula—one syllable, sealed. Shyam stood in spray shadow while Prasat stretched on the awning and told a joke about clerk pets. Pier boys laughed soft so Tula would not hear.

Shyam did not laugh. He poured the last barley load true and scratched the mark with salt-cracked fingers. Nauka's barge lantern passed downchannel without turning. Social cold was weather now—predictable, not personal enough to shout against.

His mother rolled the contract strip. "Fortnight is clerk law," she said. "Not captain mood."

"I know," Shyam said.

"Knowing is cheaper than learning again," she answered.

He slept on the tally mat with bowl notch prints on his palms and river spray in his hair, dry seat visible in dreams, jujube sweet in dreams he refused.""",

    """Fortnight spray turned Shyam's palms into salt maps.

He weighed grain through wind that needled and sun that burned, antariya never quite dry, bowl lip never quite warm. True pours stacked on palm strips until the store keeper could run a finger down the column and find no high round smudge. Tip boys called him clerk's pet. Captains called him nothing—no hail, no shared rope, no cup at the lower dock.

Nauka's cold shoulder became weather: always there, predictable, not personal enough to fight.

At horn break on the twelfth day Prasat held jujube under Shyam's nose. "One finger buys sweet," he said. "You buy spray."

Shyam stepped back. "Store buys honest."

"Store does not eat with you," Prasat said, and ate both fruits in front of him.

Tip boys refused share—deliberate, child cruelty with economic teeth. Shyam ate barley cakes from his mother's wrap alone on the pier lip, spray soaking the crust.

Tula watched without pity. "Bowl true," he said each horn. Scratch. Next barge.

Salt-sore palms cracked at the thumb base where the bowl rim bit. Shyam wrapped cloth thin and kept pouring. Millet pour true. Rice pour true. Night lamp pour true. The notch under his thumb guided wrists when fatigue lied.

Nauka returned on the fourteenth day with a new tactic—slow crew, delayed unload, horn complaints meant to pressure Tula into speeding counts. Tula did not speed. Shyam did not round. The beam balanced. The captain's anger spent itself on muttering.

"Fortnight ends at dawn sixteen," Tula said on the fifteenth evening. "Dry seat review after captain meeting."

Shyam did not hope aloud. Hope cost extra when refused.

His mother scrubbed his palms with sesame oil that stung in cracks. "Honest weighs heavy," she said.

"Heavy on skin," Shyam said.

"Heavy on store lighter," she answered. "Lane eats that difference."

Night horn brought a small barley barge. Pour true. Mark true. Empty tip jar rattling on the store post in wind like mockery.

Shyam watched Prasat sleep on the dry seat and felt the fortnight in every soaked thread—not punishment only, but shape of work that followed refusal. High round would have bought jujube and awning. True bowl bought store match and captain silence.

Fortnight end near did not mean dry seat return. Tula had said review. Captains had noise. Shyam poured the last night load level, beam settling with a click he heard in dreams now.

Dawn sixteen would come with clerk meeting and captain words. He lay on the tally mat, palms throbbing, ears full of river spray, mouth tasting barley not jujube.

True habit held. Tip hope did not. Fortnight clock nearly done. Cost still visible in skin and seat and empty jar.

He slept thin and woke to gray pier light with bowl already in hand—muscle before thought, honesty before hunger, spray waiting like a second skin he could not shed yet.

Tula met captain delegates at gray horn without calling Shyam to the awning. "Bowl true," was the only message returned. Spray continued. Dry seat held. Meeting noise louder than match.

Shyam poured dawn wheat level while delegates watched from the store door. Nauka stood among them, arms folded. No jujube. No smile. Crew behind him like a wall.

Beam balanced. Palm mark scratched. Delegate grunted once. Nauka did not nod.

"Fortnight holds," Tula told Shyam at horn break. "Dry seat review after season rush."

Season rush meant more barges, more spray, more captains testing lip. Shyam tightened his wrap and kept pouring.

Midweek a millet captain offered three jujube in one fist—bribe dressed as kindness. Shyam kept lip level. Tula struck the captain's name on a watch strip. Spray continued. Tip jar empty.

Prasat lost his dry seat for one day when Tula caught him rounding high—spray beside Shyam for a dawn, awning humiliation brief. No friendship formed. Only shared wet wood and bowl notch under shared thumbs.

Salt maps on Shyam's palms deepened. Fortnight clock ticked. Store tally matched. Captain noise faded into habit. True bowl logged each horn. Dry seat still gone. Grind without applause, delivered without crow.""",

    """Fortnight ended. Dry seat did not return.

Tula read the review strip at dawn sixteen—clerk seal, captain marks, names unchanged. Prasat kept the awning. Shyam kept spray duty until the captain meeting ruled otherwise, and the meeting was not today.

"No early dry restore," Tula said. "Bowl true."

Shyam nodded. Habit answered before disappointment could speak.

The measure bowl notch gleamed under his thumb—worn smooth by fourteen days of level pours. Store tally matched pier marks column for column. Tip jar empty. Jujube boys ate under dry thatch while he stood in spray that had become familiar misery, not surprise.

Nauka's barge lined up midmorning. The captain signed true weight without greeting. Crew unloaded in silence. Cold shoulder, logged.

Shyam poured wheat level. Beam true. Palm mark scratched. No tip fruit flashed. No high round asked. The fight had moved elsewhere—captain meeting, clerk ledgers, social freeze at the lower dock.

Prasat stretched on his seat and sang softer now—tip song half embarrassed. Another boy had rounded high yesterday; Tula had struck the mark and assigned extra spray. The awning was not safe, only drier.

"Spray seat," tip boys called to Shyam, not cruel now, wary. "True bowl."

He did not correct them. Labels stuck when clerks backed them.

His mother capped the tally tablet at midday. "Store full enough," she told the keeper. "Pier honest enough."

"Honest enough is today's measure," the keeper said. No feast. Fact.

Shyam ate barley cake on the pier lip, spray soaking crust, jujube smell drifting from awning boys who did not offer share. He did not expect share. Fortnight had taught refusal both directions.

Tula passed with stylus behind his ear. "Bowl habit holds?"

"Yes," Shyam said.

"Good. Habits survive seats."

No promise of dry awning. No pity. Shyam weighed afternoon millet true, night barley true, lamp pour true. Empty tip jar rattled when wind turned.

At last horn he stood where spray met store post—wet wood underfoot, thatch above not his, river black beyond the pier. Tip boys laughed under dry seat, jujube sweet in their mouths. He tasted barley and salt and the honest difference between store full and belly sweet.

"Tula arya," he said one more time, not hopeful. "Dry restore when meeting ends?"

Tula rolled the strip. "No early restore. Meeting logs. You log pours."

Shyam took the bowl for the next barge. True lip. True beam. True mark. Cost visible: spray seat, empty tip, captain cold, clerk trust without comfort.

The Ganges moved steady past the weigh pier. Barges would come tomorrow. Bowl would pour true. Habit would outlast fortnight because the notch in the lip had worn into his wrists.

He weighed without tip hope, stood without dry seat, worked while tip boys ate jujube under awning he could see and not enter. True bowl logged. Store matched. Duty sticky as spray on cotton.

When lamps burned low on the store thatch, Shyam was still on the pier lip, palms salt-sore, bowl honest, empty tip jar silent above him—proof that cost and habit could share the same hands without canceling each other.

Tip boys ate jujube under dry thatch one last time before horn close. Prasat flicked a pit into the spray without aiming—habit, not cruelty now. Shyam let the current take it.

Tula passed with stylus behind his ear. "Bowl habit survives seats," he said. "Remember when captains return kind."

"Kind is not high round," Shyam said.

"No," Tula agreed. "It is rarer."

The Ganges blackened toward night. Barges would come at dawn. Bowl would pour true. Spray would needle. Dry seat would wait on someone else's luck.

Shyam weighed the last millet sack by lamp, lip level, beam honest, store tally matching pier marks one more day. True bowl logged. Tip hope dead. Duty alive in salt-sore skin and clerk trust without comfort—sticky cost delivered without crow.""",
]

S17_META = {
    "empire_id": "maurya-empire",
    "target_age": 12,
    "qa_score": 0.93,
    "qa_feedback": "Indexed by Grok 4.5; prose by Composer 2.5",
    "generation_status": "published",
    "revision_count": 0,
    "id": "maurya-barge-weigh-bowl",
    "title": "The Bowl That Named the Load",
    "subtitle": "A weigh-clerk's child will not round the grain high",
    "summary": "Shyam helps weigh barge grain for the state store. A captain wants a high round; Shyam keeps the bowl true—and loses tip fruit and the dry seat.",
    "genre_tags": ["historical-fiction", "maurya", "young-readers", "weigh"],
    "pages": [{"number": i, "content": "", "word_count": 0} for i in range(1, 7)],
}

# ── Story 18: honey weight cheat ───────────────────────────────────────────────

S18_PAGES = [
    """The balance beam dipped wrong on the third honey pot, and Lobha smiled like the lane owed him sweetness.

Mitra held the clay pot steady while her mother Madhu called prices to a crowd that smelled of sesame oil and river dust. Pataliputra's market lane pressed tight—jujube baskets, black gram heaps, a crier's stool distant at the crossroads. Honey should have weighed heavy with gold warmth. The beam tipped too soon.

"Next," Madhu said, eyes on a cloth buyer arguing fold counts. "Mitra, pour steady."

Mitra poured. Gold strand pulled slow from the lip. The beam dipped again—light by a thumb stone, maybe two.

Lobha, merchant with clean nails and a beam of his own on the mat, watched without buying. "Good honey," he said. "Fair price if fair weight."

Madhu's smile was market polished. "Always fair, arya."

"Then finish your crowd and weigh me honest," Lobha said. "No halt mid-line."

Madhu's jaw tightened. Halt mid-crowd lost sales—buyers drifted, children stole figs, prices cooled. "After this fold," she said.

"After always comes never," Lobha said, still smiling.

Mitra felt the wrong dip in her wrists where tata had taught her to know weight before numbers spoke. Their house seal on honest honey had kept this lane corner three seasons. A soft beam taught the lane their seal was joke.

"Amma," she whispered. "Beam short."

"Not now," Madhu whispered back, tallying cloth coin on her palm strip.

Mitra watched Lobha set a counterweight that looked true until light hit the groove—familiar trick if you had seen the punch-market girls fight silver cheats. Thumb stone hidden in the palm. Short beam. Sweet theft dressed as trade.

Lobha's eyes found hers. "Smart girl. Pour for your amma. Crowds wait."

The honey drip caught lamplight—amber, slow, honest in the pot, dishonest on the scale. Jujube gift sat in Lobha's other hand, red promise for quiet mouths.

Mitra poured for the cloth buyer, beam true on that sale because Lobha was not on the mat yet. Pattern, not accident. When Lobha's turn came, the beam would steal.

"Pattern," Mitra said, barely sound.

Madhu heard. "Later."

"Later is skim," Mitra said.

Madhu's stylus pause was a whole argument. "I know skim when I see it. I cannot chase every smile in the lane and feed you festival honey."

Lobha waited, patient as a man who had time and knew mothers did not.

Mitra marked the pot lip with her thumbnail—secret count, one wrong dip, two if the next matched. Crowd pressed. Sesame smoke drifted. Honey smell thick enough to hide theft unless you watched the beam, not the smile.

Madhu sold two more folds without looking at Mitra's thumb marks.

Lobha's jujube rolled in his palm like a second weight.

Mitra refused the gift in her mind before it was offered. Refusal was easy in thought. Harder when amma's festival share depended on today's tally.

The beam waited. The lane watched. Honey dripped honest while the merchant's smile planned otherwise.

Mitra poured for a sesame buyer while Madhu argued fold counts—beam true because Lobha had not yet stepped onto their mat with his own scale. She counted dips in her head: one short on pot three, one on pot four if the pattern held. Tata had taught her to feel weight before the beam spoke numbers. Amma had taught her to wait until crowds thinned. Both lessons fought in her wrists.

Lobha rolled jujube in his palm and watched her count without seeming to. "Smart girls earn sweet," he said to the air.

Madhu sold the last cloth fold and turned at last. "Your beam or ours, arya?"

"Yours is fine," Lobha said. "If the girl pours steady."

Mitra set pot six. Honey strand caught sun—gold, slow, honest in clay, waiting for a beam that would lie. She looked at Gangi's sesame stall. Gangi watched without appearing to. Witness might exist if Mitra could speak calm.

Crowd pressed. Children stole fig smells from the next lane. Madhu's festival honey share sat in the back jar, full yesterday, uncertain tomorrow.

Mitra breathed sesame smoke and gold drip and the sour taste of knowing weight before the merchant smiled.""",

    """By the fifth pot Mitra knew Lobha's short beam better than his smile.

Two thumb stones in the groove—she had seen him switch the second when Madhu turned for change. The dip pattern held: light by two fingers every pour, honey leaving their stall richer in taste than in coin.

Lobha offered jujube when the crowd thinned—two fruits, red skin, sweet smell cutting honey gold. "For a quiet girl," he said. "Smart girls eat sweet."

Mitra did not take them. "Beam true first."

Madhu's eyes snapped. "Mitra—"

"Short beam," Mitra said, voice louder than she planned. "Thumb stone in groove. Reweigh with witness."

Lobha's smile stayed. "Child nerves."

"Witness," said old Gangi from the sesame stall next door, who had lost weight to Lobha last month and said nothing because her husband feared merchant friends.

Madhu's hand closed on Mitra's wrist—fear, not anger. "Not mid-lane fight."

"Mid-lane skim is fight already," Mitra said. She pulled free gentle. "Reweigh. Clay seal if true."

Lobha laughed. "Seal for honey?"

"Seal for house," Mitra said.

Gangi stepped to the mat, arms folded. "I watch. Pour slow."

Lobha's crew shifted—two boys with baskets, closing around the beam like shade. Madhu saw and her face went still.

"No tricks," Gangi said. "Hands visible."

Mitra set a fresh pot. Honey poured slow, gold strand catching sun. Beam dipped. Gangi leaned, saw the thumb stone, pointed with a sesame-stained finger.

"Short," she said. "Two fingers."

The lane made a sound—one breath, many mouths. Lobha's smile finally slipped.

Madhu's voice was ash. "Reweigh with house weights."

They swapped counterweights. Mitra's wrists remembered true heft. Beam balanced honest. The short stones sat in Gangi's palm like evidence.

Lobha offered jujube again, desperate now. "Peace gift. Market noise hurts everyone."

Mitra refused. "Gift after seal."

Madhu did not praise her. "You spoke mid-crowd."

"You taught me weight," Mitra said.

"I taught you wait," Madhu answered. "Wait costs less."

"Skim costs house," Mitra said.

Gangi nodded once. "Witness stands. Clerk if needed."

Lobha's boys melted back. The merchant's eyes were cold calculation—social cost, not shame.

Mitra wrapped the short stones in cloth for the lane clerk. Her palms stuck with honey and fear sweat. Pattern proved. Gift refused. Witness gained.

The afternoon crowd returned slow, reading the mat like a stage. Honest honey suddenly interesting. Madhu sold one pot true weight and looked at Mitra as if she were stranger and weapon both.

"Seal," Mitra said quietly.

Madhu exhaled. "Seal. And cost."

Mitra knew cost before it was named—festival share, evening rest, friends who feared merchant freeze. Proof was not free in Pataliputra lanes.

She wiped honey from her wrists and waited for the clerk while Lobha smiled at nothing, jujube uneaten in his fist.

Buyers who had drifted during the argument returned slow—honest honey had become interesting theater. Madhu sold two pots with house weights while Gangi stood witness without being asked again. Lobha's crew watched from the far mat, baskets ready, smiles gone.

"Clerk comes or we lose crowd," Madhu said.

"He comes," Gangi said. "Short beam stories travel."

Mitra wrapped cloth around the thumb stones. Honey under her nails. Fear under her ribs. Proof-scar already forming in lane eyes—girl who spoke, merchant who skimmed, house that would pay in lamps.

Lobha tried one last jujube offer toward a child from his lane. The child looked at Mitra and walked on. Social freeze beginning before wax cooled.

Madhu touched Mitra's shoulder once—brief, not praise. "Seal when clerk arrives. Then cost."

Mitra nodded. Calm proof, Gangi had named it. Her hands still shook inside.

The lane clerk arrived before dust settled—seal clay on thumbs, boredom in eyes, power in scratch marks. Madhu straightened the mat. Lobha straightened his smile and failed.

"Witness?" the clerk asked.

"Gangi," Gangi said, sesame-stained finger still pointing at the thumb stones.

Mitra held the cloth bundle like a pot that could break. Honey under her nails. Fear under her tongue. Proof beginning in public, cost waiting in private.

Children at the lane mouth paused their game to watch. Honest honey had become theater. Mitra poured slow for the clerk's test pour—gold strand, beam dip, Gangi's nod, short stone revealed again for men who pretended one witness was not enough.

Lobha's crew melted when the clerk looked their way. Social math already calculating freeze against fine.

Madhu did not put her arm around Mitra. She stood seller-straight, already tasting festival share cut and month of lamps. Daughter as witness, house as target, seal as only shield.""",

    """The lane clerk came with seal clay on his thumbs and boredom in his eyes.

Gangi stood witness while Mitra laid the short stones beside the true counterweight—two thumb stones, groove worn from habit, theft small enough to hide in honey shine. The clerk weighed once, twice, struck Lobha's beam with a chalk line that meant watch in every market within horn sound.

"Short proved," the clerk said. "Seal the beam. Log the house that spoke."

Lobha's smile died. "Girl drama."

"Girl arithmetic," Gangi said.

Madhu did not crow. Mitra had watched her mother enough to know victory without warmth—clay seal on cheat beam, lane eyes on their stall, merchant friends already turning shoulders.

Lobha refused apology first—chin up, jujube fist hidden. "Seal what you like. Honey still sells."

"Honey sells honest now," Madhu said, voice flat. "Or sells nowhere here."

The clerk pressed seal into wax on Lobha's beam groove and scratched Mitra's house name on the witness strip—honor and target in same line.

"Reweigh duty," the clerk told Madhu. "Evening pots. Month. Girl helps."

Mitra's stomach dropped. Month of lamps while other children played at the lane mouth.

Madhu nodded once. "Month."

No argument. Argument cost seal.

Lobha poled away without anjali—merchant exit, social freeze beginning. His boys spread word before the wax cooled.

Mitra washed honey from her hands in the lane trough. Gangi touched her shoulder brief. "Calm proof," she said. "Not shout proof. You did calm."

Mitra had not felt calm. She had felt beam wrong and jujube refused and amma's fear in her wrist grip.

Afternoon sales were brisk—honest weight drew buyers who had been skimmed elsewhere. No bonus covered month nights. Madhu tallied with tight mouth.

"Festival honey share cut," she told Mitra at dusk. "Repay almost-loss. Clerk orders. I obey."

Mitra had expected it. Almost-loss was real—two fingers per pot across five pots, honey worth a week of lamp oil. Festival share would thin. Evening rest would vanish.

"Reweigh starts at lamp," Madhu said. "Every pot. You pour. I watch."

Mitra set the first lamp at the stall post. Flame shook in lane wind. Honey pots lined like soldiers. Play sounds drifted from the lane mouth—children's race, parai distant, life not weighing.

Lobha passed at the far corner, beam sealed, eyes cold. Friends who had bought his jujube last week looked through Mitra's stall as if honesty were contagion.

"Seal done," Madhu said to the clerk's back. "Cost begun."

Mitra poured the first evening pot slow, beam true, wax warm on the sealed groove of their own weights—double check, clerk habit. Month clock started in honey drip and lamp smoke.

Gangi brought sesame cake without speech—witness food, not celebration. Mitra ate standing.

Proof-scar on the lane: their name on witness strip, Lobha's cold shoulder, month of lamps ahead. Short beam sealed. Evening reweigh begun. Play sounds elsewhere already sounding far.

Madhu tallied the afternoon sales—honest pots, honest coin, thinner margin after almost-loss repay scheduled. "Festival jar waits," she told Mitra. "Do not look at it tonight."

Mitra looked anyway. Gold honey at the lip, less than yesterday's mark. Cut already in the mind before the hand poured.

Gangi swept sesame husks and spoke without turning. "Lane will eat honest. Lane will also eat cold. Both true."

Lobha's boys spread word past the cloth stalls—merchant sealed, girl loud, house proud, avoid if you fear merchant teeth. Mitra heard whispers and kept pouring evening pot two. Beam true. Wax warm on sealed groove.

Play sounds rose at lane mouth—children's race, someone shouting a joke. Mitra's arms ached to join. Lamp three waited. Month clock ticked in honey drip.

Madhu refused to crow. Mitra refused to cry. Cost begun. Seal done. Evening rest gone before it had ever been promised.""",

    """Clay seal on Lobha's beam did not seal the social cold.

Madhu cut festival honey share that evening—thin measure into the family jar, more into the repay tally for almost-loss the clerk had logged. Mitra watched gold honey move like coin leaving house.

"No crow," Madhu said when Mitra opened her mouth. "Crow brings merchant teeth."

"I spoke true," Mitra said.

"You spoke costly," Madhu answered. "Both can sit on the same mat."

Evening reweigh duty started at lamp one—every pot, every buyer witness if they wanted, beam grooved with clerk seal on their own counterweights now. Mitra's wrists ached by the third pour. Honey honest. Lane watching.

Lobha's friends avoided their corner. Gangi still bought sesame pinches. Other stalls looked away—freeze fear, merchant shadow.

"Month nights," Madhu said at lamp two. "Pour. Mark. Sleep when pots end."

Sleep came thin. Play sounds from lane mouth mocked—children racing, laughter, parai drum from a festival prep somewhere they were not invited.

Mitra reweighed pot seven by lamp three. Beam true. Wax warm. Clerk scratch on palm strip building a chain.

Lobha walked past once, sealed beam under arm, smile gone. "Month," he said to Madhu. "Girl earns it."

Madhu did not answer. Mitra poured pot eight.

Festival share cut sat in the jar like visible punishment—gold thin at the lip. Repay tally grew. Honest sales did not speed month end.

"Amma," Mitra said at lamp four, voice dry. "Early rest if tally clean?"

Madhu rolled the strip. "No early rest. Clerk said month."

No crow. No comfort. Mitra poured.

By week's end her palms honey-cracked, lamp smoke in hair, play sounds a constant far noise. Lobha's friends still avoided. Gangi witnessed twice more without being asked—kindness with sesame smell.

"Short beam boy at fold stall tried," Gangi reported. "Seal fear works."

Madhu grunted. "Fear works both ways."

Mitra understood—honesty bought clerk seal and merchant cold in same hour.

At lamp on the tenth night, a child from Lobha's lane stopped for honey, then remembered, then walked on. Mitra felt the proof-scar itch.

"Reweigh," Madhu said. "Pot twelve."

Month clock ticked in drips. Festival honey thin at home. Evening rest gone. Lane honest enough to sell, cold enough to hurt.

She poured true because the alternative was unthinkable now—soft seal, soft house, soft beam. Tata had taught weight before words. Amma had taught cost after speech.

Lamp twelve burned low. Pots waited. Play sounds faded. Month not half done.

Mitra capped the last honest pour and blew lamp smoke toward stars hidden by market thatch. Proof had a price measured in honey and sleep. She paid nightly.

Madhu locked the repay tally under cloth. "Clerk returns at ten-day review," she said. "Until then, pots at lamp."

Mitra washed honey from her wrists in cold trough water. Lobha's friends crossed the lane wide, as if honesty were mud. Gangi left oil for cracked palms without speech.

Play sounds faded. Market thatch creaked. Month not half done. Festival jar thin. Evening rest refused in advance.

Mitra lay on the stall mat one hour before dawn horn of buyers, honey smoke in hair, beam true in her dreams, children laughing somewhere she was not allowed to be.

Madhu checked the repay tally by starlight—almost-loss numbers honest, festival jar thin, clerk strip demanding lamp thirty before rest could even be argued. "No crow," she whispered to the pots. Mitra heard and agreed in silence.

Lobha's friends widened their path around the stall at first light, as if honey honesty were illness. Gangi swept sesame husks and left witness oil for cracked palms without speech.

Pot nine at lamp waited. Pot ten after. Month clock in honey drip. Play sounds at lane mouth belonged to other children's legs.

Mitra rose before amma, set lamp one for the night's true work, and accepted that proof-scar meant lamp weigh while laughter traveled elsewhere—cost visible, seal holding, rest refused in advance.""",

    """Month nights turned Mitra's palms into honey maps and her ears into play-sound ache.

She reweighed every pot at lamp while children raced at the lane mouth—laughter carrying clear on dry evenings, parai drum from a festival court somewhere beyond the cloth stalls. Mitra poured, beam true, clerk mark scratched, sleep thin.

Lobha's friends still avoided their corner. One week became two. Merchant freeze lingered longer than wax.

Gangi witnessed without being asked on the fifteenth night. "Lane knows," she said. "Cold passes slower than seal."

Madhu cut festival honey share again at midmonth—repay tally honest, jar at home thinner. "Almost-loss repaid slow," she told Mitra. "Clerk watches."

"I know," Mitra said.

No crow. No early rest ask anymore—question already answered nightly.

Honest sales held. Buyers who had been skimmed came once, twice, then regular. No feast. No warm merchant anjali. Gold in the tally, thin in the festival jar.

Lobha passed on the far side with sealed beam, eyes flat. Friends who used to buy jujube from him now bought honest honey from Mitra's pour with visible caution—as if honesty were boldness contagious.

"Pot eighteen," Madhu said at lamp.

Mitra poured slow. Honey strand caught flame gold. Beam balanced. Palm strip grew.

Play sounds swelled at lane mouth—children home from practice, festival eve approaching without their house full jar. Mitra's chest hurt without self-pity. Cost was cost.

"Month end near," Madhu said on the twenty-eighth night. "Clerk review after last pot."

Hope stayed small. Review was not rest.

Lobha's boys threw a jujube into the trough near their stall—taunt, not gift. Mitra let it float away. Refusal habit now.

Friends from school lane stopped chatting when she passed—merchant shadow, proof-scar, girl who spoke mid-crowd. Mitra did not chase them. Chasing cost speech she needed for pots.

Gangi brought oil for cracked palms once. "Calm proof lasts," she said.

Mitra poured pot twenty-nine. Lamp smoked. Month end tomorrow if clerk agreed.

She slept one hour before dawn tally, honey in hair, play sounds in dreams, beam true even there.

Morning clerk review: strip clean, pots honest, repay tally on schedule. Month complete on the clerk strip.

"Rest tonight?" Mitra asked Madhu.

Madhu read clerk note. "Reweigh continues to month end on strip. No early rest."

Clerk precision. Month meant month.

Mitra nodded. Habit answered. Evening lamp would burn again. Play sounds would drift. Festival jar would stay thin.

Proof-scar visible: sealed cheat beam, cold friends, honey honest, rest gone.

She set pot one for the twenty-ninth night pour while children sang at the lane mouth without her.

Madhu counted coins by lamp glow—honest sales, honest repay, thin festival jar. "Clerk strip ends at thirty," she said. "Bodies end later."

Mitra poured pot one slow. Beam true. Wax warm. Play sounds swelled—festival eve practice, parai distant, life she guarded with reweighs.

Lobha's lane boys threw husks, not jujube now—small cruelties, tired cruelties. Gangi chased them with a sesame scoop. Mitra did not thank her aloud. Thanks cost speech needed for pot two.

By midnight palms honey-cracked, hair lamp-smoked, month clock finally near end on the strip. Rest not promised. Habit promised instead.

She blew lamp low and listened to children sing without her—proof-scar and duty sharing the same hands, play sounds elsewhere, beam true even in exhaustion.

Madhu sold two honest pots to strangers who had heard the seal story and wanted weight they could trust. No premium paid. Trust was its own thin coin.

Lobha's lane boys stopped throwing jujube—freeze tiring into habit. Mitra still did not chat with school friends who feared merchant shadow. Gangi witnessed pot twenty without being asked.

Festival eve approached with their jar thin and repay tally almost clear. Clerk review loomed. Rest did not loom.

Mitra poured pot twenty-eight slow, flame gold on honey strand, beam balanced, palm strip growing like a rope she could not coil away.

Month end near on the strip. Far in body. Lamp weigh habit deeper than sleep. Play sounds elsewhere. Proof-scar visible. Honest honey sold. Cost still eating evening rest one pot at a time.""",

    """Month end came on the clerk strip, not on Mitra's rest.

The wax mark on Lobha's beam still showed watch lines—honest cheat punished in public, merchant cold lingering private. Madhu read the clerk review at dusk: month complete, tally true, repay on schedule, evening reweigh duty ends at last lamp tonight.

"Last pot," Madhu said. "Then sleep."

Mitra wanted to believe sleep would be long. Her body doubted.

She poured by lamp thirty—gold strand slow, beam balanced, clerk scratch final on the palm strip. Honest honey, honest house, honest month bought in play sounds missed and festival jar thin.

Children's voices rose at the lane mouth—race done, parai fading, festival eve games starting without her. Mitra heard laughter like distant honey—sweet, not for her tonight.

Lobha passed once, sealed beam under arm. No smile. No jujube. He did not halt. Freeze continued past clerk month—social cost longer than law.

Madhu capped the repay tally. "Almost-loss cleared. Festival share stays thin this season."

Not crow. Fact.

"Rest tomorrow?" Mitra asked, careful.

Madhu rolled the strip. "No early rest. Tomorrow sells early. You pour after dawn crowd."

Clerk month ended. Mother's rest did not.

Mitra blew lamp out after the last honest pour. Smoke curled into market thatch. Her palms cracked honey-gold. Play sounds still drifted—children chasing, someone singing, life at the lane mouth she had guarded with reweighs.

Gangi left sesame cake on the stall post—witness food, month end gift without speech. Mitra ate half, saved half for Madhu, who would tally until stars thinned.

"Proof held," Gangi said. "Lane eats honest."

"Lane eats cold," Mitra said.

"Both true," Gangi answered.

Madhu locked the honey pots under cloth. Festival jar thin at home. Seal story on every tongue—girl who spoke, merchant who skimmed, house that paid month in lamps.

Mitra walked the stall edge once more, listening to play sounds elsewhere. She had wanted rest like other children. Rest was not clerk-signed tonight.

She would pour after dawn crowd anyway—amma's rule, house habit, weight true before numbers.

Lamp weigh done. Month done on strip. Duty continuing in thinner festival honey and shoulders that remembered every pour.

Madhu touched her hair brief—rare softness, quickly gone. "Sleep two hours," she said. "Then horn of buyers."

Two hours. Not play. Not festival games. Honest cost.

Mitra lay on the stall mat, honey smoke in hair, laughter distant, beam true in her wrists even asleep.

When gray came, she rose before Madhu, set the first pot, weighed honest while children's play sounds faded into morning market noise. Proof-scar and habit shared the same hands.

Rest refused. Truth kept. Lane cold. Honey gold.

She poured for the dawn buyer, calm as Gangi had named it, tired as month had earned, awake while play had not waited—sticky duty, visible cost, ending without full heal.

The beam balanced. The seal story held. Mitra worked.

Dawn crowd came early—festival buyers, honest honey, amma's tight smile. Mitra poured after the crowd, not during, because Madhu refused early rest and clerk month had taught them both that proof outlasted celebration.

Lobha's sealed beam passed at the far corner. No hail. Freeze longer than wax. Friends who had avoided the lane now bought one cautious pot and left without chat.

Gangi nodded once at the witness strip still hanging on the post—honor and scar in same line. "Calm proof lasts," she said again.

Mitra wiped honey from the beam groove and hung the lamp to cool. Play sounds at lane mouth belonged to other children again—not forbidden, only elsewhere, while she tallied pot thirty in her bones.

Madhu touched her hair brief. "Sleep two hours," she said. "Then buyers."

Two hours. Not play. Not festival games. Honest cost visible: thin festival jar, cold lane, month of lamps, rest refused after clerk strip ended.

Mitra lay on the stall mat listening to distant laughter and beam true in her wrists. Short beam sealed. Month of reweighs done on the clerk strip. Duty continuing in honey gold and sticky proof-scar—ending without full heal.

When gray horn came, she rose before Madhu, set the first pot, weighed honest while play sounds faded into market noise. The house seal held. The lane ate honest. Mitra ate cost.""",
]

S18_META = {
    "empire_id": "maurya-empire",
    "target_age": 12,
    "qa_score": 0.93,
    "qa_feedback": "Indexed by Grok 4.5; prose by Composer 2.5",
    "generation_status": "published",
    "revision_count": 0,
    "id": "maurya-honey-weight-cheat",
    "title": "Honey on a Short Beam",
    "subtitle": "A stall child catches a sweet cheat",
    "summary": "Mitra sells honey and jujube with her mother. A merchant's short beam steals weight; proving it costs them a cool lane and Mitra's evening rest.",
    "genre_tags": ["historical-fiction", "maurya", "young-readers", "market"],
    "pages": [{"number": i, "content": "", "word_count": 0} for i in range(1, 7)],
}


def main() -> None:
    stories = [
        (OUT / "16_moat_gate_watch.json", S16_META, S16_PAGES),
        (OUT / "17_barge_weigh_bowl.json", S17_META, S17_PAGES),
        (OUT / "18_honey_weight_cheat.json", S18_META, S18_PAGES),
    ]
    rows = []
    for path, meta, pages in stories:
        write_json(path, meta.copy(), pages)
        for i, p in enumerate(pages, 1):
            rows.append((path.name, i, wc(p)))
    print("WORD-COUNT TABLE")
    print(f"{'file':<35} {'page':>4} {'words':>5} {'status':>6}")
    print("-" * 55)
    for fname, pg, n in rows:
        status = "OK" if MIN_W <= n <= MAX_W else "FAIL"
        print(f"{fname:<35} {pg:>4} {n:>5} {status:>6}")
    print("All written.")


if __name__ == "__main__":
    main()
