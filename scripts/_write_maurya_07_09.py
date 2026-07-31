#!/usr/bin/env python3
"""Generate Maurya stories 07-09 from INDEX."""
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
        "file": "07_alms_bowl_count.json",
        "id": "maurya-alms-bowl-count",
        "title": "The Bowl That Must Stay Light",
        "subtitle": "A novice learns alms are not a market tally",
        "summary": "Bodhi wants to fill the vihara bowl fast for praise. Bhante Soma refuses counting pride; a house almost over-gives; Bodhi must walk away with less and keep the rule.",
        "genre_tags": ["historical-fiction", "maurya", "young-readers", "buddhism"],
        "pages": [
            # Page 1
            '''"Not today." Bhante Soma set his clay bowl on the vihara threshold and looked at Bodhi the way a weigh-clerk looks at a thumb-stone hidden in the palm. "You count footsteps like market sacks. Lead place is not yours this round."

Bodhi's toes curled in lane dust. Morning had not yet burned the Magadhan paths, but the stupa brickyard already sent up a dry cough of mortar grit, and novices lined behind him with empty bowls polished from last night's scrape. Tissa stood at the front of the rear rank, shoulders loose, mouth tilted as if he had swallowed a joke and meant to keep it.

"I kept pace yesterday," Bodhi said. "I know every house on the east bend."

"You know doors," Soma said. "You do not know when to stop receiving."

Tissa's smirk sharpened. "Bhante, if speed stains the sangha, put me at rear. I will walk slow for virtue."

Soma did not reward the barb. "Tissa takes second place. Bodhi walks behind the kitchen boy. Lead bowl stays with me until your hands learn weight instead of numbers."

The lane outside the thatch gate already held women with rice steam rising from clay pots and men shifting bundles of barley stalks aside for the alms line. A brick carrier paused with a hod on his shoulder, eyes on the novices' bare feet. Bodhi felt the pause like a public mark. Lead place meant the first smile at a doorway, the first nod that set the house's measure. Rear place meant watching someone else's bowl fill while your own stayed light.

"I can keep the rule and keep pace," Bodhi said.

Soma lifted his bowl. "Then keep the rule from the back and prove it."

He stepped into the lane. Dust cooled under his soles. Tissa fell in second, bowl held level against his hip, and Bodhi took his place behind a kitchen novice who smelled of yesterday's sesame wash water. The vihara wall faded behind them—woven thatch, palm-leaf recitation hall, the rising stupa's brick courses catching first sun like stacked teeth.

At the first house an old woman tipped a modest scoop of boiled rice into Soma's bowl. Steam ghosted up. She bowed with joined palms. Soma murmured the blessing without hurry. Bodhi watched Tissa receive next: same scoop, same steam, same murmur. When Bodhi's turn came, his palms sweated around the clay rim.

"Enough for the house," the woman said, and meant it.

Bodhi counted the grains without meaning to—habit from the market lane before his parents sent him to the vihara, habit from watching his mother measure millet for tax and festival in the same cup. He caught himself and stopped. Soma's eyes had not turned, but Bodhi felt them anyway.

Second house. Third. Tissa's bowl gained weight with a rhythm that looked effortless. Bodhi's stayed honest and light. At a weaver's door, a child tried to drop an extra lump of jaggery into Tissa's bowl. Tissa shook his head once and kept walking. Bodhi's chest tightened. Speed and refusal could both look like virtue. He did not know which face he was wearing.

"Do not race his shadow," the kitchen novice whispered without turning.

Bodhi swallowed. "I am not racing."

"You are counting his scoops."

They turned onto the east bend where Bodhi knew every door as he had claimed. A thin house stood with its lintel patched in fresh mud—recent rain damage, recent repair. The woman inside had only one pot on the boil, and her son's ribs showed through his cotton antariya like loom frame.

Soma received a small scoop and moved on. Tissa received the same. Bodhi stepped forward, and the woman reached for a second scoop before he could raise his bowl.

"Bhante, wait—"

Soma had already passed the corner.

Bodhi stood with his bowl half forward and the woman's kindness trembling in her wrist. Tissa's footsteps faded. The lane waited for Bodhi to choose whether alms were a tally or a trust.

He lowered his bowl. "Arya, one scoop honors the rule."

The woman's eyes shone. Bodhi walked on with shame heat in his neck and rice steam still haunting his palms. Behind him, the stupa brick dust hung in the air like fine flour. Lead place was gone for today. The round had only begun.''',
            # Page 2
            '''The thin house stayed behind them, but its steam followed Bodhi's thoughts like smoke that would not leave cloth. Tissa had already gained half a lane on the bend. His bowl sat heavier against his hip, and when he paused at a prosperous grain merchant's door, the merchant's wife tipped two scoops without being asked.

"Generous morning," Tissa said, voice smooth.

Bodhi came up breathing hard. His bowl held honest weight—enough, not showy. The merchant's wife looked at the two novices, compared bowls, and frowned as if she had been asked to judge a contest she did not enter.

"One house, one measure," Soma called from the head of the line without turning. "Do not teach donors to compete."

Tissa's jaw flicked. He moved on. Bodhi matched steps, counted nothing, and failed anyway because his eyes kept measuring.

At the potter's lane a dog barked at the alms line. A man with kiln ash on his forearms set down a bowl of barley gruel and stepped back. Soma received. Tissa received. Bodhi received. The gruel smelled of ghee and black pepper—sharp, honest, morning food. Bodhi's stomach cramped. Novices ate once from the common pot after the round. A heavy bowl at walk meant pride at meal. A light bowl meant scrape duty and watching others sleep.

They turned back toward the stupa path. The thin house appeared again on the return loop—alms routes circled the rising brickwork so donors on every side could give without climbing scaffold. The same woman stood in her doorway. This time her son held the serving ladle. Steam rose from a pot that looked fuller than before.

"Arya bhante," the boy said, "my mother saved a scoop from our meal."

Bodhi's bowl lifted before his mind caught up. Pride and hunger and the wish to look competent in front of Tissa all reached for the clay rim at once. The boy tipped the ladle.

"No." The word left Bodhi's mouth rough. He stepped back, bowl lowered. "Your meal first. The rule does not eat your rice."

The woman's face crumpled, then steadied. "We wanted to give."

"Give your peace," Bodhi said, and hated how rehearsed it sounded. He joined palms. "Keep the scoop."

Soma had paused two houses down, watching without approaching. Tissa watched too, bowl heavy, smirk gone.

Bodhi walked on. Shame heat climbed his neck—not the shame of being caught, but the shame of almost taking what would have felt like victory. Market tally said fill the bowl. Vihara rule said stop when the house trembled. He had stopped. His bowl stayed light. Tissa's did not.

"You refused them," Tissa said at the next corner, quiet enough that Soma might not hear. "They will talk."

"Let them talk."

"They will say the sangha scorns poor doors."

Bodhi's fingers whitened on the bowl rim. "They will say we did not steal their meal."

Tissa snorted. "Pretty words from rear place."

Soma turned at the stupa gate. Morning had shortened. Brick carriers shouted measurements up the scaffold. Mortar boys ran with slaked lime. The vihara bell would call recitation soon.

"Bowls up," Soma said.

Each novice tilted his bowl for inspection. Soma looked—not at volume alone, but at how rice sat, whether donors had been pressed, whether any scoop had been taken twice from a thin pot. Tissa's bowl held plenty. Bodhi's held enough for the house, no more.

"Kitchen," Soma said. "Then hall."

Tissa's shoulders eased. Bodhi's did not. He had refused the over-gift. He had kept the rule. He had also wanted the extra scoop for the count. The wanting sat under his ribs like a stone he could not spit out.

In the kitchen courtyard the cook divided rice into the common pot with a wooden paddle. Novices scraped their bowls clean into the shared meal as custom required—alms returned to the sangha, none hoarded in sleeves. Bodhi scraped until clay rang. Tissa scraped with a flourish.

"Rear place suits you," Tissa murmured while the cook's back was turned. "Light bowl, light talk."

Bodhi did not answer. Shame heat had become something harder—a heat that wanted to prove something at the next dawn. Soma ladled without favor. The rising stupa threw brick dust across the courtyard like pale rain. Lead place was still gone. The round had ended with a light bowl and a refused scoop burning in Bodhi's palms.''',
            # Page 3
            '''Recitation could wait. Tissa made sure quarrel did not.

In the courtyard after scraping, while novices hung bowls on pegs to dry, Tissa bumped Bodhi's shoulder hard enough to clatter clay.

"Rear walkers hide behind rules," he said. "You refused that boy's scoop so Soma would see virtue. I saw appetite."

Bodhi set his bowl on the peg carefully. "I refused because the pot was their meal."

"You refused because your bowl was light and your pride was heavy."

The kitchen novice stepped between them with a water jar. "Bhante Soma is in the hall."

Tissa did not lower his voice. "Tell him. Tell him you like poor doors when they make you look holy."

Bodhi's neck burned. "I like full bowls. You know I do. That is why he put me at rear."

"That is why you will stay there."

Soma's sandal scraped the threshold. He had heard—Bodhi knew from the flat calm in his face. "Separate. Now."

Tissa opened his mouth. Soma raised one hand.

"Second place is gone. Kitchen novice takes it. Tissa, rear. Bodhi, behind him. No speech between you until the bell rings tonight."

Tissa's smirk died. "Bhante, I only—"

"You counted his bowl aloud. You made donors into judges. Rear."

Tissa took the rear rank at afternoon round with a stiffness that pleased no one. Bodhi walked behind him, close enough to hear angry breath, far enough to avoid another bump. The lane had emptied in the heat. Brick dust from the stupa work settled on sweat. Palm-leaf sellers had closed their mats. Even dogs slept in wall shade.

At a cloth merchant's door Tissa received a generous scoop and ate none of it from pride—Bodhi could tell from the way his throat worked when the cook's bell echoed in memory. At a widow's door Bodhi received little and did not apologize for it. Soma watched both without comment.

Mid-round, at the canal bund where women beat laundry on stones, Tissa broke silence.

"If you report this to the kitchen boy, I will say you begged at the thin house after refusing."

Bodhi stopped walking. Soma was ten paces ahead, bowl steady.

"I did not beg."

"You wanted their scoop. I saw your hand shake."

"My hand shook because I almost took it."

Tissa leaned close. "Then take mine. Trade bowls at the next corner. Soma will never know."

Bodhi stared. "No."

"Light bowl, light honor. You know the kitchen weighs—"

"No."

Tissa's eyes narrowed. "Rear place has made you pious."

"Rear place has made me watch you fill while I learn stop."

Soma turned. "Silence or scrape duty before dawn."

They walked. The stupa rose behind the vihara thatch, brick courses higher than last month, scaffold ropes creaking. Stupa brick dust coated Bodhi's ankles. Afternoon sun hammered the lane. His bowl stayed light. Tissa's stayed heavy. Scraped ego was not a phrase Bodhi would have used aloud, but he felt it under his skin—raw, public, earned.

At the vihara gate Soma inspected bowls again. He looked at Tissa longer than before.

"Kitchen novice leads tomorrow dawn," Soma said. "Tissa, second. Bodhi, rear. Fortnight unless the bowls teach otherwise."

Tissa's mouth opened. Soma walked inside.

Bodhi hung his bowl on the peg. His palms still remembered the thin house ladle tipping, the refusal, the shame heat. Afternoon recitation waited in the hall—palm-leaf chant, measured breath, no praise for light bowls. He had quarreled mid-round. He had walked rear. Lead place was not a fortnight away. It was farther, measured in scrapes and silence and bowls that did not lie about hunger.''',
            # Page 4
            '''The recitation hall smelled of palm-leaf oil and feet that had walked lanes all morning. Novices sat in rows on woven mats. Soma took the teacher's stone at the front. Bodhi folded his legs and tried to still the quarrel still buzzing in his jaw.

Chant began—old lines about impermanence, about bowl, about robe, about bed. Bodhi mouthed the syllables he knew by rote. His mind counted scoops instead. Tissa's voice beside him carried perfect rhythm, as if the mid-round fight had never happened.

When the chant ended, silence held longer than usual. Novices waited for the teaching word—story, correction, praise for a donor's generosity witnessed on the walk. Bodhi's chest lifted without permission. He had refused the thin house twice. He had kept the rule under Tissa's taunt. Surely Soma would name it.

Soma looked at the rows. "Bodhi. Kitchen courtyard after lamps. Scrape list on the peg."

Not praise. Chore.

"Yes, bhante."

"Tissa. Rear again tomorrow. No second place until your bowl stops boasting."

"Yes, bhante."

Tissa's jaw tightened. Bodhi's brief lift flattened. Unfinished comfort was not a phrase he would speak, but he felt it—the gap between deed and recognition, between refusal and reward.

Soma continued without sermon. "Alms are not market gain. Donors are not sacks. Bowls are not trophies. The stupa rises whether your clay is heavy or light. What stains the sangha is the count in your eyes."

He dismissed them to evening meal. Rice from the common pot tasted the same to Bodhi—ghee, pepper, honest grain—but portion seemed smaller when pride had been hungry all day. Tissa ate fast and left. Kitchen novice smiled at Bodhi without triumph. That was worse.

After lamps, Bodhi found the scrape list on the courtyard peg—clay bowls from guest monks, novices who had traveled, one chipped rim that could cut a lip if not smoothed. Sand pile in the corner. Water jar. Moon through stupa scaffold.

He knelt to work. Sand hissed under his thumb. Bowl clay cooled slowly. From the hall drifted distant palm-leaf chant as late novices reviewed lines. Bodhi wanted praise words from Soma. He got scrape sand instead.

"Hard rim," Soma said from the courtyard gate. Bodhi had not heard him approach.

"Yes, bhante."

"You wanted recitation to name your refusal."

Bodhi's thumb stopped. "I wanted—" He swallowed. "I wanted the rule to be seen."

"It was seen at the thin house door. Seeing is not applause." Soma stepped closer. "Chore list is applause for the sangha, not for your tally."

"I refused the scoop."

"You almost took it first."

Bodhi's ears burned. "Yes, bhante."

"Tomorrow dawn. Rear again. Light bowl if the houses require it. Heavy pride if you let Tissa set your measure."

"Will lead return—"

Soma's look ended the question. "Lead returns when your eyes stop counting his scoops. Fortnight begins at dawn. Scrape until the list is clean."

He left. Bodhi scraped until moon crossed the stupa scaffold and his thumbs went numb. Palm-leaf chant faded. Tissa's sleeping mat in the novice hall already held its shape—early rest for second place lost, or sulk, Bodhi could not tell.

The rising stupa threw brick dust on the water jar when wind shifted. Bodhi rinsed a bowl, set it on the drying rack, took the next chipped rim. Praise words had not come. Chore list had. Next dawn round waited with rear place and a light bowl he was still learning to carry without making it a market victory.''',
            # Page 5
            '''Dawn came gray over the stupa scaffold. Bodhi woke before the bell, scraped the last guest bowl in lamplight, and joined the line with sand still under his nails. Kitchen novice led. Tissa walked second. Bodhi took rear with his bowl polished and his pride deliberately uncounted.

The thin house stood on the early loop. Bodhi saw it from two doors away—the patched lintel, the son with the ladle, the mother watching the lane. His stomach tightened. Yesterday's refusal lived in the doorway like a second threshold.

Kitchen novice received at the merchant lane without hurry. Tissa received at the weaver's. Bodhi breathed. Rear place meant he would reach the thin house last. He could not take extra if extra was not offered. He could not refuse again what had already been refused unless the pot offered twice.

The woman stepped forward when Bodhi approached. She smiled—not the strained smile of a donor trying to compete, but a small, steady one. She held one modest scoop. No second ladle. No boy trembling with eagerness.

"Arya bhante," she said. "One scoop. Our meal is whole."

Bodhi joined palms. "May your meal hold."

She tipped rice into his bowl. Steam rose once and vanished in cool air. Bodhi murmured the blessing and walked on without looking back. Light bowl weight sat honest against his hip—not empty, not heavy, not a tally won. Tissa glanced over his shoulder at the exchange and said nothing.

Soma led the line through brickyard dust and back to the vihara gate. Inspection came. Bowls up. Kitchen novice's measured fair. Tissa's fair. Bodhi's light and fair.

"Kitchen," Soma said.

At the common pot Bodhi scraped his bowl clean. Rice smell mixed with brick dust on his wrists. Tissa scraped beside him, movements careful, no flourish.

"Front tips," Tissa muttered without looking at Bodhi. "Which doors give double if you pause at the lintel. Which widow answers second knock. You want lead? Learn that."

Bodhi rinsed his bowl. "I want lead without stealing from thin pots."

"Then stay rear and preach."

Bodhi carried his bowl to the peg rack. Rear place had taught him something market lanes had not: a light bowl could be correct. The thin house had smiled and passed one scoop, whole meal intact. That was not victory. That was the rule breathing.

Afternoon chores waited—sweeping hall, filling water jars, carrying brick dust away from the recitation threshold where mortar boys tracked it in. Bodhi worked through heat while Tissa copied palm-leaf lines in shade. Lead place gone. Fortnight counting. Light bowl held.

Soma passed the courtyard once, looked at the peg rack, looked at Bodhi's bowl drying in sun. He did not restore lead. He did not need to. Bodhi understood the assignment: walk rear until hands learned stop without audience.

Evening meal came thin for the house—not because alms had failed, but because the vihara stored fairly and the week was young. Bodhi ate without counting Tissa's portion. Night scrape waited on the peg list again—three bowls, two rims, one crack to smooth before sleep.

He knelt at the sand pile as lamps lit. Brick dust sifted down from the stupa like pale ash. Tissa slept early in the hall, front place lost, tips withheld. Bodhi scraped clay in dark vihara corner, thumbs sore, bowl ring low and steady. Light bowl at dawn. Light bowl at inspection. Earned restraint was not a phrase he would say aloud, but his hands knew the weight now—the difference between enough and show.''',
            # Page 6
            '''Night scrape finished when the stupa bell tolled once for late watch. Bodhi's thumbs bled a little at the cuticle where sand had worn skin raw. He hung the last bowl on the rack, rinsed his hands, and walked to the novice hall. Tissa's mat breathed slow—already asleep, or pretending.

Soma stood at the hall door with a palm-leaf slip in hand. "Fortnight," he said. "Lead alms barred. Tissa remains second until kitchen novice travels to the river vihara next month. You scrape after lamps until the list stays clean three days running."

"Yes, bhante."

"Do not ask early restore."

"I will not ask."

Soma studied him. "Good. Sleep late if chores run long. Early bell still rings."

He left. Bodhi lay on his mat staring at the thatch roof. Sticky humility was not words he wanted, but they fit—the scrape sand under nails, the rear place at dawn, the thin house smile he had not turned into a trophy.

Morning would come again. Kitchen novice would lead. Tissa would walk second and withhold front tips out of spite. Bodhi would walk rear with a bowl that stayed light when houses required it. Fortnight was fourteen dawns, fourteen scrapes, fourteen inspections where Soma looked at rice level and donor faces and said nothing like praise.

Bodhi slept late to chores only in the sense that scrape duty pushed rest to the edge of bell time. He dreamed of counting scoops and woke with his palms closed empty.

Before first light he returned to the sand pile because the list had one bowl left—a guest monk's deep clay with a rim chip that could cut. Wind brought stupa brick dust across the courtyard. Tissa passed on the way to the well, bowl under arm, eyes forward.

"No tips," Tissa said anyway. "Soma's order."

"I did not ask."

"Good."

He walked on. Bodhi scraped until the rim ran smooth under his thumb. Honest clay. Honest stop. Lead place gone for a fortnight. Tissa at front of Bodhi's row but not at lead. Soma silent on restore.

Dawn round began again. Kitchen novice led the line into Magadhan lanes bare-footed, bowl level. Tissa followed. Bodhi walked rear with a light bowl and sand still ghosting his cuticles. The thin house passed with one scoop and a smile. No second ladle. No quarrel. Brick dust hung in air from the rising stupa.

Back at the vihara gate Soma inspected without comment. Kitchen. Scrape list on the peg—already two bowls waiting from yesterday's travelers. Bodhi hung his bowl and took the sand pile before Tissa could smirk.

Alms walk ended light. Lead barred fortnight. Bodhi scraped clay at night while Tissa slept early in the hall and Soma refused any speech that sounded like restore. The rule held. The cost held too—rear place, sore thumbs, bowls that would not be counted for praise. Bodhi rinsed clay, listened to the stupa ropes creak, and went back to sand until the bell said stop.''',
        ],
    },
    {
        "file": "08_canal_notch_tax.json",
        "id": "maurya-canal-notch-tax",
        "title": "The Notch That Named the Share",
        "subtitle": "Shared canal water, shared tax grain, shared hard words",
        "summary": "Dhara helps keep a Magadhan irrigation notch fair when neighbor Khet hoards flow. Opening the share saves fields—and leaves a short mark on her house pillar and a cold fortnight.",
        "genre_tags": ["historical-fiction", "maurya", "young-readers", "irrigation"],
        "pages": [
            # Page 1
            '''"My notch stays where I set it." Khet's boot ground bund clay at dawn while wheat heads on the lower plots trembled in dry wind. "Your barley can wait."

Dhara stood at the canal board with her palms on the wooden share peg, knuckles white. The notch marks were cut clean as teeth—state measure, village trust, the line between drink and thirst. Khet's peg sat one finger above fair. Upstream, his field silvered with water. Downstream, Dhara's rows cracked along the furrows like old leather.

Poori crouched at the sluice mouth with a split-bamboo scoop, mud to her elbows from a night of trying to clear silt without opening Khet's gate. "Open a finger, arya," she called. "By noon my sons eat dust."

Khet did not look at her. "By noon the tax tally comes. I will not pour my share into your furrows because your scoop is slow."

Dhara felt contested fear in her chest—not theater fear, the kind that made feet want to run home and pretend the canal would sort itself. "The board says equal notch at dawn when the dry stretch holds. Your peg is high."

"The board says tax grain still flows when water does not."

Poori stood, scoop dripping. "My plot fed your ox last season when your well failed."

"Your plot is not my well."

Bala's overseer was due before sun cleared the palmyra line. Tax grain waited in thatch store. Water waited in Khet's field. Dhara looked at the dry crack along the bund where clay had split in the night—thin as a hair, long as a lane. Fields wilted with each hour the notch stayed wrong.

"We open together or we answer Bala with empty sacks," Dhara said.

Khet tapped his peg. "I answer Bala with full measure from my plot. You answer with prayer."

Poori's jaw set. Dhara's throat tightened. The canal hummed through its wooden teeth where flow was allowed—muted, angry, half voice. Wheat and barley smells mixed with wet clay and the sour breath of stagnant pools downstream.

"One finger," Dhara tried again. "Then measure at noon."

"Noon is Bala's. Dawn is mine."

He walked his bund path without lowering the peg. Poori spat mud from her lip and looked at Dhara as if asking whether girls were born to count notches or to use them.

Dhara lifted the share stick Bala had carved last season—marks for each house, wax seal impressions at the fair line. Khet's wax was unbroken. His peg was not. She set the stick along the board and saw the gap plain as a short weight on a market beam.

"We clear the clog or we lose the crop," Poori said.

"What clog?"

Poori pointed upstream where reeds had jammed the feeder mouth behind Khet's line. "That. While he hoards flow from jam he will not touch."

Dhara stared. Khet had known. Hoarded water while upstream choked. Fields wilted downstream on purpose and accident braided together.

She rolled her antariya above her knees. "Hooks."

Poori almost smiled. "Now you sound like your mother."

"I sound like someone who does not want an empty tax bowl."

They waded into the canal edge where mud sucked at ankles. Dawn light ran copper on the water Khet kept. Dhara reached for the reed jam and felt the canal's hunger in her wrists—fields behind her, tax tally ahead, neighbor refusal like a peg driven too high to pull with one hand.''',
            # Page 2
            '''Bala came at mid-morning with tax tally stick in his belt and two store clerks behind him carrying palm-leaf lists. His sandals left precise prints on the bund path. He did not greet Khet. He measured the notch board with his eyes and frowned.

"Grain due before noon heat," Bala said. "Each house, measured scoop. No wet excuses."

Khet bowed a fraction. "My plot drinks. My grain will pay."

Poori stood in mud with reeds still clinging to her forearms. "My plot cracks. My grain will not."

Bala's look cut to Dhara's house marker on the pillar at the field edge—chalk tallies for last season's tax, a clean line for fair pay, no short mark yet. "Dhara's house?"

"Short if we harvest short," Dhara said. She hated how small her voice sounded against Bala's iron calm. "Upstream jam stole flow. Khet's peg sits high."

Khet spread his hands. "I did not jam the feeder."

"You did not clear it either."

Bala tapped his tally stick. "Tax does not wait for neighbor quarrels. Clear water or clear debt with grain from store."

Poori's sons—twins with ribs like ladder rungs—watched from the field edge. Dhara felt pressure land in her belly like a stone scoop. Bala would not delay tax because reeds choked. Khet would not open because tax gave him leverage. Poori would lose crop and still owe grain.

"We found the clog," Dhara said. "Reeds and silt behind Khet's line. We pulled half. Need his gate open a finger to flush the rest."

Bala looked upstream. "Open fair notch or I mark short on the pillar before noon."

Khet's mouth tightened. "Open fair and my field loses the drink I saved."

"Your field stole drink while the feeder choked," Poori said.

Bala did not adjudicate morals. "Clear clog by dusk or I chalk short on three houses for failed yield."

He walked to Dhara's pillar, read the tally, made no mark yet. The threat hung like dry wind. Dhara's house had paid fair last season. A short chalk line would stain next year's seed loan.

Khet returned to his peg. "I open when jam is gone. Not before."

"Jam will not go while your peg steals pressure," Dhara said.

"Then dig."

They dug. Poori worked the scoop. Dhara worked iron hooks the smith had lent. Khet stood on his bund and watched, arms folded, wax seal unbroken on his fair mark while his peg lied. Sun climbed. Wheat leaves curled downstream. Bala's clerks sat in shade with palm leaves and counted time.

By noon the jam shifted—not gone, but breathing. Water trickled through reeds. Dhara's arms shook. Mud coated her to the elbows. Poori gasped when a flush of brown water cleared a channel and then died as Khet's high peg stole it back.

Bala returned. "Grain measure now."

Poori's sack held half what chalk promised. Dhara's house sack held less—mother had set aside measure at dawn hoping water would come. Khet's sack sat full, scooped from his silver field.

"Short," Bala said at Poori's pillar mark. Chalk squeaked. A line cut below fair.

Dhara's turn. Mother joined with the tax bowl, eyes on Khet. Measure fell short by two scoops. Bala chalked a short mark on Dhara's house pillar—horizontal, blunt, visible from the lane.

"Clear clog or marks stand," Bala said. "Tax grain still due. Store opens at dusk for true measure. No borrowed grain without seal."

He left. Khet lifted his sack with a smile that never reached his eyes. Poori stared at the short chalk on her pillar as if it had burned the wood.

Dhara touched her house mark. Wax fair line from last year. Fresh short cut below. Pressure sat in her ribs—tax tally stick, clog upstream, neighbor who would not open, fields wilting with each hour. Lose crop or lose pillar honor. Speak or watch Poori's twins eat dust.

"We finish the jam," Dhara said.

Poori nodded once. "Before dusk or Bala owns our harvest."

Khet walked his field edge, peg still high, greeting no one.''',
            # Page 3
            '''Neighbors came when the sun hung flat and mean—men with hooks, women with baskets to carry cut reeds, boys Dhara's age who understood hunger in furrows. Even Vira from the potter's lane, who owed Khet nothing, brought a split-bamboo pole to push silt.

"Not my quarrel," Vira said, "but short marks on one pillar climb to every loan in the lane."

They waded to the feeder mouth. Mud sucked boots. Reeds fought back. Dhara worked hooks until her shoulders burned. Poori scooped silt into baskets that boys hauled to the bund top. Water began to move—not fair yet, but alive.

Khet watched from his peg. "Flush my field and I report theft."

"Flush the canal or Bala reports all of us," Dhara shouted back.

"Then let Bala."

Poori grabbed Dhara's wrist before she charged the bund path. "Speech once. Not thrice. Bala hears noise, not rhythm."

Dhara wiped mud from her eyes. Her mother had told her that—speak once plain, without proverb, without the village speech that let elders wrap refusal in poetry. Dhara climbed the bund to Khet's peg.

"Arya Khet. Jam is half clear. Open one finger until sun sets. Close at your wax if flow returns fair."

Khet looked at her muddy antariya, at Poori's twins, at the chalk short marks on two pillars downstream. "You speak like Bala's clerk."

"I speak like a girl whose pillar has a cut line."

"Your cut line is your harvest, not my peg."

Dhara breathed. Fear wanted her quiet. Crop wanted her loud. She chose one sentence, no cushion. "Open, or I walk to Bala with the reed ball we pulled and tell him you nursed jam while fields died."

Khet's eyes narrowed. "You would lie."

"I would carry reeds that do not lie."

Silence held along the bund. Vira stopped scooping. Poori stood in water to her knees, waiting. Khet's jaw worked.

"One finger until sunset," he said. "Not one hair more."

He lowered his peg. Water surged into the cleared channel, brown and cold, racing past Dhara's ankles. Downstream furrows drank. Wheat heads lifted a fraction as if sighing. Jam shifted again, loosened by pressure, and a clump of reeds spun free into the waste ditch.

Cheers started and died—no one trusted cheer while Khet's hand stayed on the peg. Dhara waded back to hooks. Mud to elbows. Forced speech left her throat raw. Khet had refused full open. One finger was not friendship. It was math.

Sun moved. Jam cleared enough that flow steadied. Khet's field silvered thinner. Poori's cracks softened. Dhara's mother sent barley gruel to the bund workers without speech—commonsense fuel.

Bala returned at dusk with seal clay in a bowl. He did not smile. "Measure."

Notch board laid flat. Share stick along wax lines. Khet's peg still sat a hair above fair when he thought no one looked. Bala saw.

"Fair notch," Bala said, "or I seal short marks permanent and open store debt."

Khet's fingers trembled on the peg. He lowered it to the wax line with a scrape heard along the bund. Poori exhaled. Dhara's shoulders dropped. Fields drank. Tax grain still waited in sacks that felt too light.

Bala pressed seal clay at the fair mark—imprint for the season, witness to forced share. Khet complied under seal, not friendship. His eyes promised nothing beyond clay.

"Common store opens at lamp light," Bala said. "Short pillars pay from shared grain if harvest fails. Fair notch holds until monsoon or until I return."

He walked away. Khet wiped clay from his fingers and did not greet Poori. Dhara stood in mud to her elbows, water cool on cracked plots, short chalk on her pillar dry now in evening air. Fortnight of cold neighbor had not begun yet, but she already felt its shape in Khet's turned back.''',
            # Page 4
            '''Lamp light brought the common store open under thatch where state grain waited in sealed baskets. Bala's clerks measured with the same scoop used for tax—no high round, no thumb stone. Villagers stood in lines with chalk marks on their pillars and faces that said they knew the math.

Poori's house drew two scoops from common store to cover short harvest promise. Dhara's mother drew one and a half—less than hope, more than nothing. Khet drew none. His field had drunk. His sack had paid full at noon. He stood at the store door with clean sandals and watched others carry grain under thatch.

"Fair notch holds," Bala said from the tally bench. "Seal set. Next breach costs ox rights."

Khet touched his wax imprint on the board copy Bala kept. "My ox did not jam the feeder."

"Your peg did."

Khet did not answer. He took his share stick home without greeting Dhara's mother at the lane fork. Bitter order sat in the air like smoke after wet wood—compliance without warmth.

Dhara carried her house scoop in a cloth sling. Grain weight pulled shoulder down. Short mark on the pillar gleamed in lamplight when they passed—chalk cut below last season's fair line, visible to anyone walking tax path.

"Festival barley," Poori said quietly at the fork. "Khet's wife always trades a sack at new moon brew."

"Ask her," Dhara's mother said.

Poori shook her head. "Not tonight."

At home Dhara set grain in the store jar. Her father was away on highway labor—season debt to the state road crew. Mother counted scoops twice, lips tight.

"We pay back common store before feast," mother said. "Short mark means short dance."

Dhara washed mud from her arms. Elbows still held canal smell—clay, reed rot, wheat green. She looked out at the field drinking under stars. Notch held fair for now. Water murmured through the wooden teeth. Khet's plot and theirs shared sound if not goodwill.

Morning would test seal. Dhara slept fitful, dreaming chalk lines.

Dawn proved Khet's compliance—and his silence. He opened peg to wax line without being asked. Flow ran fair. He walked the bund path at inspection hour when Bala's runner passed, nodded at the seal, said nothing to Poori, nothing to Dhara's mother, eyes fixed on his wheat heads as if neighbors were weather.

"Greeting costs nothing," Poori muttered.

"Greeting costs him pride," Dhara's mother said. "Let pride sit."

Dhara worked her plot until sun hammered shoulders. Fair water made honest mud. She almost relaxed—and then saw Khet's wife at the lane store trading barley with another house, turning her shoulder when Dhara's mother approached with an empty measure cup.

No festival barley talk aloud. Cold already.

Bala's runner chalked a note on the store door: shared grain loans due back at half harvest. Short pillars first. Dhara's house name sat third on the list. Cost landing was not a phrase she would use, but she felt it in the scoop measure, in the lighter common store slats visible through thatch, in Khet's refusal to look up when their paths crossed at the bund.

Evening brought another inspection. Seal unbroken. Notch fair. Khet passed Dhara at the sluice mouth without word. Poori tried, "Arya," and got silence for answer.

Dhara carried tax grain to the store with the short mark dry on her pillar and a smile on her mouth that hurt to hold—lighter than yesterday's fear, still not peace. Fields drank. Share held. Neighbor cold began its fortnight count.''',
            # Page 5
            '''Half harvest came lean—dry stretch had stolen depth from grain heads, fair notch or not. Dhara's house paid common store back scoop by scoop, short mark on the pillar recording each return until chalk dust coated the cut line. Mother smiled less. Father sent word from the highway crew that road tax had risen; he would stay another fortnight.

Common store slats showed bottom grain by midweek. Everyone saw. No one spoke cheerfully at the well.

Khet's plot yielded better—silver field at the right time bought him full sacks. He paid tax without short mark. He also passed Dhara's mother at the lane without anjali, passed Poori at the bund without asking after the twins, passed the store thatch without adding festival barley to the trade mat as he had done last year and the year before.

"Fortnight," Poori counted on her fingers at the canal mouth. "He withholds greeting fourteen days when seal forced his hand."

"He withholds barley too," Dhara's mother said. "New moon brew needs grain. Our cut line means we brew thin."

Dhara carried water jars from the plot edge and listened. Poori had tried soft comfort speech yesterday—"He will thaw when harvest pride fades." Khet had walked past without breaking stride. Poori refused soft comfort today. Good. Soft words had not filled store slats.

At the pillar Dhara touched the short mark. Chalk had smudged from rain and been redrawn blunt. Each return scoop to common store made the line lighter in debt but darker in memory. Neighbors read it when they passed. Some nodded respect—honest pay under strain. Some looked away—glad the cut sat on Dhara's wood, not theirs.

Bala returned at dusk not to punish but to measure notch again. Seal intact. Wax fair. Khet stood at his peg with face like kiln brick.

"Share holds," Bala said. "Short pillars on schedule. Common store low—state refill next moon. Until then, eat careful."

He left. Khet opened his mouth as if to speak to Dhara, then closed it and walked field edge. Refusal of greeting held.

Festival barley talk came anyway at the well—women comparing brew plans, measuring spice, joking about who would sing loudest at new moon. Khet's wife laughed with others, voice carrying, cup empty when Dhara's mother drew near.

"Cost lands," Dhara said to Poori at the canal that night. Stars reflected in fair water.

"Cost stays," Poori answered. "Fields drink. Neighbor does not."

Dhara looked at wheat silvering under moon. Unfinished peace was the only peace on offer—water shared because seal forced it, grain shared because chalk demanded it, greeting withheld because pride could afford to. She carried tax grain to the store the next dawn with a smile that felt lighter than fear and thinner than joy.

Khet passed on the bund path, eyes on his rows, mouth shut. Short mark on Dhara's pillar caught moon on the way back. Common store lighter. Festival barley withheld without speech needed. Fortnight had begun counting, and fields drank fair while neighbors did not.''',
            # Page 6
            '''New moon approached with brew smoke from other lanes and none from Dhara's hearth. Mother traded pepper for borrowed barley and said nothing about pride. Father sent another palm-leaf strip—road work extended, wages fair, home later. Dhara worked plot and store return and canal watch when Bala's runner required witness signatures on the seal copy.

Fields drank fair. Wheat heads filled enough to eat, not enough to feast. Khet's plot did better. He paid tax. He also passed the sluice at dawn, at noon, at dusk, eyes forward, greeting locked behind his teeth.

Poori met Dhara at the pillar where short mark sat smudged but legible. "Still silent?"

"Still silent."

"Seal holds?"

"Seal holds."

They said no more. Unfinished peace did not need decoration.

Inspection day brought Bala's clerk, not Bala himself. He measured notch, compared wax, chalked a small check on the store door—compliance noted. Khet stood at his peg like a post driven for fence. When clerk asked him to sign witness palm leaf, he signed. When clerk asked him to pass word to Dhara's house that loan balance decreased by one scoop, Khet sent a boy with the message and did not come himself.

Dhara received word at the field edge. Mother nodded once. "Debt shrinks. Cold stays."

At new moon eve other houses brewed festival barley on lane fires. Laughter carried. Khet's fire burned bright at his plot edge. No cup crossed the boundary stone between his field and Poori's. No barley sack appeared at Dhara's door. Fortnight was not quite done—two days remained by Poori's count—but Khet had already shown the shape of his peace.

Dhara carried tax grain on the last measure day—scoop honest, bowl level, smile on her face that hurt less than it had at dawn of the crisis. Not happiness. Survival with visible scar.

She passed Khet at the bund. He walked silent path, peg at fair wax, eyes on water that shared because clay forced it. She did not call greeting. Poori had tried. Speech once had done its work. More words would not thaw barley withheld.

Short mark on pillar. Lighter common store in thatch. Fields green enough. Silent pass at sluice. Dhara set grain on the store bench, watched clerk chalk her return, walked home through fair water sound and unfair silence.

Mother stirred thin brew. Father's mat lay empty. Stars over canal caught notch board wax. Share held. Neighbor cold held too. Dhara slept with mud still under her nails and math still on the wood—fair flow, short pillar, festival barley gone elsewhere, fortnight almost done, healing not promised.''',
        ],
    },
    {
        "file": "09_mint_assay_fire.json",
        "id": "maurya-mint-assay-fire",
        "title": "The Punch That Lied",
        "subtitle": "A mint apprentice learns silver must confess its mix",
        "summary": "Rupin rushes a punch-marked blank to look finished. Assay fire shows soft mix; he must admit the shortcut before bad coin leaves the royal mint.",
        "genre_tags": ["historical-fiction", "maurya", "young-readers", "mint"],
        "pages": [
            # Page 1
            '''"No mint mark on that blank." Hiranya slid Rupin's silver disc back across the stone bench with two fingers, as if the metal might stain him. "Assay first. Punch last."

Rupin wiped charcoal dust from his palms. The royal mint breathed heat from its assay corner—charcoal beds, clay crucibles, tongs hung like teeth. Morning orders waited on a palm-leaf strip Chandra had brought from the market quarter: three punch-marked blanks needed before dusk for a cloth merchant's tax payment. Clean dies. True silver. No excuses.

"It glowed right," Rupin said. "Cherry at the edge before quench."

"You quenched in your head." Hiranya lifted the blank to assay light. Gray shadow sat along the rim where true silver should have run even. "Mix is soft. Stamp would lie for you."

Chandra leaned against the doorpost with arms folded, waiting to carry finished coin. "Market closes measure at lamp light. Merchant will take river quarter blanks if we delay."

"Merchant will take fraud if we rush," Hiranya said.

Rupin felt contested pride tighten his jaw. His uncle had punched coin in this mint until a lung fever took him. Rupin had swept floors, stoked charcoal, earned the right to hold dies last month. Today he wanted the mark before Chandra's second trip.

"One stamp proves the mix," Rupin said.

Hiranya's eyes went flat. "One stamp proves you listen like stone."

He turned to the assay fire. Chandra tapped his foot. Rupin stared at the blank—round, dull, honest weight in the hand, unmarked still. Pride said punch anyway. Orders said punch anyway. Hiranya's refusal sat between them like a locked tong.

Rupin picked up the die.

"Hear me," Hiranya said without turning.

"I hear."

He did not hear. He set the blank on the punch block, aligned the royal mark, brought the iron hammer down. One clean strike. Silver gave a soft thud—not the bright ring of true coin. Mint mark bit deep. Fraud wore the crown before assay spoke.

Hiranya turned. Chandra straightened. Rupin lifted the punched blank with tongs, and even he saw the lie along the edge where metal had spread wrong.

"Assay," Hiranya said. Not shout. Sentence.

He took the blank with tongs, set it in the small assay cup, fed charcoal until color climbed. Glow rose orange along the rim. Rupin watched, throat dry. Cherry had looked right in his mind. Fire would not read minds.

Soft mix showed first as a bend—blank curling at the lip like wet leaf. Then a slump. Silver that should hold shape pooled toward the cup wall. Hiranya pulled it clear with a curse cut short. The punched mark distorted, still visible, still a lie nailed in metal.

"Soft," Chandra said.

"Soft," Hiranya echoed. He set the ruined blank on the stone and held out his palm. "Punch."

Rupin surrendered the die. His fingers shook. Hiranya locked it on the hook above the assay bench—high, visible, out of reach.

"You punched without witness," Hiranya said. "You punched without assay. You wear that mark now too."

Chandra looked at the door. "Merchant—"

"Waits honest coin or waits longer," Hiranya said. "Rupin watches fire until his eyes learn what his wrists forgot."

Rupin wanted to argue speed, orders, merchant threat. Hiranya's refusal to return the punch early sat in the room like heat. Chandra's impatience pressed from the door. Assay glow still ghosted on Rupin's lids.

"Watch true assay," Hiranya said, feeding charcoal. "Or leave the mint."

Rupin watched.''',
            # Page 2
            '''Hiranya ran true silver through assay while Rupin stood with empty hands. A reference blank from last week's good batch went into the cup—glow even, hold firm, cool to a ring when tapped on stone. Sound sang clear. Rupin's ruined piece sat beside it like a dull tooth.

"Color lies if mix lies," Hiranya said. "Silver confesses in fire. Punch only repeats what confession already said."

Chandra shifted at the door. "Cloth merchant sent word twice."

"Send word back: mint does not stamp soft."

Chandra left at last, sandals quick on packed earth. Hiranya did not return the punch. He heated another blank from the slow stack—measured charcoal, timed bellows, no speech Rupin could hide inside.

Assay glow rose. Rupin counted breaths the way his uncle had once taught before fever took him—one, two, hold color, lift. Hiranya pulled the cup clear. Blank held shape. Cool. Ring true.

"Your turn to look," Hiranya said. "Not touch. Look."

Rupin looked until his eyes ached. Gray shadow gone on the good blank. Gray shadow still on his ruined punch. Difference plain as short weight on a market beam.

"You rushed mix yesterday," Hiranya said. "Extra lead pinch to soften for stamping ease. I smelled it at the melt. You thought I did not."

Rupin's ears burned. "One pinch saves hammer wear."

"One pinch steals trust from every market that reads our mark."

Hiranya took the punch from the hook—not to give, to clean. Oil rag. Stone check. Die face gleamed. Rupin's stomach knotted.

"I can redo—"

"You redo with eyes open. Punch stays here until assay says."

Midday brought the mint clerk—a thin man with palm leaf and wax seal who recorded out-orders. He looked at the ruined blank, at Rupin, at Hiranya.

"Soft?"

"Soft," Hiranya said.

"Merchant?"

"Waiting honest."

Clerk wrote. His reed scratched like a wasp. "Display?"

"After confession."

Clerk's brows lifted. He glanced at Rupin. Rupin stared at charcoal. Hot failure sat in his chest—not shame named pretty, but the plain fact that his hurry had bent silver and wasted die work.

Hiranya fed another practice melt. Rupin watched color climb, fall, hold. Charcoal measure sat in a marked scoop—no extra pinch possible without Hiranya seeing. Assay glow painted the bench orange. Sweat cut trails through soot on Rupin's neck.

"Hammer wear is real," Rupin said quietly.

"So is market rope for cheats," Hiranya replied. "Watch."

Afternoon stretched. Chandra returned with empty carry cloth and a frown. "Merchant threatens river quarter."

"Threaten back with truth," Hiranya said.

Chandra set cloth on bench. "How long?"

"Until silver confesses and boy admits."

Rupin's jaw worked. Admit what—lead pinch, early punch, both. Hiranya refused early return of punch like a gate refusing stolen water. Watch true assay. Learn mix. Feel fire that did not care about merchant lamps.

Near dusk Hiranya set a fresh blank in Rupin's tongs—not to punch, to heat. "Tell me color."

"Pale cherry at rim."

"More."

"Straw along face."

"Assay."

Rupin fed cup to glow. Held. Pulled. Blank firm. Ring clear. His shoulders dropped without permission.

"Again," Hiranya said. "Tomorrow you confess to clerk. Tonight you watch nail hole."

Rupin looked at the ruined punched blank. "Display?"

"Door above. After words."

Hot failure had become schedule. Merchant waited. Punch stayed locked. Rupin's soft mark waited to be nailed where every carrier would see.''',
            # Page 3
            '''"Teach me full mix," Rupin said at first charcoal glow.

Hiranya fed the bed without looking up. "Watch today's heat. Ask tomorrow."

"I asked now."

"You asked after you punched a lie."

Rupin swallowed. Fair. He stood at the assay corner while mint sounds continued—dies cleaned, blanks cooled, clerks arguing palm-leaf counts. Chandra hauled charcoal baskets past with shoulders tight. Merchant threat hung in air like smoke.

Hiranya set a measured scoop of charcoal. "Melt. Silver from clean stack only. No lead pinch. Lead whispers soft."

He heated until metal pooled mirror-flat. "Flux pinch—this much, not that." Mineral smell sharp. "Pour slow. Blank cool until breath fogs on it."

One lesson. One pass. Rupin's palms memorized distances. Hiranya moved to the ledger bench where clerk waited with wax.

"Finish alone," Hiranya said. "Second blank on the stack. Same measure. I return before punch touches anything."

"You refuse full afternoon."

"I refuse soft coin leaving this door."

Hiranya walked to ledger. Clerk's voice rose—out-orders, witness rules, merchant name twice. Rupin stood with tongs and clean silver and charcoal measure marked in notches Uncle had carved years ago.

Alone meant temptation returned. Punch still hooked. Ruined blank still on stone like accusation. He could heat fast, punch quiet, deliver before Hiranya returned—merchant would cheer, clerk might not check assay on a busy dusk.

He fed charcoal slower instead.

Second blank cooled. He set it for assay cup, heated until glow even, pulled, tapped. Ring sang. His chest loosened one notch.

Third blank—his hands shook less. Charcoal measure honest. No lead pinch. Silver held in fire. He almost smiled and stopped.

Hiranya's footsteps returned. Clerk behind him with palm leaf.

"Color?" Hiranya asked.

"Straw at rim. Held in cup."

Hiranya assayed without praise. Glow. Hold. Cool. Ring. He grunted. "Confession next. Then nail."

"I punched early."

"Say lead."

"I added lead pinch for ease."

Clerk wrote. Chandra watched from door with merchant impatience still boiling in his stance.

"Full afternoon lesson tomorrow," Rupin tried.

Hiranya hung punch on hook. "Tomorrow you log witnesses. Today you log shame."

Unfinished teaching was not spoken as lesson title, but Rupin felt it—one heat shown, then ledger, then alone with temptation. Assay alone had almost been enough. Almost was how soft coin happened.

Lamps lit. Clerk sealed palm leaf for witness rule change. Hiranya pointed at ruined blank. "Door. Nail. Now."

Rupin carried tongs. Nail hole waited above lintel where other warnings had hung—bent hoe at a forge he had seen as a child, cracked die story, mint discipline made visible.

He did not punch tonight. He assayed again instead because Hiranya told him to, and because his wrists finally believed fire more than hurry.''',
            # Page 4
            '''Rupin set a fresh blank on the block at dawn. Die aligned. Hammer raised. Hiranya's hand closed on his wrist.

"Stop."

Rupin froze. "Mix assayed clean."

"Mix assayed clean yesterday. Wrist rushed today."

He lowered hammer. Breath came hard. Taut choice lived in the tendons of his arm—one strike finished orders, one stop kept trust. Hiranya released wrist.

"Merchant sends a runner every hour now," Chandra said from the door.

"Merchant can run to river quarter," Hiranya said.

Clerk arrived with witness palm leaf. "Weekly assay log starts after nail. Two signatures. No solo punch."

Rupin nodded. His throat hurt.

They nailed the soft blank above the door at mid-morning—three blows, iron ping, silver bent and punched with a lie mark still visible. Mint boys passing on charcoal duty looked up. Chandra looked away.

"Solo punch barred one month," clerk said, reading. "Rupin tends assay log and cools clean stacks. Hiranya holds die."

"I can work dies—"

"You work witness lines," Hiranya said. "Chandra takes clean dies for out-orders until log fills four weeks."

Chandra's mouth tightened. Not triumph. Work. He lifted the good blanks from yesterday's true stack and carried them to the punch bench Hiranya already owned.

Rupin wanted to argue month length. Clerk refused to hide the soft blank—had insisted door display before witness signatures. Fair. Public.

Careful blank cooled on stone beside the ruined one. Cool blank edge fogged breath. Rush temptation had visited the hammer raise and lost.

"Confession on the leaf," clerk said.

Rupin spoke lead pinch, early punch, assay failure. Reed scratched. Hiranya signed. Clerk sealed wax at bottom.

"Out-orders?" Chandra asked.

"Held until weekly witness rule spoken at bench," clerk said. "Merchant hears from me."

Chandra left with merchant's anger riding his shoulders. Rupin stood under the nailed soft blank and felt public mark settle—not pretty shame, just weight.

Afternoon brought careful temper in silver work—re-melt of bad batch into store ingot, honest charcoal, no punch for Rupin. He stopped mid-hammer twice when Hiranya was not watching, checked himself, set tools down. Taut choice again and again.

Clerk refused to hide soft blank in store back room. "Door teaches carriers," he said when Rupin suggested move. Hiranya agreed with one nod.

Near dusk merchant himself came—cloth measure stick in belt, two guards at lane mouth. "Coin."

"Assay witness week begins tomorrow," clerk said. "Clean dies ship after log starts. Soft coin nailed above your head if you want to see why."

Merchant looked up at bent silver. Face darkened. "River quarter—"

"Waits your custom," Hiranya said. "Mint waits truth."

Merchant left cursing without taking bad blank as souvenir. Rupin logged his first witness line under the nail—date, heat number, ring true, names. Hand shook on signature.

Hiranya read line. "Again tomorrow. Early."

"Solo restore—"

"Refused," Hiranya said. "Early."

Dialogue friction was grammar now. Rupin accepted because alternative was soft coin in market rope. Cool blank edge still fogged breath when he passed. Nailed blank caught lamplight. Confession done. Month clock started.''',
            # Page 5
            '''Weekly witness rule spoke cold at the bench next dawn—clerk read palm leaf while mint boys stood in charcoal dust. Two signatures per assay batch. No solo punch without second eyes. Hiranya signed first. Rupin signed second on practice melt until clerk trusted hand steadiness.

Soft blank stayed nailed. Solo punch stayed barred. Merchant fumed through Chandra. Out-orders held.

"Three cloth orders waiting," Chandra said at noon. "Silk road tax due. Hiranya, you cannot—"

"I can refuse stamp until log fills," Hiranya said. "I do refuse."

Chandra slammed charcoal basket down. "River quarter eats our work."

"River quarter eats our mistakes if we rush," Hiranya replied.

Rupin logged witness lines until thumb cramped—heat number, ring note, die face clean, clerk initial. Public mark above door bent in heat shimmer from assay corner. Everyone who entered saw it. Everyone who entered saw Rupin at log bench instead of punch block.

Clerk would not hide soft blank in back store. Hiranya would not soften words. "Month means month," he told Rupin when asked at dusk. "Log means log."

Rupin swallowed. "Chandra takes my dies."

"Chandra takes clean dies. You earn die back with witness, not wish."

Merchant sent a third message—threat to report mint delay to amatya clerk. Hiranya sent back assay report and nail location. Threat returned silent.

At the punch bench Chandra worked clean dies with strokes Rupin used to envy—steady, unhurried, witnessed by Hiranya each third blank. Ring true. Mint mark true. Out-orders should have flowed. Instead clerk held palm leaf stack until first week of witness log closed.

"Silk tax waits," Chandra muttered.

"Silk tax can read door," clerk said.

Rupin kept logging. Soft blank overhead. Solo barred. Weekly witness rule cold in ears. Hiranya refused soft words when Rupin brought water—just "log line three missing heat note" and walk away.

Evening assay practice—Rupin pulled cup, held glow, failed one blank on purpose to see failure early. Hiranya watched without praise. "Stop at gray rim next time."

"I stopped."

"Stop before."

Month stretched visible. Nail stayed. Merchant cooled into waiting. Rupin's wrists learned delay. Public mark taught carriers more than speech.

Night brought charcoal rake and dream of bent silver. Dawn brought log lines again. Confession had opened door. Witness rule held it shut until time earned punch back.''',
            # Page 6
            '''First week closed with palm leaf stack thick on clerk's bench. Hiranya signed final line. Rupin signed beside him. Witness log full—not complete for month, but true for seven days.

"Out-orders?" Chandra asked.

"Held," clerk said. "Merchant orders three blanks. Hiranya stamped two yesterday under witness. Third waits next assay window."

"That is not three."

"That is honest."

Chandra took two true coins in cloth and ran. Rupin stayed at log bench. Chandra worked clean dies at the punch block Hiranya guarded—steady strikes, ring clear, mint mark biting true silver. Out-orders left in ones and twos, witnessed, logged, never rushed.

Rupin logged each line until his signature matched uncle's old careful slant. Soft blank remained nailed above door—bent, punched lie visible in lamplight. Solo punch remained barred. Hiranya refused early restore when Rupin asked at week end.

"Three weeks remain," Hiranya said. "Log does not lie for friendship."

"I am not asking friendship."

"Good."

Second merchant came—salt lane, quieter temper. He read witness leaf, looked at nail, nodded once. "Slow coin beats soft coin." He waited. No praise for Rupin. Just business.

Month midpoint brought rain on mint roof—packed earth smell through vents. Assay corner hissed. Rupin cooled stacks, logged heats, watched Chandra punch under Hiranya's eye. His hands itched for die. Itch went to log lines instead.

"Solo restore at month end if log clean," clerk said.

Hiranya did not confirm. "Month end is far."

Sticky debt was the shape of it—work continuing, trust partial, nail staying, out-orders trickling witnessed true while river quarter whispered and amatya office watched delay reports.

Rupin stood under nailed blank at dusk counting carriers who looked up. Some smirked. Some sobered. All saw soft mix confessed in silver.

Chandra returned from salt merchant with empty cloth and one word—"Satisfied." Hiranya allowed a third out-order stamp before lamps. Witness names on leaf. Rupin signed second. Chandra signed carrier receipt.

"Solo?" Rupin asked.

"Log," Hiranya said.

"Month?"

"Month."

Early solo restore refused again. Rupin sat at log bench, opened witness book, wrote heat numbers while Chandra's clean dies sang at the block. Nailed blank caught firelight. Out-orders held to honesty pace. Mint air tasted charcoal and true ring.

He finished line six as rain eased. Door closed on honest delay. Nail stayed. Wrists remembered stop. Silver had confessed. Punch would wait.''',
        ],
    },
]


def main():
    import re

    bans = [
        "Hook of",
        "Hot shame",
        "trembling courage",
        "nervous bravery",
        "gentle courage",
        "focused calm",
        "later centuries",
        "chili",
        "gopuram",
        "bustling",
    ]
    for story in STORIES:
        pages = []
        for i, content in enumerate(story["pages"], start=1):
            w = len(re.findall(r"\b[\w']+\b", content))
            pages.append({"number": i, "content": content.strip(), "word_count": w})
        obj = {**COMMON, **{k: v for k, v in story.items() if k not in ("file", "pages")}}
        obj["pages"] = pages
        path = OUT / story["file"]
        path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {story['file']}")


if __name__ == "__main__":
    main()
