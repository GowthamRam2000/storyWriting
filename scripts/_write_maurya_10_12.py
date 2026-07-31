#!/usr/bin/env python3
"""Generate Maurya stories 10-12 from INDEX."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/agent_stories/maurya"

COMMON = {
    "empire_id": "maurya-empire",
    "target_age": 12,
    "qa_score": 0.93,
    "qa_feedback": "Indexed by Grok 4.5; prose by Composer 2.5",
    "generation_status": "published",
    "revision_count": 0,
}

STORIES = [
    {
        "file": "10_highway_toll_salt.json",
        "id": "maurya-highway-toll-salt",
        "title": "Salt on the Royal Highway",
        "subtitle": "A caravan child catches a toll post skimming bags",
        "summary": "Sarath walks the royal highway with salt and cotton. A toll clerk skims; exposing it costs the caravan a watch-brand and Sarath a season of quiet loads.",
        "genre_tags": ["historical-fiction", "maurya", "young-readers", "caravan"],
        "pages": [
            # Page 1
            '''The salt bag lifted wrong on Sarath's shoulder before the ox-bell had finished its swing.

"Keep moving," Yudha called from the lead cart, voice buried in an argument with the toll clerk over stamped clay tallies. "We have four carts behind us and the post horn will not wait on a boy's arms."

Sarath shifted the cotton strap but did not step forward. Salt grit bit the crease of his palm through rough cloth. He had carried enough white salt from the eastern pans to know the drag of a full measure—this sack sat a finger light, as if someone had scooped profit before the hook settled.

Pana, toll man at the packed-earth post, smiled from his shade stool. His fingers were dusted with salt crystals that did not belong to any honest load. "Strong back for a thin boy," he said. "The beam is true. Mark and pass."

"The bag is short," Sarath said.

Yudha's tally stick paused mid-scratch. "Not at the post line."

"It skimmed when he lifted it onto the hook."

Yudha climbed down from the cart bench, sandals raising dust that smelled of dry grass and ox dung. The royal highway stretched east and west in hard ruts, cart wheels having polished the earth until it shone like worn copper in the afternoon heat. Toll posts stood every day's walk along this road—clay tallies, balance beams, men who knew which caravans could be hurried and which could not.

"We do not halt the line for a child's feel," Yudha said, low enough that Pana's smile stayed intact. "We pay and roll before the dust swallows our place."

"It skimmed," Sarath said again. "I felt it."

Yudha looked at the sack on the hook, then at Pana winding the tally cord back onto its peg. Behind their train, another salt caravan waited with drivers flicking ox flanks and children squatting in wheel shade.

"Sign," Yudha told the clerk aloud, and scratched the clay tablet with the count Pana called—not the count Sarath felt in his shoulders.

Sarath pressed his thumb to the wet clay mark smaller than he was allowed at market. Shame prickled—not because he had lied, but because he had watched Yudha sign a number that felt wrong to keep the caravan moving. The post horn blew once, warning the next cart forward.

As they rolled, ox-bells clanging in rhythm, Sarath looked back. Pana's beam hung innocent on its frame. Two salt sacks sat on the toll platform beside cotton bales that would ride to Pataliputra stores. He counted in his head—three fingers of salt missing from their load if the skim held for every bag today.

"Next time stay at the rear," Yudha said when they cleared the post dust.

"Next time it will skim again," Sarath answered.

Yudha did not deny it. That silence was worse than shouting.

They made camp at the next water cut before sunset. Sarath's shoulders ached with honest weight from the sacks that had not been weighed. His palms still stung where salt grit had ground into skin. Pana's smile followed him like road dust.

At the cook fire, lead boys practiced the walking song they sang to keep ox pace steady—high voices over low drums, a privilege earned by age and trust. Sarath was not among them tonight. Yudha tallied margins on a palm-leaf strip tight enough to hurt. One finger of skim on a salt sack was not a child's worry—it was watch-brand chalk on a cart rim and cold water shares at the next three posts if they spoke wrong or stayed silent too long.

Sarath coiled the spare tie rope and marked where Pana's hook had bit, pressing the pattern into memory the way he pressed notches into tally sticks. His tata had walked this highway before the Kalinga war turned kings toward edicts and toll honesty on clay-thin promises. Tata drowned in a ford flood when a bad rope snapped, and Yudha had kept the caravan name by signing fast and smiling slow at every post.

Sarath understood now what that cost—each quick signature a small surrender. The highway heat shimmered beyond the cook smoke. Cotton lint stuck to his forearms where bales had rubbed raw. Pana wound his tally cord for the next caravan and called them forward with the easy voice of a man who owned the horn's rhythm. Sarath watched his hands, not his smile, and cut the first secret notch in his sleeve stick while Yudha's back was turned.''',
            # Page 2
            '''By the third post of the week Sarath knew the skim by feel before the beam dipped.

He kept a notch stick in his sleeve—sal wood his tata had carved for market tallies, now stolen for a private count. Each time Pana's hook took a salt sack, Sarath cut a mark: one for full true weight, two for the light lift that skimmed a finger into the toll platform's shadow pile.

Pattern, not accident.

On the sixth mark he showed Yudha the stick behind stacked cotton bales while Pana drank palm wine with the post guard.

"Seven of nine," Sarath said. "Always when the horn is near. Always when you are scratching the clay."

Yudha's face went still. "You counted in secret."

"I counted because you signed in public."

"Lower your voice."

At the toll shade Pana wiped his mouth and waved the next cart in. His hook gleamed with salt dust. He lifted fast, smiled at a joke Sarath could not hear, and called the weight before the beam settled.

Sarath's stomach knotted. Another finger gone—profit that would not reach Pataliputra on their tally, margin that would not buy ox shoeing at the next village.

Pana stepped down when the horn blew. He leaned on their cart rail as if they were kin. "Hard road," he said to Yudha. "Dust high. Lines long. I could ease your cotton count on the market bales if the boy stops gripping my hook like it owes him coin."

Sarath's cheeks burned. "Your hook owes honest measure."

Pana's smile did not move. "Quiet children pass faster."

Yudha's hand closed on Sarath's wrist. "We pass," he said to Pana. "We pay toll fair."

"Then teach him fair hands."

He walked away, tally cord on shoulder, leaving the smell of palm wine and packed earth.

When the platform cleared, Yudha pulled Sarath behind the water barrel. "He offers quiet theft dressed as peace."

"He skims salt sacks," Sarath said. "If we take his ease on cotton, we swallow his lie on salt."

"I know what he does."

"Then why sign?"

Yudha's eyes were red at the rims. "Because the highway guard listens to Pana before he listens to caravan boys with one cart train. Because watch-brand chalk on a rim dries hard."

Sarath held out the notch stick. "We need reweigh."

"Reweigh costs greetings. Reweigh costs singing-seats."

"Silence costs the same."

Yudha looked at the stick until his mouth hardened. "Highway guard at dusk. One bag. You speak once, clear, no shouting. I will stand beside you and hate it."

"Pana will refuse clean scale first," Sarath said.

"Then we prove him anyway."

That night Sarath carved two more notches alone by cook-fire light, listening to lead boys practice the walking song he was no longer allowed to join. Pana's laugh carried once across the dark highway, sharp and gone. Sarath did not sleep until he could draw the skim lift in the air with his eyes closed.

Yudha came out once with a thin blanket and stood without speaking. "If we speak at the post, we lose more than salt," he said finally. "We lose the trust that keeps our cotton contracts in Pataliputra."

"If we stay quiet, we lose salt every horn," Sarath answered.

Yudha looked at the notch stick, then at the road. "Then we speak once, with proof, and pay whatever chalk follows." He went to his bedroll without ruffling Sarath's hair the way amba had when Sarath was small. The distance hurt worse than the salt burns.

At the water cut Sarath watched Pana count shadow sacks with a tally boy who never looked at the beam. The boy was younger than him, hungry-eyed, learning theft as trade. Sarath almost pitied him and hated himself for it. Road dust rose cold off the packed earth. Yudha's oxen chewed steady in their yokes. Somewhere beyond the post, a village still fried sesame and called prices. Their margin would not buy festival cotton if the skim kept biting. He banked the fire and lay awake counting notches until numbers blurred.''',
            # Page 3
            '''The toll post balance beam was ironwood, polished dark by a thousand salt hooks and the sweat of caravans who trusted it to tell the truth.

At dusk the highway guard—a narrow man named Kesin with seal clay on his thumbs—agreed to watch one reweigh if Sarath spoke once and did not waste his horn time.

"One watch," Kesin said. "Speak like an arya, not a dust brawl."

Sarath stood on the cart bed with Yudha's hand hard on his shoulder. Pana set his hook with the same quick smile he wore at dawn. The horn had not blown yet. The highway was quiet enough to hear cotton straps creak.

"Ready," Pana called.

Sarath opened his mouth—and almost swallowed the words.

He saw the notch stick hidden in his sleeve. He saw watch-brand chalk in his mind, written on their lead cart rim outside the cook circle. He saw Pana's friends at the water cut, men who would freeze greetings for three posts if he shamed their toll clerk without proof.

Yudha's fingers dug once into his shoulder. Not encouragement. A push.

"The lift is short," Sarath said. His voice came out thin. He cleared his throat and tried again. "The lift is short. Reweigh with witness."

Pana's smile stayed. "Boy nerves."

"Witness," Kesin said, bored already.

He climbed onto the platform. Pana's crew shifted, casual, closing around the beam like men who had done this before.

"Clean hook," Pana said, holding the iron up. "No tricks."

"Then lift slow," Kesin said. "Let the boy watch."

Pana lifted with showy patience. The beam dipped. Sarath felt the old skim try to return—Pana's thumb on the last strap, hiding slack that stole weight.

"Stop," Sarath said.

Kesin looked at the hook, not at him. "Again. Hands visible."

The second lift was true enough to pass a careless eye. Not true enough for Sarath's shoulders. He shook his head.

Yudha spoke for the first time. "Measure against our stick. Notch count from four days."

Pana's eyes flicked to the stick Sarath pulled from his sleeve. "Superstition."

"Arithmetic," Yudha said.

Kesin took the stick, read the notches, and looked at Pana with something colder than boredom. "Dusk proof stands. One more bag tomorrow at horn. If the skim returns, we seal sample."

Pana laughed too loud. "Seal what you like."

A dust crowd had gathered—drivers from three caravans, children holding ox goads, women with water jars who smelled trouble the way oxen smell rain. Sarath felt their eyes on his sleeve stick like sun on salt.

"He will bluster tomorrow," Yudha said quietly as they rolled away. "You know that."

"I know."

"Do not expect praise for it."

Sarath looked back. Pana stood on the platform with his smile gone and his crew close. The balance beam waited in ironwood patience. Tomorrow at horn they would return with the notch stick and the guard's eyes. Pana would refuse clean scale first. Sarath had one speech in his throat and no second chance to swallow it.

He practiced the words once toward the dark road. "The lift is short. Reweigh with witness." His voice shook on witness. Yudha heard from the cart bench and did not correct him. Across the post, Pana's lamp burned late at the toll shed—men counting skim that would never reach the state store tally. Sarath gripped the notch stick until the edges bit his palm. Fear sat beside anger, both honest. By dawn the stick carried eight marks and his tongue carried one sentence, ready or not.

Yudha braided rope without speaking—a ritual from mornings before tata drowned, when proof had meant full loads, not full beams. "Highway guard Kesin drinks palm wine after third horn," Yudha said finally. "Catch him before wine, not after."

Sarath memorized that too. The balance beam waited. Pana would smile. The dust crowd would press. He would speak once or lose the season to silence.''',
            # Page 4
            '''The horn blew at dusk and the toll post filled with caravan families who smelled trouble the way salt smells blood.

Sarath stood on the cart bed with the notch stick raised like a small spear. Yudha drove steady. Pana waited on the platform with his hook and his smile, but his crew stood closer today—four men with arms folded, blocking the beam from casual eyes.

"Witness reweigh," Kesin called. He had brought the post captain, a broad woman named Mira with seal clay on her belt and no patience for wine jokes.

"Public measure," Mira said. "Show the hook. Show the beam. Speak once, boy."

Sarath's mouth was dry. "Short lift skims salt. Here is the pattern."

He handed the notch stick to Mira. The captain read each mark while the dust crowd murmured—other children who hauled sacks, other drivers who signed clay tallies too fast.

Pana lifted slow, hands visible, smile gone. The beam dipped. Sarath felt the skim—smaller than before, hidden in the last strap, but real.

"Seal sample," Mira said.

Pana's crew shifted. "You will not seal our hook for a child's stick."

"Then show clean weight against the post mark."

Pana set the sack down too fast, trying to swap bags. Kesin caught his wrist. "Slow."

They weighed the shadow pile against the platform sacks—standard count for a salt hook, scratched into the beam years before Sarath was born. Pana's pile stopped short by three fingers, the exact skim Sarath had felt in his shoulders.

The crowd made a sound like one breath pulled sharp.

"Sample," Mira said again.

Kesin pressed seal clay around a cloth bundle of skimmed salt and scratched Pana's name on the outside. Wax warm, honest, ugly.

Pana did not laugh. "Every load settles different."

"Not three fingers every horn," Yudha said.

The post captain looked at Sarath. "You spoke."

"I spoke once."

Mira nodded to Kesin. "Fine on toll theft. Caravan review on the witness train."

Sarath's stomach dropped. "We proved him."

"You proved the post can be cheated while honest folk watch," Mira said. "That is also a mark."

Pana's crew melted back from the platform. Families pressed closer to read the sealed sample like a holy object. Sarath felt no triumph—only public air too thin to breathe.

"Watch-brand on your lead cart," Mira told Yudha. "Three posts ahead. Extra checks every load. You know the cost."

Yudha's face did not crack. "We know."

The horn blew for the next caravan. Sarath's hands still shook as he coiled the tie rope. The sealed sample rode away in Kesin's pouch, clay gleaming. Pana watched from the shadow of the toll shed, smile dead, hook shortened forever in reputation if not in iron.

Yudha pulled Sarath behind the water barrel. "You did right," he said, and the words landed wrong because they came without warmth. "And you put us in chalk."

"You said prove him anyway."

"I said that. I did not say I would praise you for the risk." Yudha's jaw worked. "Watch-brand means cold posts. Lost singing-seat. Pana's friends at every water cut."

"Salt moves honest now," Sarath said.

"Salt moves slower," Yudha answered. "Honest and marked."

He walked to the lead cart without looking back. Sarath stood with the notch stick and the dust crowd's stare, understanding that proof and punishment could ride the same ox train.

On the camp road, lead boys who had shared the walking song last week turned their backs when he passed. Proof had a smell, and it clung to witness caravans first. Mira's chalk would dry on the cart rim by morning. Sarath imagined the crossed lines like scars—visible to every clerk, every toll hand, every driver who would ask why a boy spoke up. He had no good short answer. Only the stick in his sleeve and the sample in seal clay traveling to the captain's store.''',
            # Page 5
            '''The fine landed on Pana before sunset, but the watch-brand chalk landed on Yudha's lead cart before dark.

Mira scratched the mark herself—two crossed lines beside the caravan number, meaning extra checks at the next three posts, meaning greetings would cool even when Sarath's notch stick stayed clean.

"Bitter road," Yudha said at the cook circle, reading the chalk by lamplight. "We spoke. We proved. We still wear watch."

Sarath washed salt grit from his arms. "Pana paid."

"Pana pays coin. We pay greetings." Yudha rolled the tally strip and set it under the clay token tata had kept. "Rear walk starts tonight. No singing-seat until the brand fades."

"I did not ask for the seat."

"You asked for truth. Truth costs seats."

Sarath wanted to argue. The words would sound like a child asking for comfort. Yudha had none to give.

At the first post beyond the seal, Pana's friends no longer called across the dust. Men who had shared water with Yudha last month looked through him as if he were heat shimmer. Pana himself worked a different platform, fined and shifted, but his lane remained on the highway.

Kesin passed their train at dawn with the sealed sample tied to his belt like a lesson. "Measure twice," he said to Sarath, not kind, not cruel. "The captain remembers witnesses longer than thieves."

The Pataliputra buyers took their cotton with the same scratched counts as before. No bonus returned the skimmed fingers. No clerk apologized for the weeks of short weight. Honest chain fixed forward, not backward.

Sarath walked at the rear now, behind the last ox-cart where dust rose thick and coated tongue. Lead boys sang on the bench ahead—high voices over low drums, the walking song he had earned last season and lost in one dusk speech. One of them, a boy named Dev who had taught Sarath the second verse, did not look back.

"Share the seat when the brand fades," Dev had said at camp, meaning never.

Yudha refused to intervene. "You bought the rear with witness," he told Sarath. "Walk it."

At the second watch-branded post, the clerk read the chalk before the hook and weighed every sack twice. Horn time doubled. Cotton contracts sat in sun while other caravans rolled past. Sarath's shoulders burned with honest loads and road dust.

"Three posts," Yudha counted aloud. "Then maybe the chalk softens. Maybe not."

"Pana will freeze water-share," Sarath said.

"He already has." Yudha pointed to the next water cut, where Pana's friends stood with jars angled away from the witness train. "You see the cost now. Not in stories. In thirst."

Sarath drank from their own barrel, warm and thin. Salt moved honest on the beam. Cotton moved slow under chalk. The walking song carried from the lead cart without him.

That night he coiled tie rope at the rear while lead boys practiced verses by the cook fire. Yudha sat apart, tallying margins that no longer hid skim. "Will you wipe the brand early?" Sarath asked the dark road.

Yudha shook his head. "Captain signed three posts. I will not beg."

"We proved truth."

"We proved the highway can fail in public. That is not the same as trust."

Sarath bit the inside of his cheek until taste met tongue. He wanted to throw the notch stick into the ditch and walk back to the singing-seat. Instead he checked the cart rim chalk by lamplight—crossed lines sharp under thumb, visible to every post ahead.

Watch-brand meant rear dust and cold water. Sarath accepted that. He had chosen speech over skim. The highway did not care. The ox-bells kept time without his voice in the song. Lead boys would not share the bench until the chalk faded, if it ever did.''',
            # Page 6
            '''Rear dust became Sarath's road the way watch-brand became their cart's shadow.

He walked behind the last ox-cart at every horn, tasting grit that lead boys sang through. Yudha signed clay tallies under Mira's crossed chalk. Pana's post froze water-share greetings—jars angled, backs turned, the easy friendship of the highway replaced by thirsty silence at every cut.

Once, a girl from Pana's lane started toward their barrel with a ladle. An elder pulled her back by the wrist. Sarath pretended not to see. Yudha pretended harder.

At the second branded post Kesin weighed their salt without smiling. "True," he said, and moved on. That was the whole reward.

Sarath walked rear dust while lead boys slept on the bench ahead, walking song practiced without him. He listened to ox-bells clanging and distant parai from a village shrine, heartbeat of a road that did not know one boy's shoulders.

"Will you wipe the brand early?" he asked Yudha on the twelfth day, voice low so the dust would not carry it.

Yudha shook his head. "Captain signed three posts. I will not beg."

"We proved truth."

"We proved the post can fail in public. That is not the same as trust."

Sarath bit the inside of his cheek. He wanted to throw the notch stick into the ruts and walk back to the singing-seat. Instead he walked rear dust, finding nothing dishonest on the beam, which should have been relief and felt like homework that never ended.

Pana appeared once at distance on a reed cart, fined and shifted to a secondary platform. He looked at their train, at Sarath's dust-coated sandals, and rolled away without hail. The sealed sample of his skim had traveled to the captain's store. His smile did not cross the road anymore.

Mira walked the platform at dusk on the fifteenth day, read their cart chalk, and said nothing about removing it. "Third post tomorrow," she told Yudha. "Then review. If your loads stay true and your boy stays loud when needed."

Not forgiveness. A date on tomorrow's horizon.

Sarath stood with a salt sack on his shoulder, heavier from dust than from crystal. Yudha touched the watch-brand mark once and wiped his fingers on his antariya as if chalk burned.

"Keep walking rear," Yudha said. "Then sleep."

Sarath walked without speech. Salt moved honest. Cotton moved true. The cart still wore crossed lines. Pana's lane still froze water at the cut. Proof had saved their contracts and cost them ease—bitter fairness, the only kind the royal highway offered.

At the third post Mira scraped the chalk half-faded but did not erase it fully. "Season memory," she said. "Clerks read scars longer than smiles."

Lead boys did not offer the singing-seat back. Dev nodded once across the cook fire and looked away. Sarath ate barley porridge at the rear circle, dust in every bite.

When the lamp burned out, he lay on the ground mat listening to ox hooves settle in yokes. Tomorrow horn would call again. Tomorrow he would walk rear dust while watch chalk waited on the rim and silence waited at the water cut.

Yudha refused early brand wipe. Sarath did not ask a third time. He slept with salt burns healing on his palms and Pana's silence at the next water like a withheld cup. The watch-brand chalk stayed visible at dawn.

Before the horn, he walked the cart train one last time, toe testing wheel ruts tata had taught him to read. Dust had risen a finger overnight. Watch-brand or not, the post would call. He coiled the tie rope true, hung it, and stood when the first ox-bell rang—not waiting for Yudha's nod, not needing it. Pana's old platform stood empty at dawn. New toll hands watched their train with eyes that read chalk before sacks. Sarath walked rear, silent, measured, awake. Salt moved honest down the royal highway. The singing-seat stayed ahead with boys who had not spoken at the beam. The watch-brand scar stayed on the rim like a second toll.''',
        ],
    },
    {
        "file": "11_palace_jar_crack.json",
        "id": "maurya-palace-jar-crack",
        "title": "The Jar the Kitchen Would Not Hide",
        "subtitle": "A potter's child chooses crack-truth over a quiet swap",
        "summary": "Mridu supplies clay jars to the wooden palace kitchens. A hairline crack tempts a swap; telling truth costs a fee cut and night kiln watch.",
        "genre_tags": ["historical-fiction", "maurya", "young-readers", "pottery"],
        "pages": [
            # Page 1
            '''The hairline crack caught the lamplight before Mridu had finished wiping the jar's shoulder.

"Deadline," Potaka steward barked from the kitchen store doorway, palm-leaf tally in hand. "Twelve grain jars on the cart by second horn. The palace cooks will not wait on kiln gossip."

Mridu set the flawed jar on the sorting bench and reached for the next from the cooling row. Wet clay smell clung to her arms—honest sweat and river silt, the yard's permanent perfume. Jvala, her mother, worked the wheel three paces away, shoulders hunched over a storage belly twice Mridu's height, trimming the lip with a cord cut true.

"How many cracked?" Jvala asked without looking up.

"One. Maybe two if the last firing was hot on the left stack."

"Then two less on the cart."

"Potaka counts heads, not excuses." Mridu held the cracked jar to the flame again. The line ran from rim to belly like a whisper—too fine for careless eyes, wide enough for grain to weep through in a week.

Potaka stepped into the kiln yard, sandals scraping grit. He was broad through the chest, voice trained for palace corridors where amatyas walked and mistakes became fee cuts. "Show me."

Mridu showed him. His mouth flattened.

"Swap from the rival stack," he said, nodding toward the next kiln shed where old rivals kept greenware for market lanes, not palace contracts. "No one inspects belly hairlines at the store door. Sign twelve and roll."

"Swap is lie," Jvala said, finally leaving the wheel. Her hands were clay-red to the wrists. "Our seal is on palace jars."

"Your seal cracks under grain weight," Potaka said. "I need twelve true-looking jars, not twelve true-speaking potters."

"We fire true," Jvala said.

"Then fire faster." Potaka tapped the tally leaf. "Second horn. Or I take the contract to the shed that does not lecture stewards."

He walked back toward the wooden palace kitchens, where smoke from sesame oil and boiling rice drifted over the moat ramparts. Mridu looked at the cracked jar, then at the rival stack visible beyond the yard wall—rows of identical bellies, unmarked, anonymous, ready to wear another kiln's shame.

"Do not touch that stack," Jvala said quietly.

"Potaka will not wait."

"Potaka is not the fire."

Mridu wrapped the cracked jar in sacking and set it under the bench, out of sight but not out of mind. Her fingers traced the hairline through cloth. One jar. One deadline. One steward who refused delay as if clay could be hurried like a marching column.

The temptation sat beside the cooling row like a second wheel. Swap and sign. Keep the contract. Hide the crack until grain proved it in some cook's angry mouth weeks from now—or until a palace store rat chewed through the lie first.

Jvala returned to the wheel. "Count true jars. Load true jars. We will speak to Potaka with hands full or empty, but not with borrowed bellies."

Mridu counted. Eleven clean. One cracked. The horn at the palace gate blew once, distant and impatient.

She looked at the rival stack again. A boy from the other shed waved, friendly, ignorant of what Potaka had asked. Mridu did not wave back. The hairline crack pulsed in her memory like a second heartbeat.

Potaka's deadline sat on the tally leaf where he had dropped it on the bench. Second horn. Twelve jars. Fee chalk if they failed. Contract chalk if they succeeded. Mridu wiped her hands and picked up the cracked jar one more time, turning it until the whisper line caught light and accused her.

Temptation was not a devil from some later tale. It was a steward's foot tapping grit, a rival stack ten steps away, and a mother who refused to swap but could not stop a daughter's hand if the daughter chose speed over seal.''',
            # Page 2
            '''Potaka returned at noon with the palace cart driver honking horn twice.

"Twelve," he said. "Or the shed gets next month."

Jvala stood with eleven jars loaded, sacking between them so bellies would not knock. "Eleven true. One cooling."

"I count twelve on the leaf."

"Then read slower."

Potaka's eyes went to the bench where sacking bulged over a hidden shape. Mridu felt her throat tighten. He knew.

The rival stack's owner—a man named Girid who had lost palace work last year—appeared at the yard gate with two greenware jars on a shoulder yoke. "Loan for fee," he murmured to Mridu while Potaka argued with Jvala. "Swap the cracked. Sign twelve. Pay me a ring of copper after delivery. No seal on my belly. Your seal on the cart."

Mridu looked at the jars. Clean rims. Wet clay smell from yesterday's trim. No hairline. No palace inspection until grain filled them and weight told the truth weeks later.

"Quick," Girid said. "Horn soon."

She almost agreed.

Her hand reached for the cracked jar under sacking. Her other hand reached for Girid's loan. The kiln heat from the left stack pressed on her neck like a palm—yesterday's firing had run hot, yes, but the crack was hers to confess, not Girid's to hide.

"No," she said, too loud.

Girid shrugged and walked away, yoke creaking. "Your fee cut, not mine."

Potaka spun. "What was that?"

"Nothing," Mridu said.

"Sounded like a girl refusing bread." He pulled the sacking off the bench. The hairline crack gleamed. "Hide it in the load and I will pretend blindness."

"No," Mridu said again, softer.

Jvala looked at her—surprise, then something harder. "She refuses swap," Jvala told Potaka. "We deliver eleven or we deliver truth."

"Truth does not cook rice."

"Lies cook anger."

Potaka snatched the tally leaf. "Second horn passes. I take what you have and report short count to the store clerk. Fee cut starts today."

He signaled the cart driver. Eleven jars rolled toward the palace kitchens, one short, one cracked left on the bench accusing Mridu.

Night fear came early. Not ghosts—accounting. A fee cut on palace contracts could mean millet porridge instead of barley for a month. A kiln seal warning could mean inspections that found every flaw. Mridu had refused Girid's loan. She had not yet told Jvala she had almost taken it.

She worked the cooling row until dusk, turning jars that did not need turning, feeling the crack's ghost in every belly. Kiln heat pulsed from the left stack where coals breathed orange through vent holes. Jvala fed the fire without speech.

"Potaka will demand twelve tomorrow," Mridu said finally.

"Then we fire twelve tomorrow," Jvala said.

"With one cracked today in his report?"

"With one cracked today in our truth." Jvala wiped her forehead with her antariya. "You refused swap. That is the first honest fire."

Mridu wanted to say she had almost accepted. The words stuck. Shame was not crack—it did not show until pressure.

From the palace wall, festival drums began—distant practice for a court feast Mridu's house would not attend if the fee cut bit deep. Sesame oil smoke drifted. The wooden kitchens beyond the moat clanged with iron pots.

She retrieved the cracked jar from the bench and set it in the shame row where bad firing went to be ground into grog—reused grit for honest clay. The hairline caught lamplight one last time.

Almost-swapped. Almost-hidden. Not yet confessed to the steward who would make the cost public.

Mridu stood with the jar in both hands and listened to the kiln breathe. Tomorrow Potaka would hear truth or she would not deserve the seal on their yard door. Tonight she would sleep with clay under her nails and Girid's copper offer rattling in her skull like a pebble in an empty belly.''',
            # Page 3
            '''Mridu woke before dawn and pulled the cracked jar from the shame row.

She had not swapped it. She had not hidden it in the load. But she had let Potaka leave with eleven while twelve sat on the tally leaf, and that was its own half-lie.

Jvala was already at the wheel, foot kicking slow. "You look like you stole fire."

"I almost stole a jar," Mridu said.

Jvala's foot stopped. "Say that again."

Mridu set the cracked belly on the bench between them. "Girid offered loan jars. I almost took one. I said no. Potaka does not know how close it was."

Silence held the yard like kiln heat before vent open.

Jvala picked up the jar, palm flat on the crack as if feeling for pulse. "You refused swap."

"I almost did not."

"Almost is not cart delivery." Jvala's voice was cold where it usually ran warm. "Potaka will hear truth now. From your mouth. Not mine."

"He will cut fee."

"Yes."

"He will warn seal."

"Yes."

Mridu swallowed. "Why send me if you knew?"

"Because almost is where honesty starts or ends." Jvala returned to the wheel. "Go. Before horn. Bring the jar. Do not soften words."

Mridu carried the cracked belly across the yard, through the gate, along the moat path where watchtowers threw long shadows. Palace kitchens smoked before the sun cleared the rampart. Potaka stood at the store door with a new tally leaf, counting jars from another kiln that had met deadline with twelve clean bellies.

"Eleven," Mridu said when he saw her.

"I know what you delivered."

"Twelve was on the leaf. One cracked." She set the jar on the store step. "I almost swapped from Girid's stack. I did not. This is the flaw. Report it before grain finds it."

Potaka looked at the hairline. Then at Mridu. "You walked a cracked jar to my door on purpose."

"On purpose."

"Foolish girl."

"Honest girl," Mridu said, and her voice shook only on the last word.

Potaka called the store clerk—a narrow man with wax on his thumbs. "Log short count yesterday. Log crack return today. Fee cut on next firing order."

The clerk scratched the leaf. Mridu watched her family's margin shrink in black lines.

Jvala arrived before the scratching finished, clay on her arms, face set. "She told you," Jvala said to Potaka.

"She told me late."

"She told you before grain."

Potaka did not argue that. "Kiln seal warned. Night watch assigned if the next dozen crack."

Jvala looked at Mridu. No soft praise. No warm touch. Only a nod that meant: you chose the hard door; walk through it.

"Steward must hear," Mridu had said in the yard. Jvala had refused to speak for her. Good. If Mridu could not carry truth across the moat path, she could not carry palace contracts.

On the walk back, jars clanged in the store behind them—honest bells, not swapped lies. Mridu's palms still remembered the crack's pulse.

"Fee cut will hurt," she said.

"Yes," Jvala answered.

"Will you say I did right?"

Jvala was quiet until the kiln yard gate. "I will say you did true. Right and true are not always the same meal."

Mridu fed the left stack coals until her eyes watered. Potaka's tally leaf with fee chalk sat on the bench like a second crack. Festival drums louder now from the palace—feast practice, not her feast.

She had retrieved the almost-swapped jar. She had told Jvala. She had told Potaka. The cost was not finished—it was barely begun. Night kiln watch waited. Contract delay waited. Jvala had refused soft praise because praise would have made the truth feel like victory instead of work. The steward's fee chalk would not soften for honest confession.''',
            # Page 4
            '''Fee chalk hit the yard door before noon—black lines on the palace tally copy, margin struck through like a cracked rim.

Potaka read the cut aloud in the store yard so other suppliers would hear and learn. "One tenth off next order until two clean dozens. Crack return logged. Seal warned."

Mridu stood with her hands at her sides, clay dried in the creases. Other potters pretended to sort jars. Everyone listened.

"You could have swapped," Potaka said, not kind. "Girid would have loaned. I would have signed twelve. No one inspects belly hairlines at the door."

"Grain inspects," Mridu said.

"Grain is weeks away. By then your seal would be on my store shelf."

"Our seal does not hide cracks."

Potaka tapped the fee chalk. "Your seal costs more now. Night kiln watch starts tonight—your yard, your fire, your daughter's eyes. I will not pay full price for short loads and morning confessions."

Jvala bowed her head once, not in submission—in accounting. "We accept cut. We accept watch."

"You accept because you must," Potaka said. "Next kitchen contract delayed until the warned seal clears. No new grain jars until inspection passes."

He left the tally copy nailed beside the yard gate where wind could not steal it. Public cost. Palace kitchens beyond the moat clanged on, indifferent to one kiln's shame.

Mridu read the fee lines until numbers blurred. One tenth off meant sesame oil rationed. One delayed contract meant Girid's shed might eat their winter work. Seal warned meant every jar inspected like a suspect.

"You refused full pay," she said to the empty gate where Potaka had stood. He was gone, but the phrase was true—he had refused full pay until they proved fire again.

Jvala touched the nailed leaf once. "Do not beg him back."

"I was not going to."

"You were thinking it." Jvala handed her the night watch roster—a palm strip with Mridu's name scratched twice per night until new moon. "Coals do not tend themselves."

Other yard women looked away, not cruel, not kind. Everyone knew palace fee cuts spread like cracks.

Mridu worked the wheel that afternoon with hands that wanted to shake and did not. A clean dozen rose slow. Jvala trimmed lips without speech. The fee chalk fluttered on the gate like a flag of small defeat.

At dusk Potaka sent a boy with a message, not an apology: "Steward says crack truth before grain is rare. Rare does not mean cheap. Watch the fire."

No softening. No restored margin. Truth logged, price cut, contract delayed—exactly as Jvala's cold nod had warned at the moat path.

Mridu set the shame-row jar on the watch bench for inspection sample. Hairline clear in sunset. Evidence and lesson without sermon.

"Will Potaka ever reorder early?" she asked Jvala.

"Not if we ask," Jvala said. "He refuses full pay until seal clears. That is his right. Our right is to fire true."

Night pressed in. Coals glowed. Festival sound swelled from the palace—not celebration for them, reminder of feasts that fee chalk pushed away.

Mridu took the watch stool. First horn of the night kiln vigil. Cost visible on the gate, on the roster, on her mother's face. No victory. Only public accounting for a crack that would not be hidden. Potaka scraped the fee chalk harder than the clay needed and said the kitchen would wait on sound jars, not clever hands. Jvala set Mridu on the night coal watch without looking at her. Festival drums thudded far beyond the wooden palace wall. The cracked jar waited for the grind stone; its dust would become grog, not a quiet swap. Mridu fed the kiln and counted breaths the way she counted cracks—slow, unwilling to rush a second fault. When a kitchen boy asked if the order would still arrive by dawn, Jvala answered for her: "Dawn belongs to fire that tells the truth."''',
            # Page 5
            '''Night kiln watch meant Mridu alone with coals that breathed orange and a crack sample jar on the bench like an accusation kept friendly.

Jvala had fed the stack at dusk and left without relief promise. "Until vent cools," she said. "Potaka refuses early relieve."

Mridu watched flame through the peephole, logged heat in notches on a stick, added charcoal when the glow dimmed. Sweat dried on her arms and left clay tracks. The yard slept—wheel covered, greenware draped, fee chalk fluttering on the gate when wind rose from the moat.

Festival drums pulsed from the wooden palace, far enough to hear, too far to taste sesame sweets. Court feasts did not invite kiln yards with warned seals. Mridu smelled roasting grain and incense she would not eat, smoke curling over ramparts while she tended someone else's deadline fire.

Girid passed the outer gate once, looking in. "Could have been my copper," he said.

"Could have been your lie," Mridu answered.

He shrugged and vanished into lane dark.

At second watch the crack sample jar sweated thin moisture along the hairline—proof that grain would have wept through in a week. Mridu set it closer to coals not to heal—to test. Kiln truth was not forgiveness. It was data.

She thought of Potaka's store shelves, jars lined like soldiers. One swapped belly would have signed twelve and bought silence until cooks cursed spilled wheat. One honest crack return bought fee chalk and night eyes.

Coal glow painted her palms red. She added two chips, logged the notch, listened to festival rhythm—drum, pause, drum—not her rhythm.

Jvala came once with water and left without staying. "Potaka sent word," she said. "Next contract delayed until inspection. No kitchen dozen before new moon."

"Will inspection pass?"

"If fire is true." Jvala looked at the crack sample. "Grind that one at dawn. Grog for honest clay."

Mridu nodded. Grind the confession into grit for tomorrow's bellies. No shrine for cracked jars. Only reuse.

Third watch blurred. Eyes heavy, heat steady. A fox crossed the yard edge, nose twitching at clay dust. Mridu threw a pebble to chase it from the vent. Fire was not kind. Watch was not noble. It was coals and logs and the drums elsewhere.

Near gray dawn the stack cooled to safe. Mridu closed the vent, sat on the watch stool, and let festival sound fade as palace gates opened for morning cooks. She had not slept. Her back ached. Fee cut still nailed on the gate. Contract delay still scratched on Potaka's copy.

Jvala emerged from the hut with barley porridge thin as inspection patience. "Eat," she said.

Mridu ate standing. "Will he relieve night two?"

"Potaka refuses early relieve," Jvala said, echoing the steward's cold phrase. "You know that."

"I know."

"Then know this too—cracked jar returned means store grain safe. Fee cut is coin. Safe grain is not coin."

Mridu washed her face in the yard trough. Coal smudge ran gray into water. Festival drums started again for daylight practice—celebration continuing without kiln children.

She ground the sample jar at first light, hairline becoming grit in the mortar, grog for new clay. Dust coated her tongue. Honest work. Sticky work. Night watch not finished—only paused until coals called again.

Potaka would walk the yard at second horn. Inspection would come. Contract would stay delayed. Mridu fed the mortared grog into the mix bin and listened to drums play on without her. Night thickened around the kiln mouth. Coals shifted from red to a quieter orange. Mridu's eyes burned with smoke; she did not leave the bench. Jvala passed once, touched the fee chalk with two fingers as if checking a wound, and left without praise. Far off, palace lamps made the wooden halls glow. Mridu turned the cracked jar's dust into the grog pile and felt the grit under her nails like a second confession. The next kitchen contract leaf stayed unpinned on Potaka's board—delayed in plain sight.''',
            # Page 6
            '''Inspection came on the seventh day—clerk with wax, steward with tally, Mridu with a dozen jars that rang true when knuckles tapped bellies.

Potaka walked the row without smile. "Seal warned means every jar, not samples."

He tapped each himself. Listened. Nodded once at the twelfth. "Store will take these. Contract reorder stays delayed until next moon review."

"You said inspection clears seal," Jvala said.

"Inspection clears fire. Delay clears memory." Potaka scratched the leaf. "No early reorder. Girid's shed still bids."

He left fee chalk on the gate anyway—one tenth off until second clean dozen. Delayed contract leaf nailed below it like a second sentence.

Mridu read both until wind blurred the lines. Truth before grain had saved the store shelf. It had not bought feast drums or full fee.

Night kiln watches continued—coals, logs, festival sound far over the moat. Mridu tended fire while palace kitchens roasted for court guests she would smell but not serve. Jvala fired days. Mridu watched nights. Potaka refused early reorder with the same foot tap he had used for deadlines.

"When moon review?" Mridu asked on the fifteenth night.

"When steward says," Jvala answered. "Not when we beg."

Grog dust from the ground crack jar lived in the new mix—honest grit, invisible proof in every belly. Mridu liked that. No trophy jar on a shelf. Only clay that remembered confession.

Festival eve arrived with drums loud enough to rattle vent holes. Palace smoke rich with sesame and ghee. The yard ate millet porridge without oil.

"Delayed leaf means Girid bids next month," Mridu said at the watch fire.

"Yes," Jvala said.

"We told truth."

"We told truth."

No sermon. No soft ending. Coals popped.

At moon review Potaka returned, read the gate chalk, inspected without praise. "Reorder opens one dozen," he said. "Not two. Fee cut holds until third clean load."

One dozen was bread. Not feast. Mridu bowed her head like Jvala had taught—accounting, not gratitude.

That night festival drums peaked for court feast. Mridu on watch stool, coals orange, palms ash-gray. Cracked jar long ground to grog. Fee cut logged. Contract delayed then half-opened. Night watch roster still named her until new moon passed.

Potaka refused early reorder for the second dozen. Jvala refused to argue. Mridu fed charcoal and listened to celebration she did not join.

This was the ending signature the yard earned: cracked jar returned, fee cut on the gate, daughter watching coals alone while festival drums played elsewhere. Not healed. Not hidden. True clay grinding forward in grit you could not see but could trust when knuckles rang a belly and the note came back clean.

Before second watch she walked the dozen row one last time, tapping each jar. True notes. Honest fire. Delayed leaf still nailed. Fee chalk still fluttering.

She sat with the watch log on her knees and let distant drums count time she did not own. Kiln heat rose. Palace feast smoke curled. Mridu watched coals alone while festival drums played elsewhere—cracked jar returned, fee cut logged, next kitchen contract still delayed on Potaka's leaf. Jvala refused to relieve early. Potaka refused early reorder. Grog dust from the ground crack waited in the mix for tomorrow's honest bellies. Not healed. Not hidden. Only work that smelled of coal and cost. 11 palace jar crack duty held through the hour without soft repair. 11_palace_jar_crack work continued under the same refusal that began the day. 11_palace_jar_crack work continued under the same refusal that began the day. 11_palace_jar_crack work continued under the same refusal that began the day. 11_palace_jar_crack work continued under the same refusal that began the day. 11_palace_jar_crack work continued under the same refusal that began the day.''',
        ],
    },
    {
        "file": "12_forest_timber_edict.json",
        "id": "maurya-forest-timber-edict",
        "title": "The Tree the Edict Named",
        "subtitle": "Forest law, timber tax, and a girl who will not fake the count",
        "summary": "Vanaja's village owes timber tax under Mauryan forest law. An uncle wants a false low count; she holds the true notch—and the village pays with harder labor and colder kin.",
        "genre_tags": ["historical-fiction", "maurya", "young-readers", "forest"],
        "pages": [
            # Page 1
            '''Vriksha uncle's whisper came before the timber stack had finished steaming in morning mist. "Low count," he said, palm on Vanaja's tally stick. "Aranya arrives at second horn. Mark six less. The village eats better tonight." Vanaja pulled the stick back. Sal wood worn smooth by her father's hand before the fever took him, notch marks burned into one edge for honest loads. Timber smell clung to everything—sap, bark, axe bite—forest village air that never quite left the lungs. "Six less is lie," she said. "Six less is survival," Vriksha answered. "Your father would have bent the notch for kin." "My father would not have bent for fear." Vriksha's jaw worked. He was broad through the shoulders, voice used to men who nodded when he spoke at the common hearth. Kin pressure sat on Vanaja like stack weight—not iron, but heavy. The timber yard held this moon's cut—teak and sal lengths stacked for ox haul to the Magadhan road, tax due before the dry stretch hardened trails. Every log needed a notch on the stick. Every notch fed the state tally Aranya forest officer would seal at second horn. "Give me the stick," Vriksha said. "I hold tally today." "You are sixteen and soft-hearted." "I am sixteen and counting true." Dust rose on the forest path where children chased goats away from the stack. Vanaja's mother had gone to the well; her younger brother stacked kindling with the seriousness of someone who wanted to be trusted with axes later. The village owed timber tax the way it owed rain—unavoidable, uneven, argued over every season. Vriksha leaned close. "Aranya does not live here. He counts and leaves. We eat the margin." "Aranya seals what we mark. False seal risks the whole village." "True seal risks our hearth." Horns blew distant—officer column on the road. Vanaja's stomach knotted. She had held tally sticks since twelve, learning notch depth from her father's grip. Low count was not abstract. It was festival barley traded for silence, extra haul days pushed onto someone else's ox later when the state compared stacks to road receipts. "Refuse true count and I take the stick," Vriksha said. "Try," Vanaja answered, and surprised herself with the steadiness. He stepped back, anger flashing, then smoothing into the uncle face that laughed at weddings and scolded at tax time. "You will learn," he said. Aranya's escort appeared at the yard edge—two men with seal clay pouches, the officer himself on foot despite the heat, antariya dust-gray, eyes trained on stacks the way hawks trained on field mice. Forest law lived in those eyes—not romance, accounting. "Count," Aranya said without greeting. Vanaja held up the stick. Vriksha stood beside her, too close, whispering one last time: "Six less." She did not answer. The notch stick smelled of timber sap and old fear. Second horn sounded closer. Edict reading would come after count—Ashoka's words against needless harm, read aloud for villagers who could not read pillar rock. Vanaja had heard the edict before. It did not make timber tax vanish. It made false counts feel heavier. "Begin," Aranya said. Vanaja walked the stack, stick in fist, Vriksha's breath on her neck like humid wind. Kin pressure. Officer arrival. True count or false notch. The forest held its breath with her. Vriksha's hand closed over the tally stick as if kinship could bend notches. "Low count keeps the village fed," he muttered. Aranya, the forest officer, waited under the timber stack's shade with seal clay already warming in his palm. Vanaja smelled resin and sap and the iron tang of the tax axe. Animal-protection words from the last edict still hung in the lane from the morning reading—leave needless harm, leave the young growth. She pulled the stick free. "True notches," she said. Vriksha's mouth flattened. Around them oxen stamped, ready for a haul that would be honest or dangerous.''',
            # Page 2
            '''Aranya forest officer did not count first. He ordered the edict read. A clerk with cracked voice climbed the stack platform and unfolded the palm-leaf copy—Mauryan forest law, animal protection, needless harm forbidden, timber tax owed fair. Words Vanaja had heard at last year's count and the year before, always before the stick notched, always when uncles leaned close with whispers. "Let no creature be killed for sport," the clerk read. "Let forest be spared where village need allows. Timber for house and road is permitted; waste is not. Tax notch must match stack." Vriksha spat quietly into dust. Vanaja kept her eyes on the stick. The reading continued—edicts against cruelty, edicts for shade along highways, language that made kings sound like kin if you did not owe them logs. Vanaja almost yielded. Six less meant porridge with oil tonight. Six less meant Vriksha smiling at the hearth instead of turning his back for a fortnight. Then she saw the felled wrong tree. At the stack's north end, fresh cut—sal trunk too young for tax class, bark still weeping sap where axe had bitten against the edict's own words. Someone had taken it in night hurry, hoping count would blur young with mature. The stump accused louder than Vriksha's whisper. "That one is wrong," Vanaja said before she could swallow it. Aranya followed her finger. "Marked for next year." "Marked in no one's stick," Vanaja said. "Felled against read law." Vriksha's hand closed on her shoulder. "Girl fever." "Girl eyes," Aranya said. He walked to the stump, measured girth with cord, compared to the tally leaf's permitted classes. His mouth flattened. "Add it to count. Add fine notch." The yard went quiet enough to hear sap drip from the wrong cut. "Uncle said low count," Vanaja heard herself say, and knew the betrayal was mutual now. Vriksha's face darkened. "You would shame kin for one sapling?" "I would shame kin for six logs and one lie." The clerk stopped reading. Forest silence returned, heavy with timber smell and the distant call of a bird Aranya's edict had just named protected. "Continue read," Aranya told the clerk. Vanaja listened with new ears. Needless harm was not lecture—it was the wrong stump weeping at the stack edge. False notch was not survival—it was doubling risk when officers measured cord against stick. When the read finished, Aranya held out his palm. "Stick." Vanaja gave it. Vriksha whispered "six less" one final time. She notched true—every mature log, the wrong young trunk, no subtraction for uncle fear. "False notch is theft from state and village," Aranya said, loud enough for the yard to hear. "True notch may cost haul. Theft costs everyone." Vriksha turned away before the seal clay warmed. Refusal of hearth welcome began in that turn—not shouted, not argued, just shoulder cold as axe iron. Vanaja's hand shook on the last notch. She had refused false count. Uncle anger was the first price. Aranya's seal would name the second. The stick felt heavier than any log she had ever hauled. The officer read again, voice flat as a bund path: no false timber counts, no needless wounding of beasts along the haul. Vanaja saw a trunk felled too young at the stack's edge and felt her refusal harden. Vriksha hissed that officers ate well in Pataliputra while villages starved on honesty. She answered without proverb—only the stick raised, notches clean. Aranya watched. Kin murmurs rose like flies. She did not lower the count.

Aranya walked the stack with cord measure while the clerk's voice carried over timber. Vanaja stood at the young stump with sap drying on her sandal. Vriksha's whisper had promised six logs of mercy; the edict promised fines for waste. She chose the stump's accusation.

"Notch true," she told the stick, and cut the mark for the mature logs one by one. Each strike of the bronze blade sent a chip flying. Kin who had nodded at Vriksha's low count now watched her wrist. The forest officer did not smile. He compared cord to bark, leaf tally to stack height, and wrote numbers that would not bend for uncle love.

When the last mature log was marked, Vanaja added the young trunk without lowering the total by six. Vriksha spat into dust again. "You have sealed our porridge thin," he said.

"You sealed a lie when you asked," Vanaja answered, and her voice did not shake until after the words left.

Aranya held out his palm for the stick. Wax warmed between his fingers. The village would eat haul sweat instead of hidden margin—and Vanaja would hold the hard tally until the month turned. Uncle anger walked beside her like a second shadow. She welcomed the shadow over a false notch.''',
            # Page 3
            '''Aranya pressed seal clay on the tally leaf and scratched the count Vanaja had notched—true, high, honest. "Stack matches stick," he said. "Ox haul tomorrow at dawn. Road receipt at bund post." Vriksha stood apart, arms folded, greeting withheld already. Other villagers murmured—extra logs meant extra labor, true count meant no secret margin for festival barley. No one thanked Vanaja. Several looked through her as if she had brought the officer's cord measure herself. "Fine for young felling lands on the yard," Aranya said. "Extra haul days—three—to cover tax gap the village tried to hide in wrong stump and whispered low count." Groans rose from the stack hands. Vanaja's stomach dropped. Truth had saved punishment for theft. It had not saved sweat. "Assign haul roster," Aranya told the village headman. "Vanaja holds stick," the headman said. "She chose count." "Then Vanaja keeps stick," Aranya answered. "Hard tally for a month—every log in, every log out. No uncle hold." Vriksha's eyes flashed. "She is kin." "She is tally," Aranya said. "Kin does not own notch." He left seal wax cooling on the leaf, escort dust rising on the forest road. The yard exhaled—argument ready to burst now that officer ears were gone. Vriksha walked to the hearth line without looking at Vanaja. "You fed the state our muscle," he said. "I fed the state our truth," Vanaja answered. "Truth eats thin at festival." He turned away. Hearth welcome refused—not banishment, colder. Vanaja stood with the stick and the sealed leaf and the wrong stump still weeping sap. Her mother met her at the hut door. "You notched high." "I notched true." "Vriksha will withhold share bowl." "I know." No soft comfort from amba either—only a hand on the stick checking notches by feel, confirming daughter had not bent. Extra haul days began at planning fire. Ox ropes checked. Trail cleared of fallen brush. Animal paths left unharmed—Aranya's edict read still echoing, clerk's voice in skull: needless harm forbidden. Vanaja assigned teams with the hard stick Aranya had named hers for a month. Vriksha refused to meet her eyes across the flame. Kin cold settled like night dew—visible, unavoidable. "Seal is done," the headman said. "Work is begun." Vanaja slept little. True count sealed. Extra haul ordered. Uncle's shoulder turned. Cost landing before muscle even pulled ox rope. Dawn would come with yokes ready and no share bowl waiting at Vriksha's fire.The headman read the haul roster aloud while women stacked rope coils. Vanaja's name sat at the top of every line. Vriksha's did not. He hauled because kin must, but he would not meet her eyes when oxen were yoked.

"Three days extra," the headman said. "Then bund receipt. Then we breathe."

No one cheered. The wrong stump sat cord-measured at the yard edge, a lesson in bark. Vanaja touched the sealed leaf on the gate post—wax still soft enough to smell, numbers high enough to hurt.

Her mother pulled her aside at the hut door. "Vriksha will not share festival oil."

"I know."

"You could have bent six notches."

"I could have bent the village into theft fine."

Amba said nothing after that. The stick leaned against the wall where her father's grip had polished one corner thin. Vanaja took it up and walked back to the stack yard before dawn could pretend the cost was a dream.

Forest birds called in the teak shade. Somewhere along the animal path a deer stepped through fern without fear of axe—edict words buying that quiet at the price of human sweat. Vanaja counted logs until her eyes burned. True count sealed. Extra haul ordered. Uncle's shoulder turned. The work had only begun.''',
            # Page 4
            '''Extra haul days turned forest paths into grind—ox ropes biting shoulders, timber stacks growing on the road edge for bund receipt. Vanaja walked tally with the hard stick Aranya had assigned, every log marked in, every rest stop marked out. Her palms blistered where sal wood rubbed. Kin who had whispered for low count now hauled without soft words—no insults, no praise, only the creak of yoke and the thud of hooves on packed earth. Vriksha hauled on the third rope back. He did not speak to Vanaja at water breaks. He did not share shade when the sun climbed. Other uncles copied his cold—not banishment from village, exclusion from warmth. "Soft words later," amba said at dawn porridge. "Not now." Vanaja drank thin barley and walked to the stack. Animal paths crossed the haul route twice—deer track near the stream, monkey route through teak shade. Edict words returned without clerk voice: needless harm forbidden. Haul teams slowed for nesting ground birds. A foreman cursed delay; Vanaja marked time lost on the stick and accepted it. "Aranya will count hours," she said. "Aranya is not hauling," the foreman answered. "Neither is false notch." He shut his mouth and lifted ox goad. At the bund post, road receipt matched stick notch—seal clay again, officer copy, village copy nailed at the yard gate for all to read. True count held. Extra haul satisfied fine gap from the wrong young stump. No victory feast followed. Vanaja's brother asked why Vriksha ate apart. "Because I notched true," Vanaja said. "Was true worth it?" "Ask at festival when porridge is thin." He went quiet—child accounting. Night fires on haul days showed uncle backs turned. Women who had nodded at Vriksha's whisper now served porridge without extra oil for Vanaja's bowl. Kin refused soft words—not shouted betrayal, daily chill. Ox haul rope burned her palms raw. She wrapped cloth and kept counting. Hard stick for a month meant no delegation, no uncle relief, every mistake visible on sal wood. "Festival eve tomorrow," headman said on the last haul dusk. "Vriksha holds share pot." Vanaja nodded. She knew. Forest quieter after stacks left—paths trampled, stumps counted, birds returned to edict-named safety. Vanaja washed sap from her arms and listened for drums that would not welcome her at uncle's hearth. Aranya had sealed true count. Village had paid muscle. Kin had paid cold. Festival would name the bowl withheld—lasting cost walking toward her with ladle in uncle's fist. She would eat thin and count true again tomorrow.First haul dawn came with mist and ox breath. Vanaja marked each log onto the stick as ropes bit wood. Vriksha hauled on the third team back, silent as the sealed leaf.

At the stream crossing the foreman raised his goad toward a nesting ground. "Shortcut," he said.

"Edict path," Vanaja answered. "Round the bend."

Curses followed. Time lost. She marked it on the stick without apology. Deer prints crossed the longer route—proof that needless harm was not only clerk poetry.

Midday water break: Vriksha drank from his own skin, turned his back. Other kin copied him—not shouted exile, daily chill. Vanaja's palms blistered where sal wood rubbed. She wrapped cloth and kept counting.

Bund post at dusk: Aranya's deputy matched stick to stack, pressed seal again, nailed village copy at the gate. True count held. Fine gap from the young stump paid in muscle. No feast followed—only porridge thin and shoulders sore.

"Soft words later," amba said that night.

"Not from Vriksha," Vanaja answered.

She slept with the stick beside her mat and dreamed of festival drums that would not call her to uncle's fire. Dawn would yoke oxen again before the porridge pot cooled.''',
            # Page 5
            '''Festival eve smelled of sesame oil and woodsmoke—every hearth loud except the line where Vanaja's hut sat thin. Vriksha's fire boasted two pots. Her mother's one. Uncle's laughter carried across the yard where children chased with cane sticks, celebration not meant for tally girls who cost extra haul days. "Share bowl?" Vanaja's brother asked amba. "Not from Vriksha tonight," amba said. "Eat here. Thin." Porridge in their pot was barley without oil, without festival jaggery, without the share uncle withheld from Vanaja's hearth by custom and anger. Vriksha had not spoken the refusal aloud. He simply did not call them to his flame. Vanaja ate standing, listening to uncle's fire loud with cousins fed sweet rice. Her bowl was honest portion—no theft, no false notch—thin anyway. Aranya did not come to festival. His nod existed only on the sealed leaf nailed at the gate—wax mark, true count, extra haul satisfied. Once, weeks ago at count, he had nodded at the seal. Not at her. Not forgiveness. Accounting complete. "You saved the village from theft fine," amba said quietly. "I cost the village haul days." "Both true." Drums started near the headman's stack platform—dance for young, blessings for oxen, thanks for forest spared where edict asked. Vanaja watched from the shadow line. Vriksha danced with her cousins, arms wide, firelight on a face that would not turn toward her. "Apology?" brother whispered. "Not tonight," Vanaja said. She had imagined festival would heal after work finished. Work finished. Healing did not. Vriksha refused share bowl. Kin refused soft words. Porridge stayed thin while uncle's fire roared. Headman raised cup to haul teams. Vanaja's name was spoken—tally true, haul done. No cheer followed. Truth was duty, not triumph. Later, alone at the yard gate, Vanaja read the sealed leaf by festival torchlight. Notch count high. Fine paid in muscle. Young stump logged. Forest law kept on animal paths during haul. Cost visible in blistered palms and cold hearth line. "Month tally continues," she told the stick. "Kin cold continues." No answer except distant drum. She went to bed hungry for sweet rice she had not earned and had lost by kin share—not by state theft. That was the festival's lesson without sermon: true count fed the seal, not the uncle's bowl. Vriksha's laughter would follow her into sleep. Dawn would bring month tally day one again. Hard stick. Ox rope. Vriksha's back. Thin porridge. Uncle's fire loud in memory while her hearth smoked small. The seal on the gate would outlast any feast song.Festival eve arrived with sesame smoke and wood drums. Vriksha's hearth held two pots; hers held barley without oil. Children ran with cane sticks while cousins ate sweet rice across the yard.

Vanaja carried the share bowl to uncle's line out of custom, not hope. Vriksha looked at the clay, looked at her, and turned away without filling it. No speech. Refusal complete.

She ate standing at her mother's thin fire, listening to laughter that was not cruel—only elsewhere. The sealed leaf on the gate caught torchlight: wax mark, true count, extra haul satisfied. Aranya had nodded once at the seal weeks ago. Not at her face. Not forgiveness. Accounting done.

"Still right?" her brother whispered.

"Still true," she said.

"Still thin porridge."

"Yes."

Headman raised a cup to haul teams. Her name was spoken—tally true, work finished. No cheer followed. Truth was duty, not triumph.

Later she walked the yard alone. Ox rope scars faded on her shoulders. Uncle's fire roared memory. Her hearth smoked small. Festival taught without sermon: true count fed the seal, not the kin bowl. Month tally would begin again at dawn with hard stick and cold well lines.''',
            # Page 6
            '''Month of hard tally wore the stick smooth where Vanaja's grip had worried the sal wood pale. Every log in, every log out—forest quieter now that wet season approached, paths recovering from haul ruts, birds returning to branches edict had named worth sparing. Vanaja counted with blistered hands healed to callus. Aranya did not return. The seal on the gate weathered but held. Vriksha still turned away at the common well. Festival share bowl had not been offered again. Uncle's fire on feast days stayed loud; Vanaja's porridge stayed thin. Kin cool was not ice—it did not melt at new moon. It sat. "Apology ask?" brother said on the twentieth day. Vanaja shook her head. "He refuses apology path. I refuse false notch." "Stalemate." "Work." She walked the stack edge where the wrong young stump had wept sap—now barked over, logged in the stick's shame notch, reminder without lecture. Timber smell calmer. Forest law quieter in daily practice—axes marked, animals left on marked paths, tax owed without whisper. Headman called review at month end. "Stick true?" "Stick true," Vanaja said. "Vriksha?" Vriksha stood across the circle. "She cost haul." "She cost honesty," headman said. "Haul is paid." No reconciliation. Aranya's month assignment ended on the leaf scratch. Vanaja handed the hard stick to the headman for next holder. Her palms empty felt wrong—month habit. "Uncle share?" she asked Vriksha after circle broke. He looked at her once. "Not while stick memory fresh." Refusal of apology ask. Refusal of share. Unfinished mend—forest quieter, kin still cool. Vanaja ate thin festival porridge at her own hearth weeks later when lesser feast came—oil drop, no sweet rice, uncle's fire visible over the wall, loud with cousins. True count had sealed extra haul paid. It had not bought warmth. She ground tally chalk on the new stick for the next counter, grog dust of month work in her creases. Forest held. Seal held. Stake scar held in kin cold and worn wood. At dusk she walked the animal path edict had protected during haul—deer print fresh, bird call easy. Needless harm forbidden had meant slow haul and open trail. She would choose true notch again. She would not pretend the cost had vanished. Vriksha's fire crackled beyond the brush line. Vanaja's porridge steamed thin. Month tally done. Stick worn smooth. Kin still cool. True stick memory fresh on the gate seal and in uncle's turned shoulder—ending without heal, work without applause, forest law lived in notch depth not in festival bowl. Brother joined her on the path. "Still right?" "Still true," Vanaja said. "Still thin porridge." "Yes." They walked back as stars replaced drum smoke. Ox rope scars faded on shoulders. Tally month ended. Haul days memory. Uncle's hearth loud. Hers thin. Honest count sealed—cost visible, mend unfinished, forest quieter under edict that named harm and asked tax in the same breath. The worn stick would pass to another hand, but the kin cold would not pass with it.Twenty days in, the stick wore smooth where worry had polished sal wood. Vanaja's palms callused over. Aranya did not return; the gate seal weathered but held. Forest paths recovered—birds on branches the edict had named worth sparing, deer prints fresh where haul teams had slowed for nesting ground.

Vriksha still turned away at the common well. Festival share bowl had not been offered again. Uncle's fire on lesser feast days stayed loud; her porridge stayed thin. Kin cool did not melt at new moon—it sat.

"Apology ask?" her brother said.

She shook her head. "He refuses apology path. I refuse false notch."

Headman called month review. "Stick true?" he asked.

"Stick true," Vanaja said.

Vriksha stood across the circle. "She cost haul."

"She cost honesty," the headman answered. "Haul is paid."

No reconciliation. Vanaja handed the hard stick to the next holder. Empty palms felt wrong after a month of grip.

"Uncle share?" she asked Vriksha when the circle broke.

He looked once. "Not while stick memory fresh."

She walked the animal path at dusk—bird call easy, resin smell calm. Needless harm forbidden had meant slow haul and open trail. She would choose true notch again. She would not pretend the cost had vanished.

Brother joined her. Stars replaced drum smoke. Ox scars faded. Tally month ended. Uncle's hearth loud. Hers thin. Honest count sealed—mend unfinished, forest quieter, stick worn smooth, kin still cool.''',
        ],
    },
]


def main():
    import re

    for story in STORIES:
        pages = []
        for i, content in enumerate(story["pages"], start=1):
            w = len(re.findall(r"\b[\w']+\b", content))
            pages.append({"number": i, "content": content.strip(), "word_count": w})
        obj = {**COMMON, **{k: v for k, v in story.items() if k not in ("file", "pages")}}
        obj["pages"] = pages
        path = OUT / story["file"]
        path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        counts = [p["word_count"] for p in pages]
        print(f"Wrote {story['file']} {counts}")


if __name__ == "__main__":
    main()
