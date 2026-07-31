#!/usr/bin/env python3
"""Differentiate Maurya 05 vs 10 pages 3-6 — Wave A."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PAGES_05 = {
    3: """Morning mist sat low on the moat before the clerk would watch.

Jalini woke to Nadi already at the stern post, ferry permit unrolled in her lap. Crossed lines were not there yet—only the fear of them, chalk-colored in her mind. The clay tablet hung where sun would strike first horn: hull name, ferry number, the right to pole grain through Pataliputra's water gate. Lose that permit and the barge became borrowed wood.

"Gate clerk Vrish before wine," Nadi said, not looking up. "One haul. You speak once."

Jalini dressed with the notch stick in her sleeve. Wet coir smell rose from the dock. Drawbridge ropes groaned as a patrol boat slid into the channel. Ugra's toll platform stood across the moat, coil pegs lined like teeth.

They poled to the gate at gray light. Vrish waited with seal clay on his thumbs and a bored face that might still be just. Ugra wound his line onto the ironwood beam hook with dawn cheer.

"One watch," Vrish said. "Speak plain. Waste my horn and I walk."

Jalini opened her mouth. Nothing came.

The horn would blow soon. Three barges already queued downstream, children holding steady poles in current that wanted to spin hulls. Ugra's crew leaned on the rail, watching a girl who might stay small.

Nadi's fingers pressed her shoulder once. Hard.

"The coil on the third peg is short," Jalini said. Her voice cracked; she forced it wider. "Not the one on your shoulder—the rack peg. Switch them and the tie bites wrong."

Ugra laughed. "Girl dreams knots."

Vrish did not laugh. He walked the peg rack along the moat wall—ironwood pegs burned with standard lengths, each notch a measure every toll hand was supposed to know. He pulled the third coil and the shoulder coil and laid them on the wet plank between platform and channel.

"Stretch," he told Ugra.

Ugra stretched the shoulder coil first. It kissed the fourth peg clean. The rack coil stopped a thumb short of the same mark—same hidden bite Jalini had felt in her palm for a week.

"River wet shrinks—" Ugra began.

"Not on the rack overnight," Vrish said. "Rack sits under shed roof. Try again with hands where she can see."

Ugra retied on the hook, smile gone. The beam dipped. Jalini felt the old theft try to return in the last loop. She shook her head before Nadi could.

Vrish scratched a mark on his wax tablet. "Dusk haul with captain eyes. Bring the stick."

He meant her notch count. Jalini's knees shook as they poled away. Nadi said nothing proud. "You almost ate the words," she said quietly.

"I know."

"Eat them twice and Ugra keeps the peg game."

At the family dock Jalini washed her face in river water cold enough to sting. The drawbridge shadow crossed their bow and moved on. Ugra's lamp still burned at the toll shed though dawn had come—he was swapping coils back, or pretending to.

Jalini drew the short rack coil in the mud with a stick until the pattern looked like a lying mouth. Nadi watched, then scrubbed it away with her heel before neighbors poled past.

"You will need more than pegs at dusk," Nadi said. "Captain Bhava does not come for rack tricks. She comes when families stack on the lower plank and the channel cannot move."

"Will they come?"

"Barge mothers remember skim on their own tax sacks." Nadi rolled the permit and hung it back on the stern post. "Catch Vrish before wine. Catch Bhava after second horn. Not the other way around."

Jalini memorized horn order the way she memorized coil length—by muscle, not hope. The water-gate beam waited, ironwood dark and patient. Ugra would smile again at dusk. The moat would smell of mud and old timber and the grain dust of a dozen hulls. She had one sentence and six new notches on the stick, and no second chance to stay quiet if she wanted the permit to stay theirs.""",

    4: """By second horn the lower moat plank held more feet than oak should bear.

Barge mothers had tied pole lines across the channel—not blocking traffic, only slowing it so witness could breathe. Children sat on gunwales with sack hooks across their knees. The water gate smelled of Ganges mud, wet coir, and barley husk ground fine under boots. Jalini stood on the family bow with the notch stick wrapped in wax cloth so river spray would not blur the cuts.

Captain Bhava came down from the rampart walk with iron keys knocking her hip. Gate clerk Vrish carried the wax tablet from dawn. Ugra waited on the toll platform, coil on shoulder, smile absent for once. His crew had tried to drag a spare plank across the beam rail at dawn; Vrish had made them move it before Jalini arrived.

"Speak once," Bhava said.

Jalini unwrapped the stick. "Short rack coil skims tax grain. Eight hauls, eight bites. Here."

Bhava read each notch while barge families pressed closer on the planks. A woman from the upstream lane nodded without smiling—her own tally had been wrong twice this week. An elder from the downstream ferry muttered that his son had lost a thumb of barley on Tuesday and said nothing because watch-status chalk dried hard on permits.

"Show the coil," Bhava told Ugra.

He brought the rack length—the shed coil, not the shoulder line. Vrish stretched it along the moat measure plank where ironwood pegs marked honest reach. Wet oak gleamed under the coir, polished slick by years of pole boots. The rope stopped short of the third peg by three fingers, the same gap Jalini had carried in her bones since the first horn.

Murmur ran the channel like ripple. Ugra opened his mouth: river breath, night damp, old rope lies about shrink and swell.

Bhava held up her hand. "Cut sample where the braid fattens."

Ugra's crew surged. "You will not butcher our line for a stick carved in secret."

"Then show clean length without the knife," Bhava answered. "You cannot."

Vrish's blade flashed once. He wrapped the palm-length in wax cloth, sealed it with his thumb ring, and scratched Ugra's name on the bundle. The cut end showed the hidden loop—fat fiber, stolen slack, toll theft taught hand to hand. A barge boy on the next plank sucked in his breath. His mother clamped a hand on his shoulder.

"Fine to the store," Bhava said. "Secondary post. Review at month turn."

Ugra's mouth opened. Nothing useful came out. His crew stepped back from the beam. No one touched the sample.

Then Bhava turned to Nadi's stern permit. She took a chalk stick from her belt and crossed two lines beside the ferry number—the watch-status mark Nadi had warned about in the dark.

Jalini's stomach dropped. "We brought proof."

"You brought a crowd and a cut rope," Bhava said, voice flat as a scale pan. "The gate reads hull names twice now until season turns. Permit stays. Ferry rights stay. Extra measure every pass."

"That punishes us," Nadi said from the pole.

"That keeps the channel moving while clerks learn who stole." Bhava tapped the sealed sample. "Hang the permit where sun hits chalk. Argue rumors with clay, not dock talk."

The horn blew for the next barge. Families who had pressed close now gave space—as if witness were a sickness that might chalk their own hulls. Two girls who had traded barley husks with Jalini last market day looked at the water instead of her face.

Nadi signed the outgoing clay tally with a steady hand. Jalini hated that steadiness. Vrish passed close enough to whisper without kindness: "Morning light on chalk. Afternoon wine on tongues."

They poled home through reeds that smelled of mud and cut fiber. Ugra stayed on the platform, shortened coil in fist, watching the wax bundle ride away on Vrish's belt. Drawbridge ropes groaned overhead. Pataliputra's lamps were not yet lit, but the gate had already changed how their hull moved—wider in the channel, slower at the horn, read before seen.

At the family dock Jalini pressed palm to mooring post. The short bite ghost still lived in skin. Nadi tied off without speech. Jalini coiled their line true on the peg and looked at the permit now wearing crossed lines where morning sun would find them first.

No cheer waited in the hut. Only oil for the lamp and the night's coil work already settling into their bones like river cold."""

    5: """Red clay fine for Ugra appeared on the toll shed before Nadi's permit took chalk.

The name sat there for every barge family to read—coin owed the state store, theft named in public. Bhava crossed the permit lines herself at the family dock, two strokes beside the ferry number on the clay tablet hung from the stern post.

"Twice measure until season turns," she said. "Not revoked."

She left without waiting for thanks Nadi would not offer.

Mother and daughter stood alone at the dock while Ganges swell slapped moat timbers. The wax sample of Ugra's coil had gone upstream on a patrol boat. His laugh no longer carried across the channel. Men who had shared dock wine with Nadi last month studied their own mooring lines when the barge poled past.

"Night coils," Nadi said. "Every rope on this hull before sleep. You at the bow, me at the stern."

"I can run the checks."

"You will run them until my pole grip stops trembling."

Jalini swallowed. The hut behind them smelled of wet coir and barley husk—the same haul smell as always, except the permit now wore crossed lines like a second toll.

Dawn brought Vrish to their gunwale. He weighed the first tax sack without the clerk smile reserved for harmless children. Beam true. Count true. He scratched clay and moved on.

No clerk returned skimmed grain from the weeks of short ties. State store took its sacks on the same tallies as before. Margin in Nadi's jar under the sleeping mat did not grow. What changed was horn time—two clerks where one had stood, measuring rod tapping each hook, reading the permit before the sack.

Jalini worked the coil heap after dark under one oil lamp. Shoulder rope against the ironwood scratch Nadi had carved into the stern post after the moat-plank proof. Mooring rope. Tally rope. Each loop had to kiss the mark or be cut and retied.

Nadi checked beside her, silent, comparing wet fiber to peg length. Feast rice was not mentioned. Festival oil was not mentioned. Watch-status chalk dried pale on the permit outside where sun would hit it first.

At the lower landing a barge from upstream passed without the pole wave that meant safe turn. Jalini wrote the hull name on her sleeve stick in a new column beside theft notches. Nadi watched and did not tell her to stop.

Ugra worked the far secondary post beyond the drawbridge, fined and shifted. Once, at distance on a reed boat, he looked at their lamp and turned upstream without hail.

"Season turns when Bhava says," Nadi answered the question Jalini did not ask aloud. "Not when our ropes feel true."

Jalini coiled the last line and hung it on the peg. Drawbridge ropes creaked. A distant parai drum beat from city barracks—Pataliputra's heartbeat, indifferent to one permit's crossed lines.

She dreamed of the beam dipping wrong and woke before dawn to find Nadi at the stern post with mooring coil stretched against the ironwood scratch by starlight.

"You slept little," Nadi said.

"You did not sleep."

"No." Nadi pressed the chalked permit into Jalini's palm. The crossed lines bit under thumb. "Permit, not pride. Hang it where sun finds chalk."

Jalini rolled the tablet, hung it on the stern post, and began coil checks in the dark—each true length a answer the gate would demand again at first horn.""",

    6: """Fourteen nights of coil checks taught Jalini how a permit could weigh more than grain.

Clerks read the crossed lines on the stern tablet before they looked at her face. Toll hands who once waved Nadi through now walked the gunwale with measuring rods, tapping hooks while the horn queue lengthened. Other barges poled ahead in sun. Margin shrank in the wait. Wheat dust coated her tongue on slow afternoons. Barley husks stuck to forearms where sacks had rubbed raw during the second measure.

Jalini coiled after dark because Nadi ordered it and because her hands would not stay still otherwise. Shoulder line, mooring line, tally line—each stretched to the ironwood mark on the stern post until fingers went numb. Lamp oil smoked. River mist crept up the moat and pooled around the family dock posts.

Ugra's crew passed on the far platform without hail—only the flat absence of men who had traded river news at the lower landing. His laugh no longer crossed the water. The wax sample sat in the captain's store, teaching clerks theft in fiber while Ugra worked the secondary post beyond the drawbridge with a shortened coil.

On the tenth night a boy from Ugra's lane reached for their bow pole at the tight turn. An elder on the moat plank caught his wrist and shook his head, eyes on Jalini as if she were the short tie itself. She kept coiling. Nadi kept poling. Neither spoke of it.

Horn time doubled. Nadi signed outgoing tallies without tremor while Jalini hated how steady that hand could be. Vrish weighed their sacks with bored precision—beam true, count true, no warmth. State store took grain on the same numbers as always. No clerk returned the skimmed fingers from the weeks of short ties.

Jalini walked the gunwale in the dark between coil rounds, toe testing planks tata had pegged before the spring flood took him—wood firm here, soft there, river rise a finger overnight. Watch-status or not, the horn would call. The moat channel would open. New toll hands would read chalk before sacks.

Bhava walked the platform at dusk on the twentieth day. She read the permit chalk and scraped nothing. "Next season," she told Nadi. "If ropes stay longer than trouble."

Not lifted. Scheduled—a door marked closed until then.

Jalini stood with damp coil on her shoulder, heavier from mist than hemp. Nadi touched the chalked permit once and wiped her fingers on her antariya. "Mooring line," she said. "Then sleep if sleep comes."

Jalini coiled without speech. The rope was true. The permit still wore crossed lines visible to every clerk at the water gate. Ugra's friends still turned their backs at the lower plank. Greetings had gone cold the way river mist went cold—without announcement, sticking to skin.

She lay on the deck mat before the lamp died, listening to drawbridge ropes creak and a distant parai drum from city barracks. Other children slept in huts whose permits bore no marks. Her sleep came thin and broke before dawn.

Nadi was already measuring mooring coil by starlight when she woke. "Horn soon."

Jalini nodded. She did not ask Bhava for early mercy. The season would turn when the captain said, not when honesty felt finished.

Before first horn she walked the gunwale once more, hung tally rope true on its peg, and stood at the bow when the moat channel opened. Ugra's old primary post stood empty at dawn. New toll hands read chalk before sacks. Jalini met their eyes, poled on, coil-scarred palms on the pole, measured and awake while Pataliputra's lamps blinked on beyond the rampart without knowing one girl's notches."""
}

PAGES_10 = {
    3: """Sarath found the brown grit before the guard agreed to watch.

He had been walking rear that morning—not punishment yet, only habit from hauling salt at the cart tail. Dust from the toll platform had settled on the ironwood pan beneath Pana's balance beam, and when Sarath brushed it with his finger the crystal on his skin glittered white while the pan scrape stayed dull brown. Road dust. Not salt.

He showed Yudha at the water cut. Yudha rubbed the grit between thumb and forefinger and went still.

"Pan scrape lies," Sarath said. "Beam can look true while the pan eats weight."

"Post guard at dusk," Yudha answered. "One bag. You speak once."

They rolled back at gray evening. Post guard Rava waited with seal clay on his thumbs. Pana set his hook with the quick smile he wore at dawn. Ox-bells from the queued caravans clanged down the highway. Cotton straps creaked. Salt grit worked into every crease of Sarath's palms.

"One reweigh," Rava said. "Plain words. No brawl."

Sarath opened his mouth and almost swallowed the speech.

He saw the leather tally in his sleeve. He saw watch-brand chalk in his mind—two crossed lines on the lead cart axle, three posts of cold clerks ahead. He saw Pana's friends at the shade stool, men who would angle water jars away if a boy shamed their toll hand without proof.

Yudha's fingers dug into his shoulder. Not comfort. A shove.

"The pan holds road dust," Sarath said. Voice thin first, then harder. "Scrape before lift. Compare crystal."

Pana laughed. "Boy plays sand tricks."

"Scrape," Rava said.

Pana scraped too fast, palm cupping the pan edge to hide brown grit. Rava caught his wrist and scraped again—slow. Dull brown mixed with white sparkle on the knife edge.

Rava held the scrape to afternoon light. "Dusk proof," he said. "One sealed bag at horn tomorrow. Bring the hide tally."

Caravan drivers had gathered without Sarath noticing—dust crowd, children with ox goads, women holding water jars who smelled trouble the way oxen smell rain. A driver from the eastern line spat into dust. "My pan looked true Tuesday."

Pana's smile died. His crew closed around the beam—not blocking, only crowding, the way men closed when a clerk might see too much.

They rolled away with the hide tally stiff in Sarath's sleeve. Yudha did not praise him. "You almost ate the words," he said.

"I know."

"Eat them twice and Pana keeps the pan game."

At camp Sarath scraped a clean salt crystal onto leather and compared it to road dust from the post edge until the difference lived in his eyes. Yudha braided tie rope without the morning ritual of teaching walking-song verses. Lead boys practiced on the bench ahead, high voices over low drums—a seat Sarath still held tonight, though not for long if horn went wrong.

"Pana will wash the pan before witness," Yudha said. "Catch Rava before wine. Catch the sergeant after second horn, not before."

Sarath memorized that. The balance beam waited in ironwood patience. Three toll posts stood ahead on the highway like teeth. He had one sentence and eight double-strikes on hide, and the brown grit still under his nails like a promise.""",

    4: """The horn at dusk brought ox-carts, dust, and post sergeant Bhuvan.

Sarath stood on the lead cart bed with the leather tally unrolled. Yudha held the reins steady. Pana waited on the platform, hook in hand, crew at his back. Rava had the sealed scrape jar from yesterday tied to his belt. Bhuvan opened a wax tablet without preamble.

"Show the pattern," Bhuvan said.

Sarath read the double-strikes—seven of nine lifts short when horn pressed. Drivers murmured. Dev, a lead boy who knew the walking song's second verse, leaned from the bench and went quiet when Yudha glared.

Pana lifted slow, hands visible. The beam dipped. Sarath felt the skim in his shoulders—smaller than before, hidden in strap slack, but real.

"Fresh sack mouth," Bhuvan ordered.

Rava broke seal on a standard salt sack from the witness train. White crystal poured bright. Pan scrape from Pana's ironwood compared dull brown against the bright pour—road dust baked into pan belly, stealing weight every lift.

The shadow pile beside the beam stopped short by three fingers. Exact.

Bhuvan sealed pan scrape in clay jar, scratched Pana's name on wax, and named the fine before the crowd finished breathing.

"Secondary platform," he told Pana. "Review at month turn."

Then he walked to the lead cart axle with a chalk stick. Sarath's stomach dropped.

"We proved—" he began.

"You proved the post could lie while honest trains watched," Bhuvan said. "Watch-brand. Three posts ahead. Twice measure every load."

He crossed two lines beside the caravan number on the axle wood—three-post brand meaning cold clerks, extra hooks, horn time doubled.

Yudha's jaw locked. "We brought witness."

"You brought dust and a jar." Bhuvan tapped the sealed scrape. "Clerks read axle chalk before sacks. Argue with clay, not camp talk."

The horn blew for the next caravan. Drivers who had pressed close now stepped back. Sarath felt no triumph—only dust in his teeth and public air too thin.

Yudha pulled him behind the water barrel when the platform cleared. "You did right," he said, and the words landed cold. "And you put chalk on my axle."

"You said prove him."

"I said prove. I did not say I would like the price."

He walked to the lead cart without looking back. Sarath stood with leather tally and the stare of the dust crowd, understanding that truth and mark could ride the same ox train.

Camp that night smelled of cotton lint and warm barley porridge. Lead boys sang without him. The watch-brand chalk dried on the axle where morning sun would find it first.""",

    5: """Pana's fine name appeared on the toll shade before the axle brand dried.

Red clay listed coin owed the state store. Bhuvan's crossed chalk sat on the lead cart wood—three posts of extra measure, clerks reading numbers before hooks. Yudha read both by lamplight at the cook circle and said nothing soft.

"Rear walk," he told Sarath. "No singing-seat until the brand fades."

"I did not ask for the seat."

"You asked for scrape truth. Seats cost."

Sarath wanted to argue and heard how childish it would sound. Yudha had none to give.

At the first branded post beyond seal, Pana's friends no longer called across dust. Men who had shared water with Yudha last month looked through him like heat shimmer. Pana worked a secondary platform, fined and shifted, hook shortened in reputation if not iron.

Rava passed at dawn with the sealed jar on his belt. "Weigh twice," he told Sarath. "Sergeants remember witnesses longer than thieves."

Pataliputra buyers took cotton on the same scratched counts as before. No clerk returned skimmed fingers from the weeks of short lifts. Margin on Yudha's palm-leaf strip stayed tight. What changed was pace—every sack twice, horn queue lengthening, contracts sitting in sun while other caravans rolled past.

Sarath walked rear as ordered, behind the last ox-cart where dust rose thick and coated tongue. Salt grit ground into sandals. Lead boys sang on the bench ahead—Dev carrying the second verse Sarath had taught him. Dev did not look back.

"Share the seat when brand fades," Dev had said at camp, meaning never.

Yudha refused to intervene. "You bought rear with witness," he told Sarath. "Walk it."

Second branded post: clerk read axle chalk before hook, weighed every sack twice. Horn time doubled. Cotton bales sat in heat. Sarath's shoulders burned with honest loads and road dust.

Third post on the horizon—mile marker stone, toll shade, clerk already squinting at their axle before horn.

At the water cut Pana's lane stood with jars angled away. Yudha pointed once. "Thirst is also toll."

Sarath drank from their barrel, warm and thin. Salt moved honest on the beam. Cotton moved slow under chalk. Walking song carried from the lead cart without his voice in it.

That night he coiled tie rope at the rear while lead boys practiced verses by the cook fire. Yudha tallied margins that no longer hid skim. "Three posts," he counted aloud. "Then review. Maybe."

"Maybe is not mercy," Sarath said to the dark road.

"Maybe is schedule," Yudha answered. "Sleep if sleep comes."

Sarath checked axle chalk by lamplight—crossed lines sharp under thumb, visible to every clerk ahead. Ox-bells settled in yokes. Dust cooled. The singing-seat stayed on the bench with boys who had not spoken at the beam.""",

    6: """Rear dust became Sarath's lane after the axle took chalk.

He walked behind the last ox-cart at every horn, tasting grit lead boys sang through. Yudha signed clay tallies under Bhuvan's crossed mark. Pana's post froze water-share—jars angled, backs turned, highway friendship replaced by thirsty silence at every cut.

Once a girl from Pana's lane started toward their barrel with a ladle. A driver pulled her back by the wrist and shook his head. Sarath kept walking. Yudha kept driving. Neither named what they saw.

At the second branded post Rava weighed salt without smiling. "True," he said, and moved on. One word. No warmth.

Sarath walked while lead boys slept on the bench ahead. Ox-bells clanged. Distant parai from a village shrine marked a road that did not know one boy's shoulders.

Bhuvan walked the platform at dusk on the twelfth day. He read axle chalk and said nothing about wiping it. "Third post tomorrow," he told Yudha. "Then review if loads stay true."

Scheduled, not lifted.

Sarath stood with salt sack on shoulder, heavier from dust than crystal. Yudha touched the brand once and wiped fingers on his antariya. "Keep rear," he said. "Then sleep."

Sarath walked without speech. Salt moved honest. Cotton moved true. Crossed lines stayed on the axle where sun found them first. Pana's lane still held water away at the cut.

Third post: Bhuvan scraped chalk half-faded but did not erase it fully. "Season memory," he said. "Clerks read scars longer than smiles."

Lead boys did not offer the singing-seat back. Dev nodded once across the cook fire and looked away. Sarath ate barley porridge at the rear circle, dust in every bite.

When the lamp burned out he lay on the ground mat listening to ox hooves settle. Horn would call again. Rear dust would rise. Chalk would wait on the axle. Silence would wait at the water cut.

Yudha did not beg early wipe. Sarath did not ask a third time.

Before horn he walked the cart train once, toe testing ruts tata had taught him to read—dust risen a finger overnight, wheel rut shallow here, deep there. He coiled tie rope true, hung it, and took rear position when the first ox-bell rang.

Pana's old platform stood with new toll hands at dawn. Eyes read chalk before sacks. Sarath walked rear, sandals white with salt and road, measured and awake while the walking song stayed ahead on the bench.""",
}


def word_count(text: str) -> int:
    return len(re.sub(r"\s+", " ", text.strip()).split())


def main() -> None:
    for fname, pages in [
        ("05_ganges_toll_rope.json", PAGES_05),
        ("10_highway_toll_salt.json", PAGES_10),
    ]:
        path = ROOT / "data/agent_stories/maurya" / fname
        data = json.loads(path.read_text())
        for num, content in pages.items():
            wc = word_count(content)
            if wc < 620 or wc > 820:
                print(f"WARN {fname} page {num}: {wc} words (target 620-820)")
            for p in data["pages"]:
                if p["number"] == num:
                    p["content"] = content
                    p["word_count"] = wc
        if fname == "05_ganges_toll_rope.json":
            data["qa_feedback"] = (
                "Wave A differentiate — deduped pages 3–6 vs 10_highway_toll_salt; "
                "Indexed by Grok 4.5; prose by Composer 2.5"
            )
        else:
            data["qa_feedback"] = (
                "Wave A differentiate — highway-only pages 3–6 vs 05_ganges_toll_rope; "
                "Indexed by Grok 4.5; prose by Composer 2.5"
            )
        data["revision_count"] = data.get("revision_count", 0) + 1
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        print(f"Updated {fname}")
        for num in sorted(pages):
            print(f"  page {num}: {word_count(pages[num])} words")


if __name__ == "__main__":
    main()
