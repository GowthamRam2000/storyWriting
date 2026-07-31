#!/usr/bin/env python3
"""Pad Maurya 13-15 pages to 620-820 words with new beats."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAURYA = ROOT / "data/agent_stories/maurya"

PADS = {
    "13_crossroads_crier.json": {
        5: '''
On the ninth dawn a cloth trader blocked the stool with his ox cart and demanded Prakash skip the shade-post clause because his cousin's team had already watered at a private trough. Prakash cried the clause anyway while the trader cursed and the ox stamped dust into Prakash's sandals. Ghosa watched from the toll line without stepping in. When the trader finally moved, he left no coin and told two lane boys that dawn cries brought bad luck to honest haulers.

Lipi stood at the awning with his coin still rolling, never offering, never leaving. Once he called across the ruts, "One softened verb and your throat rests." Prakash drank from the public jar and did not answer. The worn clay corners flaked pale dust onto his cotton wrap each morning; he brushed it off and climbed again.

Deva's noon crowd grew louder as Prakash's dawn audience thinned. A potter's wife told him at the jar that her brother had heard the bribe clause and stopped paying the cousin clerk who took copper for soft words. No tip followed the story. Truth traveled without buying oil.

Ghosa added a second tablet—road repair fines—and made Prakash memorize it between horns. Throat sand became normal. Hope for noon stayed traitor guest until the thirteenth evening when Ghosa named the fortnight end and refused noon anyway.''',
        6: '''
Mother heated barley porridge thin on the fourteenth morning and did not ask why Deva's name appeared in market talk as the boy who owned shade. Father mended a cart strap at the courtyard post and listened to Prakash practice the bribe clause under his breath. "Cry it once here," father said. Prakash cried it. Father nodded at the hard words and went back to leather.

At the yard Ghosa compared worn clay to backup tablet and chose wear. "Listeners trust a copy that shows use," he said. Prakash wanted that to mean noon restored. Ghosa assigned grain measures next—shorter tablet, meaner toll lines, same dawn stool.

A message boy from the amatya office paused to listen at the practice corner. "Pillar men heard your beast cry," he said. "They did not tip either." He ran on before Prakash could ask what that meant for a boy's rice bowl.

Evening market brought Deva's six bits clinking into a jar that caught torch light. Prakash counted one bit from the gate guard and wrapped the worn clay for tomorrow. Lipi's detour at the yard gate had become habit—path bending like a softened verb Prakash would not speak.

Tip boys slept under the awning with message cords coiled at their belts. Prakash stood once more at the crossroads in first gray, staff wood familiar as a second spine, and cried the edict before drums finished waking the city. Noon stayed with Deva. Ghosa refused easy slot. The crossroads listened because stone could not speak for itself.''',
    },
    "14_iron_hoe_temper.json": {
        1: '''
Rival forge smoke drifted from the highway bend where a driver shouted prices through noon heat. Senap had compared marks at the well yesterday—Mauryan punch against highway scratch—and chosen speed over lecture until barley cracked. Tamrak had watched from the bellows and promised himself the stamp before sundown.

Charcoal boys crossed the yard with baskets, eyes flicking to the unstamped blade and away. Lohara's wall notches listed hoe, plowshare, kitchen iron—each measure earned by years of quench truth. Tamrak had skipped the last notch to save four breaths at the bellows. Four breaths had bought softness.

Senap tapped his list stick against his palm. "Field cracks tonight if rain holds off. My cousin already bought one highway hoe."

"Buy two and learn twice," Lohara said.

Tamrak felt heat climb his neck. The guild stamp sat in its wooden case like a sleeping eye. He had imagined the punch bite and Senap's nod and the rival forge driver spitting dust in disappointment. Imagination had outrun iron.

When Lohara refused the stamp, the case stayed shut. Senap's patience wore to wire. Tamrak's wrist still remembered the early quench hiss—satisfying, fast, wrong. The trough water darkened as afternoon leaned toward test time. Village boys would gather at the field edge. Iron would confess where eyes could not.''',
        2: '''
Children by the well watched Tamrak shoulder the bent hoe on the walk back. A girl asked if the blade was scrap. He did not answer. Lohara walked behind with tongs hooked in his belt and silence hooked in his jaw.

At the forge door Lohara pointed to the nail above the lintel where warnings hung for carriers who forgot temper. "There," he said. Tamrak hung the bent hoe. Iron rang once against wood and stayed ringing in his ears through supper.

Senap's voice carried from the lane—telling another farmer that Mauryan mark had failed field. Highway forge gained a listener. Tamrak ate millet porridge without taste and heard his own confession repeated in his head: quenched before shoulder color held.

Lohara assigned dawn heat without promising afternoon lesson. "Watch color," he said. "Cherry. Blood. Dark blood. Say it aloud until breath matches bellows."

Tamrak whispered colors in the dark until sleep took him. The bent hoe caught moon through the smoke hole and threw crooked shadow across charcoal bags. Failure had a shape now. It hung above the door where buyers would see before they entered.

Morning would bring second heat, field clod memory, and Senap's list stick tapping patience thin. Tongs stayed in Lohara's hand. Tamrak would watch until watching hurt worse than hurry.''',
        3: '''
Senap's cousin appeared at the forge mouth before dusk with a plowshare list and eyes on the bent hoe nail. "Highway mark on my uncle's blade," he said. "Edge nicked in two days. Still cuts."

Lohara looked at the nick without sympathy. "Cheap buys twice."

"Fast buys once," the cousin answered. "Bent hoe boy loses spring."

Tamrak pumped bellows until arms burned. The practice strip rang true. The hoe blank waited heavier—shoulder thick, edge narrow, color climbing with each honest measure. Hurry whispered that Senap's cousin would leave with highway iron before dark. Tamrak fed charcoal exact and held blood dark one breath longer.

Quench hiss rose. Steam ghosted his face. He ground careful, listening for the dull note that meant soft shoulder. Ring came back tight. Lohara returned, assayed thumb on steel, grunted once.

"Field test at Senap's clod tomorrow," Lohara said. "Nail stays until village stops asking."

Tamrak cut first witness notch on the stick Lohara hung beside charcoal measure—heat number, color words, his name shaky as new script. Partial lesson, full responsibility. Senap's cousin walked away without order. Village trust leaked like trough water through cracked clay.

Night wind moved the door. Bent hoe creaked. Tamrak slept with tongs near hand and colors on his tongue.''',
        4: '''
The amatya clerk argued wax and palm leaf while Lohara refused to hide the bent hoe in scrap. "My sheet likes clean counts," the clerk said. "Buyers like clean doors."

"Buyers like iron that rings true in barley ground," Lohara answered. Tamrak stood between anvil and nail with the good blade wrapped and the bad blade displayed—failure public, second blade unproven until field spoke.

Senap arrived mid-argument with arms folded. "Cousin bought highway plowshare. Nicked already. I want one Mauryan line before spring planting."

"One line after witness week," Lohara said. "Not before."

Senap's jaw worked. He looked at the bent hoe, at Tamrak's charcoal-stained hands, at the witness stick with its first notch. "Week is long when field cracks."

"Field cracks slower than soft iron," Lohara replied.

Tamrak rehearsed color words at the bellows without fire—cherry, blood, dark blood—until the clerk left with bent serial written and good blade still unstamped. Rush had visited when wax warmed. Bent nail had stopped his hand mid-reach.

Evening brought rain on forge roof and packed earth smell through vents. Tamrak logged second notch under Lohara's quench while calling colors aloud. Senap watched from the door without placing order. Highway cart rattled past outside. Village would talk at the well tonight. Nail would teach better than rumor.''',
        5: '''
Week two brought customers who asked about the bent hoe before asking price. A woman buying kitchen iron touched the display nail and told Tamrak about a pot handle that snapped from soft shoulder last year. "Hang yours where eyes land," she said. Not comfort—witness.

Senap passed the well lane without wave on the fourth day. His cousin shouted highway prices from a cart. Tamrak counted lost plowshare lines on his fingers and kept pumping bellows. Solo quench stayed barred. Lohara's refusal sat flat each morning: "Not yet."

Tamrak called colors at every quench Lohara performed—cherry, blood, dark blood—until rhythm replaced pride's language. Witness stick notches thickened. Bent hoe rust-threatened once; Lohara nailed it higher under eaves.

"How long?" Tamrak asked at dusk.

"Until village stops asking why it hangs," Lohara said.

That might outlast the solo month. Senap's cool orders felt like winter on spring planting. Highway forge cart came daily now, driver shouting through rain. One customer bought cheap share and returned two days later with cracked edge and no smile.

Lohara set guild stamp on shelf, not anvil. "Tomorrow witness. You bellows. I quench. Month turns week three."

Tamrak nodded. Soft comfort would have been permission to hide the bend. Lohara refused. Public mark stayed. Orders stayed partial. Truth stayed iron.''',
        6: '''
Senap's single plowshare line landed on palm leaf like a thin rain after drought—not three orders, not spring full, one honest line with witness initials beside it. Highway cart passed without stopping that day. Cousin who had laughed at bent hoe boy fell silent at the well.

Week three witness log wore smooth where Tamrak's thumb pressed. Lohara quenched while Tamrak called colors. Cherry. Blood. Dark blood. Hiss. Notch. Rhythm outlasted urge to rush—mostly.

"Two days until solo review," Lohara said at dusk. "Review is not restore."

Tamrak swallowed. Senap had skipped twice before buying once. Skip still stung. Partial trust was still trust measured in notches, not speeches.

Village boys who had watched field bend now watched witness stick fill. A charcoal carrier asked why two marks hung above door—bent hoe and witness wood. Tamrak answered with plain facts: early quench, hard clod, hung before lie spread. Carrier nodded and told another boy at the well.

Lohara locked trough gate—a habit since field test. "Sleep," he said. "Bellows at gray."

Tamrak lay on his mat seeing blood color behind his eyes. Hoe that lied soft still hung. Hoe that rang true waited unstamped on shelf. He worked bellows, not quench. Witness logged. Senap bought elsewhere once and here once. Sticky debt continued—visible, earned, public—while bent metal caught lamplight above the door.''',
    },
    "15_sandal_stupa_offer.json": {
        1: '''
Novices swept brick dust in lines that met Piyadasa's toe without crossing. Donor porch smelled of muslin and impatience. Kesin managed lists there—names, coin, favors—while grind girls worked sandal into powder fine enough to vanish in flame.

Nalika had seen Sugandha take Kesin's tips last festival and sleep through afternoon heat while others ground in sun. The memory sat beside today's offer like a second coin. Two bits bought lamp oil. Two bits also bought silence when a patron's smoke rose too thick and bhante frowned.

Piyadasa's refusal closed the steward's path without shouting. Kesin scooped his coin back and walked toward donor porch, sandals scraping brick. "Then your stupa smells poor," he muttered loud enough for novices to hear.

Nalika resumed grinding. Sandalwood released sweet smoke even in powder—wood so precious it traveled from southern forests on guarded ox carts. Each grain in the measure cup had weight in coin and prayer. Straightedge scrape had to be level—no heap, no hollow.

Sugandha whispered when Piyadasa passed to stupa base. "Two bits is two bits. Heavy pour buys shade rest."

"Heavy pour stains name," Nalika whispered back.

"Names stain easy."

Noon offering approached like heat on stone. Kesin watched from porch with coin rolling across knuckles. Tip offer hung sweeter than sandal. Piyadasa had refused favor-smoke. Kesin had not. Nalika's palms sweated on the pestle.''',
        2: '''
Patron muslin brushed Nalika's arm as he turned from altar—anger without touch. Kesin followed, muttering about poor courtyards and richer monasteries elsewhere. Novices washed cups with quick hands, eyes down. Honest smoke lingered thin above brick.

Piyadasa logged names on palm leaf—patron, measure, time—without favor gaps. Nalika watched standard count beside council uncle's tablet and felt relief mix with fear of steward revenge. Crowd memory was longer than noon.

Sugandha met her at grind stone after offering. "You left two bits on his fist."

"I left measure in the bowl."

"Shade rests on bits," Sugandha said, practical not cruel.

Kesin called rotation from donor porch before Nalika could answer. Sun stone. Her name. Porch shade. Sugandha. Stomach dropped. Afternoon heat bounced from stupa brick and turned sandal dust into choking perfume on bare arms.

"Piyadasa—" Nalika began.

Piyadasa did not look up from tally. "Rotation is Kesin's chore chart. Measure stays true in sun or shade."

No soft pity. Refusal clean.

Kesin smiled. "Heavy pour buys shade back. You know price."

Nalika carried pestle to sun stone while Sugandha took porch with glance not quite apology. Incense from true offering drifted across courtyard. Tip coin stayed in Kesin's fist. Sun waited on grind. Fortnight heat had not officially started in speech. Wrists already knew.''',
        3: '''
Brick carriers gossiped that council patron had donated three stupa courses without tipping grind girls. Honest brick, honest smoke, no copper for sun hands. Nalika's mother was proud in silence. Father counted lamp oil jars and said nothing about missing bits.

Midday Kesin brought merchant guild patron—different man, same demand. "Extra smoke for guild name."

Piyadasa repeated refusal before Nalika reached ledge. Kesin glared. "Sun girl learns slow."

Pestle rhythm matched heartbeat—lift, crush, scrape. Blistered palms stuck to wood. Stupa scaffold creaked with mortar boys shouting counts. Measure cup waited—level scrape each time, no favor heap though coin clicked on donor porch.

Sugandha lifted water jar once toward sun stone. Kesin cleared throat. Jar lowered. Refusing water-share once was message. Nalika learned to fill clay cup at dawn before heat climbed brick.

Piyadasa inspected cup scrape in sun long enough to read truth. "Hold," he said one word. Not porch restore. Not pity. Offering discipline.

Night brought thin barley porridge and wrists wrapped in cotton. Mother rubbed sesame oil on blisters without questions. Stupa courtyard rules girls learned in heat. Dawn chart posted again. Sun stone. Nalika. Porch. Sugandha.

"Fortnight without shade," Nalika said at well.

"Fortnight without stain," Sugandha answered, and took porch.''',
        4: '''
Visitor bhante from river monastery watched offering without comment until smoke rose thin and exact. "I smell no favor oil," he said quietly to Piyadasa.

"Girl held cup," Piyadasa answered.

Nalika's chest burned—relief mixed with fear. Crowd watched. One merchant nodded at thin smoke like man who counted honest weights at market. Another spat into dust and left early. Public restraint had a price—steward muttering, patron cool, tip jar hollow on donor table.

Kesin caught her elbow at grind porch. "Fortnight sun continues. Patron donates brick, not tips. Jar stays empty."

"Jar stayed empty when I took coin too," Nalika said.

"Then enjoy brick dust ankles."

Council procession drums faded toward donor hall. Novices scrubbed altar ledge until brick hurt knees. Nalika ground last sun measure before noon—level scrape, wrists screaming, cup true.

Sugandha left water jar near sun stone after crowd thinned—not share, not speech. Nalika drank alone. Truce without words.

Evening brick dust stained ankles red-brown. She washed in courtyard trough while scaffold creaked. Kesin counted donor coin—brick donations, not tip copper for grind girls. "Fortnight sun," he said without looking up. "You chose measure."

"Measure chose me," Nalika said, too tired for argument.

Kesin snorted. "Poetry grinds slow. Pestle faster."

Piyadasa passed once. "Hold," he said. Fortnight sun stretched ahead. Shade still on Sugandha's porch. Clean offering habit settled in wrists where blisters had been.''',
        5: '''
Day ten brought extra donors for stupa brick blessing. Nalika fed six cups—all level, all thin smoke, all logged on Piyadasa's palm leaf. Kesin watched each pour hunting mistake. Found none.

Patrons who wanted bought devotion left for richer courtyards. Girls who held cup true stayed in sun. Nalika stopped watching tip jar. Watching hurt worse than empty.

Storm one night cooled courtyard stone. Rare cloud shade vanished by second horn. Sugandha whispered at porch edge, "Two days."

"Two days sun," Nalika answered.

"Two days true."

Not friendship. Residue.

Kesin offered one bit mid-grind on twelfth day. "Half measure heavy. No one looks."

Nalika set pestle down. "Cup holds or I do not."

Coin returned to fist. "Sun lasts full fortnight."

Father said at home that honest smoke traveled farther than thick pinch. Mother cut festival oil share anyway—cost of honest courtyard. Thin lamp at their hearth while lane lamps burned bright elsewhere.

Fortnight eve six cups fed altar. Steward eyes hunted error. Brick dust on ankles like red socks. Stupa rose half-finished—no tall gateway, only brick and scaffold and honest smoke memory in courtyard air.''',
        6: '''
New chart at second horn named Sugandha for porch shade and another girl for sun carry—monastery visitor, not restore for Nalika. Carry duty meant hauling washed cups and brick tallies. Better than sun stone. Worse than porch rest.

Piyadasa met her at altar before offering. "Clean measure habit stays," he said. "Tip jar empty by your choice. Porch stays Sugandha's until I say otherwise. I will not restore early."

"I held cup," Nalika said.

"You held cup." Anjali without parade. "Offering thanks you. Porch is Kesin's chart."

Noon smoke rose thin and honest from six cups. Council patron did not come. Kesin stood with empty tip jar visible—deliberate reminder. Nalika poured standard measure without watching for coin.

Sugandha took porch shade with pestle idle between measures. Nod across courtyard—neutral ground, not greeting refused.

Kesin passed with patron list. "Heavy pour still buys shade," he muttered.

"Measure buys sleep," Nalika said.

Evening honest smoke drifted from altar bowl while grind girls washed cups. Piyadasa logged names. Palms smelled sandal and sun. Empty tip jar caught last light—copper absent, lesson present.

Practice cup ground alone after novices left—not for offering, for wrist memory. Level scrape. No heap. No tip flash in mind.

Clean measure offered. Tip refused. Sun grind done. Porch not restored. Cost visible without sermon: incense not bribe, shade not wage, bhante trust not coin. Dawn would bring carry duty and standard smoke. Sugandha would take porch. Tip jar would stay empty. Piyadasa would refuse early restore. Nalika would grind without tip hope anyway.''',
    },
}


def pad_page(content: str, extra: str) -> str:
    return content.strip() + "\n\n" + extra.strip()


def wc(text: str) -> int:
    return len(re.findall(r"\b[\w']+\b", text))


def main():
    for fname, page_pads in PADS.items():
        path = MAURYA / fname
        data = json.loads(path.read_text(encoding="utf-8"))
        for pg in data["pages"]:
            n = pg["number"]
            if n in page_pads:
                pg["content"] = pad_page(pg["content"], page_pads[n])
            w = wc(pg["content"])
            pg["word_count"] = w
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        counts = [pg["word_count"] for pg in data["pages"]]
        bad = [i + 1 for i, c in enumerate(counts) if c < 620 or c > 820]
        status = "OK" if not bad else f"FAIL pages {bad}"
        print(f"{fname}: {counts} {status}")


if __name__ == "__main__":
    main()
