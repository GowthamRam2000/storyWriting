#!/usr/bin/env python3
"""Length-repair maurya stories 14-15: dedupe wallpaper, enforce 620-820 words/page."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAURYA = ROOT / "data/agent_stories/maurya"


def word_count(text: str) -> int:
    return len(re.findall(r"\b[\w']+\b", text))


def sync_story(path: Path, pages: list[str]) -> list[int]:
    data = json.loads(path.read_text())
    counts = []
    for i, content in enumerate(pages, start=1):
        wc = word_count(content)
        data["pages"][i - 1]["content"] = content
        data["pages"][i - 1]["word_count"] = wc
        counts.append(wc)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    return counts


# --- 14_iron_hoe_temper.json ---
P14 = [
    '''Lohara set the hoe blade on the anvil and did not reach for the guild stamp.

Tamrak wiped charcoal sweat from his forearms. The Magadhan forge breathed heat into afternoon—bellows wheezing, quench trough hissing when stray drops hit, iron smell thick enough to taste. Senap the village order man waited by the door with folded arms and a list stick, patience wearing thin on the third visit this week.

"Stamp it," Tamrak said. "The edge is true. Senap's field waits."

"Pretty is not temper." Lohara ran a callused thumb along the shoulder where Tamrak had ground the bevel. The metal shone clean—charcoal polish, even line—but the thumb found softness where heat had not sat long enough before quench.

"I followed the color," Tamrak said.

"You followed hurry." Lohara lifted the hoe toward forge light. "Red like sunset is not red like blood. You quenched when the blade still wanted fire."

Senap shifted. "My barley field cracks if we wait. The old hoe split yesterday."

"Then use the old hoe until this one earns stamp," Lohara said.

"I came for Mauryan mark, not lecture."

"Mauryan mark is my refusal today."

Tamrak had quenched fast to impress—to finish without hand-holding, to beat the highway forge to Senap's contract. The quench hiss had sounded like victory. Steam had risen. Lohara heard lie in the ring.

"Give me the tongs," Tamrak said. "I will reheat."

Lohara folded his arms. "Tell Senap what you did first."

Tamrak's mouth went dry. Senap talked at the village well. Shame traveled faster than ox carts.

"I quenched early," he said, voice low.

"Louder."

"I quenched before the shoulder color held."

Senap's eyebrows rose. "So the hoe is soft."

"The hoe is unproven," Lohara said. "Stamp waits on temper truth."

He released Tamrak's wrist. Charcoal measure hung on the wall—Lohara's notches for hoe shoulder, hoe edge, plowshare belly. Tamrak had skipped the last fuel notch to save time. Small cheat. Iron would not care.

"Reheat now," Lohara said, "or tell Senap to buy highway iron."

Senap uncrossed his arms. "I will watch reheat or watch highway cart."

Tamrak pumped bellows until charcoal bloomed white at the edge. Cherry color climbed—too cold still. Blood color pooled along the belly. He wanted to plunge. Lohara's eyes said wait.

"Dark blood," Lohara said. "Then quench. Count four breaths in trough."

Tamrak counted. Hiss even. Steam white, not angry. The blade cooled gray along the shoulder. He tapped anvil. Ring clearer than morning—but still unproven.

"Field confesses at dusk," Lohara said. "Senap's hard clod. Not garden sand."

Senap nodded once. "Highway forge promised three hoes in two days."

"Highway forge promises bent clods," Lohara answered.

Tamrak set the hoe aside. Pride had moved his wrists faster than charcoal measure allowed. Stamp refused. Field at dusk would not read excuses. The quench hiss still lived in his ears from the rushed pull—satisfying sound, wrong truth.

Lohara hung the guild stamp on its nail but did not touch it to iron. "Watch color until your mouth names it without guessing."

Tamrak watched. Senap's ox stamped in lane dust. Highway smoke drifted from the east. Hurry had brought him to this anvil. Fire and field would decide what followed.''',

    '''They tested in Senap's barley field at dusk because village men trust iron where dirt lies.

Tamrak carried the unstamped hoe on his shoulder, blade still warm from the second heat. Lohara walked behind with tongs hooked in his belt. Senap led them past the well to a plot where clods sat hard as small stones after a week without rain.

"Here," Senap said. "Not sand garden. Real field."

Children followed at distance—iron gossip traveled faster than ox carts. Tamrak wished them gone and could not blame them. Last season he had watched another apprentice hang a bent plowshare for a month.

Tamrak set his feet, lifted the hoe, and struck.

The blade bit the first clod clean. Hope flared. He struck deeper where drought had baked soil to stone.

The hoe shivered. The edge bent sideways with a sound like a bad cart rim hitting rock.

Silence. Senap's sharp breath.

Tamrak stared at the bend. Failure sat in iron, visible to everyone. He had wanted speed. Field had confessed softness.

"Soft," Senap said. Not shout. Fact, flat as a short tally.

Lohara held out the tongs. Tamrak reached. Lohara pulled them back.

"Say what the blade did."

"Bent on hard clod."

"Say why."

"I quenched before temper held."

Senap wrote on his list stick—highway forge, question mark, date. "Mauryan mark cannot hold barley ground. I tell the village order stick."

"Wait on mark," Lohara said. "Not on boy hurry."

"I wait on iron that works." Senap walked toward the lane without taking the hoe.

Lohara pressed tong handles into Tamrak's palms at last. "Carry it back. Hang it where buyers see. No stamp until color lives in your wrists."

Tamrak shouldered the bent tool. The walk to the forge felt longer than the highway to Pataliputra. Lane women paused with water jars to watch a boy carry failure.

At the forge door Lohara pointed to a nail above the lintel. "There."

Tamrak hung the hoe. Wood creaked. Iron rang once and stayed crooked in lamplight from the forge mouth.

"Senap leaves without order," Tamrak said.

"Senap leaves without lie." Lohara banked coals. "Watch temper at gray. Full afternoon when I say."

Tamrak stared at the bend. Tongs hung on the high hook—out of reach, familiar punishment shape. Lohara had refused early return when Tamrak asked once. Silence was answer.

Evening brought village women with a kitchen pot question. Lohara served slow-quenched iron from the back stack, stamp clear, ring true. They smelled trouble on the bent hoe and bought honest instead.

Senap stayed in the doorway. "Three hoes before plow. I get one lesson and one bent blade?"

"You get schedule," Lohara said. "Witness rule starts after nail."

Senap unhitched his ox without farewell warmth. "Dusk word tomorrow."

"Tomorrow," Lohara said.

Tamrak banked coals. The bent hoe shadow stretched across the floor like a second apprentice who had failed guild. His wrists remembered the wrong shiver on hard clod. Night brought dream of cherry color that lied. Dawn would bring nail hole and gray heat.''',

    '''"Teach full quench," Tamrak said at first charcoal glow.

Lohara fed coals. "Watch this heat. Ask tomorrow."

"I asked now."

"You asked after field bent."

Fair point. Forge sounds continued—bellows sigh, quench memory in ears, village rooster beyond clay wall. Senap's palm-leaf order still clipped to the door lintel where wind tapped it.

Lohara set charcoal scoop to marked notch. "Heat until orange pools along belly. Not face color. Belly truth."

He turned a practice strip in coals. "Quench slow—edge first, not plunge like frightened duck. Count four breaths in water. Pull. Air cool. File test."

Tamrak's palms memorized angles. Lohara walked to ledger nook where village dues were scratched on palm strip.

"Second blade alone," Lohara said. "Same measure. I return before stamp touches anything."

"You refuse full afternoon."

"I refuse soft tools leaving this door."

Ledger nook swallowed Lohara's back. Senap appeared without ox—on foot, stern. "Witness rule talk at dusk. I listen now if you teach."

"Listen. Do not touch."

Tamrak heated second blank hoe. Temptation returned—quench fast, stamp quiet, satisfy Senap before Lohara returned. Highway forge whispered speed. Palm-leaf order fluttered.

He fed second basket to full notch instead of short.

Orange along belly. Cherry at edge. Four breaths in trough. Hiss even. Air cool. File test—bite true. Ring on anvil.

Lohara's footsteps returned. Senap stood witness without praise.

"Color?" Lohara asked.

"Orange belly. Cherry edge. Four breaths."

Lohara quenched test chip himself. Ring. Grunt. "Confession next. Then nail stays public."

Tamrak spoke fast pull, short basket, field bend. Senap nodded once—business, not forgiveness.

"Full afternoon tomorrow?" Tamrak tried.

"Tomorrow witness log. Today bent blade teaches door."

Unfinished teaching felt in one heat shown then ledger—Tamrak alone with temptation almost winning. Almost was how soft hoes happened.

They carried the first bent hoe higher on the nail at mid-morning. Three blows. Iron ping. Crooked blade caught light.

"Solo quench barred one month," Lohara said. "Tamrak tends bellows and witness stick. I hold quench."

Senap read updated palm strip. "Three village orders waiting."

"Two wait honest. One waits witness."

"I buy elsewhere once," Senap said cold. "Not twice."

Tamrak's chest tightened. Senap's cool on orders was market pain sharper than nail.

Lohara refused full afternoon again at noon. "Log means log."

Tamrak worked bellows while second true hoe cooled for stamp under Lohara's hand. Guild mark bit deep. Honest. Senap took one, left two on order hold.

Alone at dusk Tamrak stared at hung bent blade. Second blade temptation had lost. Month of barred solo stretched ahead. Senap's elsewhere once already spoken.''',

    '''Tamrak raised fresh hoe toward trough at dawn. Lohara's hand closed on his wrist.

"Stop."

"Color matched lesson blade."

"Wrist rushed anyway."

Tamrak froze. Taut choice lived in tendons—one plunge finished Senap's waiting order; one stop kept guild mark true. Lohara released wrist.

"Clerk here at noon," Senap said from door. "Witness rule written."

The village clerk arrived with palm leaf and reed—thin man who recorded tool orders for amatya tax on forge output. He looked at bent hoe above door, at Tamrak, at Lohara.

"Soft?"

"Soft," Lohara said.

"Display stays?"

"Stays."

Clerk wrote. "Weekly temper witness. Two names. No solo quench."

Tamrak nodded. Throat dry.

Careful hoe cooled on stone—edge color gray-true, file marks honest. Rush temptation had visited hammer raise yesterday and lost again at trough edge.

"Confession on leaf," clerk said.

Tamrak spoke fast quench, short basket, field bend. Reed scratched. Lohara signed. Senap signed witness to field test. Wax dabbed at bottom.

"Solo restore?"

"Month means month," Lohara said.

Clerk refused to hide bent hoe in back store. "Door teaches farmers."

Public mark settled—weight not named pretty, just iron overhead.

Afternoon Senap returned with two neighbors needing hoes. Lohara sold slow-quenched stock under witness eye. Tamrak pumped bellows, logged heat colors on stick Senap had carved for witness purpose.

"Color?" Lohara called.

"Orange belly."

"Cherry edge?"

"Waited."

"Quench."

Four breaths. Hiss. Ring. Clerk initial on stick.

Senap watched without smile. "I buy elsewhere once," he repeated. "Next order depends on log."

Tamrak swallowed. Elsewhere once was already pain.

Near dusk a boy from highway forge lane passed, laughed at bent hoe. Tamrak's jaw locked. Lohara said only, "Log line four missing breath count."

Tamrak fixed line. Choice repeated—rush or stop. Stop won.

Field test at Senap's hard clod came again with the second blade. Tamrak struck deep. Edge held. Metal rang true. Senap's breath eased.

"Stamp?" Senap asked.

"After clerk sees witness stick," Lohara said.

Clerk initialed final line. Lohara stamped one hoe—not celebration, inventory. Senap took it without thanks. Two lines still waited on honest pace.

Display hoe caught lamplight. Confession on leaf. Witness week begun. Senap cool on orders. Solo quench barred. Sticky debt shaped like hung iron.''',

    '''The bent hoe hung above the forge door where every village buyer saw it before entering.

Senap came on the fourth day with his list stick and left without placing three plowshare lines. "Highway forge quotes lower," he said at the threshold. "My cousin will not sign until your witness log fills a week."

Lohara wiped anvil dust. "Sign highway if their iron rings true."

Senap paused at the bent hoe. "Mauryan mark used to mean no bent blades at door."

"Mauryan mark means no bent blades sold as true," Lohara answered. "That one is confession, not stock."

Senap left cool on orders—the public mark Tamrak wore in village talk. Tamrak pumped bellows while Lohara ground stamped stock. Solo quench stayed barred: Tamrak could heat, grind, carry, notch witness stick, but the trough was Lohara's hand alone until month end.

"You want soft comfort?" Lohara had asked when Tamrak pleaded once.

"I want quench back."

"I refuse early solo." No pat. No sermon. Refusal like closed tongs.

Tamrak worked bellows until palms blistered inside leather grips. Bent hoe caught afternoon sun through the door and threw crooked shadow across charcoal measure. Customers saw it and asked. Tamrak answered plain: early quench, hard clod, hung before lie spread.

A woman buying kitchen iron nodded. "Pot handle snapped last year from soft shoulder. Hang yours where eyes land."

Not comfort. Witness.

Witness stick filled notches—each quench Lohara performed while Tamrak called color aloud. Cherry. Blood. Dark blood. Rhythm became grind. Senap passed the well lane without wave. Highway cart rattled past shouting prices. Tamrak counted lost orders on his fingers.

Lohara nailed bent hoe higher when rain threatened rust. "Public mark stays. Senap cools. Highway buys once. Nail stays."

"For how long?" Tamrak asked.

"Until village stops asking why it hangs."

Evening brought Senap's cousin with plowshare under his arm—highway mark on shoulder, edge already nicked. "Cheap," the cousin said. "Bent hoe boy loses."

Lohara looked at the nick. "Cheap buys twice. Wait on witness."

Cousin spat into dust and left. Tamrak felt neither triumph nor shame—only nail, barred trough, cool orders like winter on spring planting.

Lohara set guild stamp on shelf, not anvil. "Tomorrow more witness. You bellows. I quench. Month turns week three."

Tamrak nodded. Soft comfort would have been Lohara saying bent hoe could come down when Senap returned. Lohara refused. Hoe stayed. Orders stayed gone. Truth stayed public.

Night wind moved the door. Bent blade creaked. Tamrak slept with bellows rhythm in his ribs and dream of curved iron brighter than stars.''',

    '''Week three brought witness logs thick as a man's thumb and Senap buying once from highway forge.

Tamrak stood at bellows while Lohara quenched a plowshare edge, calling color aloud for stick notch. Cherry. Blood. Dark blood. Hiss. Notch. Rhythm had outlasted urge to rush—mostly.

Senap appeared mid-quench. Lohara did not hurry trough. Senap waited. That alone felt like small movement.

"One plowshare from highway," Senap said when steam cleared. "Edge nicked in two days. Cousin laughs. I do not."

Lohara dried the share, set it aside unstamped. "You buy here when witness week completes."

"You buy elsewhere once," Tamrak said before he could stop. "Nail still hangs."

Senap looked at bent hoe. "Nail reminds. I remember."

He placed one line on order stick—not three, not spring full. One plowshare. Highway had not won forever. Skip still stung.

Lohara logged single order on palm leaf. "Witness week ends at dusk. Solo quench stays barred two more days."

Tamrak had hoped week would erase month. Lohara refused early solo again—clean, flat, no comfort speech.

"Bellows boy thinks quench is punishment," Senap said.

"Bellows boy thinks quench is truth," Lohara answered.

Senap signed one line and left. Highway cart did not pass that day.

Tamrak cut final witness notch at dusk. Stick wore smooth where thumb pressed. Bent hoe still hung—village still asked why.

"You work bellows tomorrow," Lohara said. "Not trough. Two days until solo review."

Tamrak wiped charcoal sweat. "Senap returns one order."

"Senap returns one order. Highway keeps other two until iron proves."

No parade. No stamp celebration. Guild mark sat on shelf while bent hoe confessed at door and witness stick told week in notches.

At the well Senap's cousin moved to far jar—cool refusal. Village knew bent hoe story. Some nodded. Some bought highway. Both were costs.

Lohara hung witness stick beside bent hoe. Two public marks—failure and watchfulness. Trough gate locked since field bend.

Tamrak lay seeing blood color behind eyes. Hoe that lied soft still hung. Hoe that rang true waited unstamped on shelf. He worked bellows, not quench. Witness logged. Senap bought elsewhere once. Nail staying.

Gray came. He pumped. Lohara quenched. Village trust returned one notch at a time while bent metal caught light above the door. Sticky debt, not healed—iron truth continuing.''',
]

# --- 15_sandal_stupa_offer.json ---
P15 = [
    '''"Extra smoke for my patron's name," the steward said, palm open over the measure cup as if coin could bend sandal dust. "Bhante Piyadasa reads offerings by scent. Rich smoke says devotion. My patron pays well."

Bhante Piyadasa did not look up from the brick courtyard where novices swept stupa dust into neat piles. Morning sun climbed the rising stupa's half-finished courses—Magadhan brick red, mortar pale, only wooden scaffold and thatch porch where grind girls worked sandalwood into offering powder. Nalika knelt at the grind stone with pestle in both hands, wrists already aching from yesterday's measure.

"The cup is the cup," Piyadasa said. "Offering is not auction."

The steward smiled with teeth too clean for courtyard dust. "A girl's hand tips. A bhante's eye blinks. One extra pinch for the name clay—my patron's uncle sits on the amatya council."

Piyadasa set his palm-leaf tally down. "I will not bless favor-smoke. Measure stays true or offering stays unwashed."

Nalika's pestle paused. She knew the steward—Kesin, who managed donor lists and tip jars for the grind porch. Kesin had once slipped her two punch-marked bits for fast work when festival crowd pressed. Tip coin bought lamp oil. Tip coin also bought silence sometimes. She felt the old bargain itch in her fingers.

Kesin turned to her. "You grind fine powder. Pour heavy for my patron's name tablet. Bhante need not know every grain."

"Piyadasa knows scent," Nalika said before courage fled.

"Bhante knows prayer. Girls know measure." Kesin flipped a coin onto the stone—copper bright against gray dust. "Double if smoke rises thick at noon offering."

Sugandha, porch girl on the shade side, glanced over and looked away fast, mouth tight. She had taken Kesin's tips before. Everyone had.

Piyadasa stood. Anjali without smile. "Kesin. Cup or courtyard gate."

"You threaten a council uncle's smoke?"

"I threaten a stained offering." Piyadasa's refusal did not shout. It closed the path Kesin wanted. "Nalika grinds standard measure. Name tablets receive standard smoke. No favor pinch."

Kesin scooped his coin back. "Then your stupa smells poor."

He walked toward the donor porch, sandals scraping brick. Nalika resumed grinding. Sandalwood released sweet smoke even in powder form—wood so precious it traveled from southern forests on ox carts with armed guards. Each grain in the measure cup had weight in coin and prayer.

Sugandha whispered when Piyadasa passed to the stupa base. "Two bits is two bits. Heavy pour buys shade rest."

"Heavy pour stains name," Nalika whispered back.

"Names stain easy."

Piyadasa called novices to carry washed cups to the altar ledge. Nalika filled standard measure—level scrape with bamboo straightedge, no heap, no hollow. Kesin watched from donor porch, coin rolling across his knuckles.

Tip offer hung in the air sweeter than sandal. Piyadasa had refused favor-smoke. Kesin had not. Nalika's palms sweated on the pestle.

Noon offering approached like heat on stone. Courtyard brick held morning cool before sun climbed stupa courses. Kesin knew donor politics the way market women knew grain weevils. Council uncle's name on a tablet brought brick donations and whispered favors. Extra smoke was visible favor to him—not prayer.

Piyadasa's refusal closed the favor path without shouting. Kesin turned to Nalika because girls were chore chart and tip jar, because bhantes read scripture while stewards read hunger.

Nalika leveled cup with bamboo straightedge. Sandal dust pink-gray on stone. Smoke for the rising stupa would rise honest or not at all. Kesin had not finished pressing.''',

    '''Noon offering brought courtyard crowd—donors with name tablets, novices with washed cups, incense smoke beginning to thread the air.

Nalika carried the measure cup on bamboo tray, powder level to the straightedge mark Kesin had tried to buy. Piyadasa waited at the altar ledge with palm-leaf names in order. Kesin stood beside a fat patron in fine muslin who smelled of sesame oil and impatience.

"Tablet for council uncle," Kesin murmured as she passed. "Heavy smoke. Two bits waiting."

Nalika set the cup on the ledge. Her hand trembled—not fear named pretty, plain muscle tired. She lifted the pour spout.

Extra pinch hovered in her wrist. One tilt would thicken smoke. Piyadasa's eyes were on stupa brick, not her hand. Kesin's coin clicked softly in his fold. Sugandha watched from grind porch, shade on her shoulders, envy plain.

Nalika tilted—stopped.

The spout held level. Standard measure flowed into the fire bowl. Sandal powder met flame and rose in honest smoke—sweet, thin, true to cup.

The patron's face tightened. "Smoke is poor."

"Smoke is measured," Piyadasa said.

Kesin stepped close, voice low. "You cost me patron praise. Coin dies in my palm because you fear a bhante glance."

Nalika's throat closed. "I fear stained offering."

"Bread fears hunger more." Kesin flashed two bits, then closed his fist. "Tip refused is friendship refused. Remember at grind."

He guided the patron away, muttering about poor courtyards and richer monasteries. Nalika's hands shook on the empty cup. Incense smoke lingered in her hair, honest and insufficient for men who bought devotion by the heap.

Piyadasa approached. Nalika braced for scolding.

"Measure held," he said.

"Patron angry."

"Patron angry is not bhante stained." Piyadasa took the cup for washing. "Kesin will press again. Hold cup or hold nothing."

He saw. That was worse and better than punishment.

Sugandha met her at the grind stone after noon. "You left two bits on his fist."

"I left measure in the bowl."

"Shade rests on bits," Sugandha said, not cruel, practical.

Kesin called from donor porch. "Grind girl rotation changes at dusk. Nalika—sun side. Sugandha—porch shade."

Sun grind meant pestle on bare courtyard stone where afternoon heat bounced from stupa brick and turned sandal dust into choking perfume. Porch shade meant rest between measures, water jar cool, wrists healing.

"Piyadasa—" Nalika began.

Piyadasa did not look up from tally. "Rotation is Kesin's chore chart. Measure stays true in sun or shade."

No soft pity. Refusal clean.

Kesin smiled. "Heavy pour buys shade back. You know price."

Nalika carried pestle to sun stone while Sugandha took porch with a glance that was not quite apology.

Incense smoke from true offering drifted across courtyard. Tip coin stayed in Kesin's fist. Sun waited on the grind. Brick dust already coated her ankles before first afternoon name.''',

    '''Sun on stone turned the courtyard into a griddle by second horn.

Nalika ground sandalwood with pestle rhythm that matched her heartbeat—lift, crush, scrape, lift. Sweat ran into her eyes. Stupa brick threw heat back at her bare arms. Sandal dust coated her lips sweet and dry. The measure cup sat ready—level scrape each time, no favor heap, though Kesin watched from donor porch with coin on his knuckles.

Sugandha worked shaded porch, wrists loose, water jar within reach. Once at midday she lifted cup toward Nalika. Kesin cleared his throat. Sugandha lowered the jar and turned away—refusing water-share once, message clear: tips and shade belonged to girls who poured heavy.

Nalika did not ask again.

Piyadasa crossed courtyard with novices carrying brick tallies. He paused in sun long enough to read her measure scrape. "Cup true," he said. No pity. No porch restore.

"Bhante," Nalika gasped, "shade rotation—"

"Kesin assigns shade. I assign offering." Piyadasa's eyes were kind only the way stone is kind—solid, unmovable. "You refused tip. Kesin refuses shade. I will not steal his chore chart to reward you. Measure stays."

He walked on. Nalika returned to pestle. Her palms blistered. Brick dust mixed with sandal on her ankles.

Kesin brought a patron at dusk—different man, same demand. "Extra smoke for merchant guild name."

Piyadasa repeated refusal before Nalika reached the ledge. Kesin glared. "Sun girl learns slow."

Night brought thin barley porridge and wrists wrapped in cotton. Nalika's mother rubbed sesame oil on blisters and asked no questions. The stupa courtyard had rules girls learned in heat.

Morning gray, Kesin posted chart again. Sun stone. Nalika. Porch. Sugandha.

Sugandha passed at dawn with cool nod—not friendship, not enemy. Between. "Hold cup," she whispered. "Sun lasts fortnight if you bend."

"Fortnight without shade," Nalika said.

"Fortnight without stain," Sugandha answered, and took porch.

Piyadasa led offering prayer at stupa base, voice steady over brick dust and honest smoke. Nalika watched standard measure rise from other girls' cups—thin sweet threads. Rich enough for prayer. Poor enough for patrons who wanted bought devotion.

Kesin stood with empty tip jar visible on donor table. "Sun grind until you learn weight of coin," he told Nalika.

She learned weight in blisters and brick heat, not in bent measure.

At dusk Piyadasa refused again when she asked porch restore. "Not until Kesin charts otherwise. Offering clean is your wage."

Not coin. Not shade. Clean measure.

Nalika slept with sandal in her hair and sun on her shoulders even in dreams. Next offering waited. Fortnight sun waited longer.''',

    '''Clean offering day came with council donor procession—clay name tablets, muslin banners, novices scrubbed until brick hurt their knees.

Nalika ground last sun-side measure before noon. Cup level. Straightedge true. Wrists screamed. She carried tray to altar ledge where Piyadasa arranged names in order without favor gaps.

Kesin hovered with council patron from the first day—uncle connection heavy in his smile. "Today smoke speaks council devotion. Extra pinch is tradition."

"Tradition is not measure cup," Piyadasa said.

Crowd pressed courtyard edges. Merchants, brick carriers, a bhante visitor from river monastery. Public day. Public smoke.

Nalika poured. Standard measure. Flame took sandal. Smoke rose thin and exact—scent true to weight, not to bribe.

Council patron frowned. "Other stupas heap."

"Other stupas answer their bhantes," Piyadasa said. "This cup answers brick and deva donation log."

Murmurs. Kesin's jaw tightened. He had promised rich smoke. Nalika had refused tip twice now. Steward refused smile when she passed with empty cup.

"Measure exact," visitor bhante said quietly to Piyadasa. "I smell no favor oil."

"Girl held cup," Piyadasa answered.

Nalika's chest burned worse than sun stone—not pride, relief mixed with fear. Crowd watched. One merchant nodded at thin smoke like a man who counted honest weights at market. Another spat into dust and left early.

Kesin caught her elbow at grind porch. "Fortnight sun continues. Patron donates brick, not tips. Jar stays empty."

"Jar stayed empty when I took coin too," Nalika said.

"Then enjoy brick dust ankles."

He walked away. Public restraint cost—steward muttering, patron cool, tip jar hollow on donor table.

Sugandha worked porch with eyes down. After crowd thinned, she left water jar near sun stone—not share, not speech. Nalika drank alone. Sugandha had refused greeting at dawn and refused water-share once before. This jar was truce without words.

Piyadasa logged offerings on palm leaf—each name beside measure count, no heap marks. "Clean offering day holds," he told novices. "Tomorrow standard again."

No praise parade. Exact cup. Crowd memory.

Evening brought brick dust on Nalika's ankles like red socks. She washed in courtyard trough while stupa scaffold creaked. Kesin counted donor coin at porch table—brick donations, not tip copper for grind girls.

"Fortnight sun," he said without looking up. "You chose measure."

"Measure chose me," Nalika said, too tired for argument.

Kesin snorted. "Poetry grinds slow. Pestle faster."

She returned to sun stone until dark. Clean offering habit settled in her wrists where blisters had been—level scrape, honest smoke, empty tip hope. Fortnight sun stretched ahead. Shade still on Sugandha's porch. Council patron's mutter would travel.''',

    '''Fortnight sun grind wore Nalika's wrists smooth and her tip hope thinner than measure dust.

Day after day she worked sun stone while Sugandha took porch shade and Kesin kept donor jar empty of girl tips. Brick dust stained her ankles red-brown. Sandal perfume lived in her hair until strangers could smell offering on her at the well lane. Patrons came and went—some nodded at true smoke, some followed Kesin to richer courtyards with promises of heavy pinch and thick scent.

Nalika stopped watching the tip jar. Watching hurt worse than empty.

Once Kesin offered one bit mid-grind. "Half measure heavy. No one looks."

Nalika set pestle down. "Cup holds or I do not."

Kesin took coin back. "Sun lasts full fortnight."

Sugandha refused water-share once more at midday heat—jar lifted, then lowered when Kesin cleared throat. Nalika learned to bring her own clay cup filled at dawn before sun climbed stupa brick.

Piyadasa inspected measures without porch pity. "Exact," he said on the tenth day. "Kesin charts sun until horn after fortnight."

"Will porch restore?" Nalika asked.

"Ask Kesin."

Kesin laughed from donor table. "Ask heavy pour."

Circle closed.

Brick carriers gossiped that council patron had donated three courses of stupa height without tipping grind girls. Honest brick, honest smoke, no copper for sun hands. Nalika's mother was proud in silence. Father counted lamp oil jars and said nothing about missing bits.

On the thirteenth day a night storm cooled courtyard stone. Nalika ground in rare cloud shade that vanished by second horn. Sugandha whispered at porch edge, "Two days."

"Two days sun," Nalika answered.

"Two days true."

Not friendship. Residue.

Fortnight eve brought extra donors for stupa brick blessing. Nalika's final sun measures fed six cups—all level, all thin smoke, all logged on Piyadasa's palm leaf. Kesin watched each pour with steward eyes hunting mistake. He found none.

"Tomorrow porch chart," Kesin said at dusk. Not apology. Schedule.

"Tomorrow empty tip jar," Nalika said.

"Jar was always empty for honest girls."

Cruel and maybe true.

She washed brick dust from ankles in trough water cool from storm. Stupa rose half-finished against dark—only brick and scaffold and honest smoke memory in courtyard air. Tip coin gone. Shade assigned elsewhere. Sun grind leaving wrists stronger and coin purse unchanged.

Sugandha left porch early without greeting. Nalika slept on mat with sandal in lungs and sun on shoulders one more night. Fortnight end near. Porch maybe. Tip jar never.''',

    '''Fortnight end came on a morning when the donor jar still sat empty and the porch chart still named Sugandha.

Nalika ground dawn measure on sun stone one last time—level scrape, pestle rhythm steady, blisters become callus. Kesin posted new chart at second horn. Porch shade: Sugandha. Sun carry: another girl from river monastery visit. Not Nalika. Not restore.

"Porch?" Nalika asked.

Kesin pointed at chart. "You graduate to carry duty, not shade. Piyadasa approved."

Carry duty meant hauling washed cups and brick tallies—better than sun stone, worse than porch rest. Not the shade she had lost for refusing tip. Partial movement without full heal.

Piyadasa met her at altar ledge before offering. "Clean measure habit stays," he said. "Tip jar empty by your choice. Porch stays Sugandha's until I say otherwise. I will not restore early."

Refusal again—no soft pity, no reward parade for fortnight sun. Nalika swallowed brick dust taste.

"Bhante," she said, "I held cup."

"You held cup." Piyadasa anjali. "Offering thanks you. Porch is Kesin's chart. I refuse early restore."

Sticky duty. Measure true. Shade elsewhere.

Noon offering rose thin and honest from six cups. Council patron did not come. Kesin stood with empty tip jar visible on donor table—deliberate reminder. Nalika poured standard measure without watching for coin. Habit held.

Sugandha took porch shade with pestle idle between measures. She nodded once across courtyard—not greeting refused, not water-share refused. Neutral ground.

Nalika carried cups in sun heat, wrists strong, purse empty. Tip coin gone for fortnight and forward. Porch shade assigned to another. Grind without tip hope meant pestle rhythm for its own sake—sandal dust rising, stupa brick climbing, measure level.

Kesin passed with patron list. "Heavy pour still buys shade," he muttered.

"Measure buys sleep," Nalika said.

He walked on.

Evening brought honest smoke drifting from altar bowl while grind girls washed cups. Piyadasa logged names. Nalika's palms smelled sandal and sun. Sugandha stretched under porch thatch. Empty tip jar caught last light—copper absent, lesson present.

Nalika ground one extra practice cup alone after novices left—not for offering, for wrist memory. Level scrape. No heap. No tip flash in mind.

Clean measure offered. Tip refused. Sun grind done. Porch not restored. She understood cost without sermon: incense was not bribe, shade was not wage, bhante trust was not coin.

She slept without dreaming of heavy pour. Dawn would bring carry duty and standard smoke. Sugandha would take porch. Tip jar would stay empty. Piyadasa would refuse early restore.

Nalika would grind without tip hope anyway.''',
]


def main() -> None:
    before = {
        "13_crossroads_crier.json": [903, 680, 571, 586, 491, 536],
        "14_iron_hoe_temper.json": [497, 531, 460, 332, 328, 348],
        "15_sandal_stupa_offer.json": [628, 425, 332, 371, 293, 347],
    }

    after_14 = sync_story(MAURYA / "14_iron_hoe_temper.json", P14)
    after_15 = sync_story(MAURYA / "15_sandal_stupa_offer.json", P15)

    # Story 13 already repaired in workspace; resync word_count only
    p13 = MAURYA / "13_crossroads_crier.json"
    d13 = json.loads(p13.read_text())
    after_13 = []
    for page in d13["pages"]:
        wc = word_count(page["content"])
        page["word_count"] = wc
        after_13.append(wc)
    p13.write_text(json.dumps(d13, indent=2, ensure_ascii=False) + "\n")

    print("BEFORE / AFTER word counts (per page):")
    for fname, bcounts, acounts in [
        ("13_crossroads_crier.json", before["13_crossroads_crier.json"], after_13),
        ("14_iron_hoe_temper.json", before["14_iron_hoe_temper.json"], after_14),
        ("15_sandal_stupa_offer.json", before["15_sandal_stupa_offer.json"], after_15),
    ]:
        print(f"\n{fname}")
        print("page | before | after | status")
        for i, (b, a) in enumerate(zip(bcounts, acounts), 1):
            status = "OK" if 620 <= a <= 820 else "FAIL"
            print(f"  {i}  | {b:4d}   | {a:4d}  | {status}")


if __name__ == "__main__":
    main()
