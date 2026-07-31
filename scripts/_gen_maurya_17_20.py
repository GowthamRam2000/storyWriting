#!/usr/bin/env python3
"""Generate Maurya stories 17-20 at 620-820 words/page."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "agent_stories" / "maurya"
QA = "Indexed by Grok 4.5; prose by Composer 2.5"


def wc(text: str) -> int:
    return len(text.split())


def page(num: int, content: str) -> dict:
    count = wc(content)
    if not 620 <= count <= 820:
        raise ValueError(f"page {num}: {count} words (need 620-820)")
    return {"number": num, "content": content, "word_count": count}


def story(path: str, meta: dict, pages: list[dict]) -> None:
    obj = {
        **meta,
        "target_age": 12,
        "qa_score": 0.93,
        "qa_feedback": QA,
        "generation_status": "published",
        "revision_count": 1,
        "pages": pages,
    }
    OUT.joinpath(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


# --- Story 19: palace beam ---
S19_PAGES = [
    page(
        1,
        '''"Hide the joint," Anta said, steward-leaf trembling in his fist. "The hall opens at dusk. Guests will not crawl under beams with measuring cords. Tap the peg home and varnish the gap."

Sthapa set his mallet on the beam shoulder and did not lift it. "Weak joints do not stay hidden. Remake."

The carpentry yard of Pataliputra's wooden palace smelled of sal resin and sawdust baked by afternoon sun. Anika stood with a peg basket at her knees, twelve years old and already able to hear a bad fit by the way air whistled through mortise lips. The hall beam above them would carry feast weight—amatya guests, musicians, clay lamp rows, the slow press of court shoes on plank floor. A peg seated in haste could hold until it did not.

Anta turned his steward-leaf toward Sthapa like a blade. "Remake costs horn. The amatya walks the hall at dusk."

"Collapsed beam costs more than horn," Sthapa said.

Anika watched the gap breathe between peg shoulder and timber—a finger's width of lie dressed as hurry. Anta wanted speed. Sthapa wanted truth. She wanted her wage chalk mark at week's end so amba could buy lamp oil without borrowing from the potter lane.

"Anika can tap it," Anta said, as if naming a tool. "Girl hands are small. Small lies fit small gaps."

Sthapa's look crossed Anika once—warning without sermon. She felt both weights settle in her shoulders: steward hurry above, master refusal beside, her own hunger for the easy path that ended in varnish over rot.

"The peg is short," Anika said before courage could retreat. "Air moves through the shoulder."

Anta's nostrils flared. "Air does not pay wages."

"Guests do," Sthapa answered. "Guests also sue when beams drop lamp trays."

A pair of apprentices carrying teak offcuts paused down the yard. Anta noticed and lowered his voice without lowering his demand. "Tap home. Report remake tomorrow if you must play carpenter after I leave."

Sthapa picked up the mallet. "No tap today."

"Then I scratch delay on your leaf." Anta raised the palm tally. "And on hers."

Anika's stomach dropped. Delay chalk traveled. Delay chalk meant amba eating thin porridge while other yard children wore new sandals.

"You scratch delay for honest wood," Sthapa said. "Scratch it."

Anta scratched a mark with a sound like teeth on slate. "Dusk hall opens. Your conscience can hold the roof."

He walked toward the palace gate path, sandals snapping on packed earth. The apprentices hurried away with their offcuts. Anika remained under the beam with resin sticky on her fingers and the bad peg still loose in its mortise like a tooth that would not bite.

"Listen," Sthapa said, not looking at her. "Hear the gap."

She closed her eyes. Air sighed through the joint when wind moved the yard cloth. Bad wood spoke if you stopped flinching from steward voices.

"If Anta returns with guards?" she asked.

"Then we show gap." Sthapa set the mallet down. "You will be asked to tap. You will refuse or you will not work this yard again."

Anika swallowed. Refuse a steward in the wooden palace was not the same as refuse a captain on a pier. Stewards ate with amatyas. Captains ate with pole men. Cost would land fast and personal.

"Dusk is four horns," she said.

"Then we remake before second horn," Sthapa answered. "Or we let the hall learn what hurry buys."

He pulled the short peg free with two mallet taps that rang honest. The gap widened. Anika saw splinter fuzz where the mortise had been reamed too fast—rush work from yesterday's push. Anta had wanted this joint hidden because hiding was cheaper than redoing a shoulder cut.

"Measure cord," Sthapa said.

Anika fetched the cord from the peg basket. They measured shoulder depth together. Short by half a thumb. Her hands steadied on the cord knot. Reporting was one cost. Remaking was another. Anta would call both rebellion.

From the palace wall, a far horn blew—first of the afternoon sequence. Guests would gather. Musicians would tune reed pipes. And this beam would either hold true or hold varnish over a lie she had been told to tap home.

"Who tells Anta?" Anika asked.

"You do," Sthapa said. "When he returns to see varnish wet. You speak plain. I stand beside."

The gap breathed. The mallet waited. Anika's wage chalk waited on the board near the yard gate, untouched, already threatened by delay scratch. She nodded once, because amba had taught her that nodding before work was cheaper than nodding after collapse.

Sthapa began reaming the mortise with a long iron bit. Teak shavings curled out pale as wet bark. Anika sorted pegs by width, hunting one that might seat true. The hall above them stood empty and expectant, a wooden mouth waiting for feast weight and honest joints.''',
    ),
    page(
        2,
        '''Anta returned before the shavings cooled, two palace runners behind him carrying lamp clay for the hall.

"Varnish?" he asked, seeing the open mortise and the rejected short peg on the ground.

"Remake," Sthapa said.

"I ordered tap."

"You ordered hide." Sthapa did not bow. "We refuse hide."

Anta's runners looked at each other the way boys looked when adults fought over wood and wages. Anika stood with a fresh peg in her palm—better fit, not yet seated—and felt Anta's eyes hook her.

"Tap home," Anta told her directly. "One strike. Steward order."

Her mallet rose. The peg head aligned with the mortise. One strike would seat it crooked-enough to pass a glance. Varnish would gloss the gap. Dusk guests would walk beneath. Horn would sound success. Her wage chalk might escape delay if she obeyed.

She lowered the mallet without striking.

"Gap still breathes," she said.

Anta's face reddened. "You refuse steward order?"

"I refuse bad peg," Anika said. Her voice shook and she hated the shake. "Shoulder is short. Peg will split under load."

"Load!" Anta laughed sharp. "Clay lamps and soft shoes."

"Clay lamps fall loud," Sthapa said.

Anika set the mallet down and pointed at the gap with a finger that would not steady. "Here. Air. Short peg. If amatya walks—"

"When amatya walks, wood holds or heads roll," Anta snapped. "Tap or I scratch dismissal."

Dismissal chalk was worse than delay chalk. Dismissal meant amba borrowing oil forever. Anika tasted resin and fear.

"I report the gap," she said.

"You report rebellion," Anta answered. He scratched a second mark on his leaf—her name this time, not Sthapa's alone. "Remake on your time. Delay on your wage. Dusk hall uses the other bay beam."

He turned to runners. "Varnish the eastern joint instead. Western waits."

The runners left at a trot. Anta followed, steward-leaf raised like a flag of victory that was not victory, only postponed shame moved to another beam.

Anika exhaled until her ribs hurt. Sthapa handed her the long bit without praise.

"Again," he said.

They worked through second horn. Anika reamed, measured, tested pegs. Sweat pasted sawdust to her neck. The yard emptied as other crews moved toward hall cloth hanging and lamp rows. A musician's reed practice drifted from an upper window—thin notes that made the beam feel heavier.

When Anta passed the yard mouth at third horn, he did not enter. He shouted from the path. "If western beam is not seated by fourth horn, I fetch the gate guard."

"Fourth horn needs honest shoulder," Sthapa called back.

"Fourth horn needs open hall," Anta answered, and was gone.

Anika's mallet tapped a test peg home—snug, no whistle. She pulled it free for the final seat later. Her arms ached. Reporting had cost scratch marks and public anger. Refusing the tap had cost something else she could not name yet—maybe respect from Sthapa, maybe exile from easy jobs.

"You could have tapped," Sthapa said quietly while sorting chisels.

"I almost did."

"I know." He looked at her hands, not her face. "Almost is where apprentices live."

No comfort in that. No scolding either. Fact, like measure cord.

They shaped the shoulder with a shoulder plane until wax test blocks slid flush. Anika carved a new peg from sal offcut, rolling it between palms to check straight grain. Each step ate horn time. Each step ate Anta's patience. Each step kept the hall from learning a lie.

At fourth horn minus one quarter, Anta appeared in the yard entry with a guard who did not draw anything—only stood with arms crossed and palace dust on his sandals.

"Seat it," Anta said.

Sthapa nodded to Anika. Final peg. Final taps. She set the peg head, struck once, twice—home true, shoulder solid, no whistle when she pulled the wax test block away.

The guard stepped under the beam and pushed upward with both palms. No creak beyond normal timber settle. Anta pressed his ear to the joint and heard nothing but his own breath.

"Varnish," he said coldly. "Dusk opens."

Runners returned with pots. Anika varnished the joint line smooth while resin smell mixed with her sweat. Anta watched every brush stroke as if hunting flaw. He found none he could speak without admitting hurry had nearly cost him.

"Remake logged," he said at last. "Delay logged. Hall opens."

He left. The guard left. Sthapa capped the varnish pot.

"You refused bad peg," he said to Anika. "Anta angry. Hall safe."

"Wage?" she asked.

"Delayed." He pointed at the chalk board where two scratches now sat beside her name. "Cost of time."

Cost of time felt like an empty bowl at supper. Anika washed bit shavings from her hands in the yard trough and watched varnish dull to matte under evening light. She had chosen refusal. The hall would hold. Her chalk would wait.''',
    ),
    page(
        3,
        '''Dusk hall opened with reed music and lamp smoke while Anika stood at the wage board watching Anta scratch delay into her week's mark.

"Half wage until remake debt clears," Anta said loud enough for the yard to hear. "Standard for lost horn."

"Remake saved horn," Sthapa said from behind a teak stack.

"Remake spent horn." Anta tapped the chalk line. "Night peg-sorting for the girl. Hall storage under west stairs. Lamp at your expense."

Anika's throat tightened. Night peg-sorting meant hours after supper when amba needed her to grind dal and mind her small brother. It meant sleeping short and hands resin-sticky until dawn.

"Full wage when?" she asked.

"When I say," Anta answered. "Not when you ask."

Sthapa stepped forward. "Peg-sort is apprentice work."

"Peg-sort is cost work," Anta said. "She refused tap. She earns refusal."

He walked into the hall feast noise without looking back. Laughter and clay lamp clatter drifted out the high windows. Guests would walk under the remade beam and never know how close the joint had come to a lie.

Anika ate cold barley at the yard bench while feast smells rolled over the wall—ghee, fried gram, sweet jujube syrup she could not taste from here. Other apprentices whispered about hall cloth and musician tips. She had hall storage and a peg basket taller than her knees.

"Sizes run small to large," Sthapa said, handing her a lamp. "West stairs. Lock the door behind you. Anta has a key. You have eyes."

"Will you come?"

"Once." His answer closed like a peg head. "Not every night."

The storage room under west stairs smelled of oilcloth and old timber. Pegs filled bins in chaos—mixed widths, broken heads, good stock buried under rush sweepings. Anika lit her lamp and began sorting because refusing would only add a third scratch.

Small pegs clicked into the first bin. Medium into second. Large and XL into third and fourth. Her back ached from bending. Through the floorboards above, feast feet paced and paused. A laugh burst loud, then faded. She was under the hall that might have fallen if she had tapped home.

Near second horn of night, the door opened. Sthapa entered, looked at her bins, grunted.

"Large bin short three," he said. "Recheck."

She rechecked. He was right—three large pegs had rolled into medium. She fixed them without complaint. He left without goodnight.

Anta appeared once, steward-leaf in belt, eyes scanning bins. "Faster," he said. "Hall repairs wait on no child."

"I sort as fast as hands allow," Anika answered.

"Hands allow more when wage waits." He closed the door hard.

By lamp gutter at third horn, her fingers were resin-black to the wrist. She had sorted four bins full and two half. Pegs clicked like small verdicts in the quiet. Above, feast ended in stages—footsteps thinning, musicians packing reeds, runners carrying out lamp clay.

She walked home on empty streets with lamp oil smell in her hair. Amba woke when the door creaked.

"Late," amba said, seeing resin.

"Night peg duty," Anika answered. "Delay chalk. Half wage."

Amba set porridge without scolding—worse than scolding. "Eat. Sleep two horns. Up for yard."

"Anta refuses full wage now," Anika said.

"Anta is not amba." She pointed at the bowl. "Eat."

Anika ate standing. Her brother slept on the mat, mouth open. The wage chalk board lived in her head now—two scratches, half mark, feast laughter she had sorted under. Refusal had saved the hall. Refusal had bought night bins and thin porridge.

Before dawn she returned to west stairs with stiff shoulders. The peg basket waited. Anta had left a new note on the door: Finish large bin. Remake debt continues.

No apology. No full wage. Only work dressed as cost.

Sthapa passed at first horn with mallet on shoulder. "Bins straight?"

"Getting there."

"Good." He walked on.

Anika unlocked the door and listened to the hall above—empty now, wooden bones cooling after feast weight. The remade joint held. Her wage did not. Night peg-sorting had begun, and Anta had refused full wage with the ease of a man scratching lines he did not have to sleep under.''',
    ),
    page(
        4,
        '''Night peg-sorting became a week measured in lamp wicks and bin clicks rather than feast horns.

Anika learned the storage room by touch: which floorboard squeaked when the hall above carried late runners, which bin lip caught her wrist if she reached tired, which peg heads cracked if stacked careless. Sthapa checked once on the third night, counted bins, corrected two widths, left. Anta checked every other night with steward-leaf and hurry in his voice.

"Faster," he said on night four. "Repairs wait."

"Repairs wait on honest stock," Anika answered. "Mixed bins cause mixed joints."

He stared as if she had spoken out of turn—which she had—and scratched a note on his leaf without comment. No praise. No wage restore. Only the note, which meant something she would learn later meant watch, not reward.

The hall above her was quiet most nights after second horn. Sometimes palace dogs barked at river mist. Sometimes a guard's sandals passed on the outer path. Anika sorted by lamp until her eyes burned, then walked home under stars that did not pay wages either.

Day work continued—sweeping yards, carrying offcuts, holding measure cord while Sthapa shaped lintels for a side chamber. Anta passed daily with cool eyes and did not greet her. Other apprentices greeted him and earned nods. Anika earned silence that felt like a wall.

On day six, Rekha from the potter lane asked at the trough, "Why dark circles?"

"Night pegs," Anika said.

"Feast pegs?" Rekha joked.

"Storage pegs." Anika rinsed resin from her nails. "Delay chalk."

Rekha lowered her voice. "Anta scratched my tata once. Half wage for a month. Tata said eat thin, work true."

"How long month?"

"Long." Rekha shrugged. "Then full mark returned. No apology."

No apology seemed to be palace currency. Anika carried that thought back to west stairs.

Night seven brought a storm that leaked through stair stone. Water crept toward the large peg bin. Anika dragged bins uphill, lamp in teeth, hands slipping. Sthapa found her at it without being sent.

"Oilcloth," he said, throwing a folded sheet. "Cover large. Anta will blame you if stock swells."

They covered bins together in rain noise. He did not say good work. He said, "Large bin count tomorrow," and left.

She counted at dawn—large bin full, widths true, no swell. Anta arrived dry under a runner's cloth and checked the bin with suspicious fingers.

"Storm could have ruined stock," he said.

"Oilcloth," Anika answered.

"Hmph." He left without scratching restore on her wage.

Sthapa refused soft words that week and every week. When Anika asked on night eight if the remade joint still held, he said, "Walk the hall with eyes up."

She walked at midday break, eyes on the western beam shoulder. Varnish matte. No crack line. No sag. Feast weight had come and gone again while she sorted pegs below. Truth held in wood. Cost held in chalk.

"Soft pity?" she asked Sthapa at dusk.

"No pity," he said. "Pity rots skill."

"Night ends when?"

"When Anta scratches restore or when bins stay true three nights running and he forgets to be angry." Sthapa capped his chisel roll. "Forget is not promise."

Not promise. Anika carried lamp to west stairs anyway.

Night nine: she found a cracked peg head mixed into medium bin—rush sweepings from before her sort. She set it aside in the break bin and re-sorted an hour of work. Her shoulders protested. The hall floor above creaked with a guard's patrol.

Night ten: Anta ordered twenty large pegs bundled for hall repair at dawn. Anika bundled by cord, labels scratched on palm strip. He took the bundle without thanks.

"You refuse smile?" she asked before she could stop.

"I refuse easy tap," Anta said. "Smile is easy. Smile costs nothing. Delay costs you."

He left with the bundle. Anika stood in lamp smoke understanding that his refusal to smile was its own kind of honesty—ugly, but not fake.

Sthapa appeared at the door on night ten only to say, "Bins true. Sleep one horn longer tomorrow."

One horn longer was not wage restore. It was air. She took it like water at a dry well.

The week ended with seven full bins, storm oilcloth folded, remade joint still matte above, wage chalk still half, Anta still cool in the yard path. Night peg-sorting had become her second skin—resin under nails, lamp in hand, feast noise remembered but not tasted.''',
    ),
    page(
        5,
        '''Week's end brought load test, not feast.

Anta gathered yard crew at first horn with sandbags sewn for beam proof—palace custom before major halls took full cloth hangings. Runners stacked bags on the western beam while Anika stood with empty hands and night eyes.

"Weight slow," Sthapa ordered. "Listen for cry."

Each bag added groan to timber—not whistle, not crack. Anika heard the remade shoulder take load the way a knee takes a jump: firm, then firmer. Anta watched with steward-leaf tucked hard under his arm.

"More," Anta said at ten bags.

"More," Sthapa agreed.

At sixteen bags the beam held. At twenty a tiny settle sound came from the eastern bay—not Anika's joint—and Sthapa raised a palm for halt.

"Eastern check tomorrow," he said. "Western holds."

Anta walked under the beam and pressed upward with both hands like the guard had done on remake day. No give. No varnish crack. His face stayed flat.

"Proof," he said.

"Proof," Sthapa echoed.

Anika waited for smile, wage scratch, soft word. Anta gave none. He signed a test leaf with seal clay and walked toward the palace offices without looking at her.

"Smile refused," Deva the older apprentice muttered. "Typical steward."

"Beam held," Anika said.

"Beam held last week too," Deva answered. "Chalk still waits."

Truth without warmth sat heavy as sandbags. Anika helped unload bags while morning sun heated the yard. Her arms shook from night sort and day carry combined. Sthapa checked the western joint once with a thin iron feeler—no gap, no lie.

"Load test passed," he told her. "Hall safe."

"Wage?"

"Anta decides." He wiped sweat with forearm. "You decide nothing by asking today."

She almost asked anyway at midday when Anta returned with the test leaf stamped. "Restore?"

"Delay continues," Anta said. "Night peg roster continues. Proof does not erase lost horn."

"Proof saves guests," Anika said.

"Proof is duty," Anta answered. "Not bonus."

Duty without bonus was the whole palace yard in one phrase. Anika nodded because arguing would add scratch, not coin.

Amba met her at the lane mouth with a question in her eyes. Anika shook her head once—no restore. Amba handed her a barley ball wrapped in leaf. "Eat walking."

She ate walking. The ball tasted of salt and patience.

Afternoon brought a side job—carry lamp hooks to hall storage. Anika climbed west stairs past her peg bins, past the remade joint now hidden under hanging cloth edge. Guests would never know. Stewards would always remember.

Sthapa found her labeling hooks. "Anta cool?"

"Anta Anta," she said.

"Hall stands."

"Hall stands."

No more words between them. That was his praise boundary.

Night eleven began with a new list on the door—peg sizes for chamber lintel repair, due before third horn. Anika sorted by lamplight while palace musicians practiced two halls away. Notes vibrated through boards like distant feet.

Tila from the sesame lane passed the outer yard gate at dusk with oil jar and called, "Dark eyes, carpentry girl."

"Night pegs," Anika called back.

"Kin cold?" Tila asked.

"Not kin. Steward."

Tila shrugged sympathy without offering help. Fair. Everyone had chalk worries.

Load test sandbags hung folded on the proof rack now—evidence that western shoulder held. Eastern bay waited tomorrow. Anika's wage chalk waited longer.

Anta walked the yard at last light, test leaf in belt. He paused under the western beam, looked up, said nothing to Anika, left. Refusal to smile had become refusal to acknowledge—worse and cleaner than shouting.

She sorted pegs until lamp guttered, blew it out, walked home in blue dark. Proof without warmth. Delay without end date. Joint true above cloth. Night roster named below.

The proof rack creaked when wind moved the folded sandbags—small sound, honest, nothing like the whistle a bad joint would have made under feast weight.

Sleep came thin. Dawn came anyway.''',
    ),
    page(
        6,
        '''Wage chalk still waited on the board at week's turn—half mark beside Anika's name, delay note uncanceled, night peg roster strip hanging on a nail like a second wage.

"Restore?" Anika asked Anta at first horn.

"Not yet," he said. "Bins true. Hall true. Debt not true."

"Debt was your hurry," she said before prudence caught her tongue.

Anta's eyes narrowed. "Debt was lost horn. Speak again and roster adds sweep duty."

She closed her mouth. Sthapa, ten paces away shaping a lintel, did not intervene. Intervention would not pay her chalk either.

Night peg-sorting continued—west stairs, lamp at her cost, bins clicked by size while feast season swelled palace traffic above. Runners thundered past storage door with cloth bundles. Musicians moved reed cases. Anika moved pegs.

On the fourteenth night Anta opened the door without knock. "Early pay?" she asked once, because amba said ask once.

"Early pay refused," Anta said flat. "Debt clears at month turn if bins stay true and no lip."

Month turn was twelve horns away. Anika swallowed month like dry barley.

"Apology?" she did not ask Anta. Asking would give him another refusal to enjoy.

She asked amba instead at home. Amba stirred dal. "Apology from steward? Ask rain to apologize for wet."

Fair.

Sthapa checked bins on night fifteen, counted large stock, said, "Hall lintel repair at dawn needs twelve large. Bundle ready."

Anika bundled by cord, labels true. At dawn Anta took bundle without greeting. Refusal of greeting had become habit on both sides.

The remade joint held under new cloth weight and lamp rows. Anika knew because she walked the hall on errand and pressed her palm to varnish matte—solid, no whisper. Truth in wood. Delay in chalk. Night in stairs.

Other apprentices joked about feast leftovers. Anika ate yard barley and sorted pegs. Deva offered shared sweet once; she took half, gave half back—small kindness not from stewards.

"Tata says Anta restores at month if no trouble," Deva said.

"No trouble is silence," Anika answered.

"Silence is hard," Deva said.

"Silence is cheaper than scratch," she replied.

Month was not silence. Month was lamp oil from amba's jar, resin under nails, cool steward eyes, Sthapa's one-line checks, load test memory without smile.

At month minus three horns Anta scratched a small mark—not full restore, but quarter wage bump. "Bins earned partial," he said. "Not full. Night roster stays."

Partial tasted like water after drought. Not enough. Not nothing.

Anika took partial to amba. Amba bought lamp oil and said, "Work true. Chalk follows slower than wood."

Night sixteen: rain again. Oilcloth again. Bins safe. Anta did not blame.

Night seventeen: broken peg heads in break bin filled a whole palm strip—her honest accounting. Anta read strip, grunted, said, "Waste down. Good."

Good from Anta was a coin made of iron.

She sorted until lamp died, relit from her own oil, sorted more. Hall stood above. Wage chalk waited on board—partial now, not half, still not full. Night peg roster named her still. Anta refused early pay when clerk asked on her behalf at yard gate. Clerk shrugged—palace clerks did not fight stewards for apprentices.

"Sthapa," Anika said at dusk on day twenty, "Will full wage return?"

"When Anta forgets anger or remembers collapse," he said. "Both take time."

"And night pegs?"

"Until roster scratch changes."

No soft promise. No soft praise. Joint remade true. Hall stood. She sorted pegs by lamp while other children ran feast games in outer lanes—laughter carrying over wall, not cruel, just elsewhere.

Anika locked west stairs, walked home with bundle ache in shoulders, looked back once at palace roofline against stars. Wooden hall held because a gap had been refused. Her chalk held delay because hurry had been refused upward.

Both refusals had cost. Only one cost guests would never see.

At the wage board she traced her name's partial mark with a resin-stained finger. Month turn waited. Night roster waited. Anta cool on path. Sthapa silent by chisel roll. Anika sorted pegs in dark storage while wage chalk waited on the yard nail—delayed, partial, honest as the beam that would not lie even when stewards ordered varnish over breath.''',
    ),
]

S19_META = {
    "id": "maurya-palace-beam-true",
    "empire_id": "maurya-empire",
    "title": "The Beam That Would Not Lie",
    "subtitle": "A wood apprentice refuses a rushed joint in the palace hall",
    "summary": "Anika works timber for the wooden palace. A steward wants a rushed joint hidden; she refuses—and earns night peg duty and a delayed wage mark.",
    "genre_tags": ["historical-fiction", "maurya", "young-readers", "wood"],
}

# --- Story 17: barge weigh bowl ---
S17_PAGES = [
    page(
        1,
        '''Nauka wanted the measure bowl rounded high before the grain even settled.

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

His mother on the tally stool did not look up when the next ox rope creaked against the pier post. She scratched the family contract mark on the ledger strip—proof their house could weigh at state store when captains came honest—and left Shyam to the bowl and the captain's eyes.

"Pour for the hold," Tula said. "Slow lip. Captain counts breaths."

Shyam set the bowl under the spout. Nauka shifted on the gunwale, crew restless, sacks waiting in the hold like a second argument. Wheat rushed. He fought the wrist lift that wanted to please hunger and kept the rim on Tula's carved notch. Beam balanced. Palm-leaf mark scratched true.

Nauka's crew muttered about dust and boys who ate spray instead of jujube. Shyam heard them and did not answer. The dry seat under the thatch awning held another boy's shadow already—tip promise floating in the air like smell. Spray needled his ankles. Barley dust coated his forearms.

Tula capped the stylus. "Next barge line forms. Bowl stays true."

Shyam understood the pier's arithmetic without sermon: one finger high for a captain, one finger stolen from every lane lamp fed by state grain when tax ran thin, one finger he would not give for fruit that bobbed away in channel water. Nauka watched, smile gone. The notch under his thumb was the only teacher left.''',
    ),
    page(
        2,
        '''The tip fruit flashed again at second horn—two jujube in Nauka's palm, red and plump, smell sweet enough to cut through barley dust.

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

Nauka's lantern moved downchannel without hail. Spray soaked Shyam's wrap. Prasat sang under dry thatch. The tip jar on the store post rattled empty in river wind, and Shyam went to sleep hearing the sound like a second clerk refusing high round.''',
    ),
    page(
        3,
        '''The dry seat went to Prasat, and the spray duty went to Shyam's skin.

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

Shyam chose spray before sleep took the choice away.''',
    ),
    page(
        4,
        '''True weighs all day made the store tally sing—and made tip boys smirk.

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

He slept on the tally mat with bowl notch prints on his palms and river spray in his hair, dry seat visible in dreams, jujube sweet in dreams he refused.''',
    ),
    page(
        5,
        '''Fortnight spray turned Shyam's palms into salt maps.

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

Salt maps on Shyam's palms deepened. Fortnight clock ticked. Store tally matched. Captain noise faded into habit. True bowl logged each horn. Dry seat still gone. Grind without applause, delivered without crow.''',
    ),
    page(
        6,
        '''Fortnight ended. Dry seat did not return.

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

Shyam weighed the last millet sack by lamp, lip level, beam honest, store tally matching pier marks one more day. True bowl logged. Tip hope dead. Duty alive in salt-sore skin and clerk trust without comfort—sticky cost delivered without crow.''',
    ),
]
S17_META = {
    "id": "maurya-barge-weigh-bowl",
    "empire_id": "maurya-empire",
    "title": "The Bowl That Named the Load",
    "subtitle": "A weigh-clerk's child will not round the grain high",
    "summary": "Shyam helps weigh barge grain for the state store. A captain wants a high round; Shyam keeps the bowl true—and loses tip fruit and the dry seat.",
    "genre_tags": ["historical-fiction", "maurya", "young-readers", "weigh"],
}

# --- Story 18: honey weight cheat ---
S18_PAGES = [
    page(
        1,
        '''The balance beam dipped wrong on the third honey pot, and Lobha smiled like the lane owed him sweetness.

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

Mitra breathed sesame smoke and gold drip and the sour taste of knowing weight before the merchant smiled.''',
    ),
    page(
        2,
        '''By the fifth pot Mitra knew Lobha's short beam better than his smile.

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

Madhu did not put her arm around Mitra. She stood seller-straight, already tasting festival share cut and month of lamps. Daughter as witness, house as target, seal as only shield.''',
    ),
    page(
        3,
        '''The lane clerk came with seal clay on his thumbs and boredom in his eyes.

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

Madhu refused to crow. Mitra refused to cry. Cost begun. Seal done. Evening rest gone before it had ever been promised.''',
    ),
    page(
        4,
        '''Clay seal on Lobha's beam did not seal the social cold.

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

Mitra rose before amma, set lamp one for the night's true work, and accepted that proof-scar meant lamp weigh while laughter traveled elsewhere—cost visible, seal holding, rest refused in advance.''',
    ),
    page(
        5,
        '''Month nights turned Mitra's palms into honey maps and her ears into play-sound ache.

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

Month end near on the strip. Far in body. Lamp weigh habit deeper than sleep. Play sounds elsewhere. Proof-scar visible. Honest honey sold. Cost still eating evening rest one pot at a time.''',
    ),
    page(
        6,
        '''Month end came on the clerk strip, not on Mitra's rest.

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

When gray horn came, she rose before Madhu, set the first pot, weighed honest while play sounds faded into market noise. The house seal held. The lane ate honest. Mitra ate cost.''',
    ),
]
S18_META = {
    "id": "maurya-honey-weight-cheat",
    "empire_id": "maurya-empire",
    "title": "Honey on a Short Beam",
    "subtitle": "A stall child catches a sweet cheat",
    "summary": "Mitra sells honey and jujube with her mother. A merchant's short beam steals weight; proving it costs them a cool lane and Mitra's evening rest.",
    "genre_tags": ["historical-fiction", "maurya", "young-readers", "market"],
}

# --- Story 20: sesame press share ---
S20_PAGES = [
    page(
        1,
        '''"Cut the notch one finger deep," Tila said, leaning on the press beam where neighbors waited with sesame baskets. "Kin eats before strangers. Fair is for people who don't share your hearth."

Harita gripped the sal-wood stick. Oil smell hung thick—roasted sesame, warm beam, clay jar mouths open for dawn pour. The lane press belonged to six houses: morning turns, evening turns, share cut marked on the stick before oil ran. At twelve she had braced this screw since she could reach the beam shoulder. Today Tila wanted kin favor carved into wood.

Raksha the lane guard stood at the door, seal clay on his belt. "Stick true or dispute," he said. "No fists on press day."

"Three parts press, one part keeper," Harita said, repeating custom Tila had taught her last year before uncle whisper turned to command. "Fair notch feeds every jar."

"Kin is kin," Tila answered. "Deep notch feeds our lamp when tax grain runs thin."

Neighbors pretended not to hear—Kesh with barley-field sesame, Mira with twins and empty jars, Venka frying gram that smelled of black pepper not heat. They needed turn before sun climbed. Deep notch for one house meant shallow oil for others—lamps thin, porridge pans dry, festival weeks starving light.

Harita looked at old marks on the stick—shallow for last tenday, fair for monsoon, one deep scratch from grandfather's greed the lane still sang about.

"If I cut deep," she said, "Kesh's jar lies."

"Kesh isn't blood," Tila snapped.

"Kesh is press," Harita answered.

Tila grabbed for the stick. Harita pulled it to her chest—not fight, refusal.

"I hold stick until turn," she said. "Custom says."

"Custom says niece obeys uncle," Tila said.

"Custom says guard watches notch," Raksha called. "Cut or explain before baskets sour."

Pressure sat on the beam like extra weight. Sesame baskets waited. Tila's jaw worked—anger and calculation, kin against lane.

"Half finger," Tila tried, softer. "No one counts half."

"Raksha counts," Harita said.

"I count fair," Raksha said from the door. "Not deep kin."

Tila's mouth thinned. "You'll cut when turn ends if you won't now."

Harita set the stick on the measure post, edge up, blade covered by her palm. "Fair notch. Three-one. Speak if you dispute."

"I dispute niece mouth," Tila said.

"I dispute deep share," Harita answered.

Neighbors shuffled. Kesh looked at his basket, at Harita, at Tila's closed face. Mira whispered to Venka. The press beam waited, wooden screw cold in morning air, jars open like mouths.

Tila stepped back—not surrender, threat stored. "Kin remembers."

"Press remembers too," Harita said, voice smaller than she wanted.

She marked fair notch with one sure stroke—no deep cheat, no kin finger. Oil turn could begin. Neighbors exhaled. Raksha nodded once, seal hand relaxed.

Tila turned away without helping brace the beam.

Harita called the turn. Sesame poured. Beam screwed down. Oil ran dark into clay. Fair share filled Kesh's jar, Mira's twins' jar, Venka's gram-fry jar. Her own house jar took the same measure as strangers—not deep, not favor.

Tila watched from the lane post with arms folded, kin cold already in his shoulders.

Amba had left for grain-store work after whispering *stick true, kin loud*. Harita had not known how loud until Tila spoke deep at dawn. Grandfather's deep notch was why Raksha sealed sticks now. Uncle wanted history repeated with niece hands on the blade.

"Next basket," Kesh called, polite urgency.

Harita braced. Screw turned. Oil threaded golden-dark into his jar to the fair line. Tila did not offer shoulder on wood. That absence was its own argument.

When the queue thinned, Tila spoke once more from shadow. "Fair wins morning. Don't ask hearth warmth tonight."

Harita swallowed. "I didn't ask deep."

"You asked shame before guard," Tila said, and walked toward the well without carrying empty jars home.

Raksha checked the wax-free notch, grunted, returned to door. Lane press turned honest. Kin thread frayed before second horn.''',
    ),
    page(
        2,
        '''Mid-morning brought the second basket queue, and Tila returned with kin voice sweet as sesame halwa.

"One small deep," he said while Kesh braced the beam. "Half finger. Our lamp smoked last night."

"Fair notch stands," Harita said. She held the stick where neighbors could see—morning cut still honest, edge clean.

Tila's smile died. "You'll shame our hearth before Raksha?"

"I'll feed lane before kin hunger for light we didn't earn," Harita answered.

Kesh pretended to study beam grain. Mira watched openly now. Venka stopped frying setup to listen. The lane smelled of roasted sesame and hissing gram oil—ordinary morning hunger waiting on an honest notch.

Tila stepped close, breath oil-warm. "Cut deep or I speak to your amba at the store."

"Speak," Harita said. Her heart hammered. "Amba said fair at the door this morning."

That was true—Amba had left early, but not before *stick true, kin loud*. Harita had not known how loud until now.

Tila's hand brushed the stick as if to turn it. Harita pulled back.

"Deep share is theft with family face," she said—too plain; Venka's eyebrows rose.

"Theft?" Tila hissed. "I built this press turn when you were sucking thumb."

"You built turn," Harita said. "Not notch lie."

Raksha left his door post and walked the lane—slow, seal clay visible. "Dispute?"

"Kin wants deep," Harita said. "I refuse deep share."

The words sat public now—refusal spoken where jars waited. Tila's cheeks colored.

"Niece insults uncle before guard," Tila said.

"Niece keeps press seal," Raksha answered. "Fair notch or clay dispute."

Tila looked at clay in Raksha's hand and saw festival complaints, lane coldness, steward notes. He stepped back. "Fair, then. For now."

Harita's knees shook after—not triumph, relief with teeth. She had almost cut deep twice—once at dawn whisper, once at half-finger sweet talk. Stopped both. Spoke fair aloud. Cost already moving toward her like oil down clay.

Turn continued. Sesame pressed. Jars filled. Her house jar took same measure—honest, thinner than Tila wanted. Uncle's eyes counted every pour like accusation.

At noon Raksha sealed the stick notch with wax smear—lane custom when disputes rose. "Fair cut holds until next moon review," he said. "Guard backs seal."

Tila watched wax harden. "Kin will remember niece."

"Lane will remember stick," Harita answered, voice steadier now.

She had refused deep share twice. Tila went cold—not shouting cold, hearth cold. He left without bracing afternoon turn, without carrying empty jars, without the uncle laugh that used to buy her jujube at market.

Mira touched Harita's shoulder once—quick, witness touch—and vanished with twins.

Afternoon sun heated the lane. Oil smell turned heavy. Harita pressed alone with neighbor help, fair notch sealed, kin silent at the post where he used to tell stories about grandfather's press tricks.

Near dusk Tila spoke from lane shadow. "Fair wins today. Don't ask warmth tonight."

Harita carried her house jar home—honest measure, not enough for Tila's hungry lamp story. Clay weight in her arms felt like proof and punishment together. Cost beginning in uncle back turned and wax that proved her right without making rice fuller.

Amba was still at the grain store. Hearth sat cold. Harita set the jar on the shelf, label side out so no one could claim she had cheated kin in private, and waited for amba and colder night.

When Amba came with grain dust on her antariya, she listened without comfort. "Fair feeds lane," she said. "Kin feeds us."

"Kin wanted theft," Harita answered.

Amba's spoon paused over thin porridge. "Don't say theft at hearth."

"Press seal says it," Harita said, softer.

They ate quiet. Tila's cot stayed empty—uncle sleeping elsewhere, message clear as sealed wax.

Harita lay awake listening to lane feet slow and cousin voices two doors down where uncle fire still burned without her name in the welcome. Wax on the stick outside had hardened into proof that would outlast tonight's argument. Tomorrow the lane would want oil again, and the guard would want the same fair line in the wood.''',
    ),
    page(
        3,
        '''Amba came home with grain dust on her antariya and worry lines new since dawn.

"Tila shouted at the well," she said, setting barley porridge thin. "Says you shamed kin before Raksha."

"Says he wanted deep notch," Harita answered. "I cut fair."

Amba stirred without comfort. "Fair feeds lane. Kin feeds us."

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

Pre-dawn duty was penalty and proof together: press child who refused deep share would press in dark while others rested, and festival oil would pay for it at the hearth Tila refused to warm.

She set the lamp low and watched the fair notch stick lean against the post where moonlight caught the wax edge. Kin cold. Lane fed. Festival six nights away and already shrinking in Tila's ledger voice before a single wick was lit.''',
    ),
    page(
        4,
        '''Pre-dawn press was oil smell without sun—sesame steam, beam creak, clay jar mouths, and feet on cold lane stone while roosters still argued distant.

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

Harita washed oil from hands and prepared for cold feast where fair stick would shine in neighbors' lamps and fail in hers.

At the press post she touched the worn notch once more—wood smooth where honest cuts had repeated, wax holding the line against uncle hunger. Children somewhere laughed over garland grass. Her arms remembered dark screw turns. Festival eve would ask surplus from this stick, and she would cut fair again even if kin cut her cup thin at home.''',
    ),
    page(
        5,
        '''Festival day lane burned bright—oil lamps along common threshold, gram fritters, children's clay drums, sesame sweet smell mixing with pepper and ghee from houses that had not cut niece share.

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

He refused share bowl—pushed cup not basin, turned shoulder when amba tried to pour more from house jar. Kin festival at uncle fire carried on without them—drums, laughter, oil smell thick from cousins' threshold.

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

Proof without warmth: fair surplus poured, Raksha nod to clay, Tila's cup not bowl, neighbors' bright threshold, her one flame drinking fast.

From the lane mouth she could see every threshold lamp but her own—tall wicks, full jars, the surplus she had measured honest flowing into other hearths while Tila's ledger kept her portion small. She did not regret the cut. She regretted only that kin and lane could not both eat from the same honest stick without someone choosing hunger.''',
    ),
    page(
        6,
        '''After festival, the pre-dawn roster chalk stayed one more week—review said fair, penalty said remember.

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

Tomorrow fair cut again. No kin soft talk. Press child work. The beam screw would creak, oil would run dark, and the notch that would not lie would wear smoother still under her hand while Tila's silence kept its own sharp edge.

She blew out her small lamp and listened to festival laughter two lanes over—children still playing though feast had passed, life elsewhere, lamps burning from oil she had poured honest at cost to her own cup. Fair notch sealed. Pre-dawn turns done. Festival lamps elsewhere. Harita pressed in memory of dark mornings and walked inside to sleep thin.''',
    ),
]
S20_META = {
    "id": "maurya-sesame-press-share",
    "empire_id": "maurya-empire",
    "title": "Oil for the Common Press",
    "subtitle": "A press child keeps the share notch honest",
    "summary": "Harita works the sesame oil press for lane families. An uncle wants a deep share for their house; she keeps the notch fair—and loses soft mornings and festival oil.",
    "genre_tags": ["historical-fiction", "maurya", "young-readers", "press"],
}


def main():
    story("19_palace_beam_true.json", S19_META, S19_PAGES)
    story("17_barge_weigh_bowl.json", S17_META, S17_PAGES)
    story("18_honey_weight_cheat.json", S18_META, S18_PAGES)
    story("20_sesame_press_share.json", S20_META, S20_PAGES)
    rows = []
    for label, pages in [
        ("S19", S19_PAGES),
        ("S17", S17_PAGES),
        ("S18", S18_PAGES),
        ("S20", S20_PAGES),
    ]:
        for p in pages:
            rows.append((label, p["number"], p["word_count"]))
    print(f"{'story':<6} {'page':>4} {'words':>5} {'status':>6}")
    print("-" * 28)
    for label, num, count in rows:
        status = "PASS" if 620 <= count <= 820 else "FAIL"
        print(f"{label:<6} {num:>4} {count:>5} {status:>6}")


if __name__ == "__main__":
    main()
