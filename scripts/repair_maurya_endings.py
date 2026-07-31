#!/usr/bin/env python3
"""Replace padded Maurya closing tails with concise INDEX-faithful endings."""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STORIES = ROOT / "data" / "agent_stories" / "maurya"


TAILS = {
    "01_edict_chisel.json": """Dhanu returned while Sumana was setting the eighth line. He tested it with one fingernail, then pointed to the two empty spaces on the slab.

"The rice bell rang," Sumana said.

"Stone did not hear it."

Sumana reset the chisel. Across the yard, Kala stretched a chalk cord over the next roadside face. The sight still pinched, but Sumana kept his eyes on the small shadow beneath his own iron point. His ninth stroke rang bright. The tenth began too steep; he stopped, flattened it, and started again.

By the time he wrapped the chisel, the food pots were cold. His name remained on the slow-slab board. Kala still had tomorrow's public face. Yet the ten grooves under Sumana's hand sat straight enough to catch the last lamp flame without bending it.""",
    "02_punch_mark_scale.json": """Before Vasu lowered the awning, a woman brought a single punch-marked coin for barley. Padma checked the stone, steadied the pans, and waited until the beam stopped trembling. The woman watched her hands rather than her face.

"True?" Vasu asked.

"True."

He entered the sale and tied the festival pouch shut. Two coins were still missing from Padma's share. Across the lane, Gopa passed the sealed tally post and chose another turning. Nobody called after him.

Padma covered the weights and left the beam hanging level. She would uncover it before sunrise, while the jujube seller's children still slept. As the lamps went out one by one, the empty pans moved in the night breeze, dipping and returning to balance without a thumb to guide them.""",
    "03_elephant_capital.json": """At the grit shelf, Megha counted tomorrow's jars into two rows and found one cracked at the lip. He moved it aside before Bhima could ask. The mason noticed, but his gaze passed on to the rope crew.

Above them, the elephant capital caught the last copper light. The clouded patch remained faintly visible near the ear, a pale memory inside an otherwise even sheen.

"Next raising?" Megha asked.

Bhima lifted a sound jar and placed it on Megha's yoke. "You carry for it."

That was all. Kala and the face-polishers covered their cloths while Megha bent under the jars. His name remained on the grit-boy slate, and Bhima had offered no word to the foreman. Megha walked beneath the finished pillar, hearing the handles knock softly against the clay.""",
    "04_sealed_leaf_courier.json": """The next morning, the glory boys splashed through the gate before sunrise. Viraj heard their badges tap against their chests while he sharpened a stylus at the copy desk.

Chanak laid a fresh route strip beside his hand. One fork bore a new warning mark where Senaka's false stamp had been reported.

"Copy six," Chanak said.

Viraj touched the empty threads on his tunic, then began. Ford post. Mid-post. Witness mark. Delivery slot. He wrote each sign slowly enough that another runner could trust it in rain.

Outside, the last of the sprint line vanished among the wet trees. Viraj did not follow. His delivered strip hung above him, ugly with honest stamps, while the unmarked space on his chest rubbed against the desk edge every time he leaned forward.""",
    "05_ganges_toll_rope.json": """On the fourteenth night, Jalini finished the coil check before the ferry horn. Nadi compared the knots with the permit board and handed her a dry cloth. The watch mark beside their family name remained.

Ugra's men carried the gate ladder past without greeting. In the locked tally box lay the short rope Jalini had dragged from the water, its false knot stiff with river grit. It would stay there for the next inspection.

Jalini wiped her palms and climbed onto the moored barge. Their ferry right still held, but every sack would be watched on the next run, and she would return to the dark pier after unloading.

The hull shifted against the posts. She felt the true rope take the strain, knot by knot, before the water gate horn sounded across the mist.

Nadi remained on the pier with the permit board. As Jalini's barge moved away, he turned the watch strip toward the next arriving ferry instead of taking down her family's mark.""",
    "06_stable_shade_water.json": """The younger elephant drank beneath the moved shade cloth, first in cautious mouthfuls and then in one long pull. Hastin waited beside the trough until its trunk lifted.

Danta made another mark on the water board. He did not erase Hastin's extra jars.

"First rain?" Hastin asked.

"Ask after the ground cools," Danta said.

Kapi passed with the night feed and kept his eyes on the basket. Devaki had left rice on Hastin's mat, but the yoke was already back on its peg for the first horn. Its leather straps had dried in the shape of his shoulders.

Gaja rumbled from the shaded pen. Hastin lifted the empty jars for one final tank run, and the stable giant answered with the slow splash of water taken without fear.""",
    "07_alms_bowl_count.json": """Before dawn, Bodhi hung the last scraped bowl on the rack. Its repaired rim caught against his thumbnail, so he took it down and worked the rough place once more.

Tissa passed with the alms line forming behind him. "Rear place," he said.

Bodhi washed the sand from his bleeding thumb and joined the end. The kitchen novice led; Tissa walked second. Soma inspected the bowls at the threshold and moved on without changing the fortnight notice.

In the first lane, a householder reached for Bodhi's light bowl with a generous ladle. Bodhi covered the rim before it could overflow.

"Enough, amba. The next house must also give."

He left with less rice than she had offered. Behind him, the stupa ropes creaked in the morning wind, and the empty space in his bowl stayed light all the way to the next door.""",
    "08_canal_notch_tax.json": """At the final inspection, the clerk pressed a fresh seal beside the fair notch. Khet signed the witness leaf without looking at Dhara and walked back along the upper bund.

That evening his festival fire burned bright across the boundary stone. No cup came to Dhara's house. Her mother stirred their thin barley with pepper borrowed from Poori, while the short tax mark remained on the house pillar.

Dhara went once more to the sluice. Water touched every wooden tooth and ran toward the lower plots in an even sheet. Khet stood on the parallel path, close enough to hear but too proud to speak.

She did not call to him. She set the share peg, wiped mud from the wax seal, and followed the sound of water home through fields that would now survive the dry week.""",
    "09_mint_assay_fire.json": """At dusk Hiranya locked the dies and left Rupin at the witness bench. The crooked blank remained nailed beside the door, bending the last strip of light.

Chandra carried two tested coins to the salt merchant. A third waited in the assay tray until the next clerk signed the heat line. Orders moved again, but only at the pace of names entered in the book.

Rupin asked once about returning to the punch block.

"Month first," Hiranya said. "Read line seven."

Rupin found the missing witness mark and copied the assay again. Beyond the wall, buyers complained about delay; inside, the bellows settled into their night wheeze. He wrote until the doorway darkened and the nailed blank became a black curve against the cooling fire.""",
    "10_highway_toll_salt.json": """At the next post, the clerk read every stamp and left the faded late-mark on the cart rim. Yudha accepted the strip without bargaining.

"Rear again," he told Sarath.

The lead boys began the second road verse as the oxen moved. Dev carried Sarath's old place on the singing bench. Salt grit worked under Sarath's nails while he walked behind the last wheel, checking ruts before the cart entered them.

At noon the caravan passed a dry side lane much like Pana's shortcut. No one turned. The stamped road bent farther east through heat and dust.

Sarath pressed one thumb against the pale chalk curve on the rim, then let the cart pull ahead. The song reached him a line late, carried backward by the bells.""",
    "11_palace_jar_crack.json": """Before dawn, Mridu walked the new dozen and tapped each belly. Twelve clear notes answered. The cracked jar had already been ground into grog; its pale grains waited in tomorrow's clay.

Potaka's fee cut still hung on the gate. He had reopened the order for one dozen, not two, and Girid's shed would bid for the rest. Jvala read the leaf and returned to her wheel.

"Will the full order come back?" Mridu asked.

"Fire first," Jvala said.

Mridu sat beside the kiln until the watch horn. Across the moat, palace drums shook the dark while her own supper cooled untouched. She added one piece of charcoal, recorded the change, and listened as the jars inside answered the heat with small, settling clicks.""",
    "12_forest_timber_edict.json": """At the month review, the headman checked the tally stick and passed it to the next holder. Vanaja's palm felt strangely empty without the worn sal wood.

"Stick true?" her brother asked.

"True."

Vriksha stood across the circle. He had completed the extra haul, but he still would not share his hearth or meet her at the well. When Vanaja asked whether she might bring grain, he shook his head once.

She took the animal path home. New deer prints crossed the mud where timber teams had slowed for nesting ground, and bird calls had returned to branches left standing under the edict. Behind her, her uncle's fire sounded loud with company. Ahead, their own pot held thin porridge. Vanaja walked between the two with sap still caught beneath her nails.""",
    "13_crossroads_crier.json": """The following dawn, Prakash climbed the crier's stool with the worn clay copy wrapped beneath his arm. Deva's easier noon staff rested against the wall, beyond reach.

Prakash cried the beast-shade clause, the road duty, and the bribe fine without softening Lipi's cousin lane. His tip jar remained almost empty.

Near the third marker, an ox driver pulled his animal into compulsory shade. The man did not know Prakash's name. He only heard the rule and obeyed it.

Ghosa corrected one swallowed syllable after the crowd had gone, then handed Prakash the next tablet for grain measures.

At noon Deva took the busy stool and collected six bits. Prakash returned the worn copy to its shelf and saved his voice for another gray morning.""",
    "14_iron_hoe_temper.json": """Senap returned with an order for one plowshare, not the three he had once promised. He set the stick beside the bent hoe nailed at the forge door.

"Highway forge keeps the other work," he said. "For now."

Lohara accepted the single line and kept the guild stamp in his pocket. Tamrak would pump the bellows and call the heat colors; he would not quench alone.

That evening, a boy at the well saw Tamrak and chose the far jar. Tamrak carried the water back without answering. At the forge he oiled the bent hoe so rust could not soften its warning.

When the metal in Lohara's tongs reached blood-red, Tamrak counted each breath aloud. Lohara waited for the final number before lowering the iron toward the trough.""",
    "15_sandal_stupa_offer.json": """At fortnight's end, Kesin moved Nalika from the sun stone to carry duty. Sugandha kept the shaded porch.

"Not back to grinding?" Nalika asked.

"Cups and brick tallies," Kesin said. "The porch is still hers."

Nalika carried six level measures to the altar. The smoke rose thin and clean, without the heavy sweetness the steward had tried to buy. Her tip jar remained empty.

A novice asked Piyadasa why the offering was so slight. He held up the level cup. "Because each name receives the same measure."

When the courtyard emptied, Nalika ground one practice cup for her own wrist. Across from her, Sugandha rested the pestle in the porch shade. Nalika washed the cup, lifted the carrying tray, and stepped back into the sun.""",
    "16_moat_gate_watch.json": """The first merchant hull of the morning entered the channel under a low horn. Rekhan threw the repaired latch; it seated with one clean click.

Kush watched the barge pass without striking the gate. His name still stood in the wet-rope column, and Dvara had rolled away the roster without granting him the easy night shift.

At the next horn, Kush checked the damp coil before Rekhan could make a joke.

"Wet," he said. "Not rotten."

Dvara entered both words on the strip. Rekhan took the throw arm in silence.

Sunlight reached the top of Pataliputra's wooden rampart while Kush lowered another cold rope into place. Night boys slept beyond the platform. The repaired iron held above him, and the river kept sending hulls toward the gate.""",
    "17_barge_weigh_bowl.json": """At last horn, Shyam asked once more about the dry seat.

Tula rolled the review strip. "Not yet. The meeting records it."

Nauka's final millet sack came under the lamp. Shyam leveled the bowl, waited for the beam, and scratched the same weight the store clerk had written. No fruit appeared from the captain's pouch.

Under the thatch, Prasat split a jujube and flicked the pit into the river. This time it was habit rather than mockery. Shyam watched the current take it.

Spray soaked the edge of his barley cake as another barge horn sounded downstream. He set the bowl beneath the chute, thumb against its worn notch. The dry bench stayed above him, close enough to smell and still not his.""",
    "18_honey_weight_cheat.json": """At the thirtieth lamp, the clerk closed the watch strip. Mitra poured the final pot, and the honest beam settled level.

"Sleep now?" she asked.

Madhu covered the jars. "Two hours. Festival buyers come at first horn."

Their honey share remained thin; the almost-loss had eaten what might have sweetened the house feast. Across the lane, Lobha passed with his sealed beam and did not greet them. The law's month had ended before the market's coldness did.

Gangi left a sesame cake on the stall post. Mitra split it with her mother, then lay on the mat with wax smoke in her hair. When the horn sounded, she rose, set the first pot on the pan, and steadied the beam while children's festival songs faded into morning trade.""",
    "19_palace_beam_true.json": """Three horns before month-turn, Anta added a quarter mark beside Anika's delayed wage. It bought lamp oil, not the feast sweets she had missed.

The night roster still sent her to the peg bins. She sorted large pegs from split heads while the remade hall joint carried cloth, lamps, and the weight Anta had wanted hidden.

"Full wage?" she asked Sthapa.

"When the board says it."

He did not speak to the steward for her. Anika relit the store lamp from her own oil and finished the west bin. Outside, feast games scattered through the palace lanes.

Before locking the stairs, she pressed one palm against the sound beam. It gave no answer. On the wage board below, the incomplete chalk mark shone pale in the same lamplight.""",
    "20_sesame_press_share.json": """The council cleared Harita's pre-dawn roster after the review, but it could not return the festival oil already spent in other lamps. Tila remained at the lane mouth with his arms folded.

"Fair notch still," he said.

"Still fair," Harita answered.

He did not offer the shared cup or walk home with her. She covered the waxed measure stick and locked the press rope while the neighbors carried their jars away.

At home, one small lamp burned from the oil left to their house. Amba had set out barley and gone to sleep. Tila's cot was empty.

Before dawn Harita returned to the press. She uncovered the worn notch, fitted it beneath the beam, and opened the lane door to six waiting baskets and one more day of equal turns.""",
}


MIDDLE_PAGE_TAILS = {
    ("03_elephant_capital.json", 4): """Megha carried the wax map to the capital and marked the cloud's edge without touching it. Coarse grit first. Medium only after the grain opened. Fine cloth last, if the knuckle note stayed clear. The order looked simple in wax and difficult in the stone.

Bhima checked the braces, then returned to the base drum. He would not stay beside Megha or hold the cloth for him. Loha's measuring stick remained on the crib, and the raising ropes groaned through another practice lift beyond the yard wall.

Megha set three grit jars in a row beneath the ear. He waited until the rope drill ended and the trembling stone went still. Only then did he light the first lamp and unwrap the coarse cloth. The night repair began with no audience except the cloud his own hand had made.""",
    ("09_mint_assay_fire.json", 5): """At the end of the first week, the clerk counted the witness lines twice. Seven days were clean, but the rule named a month. Rupin's hand remained at the log bench.

The cloth merchant sent another complaint. Hiranya returned the assay record instead of an apology. Two tested coins left under Chandra's cloth; the third waited for its second signature.

Rupin watched Chandra raise the die. The strike rang true across the mint, and Rupin entered its heat number before the sound faded.

"Solo punch?" he asked when the lamps were lit.

Hiranya pointed to the nailed blank above the door. Rain had darkened the wood around it, but the silver bend remained easy to see.

"Three weeks," he said.

Rupin opened the next leaf and ruled a line for tomorrow's witnesses.""",
    ("14_iron_hoe_temper.json", 5): """By the seventh day, the witness stick carried a full row of notches. Tamrak had called every heat while Lohara held the tongs. The village still stopped beneath the bent hoe to ask what had happened.

Senap returned once, read the stick, and placed a single plowshare order on the bench. Two other orders remained with the highway forge.

"The week is complete," Tamrak said.

"The month is not," Lohara answered. He locked the trough gate and put the guild stamp back on its shelf.

At dusk Tamrak oiled the displayed hoe where rain had touched its shoulder. The blade creaked once above him as the door shifted. Beside it, the witness stick hung straight. One showed the rushed quench; the other showed seven days of waiting. Neither came down when the forge lamps were extinguished.""",
    ("18_honey_weight_cheat.json", 5): """On the twenty-ninth evening, the clerk compared Mitra's strip with the sealed beam and found every pot entered. One night remained.

Children raced past the lane mouth carrying clay lamps. Mitra heard their song while she warmed wax and set the next honey pot on the pan. Gangi left sesame oil for the cracks in her palms, then chased away two boys who had thrown husks at the stall.

Madhu counted the repayment coins. The missing weight had nearly been recovered, but their festival jar was still thin.

"Tomorrow ends the strip," Mitra said.

"The strip," Madhu agreed. She did not promise the lane would grow friendly with it.

Mitra poured until the beam settled, recorded pot twenty-nine, and hung the lamp low. Beyond the awning, the children's song moved toward another street.""",
}


TEXT_REPLACEMENTS = {
    "No softening. No restored margin. Truth logged, price cut, contract delayed—exactly as Jvala's cold nod had warned at the moat path.":
        "Jvala did not restore the margin. The truth was logged, the price cut, and the contract delayed exactly as she had warned at the moat path.",
    "No praise parade. Exact cup. Crowd memory.":
        "The cup stayed level, and the watching novices remembered it.",
    "No praise. No release. Kush coiled while the captain poled away.":
        "Dvara left Kush on coil duty while the captain poled away.",
    "No praise. No wage restore. Only the note, which meant something she would learn later meant watch, not reward.":
        "The wage mark did not change. Anta's new note meant watch, not reward.",
    "Harita's knees shook after—not triumph, relief with teeth.":
        "Afterward Harita's knees shook, and relief left her jaw aching.",
    "I refuse an afternoon that lets you blame my eye instead of training yours.Bhima left":
        "I refuse an afternoon that lets you blame my eye instead of training yours.\"\n\nBhima left",
    "No soft word.":
        "Dhanu kept his eyes on the groove.",
    "Bhima checked the surface with two fingers, found no soft praise in his mouth, and assigned the grit-boy slate without ceremony.":
        "Bhima checked the surface with two fingers, then assigned the grit-boy slate without ceremony.",
    "No soft comfort.":
        "Chanak returned to the route copy.",
    "Thiran sent no praise leaf":
        "Thiran sent no reply",
    "Scraped ego was not a phrase Bodhi would have used aloud, but he felt it under his skin—raw, public, earned.":
        "The quarrel burned under Bodhi's skin long after the lane fell quiet.",
    "Afternoon recitation waited in the hall—palm-leaf chant, measured breath, no praise for light bowls.":
        "Afternoon recitation waited in the hall—palm-leaf chant, measured breath, and nobody naming the light bowl.",
    "Soma continued without sermon.":
        "Soma opened the chore list.",
    "Earned restraint was not a phrase he would say aloud, but his hands knew the weight now—the difference between enough and show.":
        "His sore hands had begun to know the difference between enough and show.",
    "Not triumph.":
        "The confession had only stopped the bad blank.",
    "Yudha's hand closed on Sarath's shoulder—not comfort, control.":
        "Yudha's hand closed on Sarath's shoulder and held him in place.",
    "Evidence and lesson without sermon.":
        "The cracked jar made the warning plain.",
    "Cost visible on the gate, on the roster, on her mother's face.":
        "The gate mark remained, her roster stayed long, and her mother would not meet her eyes.",
    "\"Not comfort.\" Mridu fed charcoal":
        "\"The fee still stands.\" Mridu fed charcoal",
    "Cost visible.":
        "The gate mark remained.",
    "No soft comfort from amba either—only a hand on the stick checking notches by feel, confirming daughter had not bent.":
        "Amba ran one hand over the notches, checking by touch that her daughter had not bent them.",
    "Kin who had whispered for low count now hauled without soft words—no insults, no praise, only the creak of yoke and the thud of hooves on packed earth.":
        "Kin who had whispered for a low count now hauled in silence, accompanied by the creak of yoke and the thud of hooves.",
    "Truth was duty, not triumph.":
        "The headman moved to the next name.",
    "Cost visible in blistered palms and cold hearth line.":
        "Blisters covered her palms, and no bowl waited at her uncle's hearth.",
    "That was the festival's lesson without sermon: true count fed the seal, not the uncle's bowl.":
        "The sealed count had satisfied the officer, but it had not filled her uncle's bowl.",
    "Friends cool, greeting gone—cost visible in the detour.":
        "Former friends crossed the road rather than greet him.",
    "morning that had no cousin lanes and no softened breath":
        "a morning in which every lane heard the same rule",
    "Witness without sermon.":
        "The test mark remained on the clay.",
    "answering questions without sermon":
        "answering the same hard questions",
    "\"Tomorrow standard again.\" No praise parade.":
        "\"Tomorrow, standard again.\" Piyadasa moved to the next cup.",
    "Keep the boys on wet rope until pin seats without drama.\" No praise.":
        "Keep the boys on wet rope until the pin seats without drama.\" Dvara rolled up the inspection strip.",
    "No praise leaf from the amatya's office.":
        "No message came from the amatya's office.",
    "the pier's arithmetic without sermon":
        "the pier's arithmetic",
    "Cost visible: spray seat, empty tip, captain cold, clerk trust without comfort.":
        "His spray seat and empty tip jar remained; the captain stayed cold even as the clerk began to trust his figures.",
    "warning without sermon":
        "a warning sharp enough to stop her hand",
    "For now.\" Harita's knees shook after—not triumph, relief with teeth.":
        "For now.\" Afterward Harita's knees shook, and relief left her jaw aching.",
    "Pre-dawn roster cleared but cost visible in uncle shoulder turned, cup jar thin, mornings gone to dark while neighbors slept.":
        "The pre-dawn roster cleared, but her uncle still turned away, the household jar stayed thin, and the lost mornings did not return.",
    "He did not dress it as bravery. He did not ask for praise.":
        "Viraj gave each fact in order and stopped before explanation could soften it.",
    "At noon Chanak pinned Viraj's own delivered strip above the desk—not as trophy, as text.":
        "At noon Chanak pinned Viraj's own delivered strip above the desk as a route lesson.",
    "No soft praise. No comfort dressed as wisdom. Only the soft hiss of correct grit and the smell of lamp oil burning low.":
        "Bhima answered only with the hiss of correct grit and the smell of lamp oil burning low.",
    "No soft praise. No warm touch. Only a nod that meant: you chose the hard door; walk through it.":
        "Jvala gave one tight nod: Mridu had chosen the hard door and would have to walk through it.",
    "Jvala had refused soft praise because praise would have made the truth feel like victory instead of work.":
        "Jvala's silence kept the confession from turning into a victory speech.",
    "Refusal, plain as empty jar.":
        "Hastin looked at the unchanged weight line.",
    "Care continued. Cost stayed visible.":
        "The younger pens now needed the same water route.",
    "No pat on shoulder. No sermon on pride. Just refusal like a closed tong.":
        "Lohara shut the trough gate with the finality of closed tongs.",
    "Not comfort. Witness.":
        "The woman had not excused him; she had chosen to watch.",
    "Soft comfort would have been Lohara saying the bent hoe could come down when Senap returned. Lohara refused.":
        "Tamrak wanted Lohara to take the bent hoe down when Senap returned. Lohara left it on the nail.",
    "No soft pity. Refusal clean.":
        "Kesin pointed toward the sun stone.",
    "No soft promise. No soft praise. Joint remade true. Hall stood.":
        "The joint held. Anika returned to the peg bins.",
    "No feast. Fact.":
        "The keeper returned to the tally.",
    "No reconciliation.":
        "Vriksha still would not meet her eyes.",
    "A rope team shouted beyond the dust wall.":
        "A rope team shouted from the lifting ground.",
    "Rope teams creaked beyond the dust wall, raising practice loads to test knots.":
        "Rope teams raised practice loads on the far side of the yard to test their knots.",
    "Rope teams beyond the dust wall tested knots for raising day.":
        "At the lifting ground, rope teams tested knots for raising day.",
    "Dawn prep drums sounded beyond the dust wall.":
        "Dawn drums sounded from the lifting ground.",
    "Bhima unwrapped a coarser cloth and worked the practice drum at the yard's edge with slow circular passes.":
        "Bhima unwrapped a coarser cloth and demonstrated slow circular passes on the practice drum.",
    "Bhima worked the practice drum with circular passes that never squealed—the sound Megha's hurried cloth had made chasing shine.":
        "Bhima's cloth moved across the practice stone without the squeal Megha's hurried polishing had made.",
    "For an hour Megha stood with empty hands while Bhima worked the practice drum.":
        "For an hour Megha stood with empty hands while Bhima demonstrated each grit grade.",
    "At the punch bench Chandra worked clean dies with strokes Rupin used to envy—steady, unhurried, witnessed by Hiranya each third blank.":
        "At the punch bench, Chandra's measured strikes marked true silver under Hiranya's watch.",
    "Chandra worked clean dies with strokes Rupin used to own—ring true, mint mark biting, out-orders leaving in ones and twos under witness eye.":
        "Clean coins left Chandra's bench in ones and twos, each entered under a witness name.",
    "Cherry. Blood. Dark blood. Quench.":
        "First red. Deeper red. Hold. Quench.",
    "Tamrak logged the first heat number on clay—cherry, blood, dark blood, four breaths—and understood public mark: failure hung where buyers looked, witness stick where masters signed.":
        "Tamrak logged the heat sequence and four-breath hold on clay. Failure hung where buyers looked; the witness stick waited for the master's mark.",
    "A child on the gunwale grabbed rope until knuckles whitened.":
        "A young passenger grabbed the gunwale rope until both hands blanched.",
    "The barge passed on the second approach without knock, pole men silent, child on the gunwale watching Kush as if he were part of the gate now—not friend, not joke, a fact.":
        "The barge passed on its second approach without a knock. Pole men stayed silent, and the young passenger watched Kush as though he belonged to the gate mechanism.",
    "The child on the gunwale from the near-miss did not ride this barge;":
        "The passenger from the near-miss did not ride this barge;",
    "A barge passed with a child on the gunwale.":
        "A grain barge passed with a family crouched beside its cargo.",
    "Shyam set the bowl, opened the spout, felt Nauka's eyes on his elbows.":
        "Shyam placed the bowl beneath the spout and felt Nauka watching his elbows.",
    "Shyam set the bowl under the spout.":
        "The bowl went beneath the spout.",
    "Shyam set the bowl without looking at the captain's eyes.":
        "Without meeting the captain's eyes, Shyam aligned the bowl with the chute.",
    "Gangi left oil for cracked palms without speech.":
        "Gangi set a small oil cup beside Mitra's split knuckles and walked on.",
    "Gangi swept sesame husks and left witness oil for cracked palms without speech.":
        "After sweeping the sesame husks, Gangi pushed a little oil cup beneath the stall cloth.",
    "Gangi brought oil for cracked palms once.":
        "Once, Gangi brought sesame oil for Mitra's sore hands.",
    "like a public mark":
        "like a fault every worker could see",
    "Sticky humility was not words he wanted, but they fit—the scrape sand under nails, the rear place at dawn, the thin house smile he had not turned into a trophy.":
        "Sand remained beneath his nails, rear place waited at dawn, and the thin house's smile no longer felt like something he could claim.",
    "Unfinished peace did not need decoration.":
        "Neither added anything.",
    "\"Cost lands,\" Dhara said to Poori at the canal that night. Stars reflected in fair water.\n\n\"Cost stays,\" Poori answered. \"Fields drink. Neighbor does not.\"":
        "\"The field drinks,\" Dhara said to Poori at the canal that night. \"The store still shows its floor.\"\n\nPoori watched the stars shake in the current. \"And Khet still walks past us.\"",
    "Unfinished peace was the only peace on offer—water shared because seal forced it, grain shared because chalk demanded it, greeting withheld because pride could afford to.":
        "The seal had brought water and the chalk had brought grain, but neither could make Khet greet them.",
    "healing not promised":
        "Khet's silence unbroken",
    "One lesson. One pass. Rupin's palms memorized distances.":
        "Hiranya showed the measure once, and Rupin fixed each distance in his mind.",
    "Public mark above door bent in heat shimmer from assay corner.":
        "The bent blank above the door wavered in heat from the assay corner.",
    "Public mark taught carriers more than speech.":
        "Carriers looked at the bent blank before handing over their order strips.",
    "public mark until village stopped asking why it hung":
        "the bent hoe would stay until the village stopped asking why it hung",
    "Senap left cool on orders—the public mark Tamrak wore in village talk.":
        "Senap left without placing an order, and by noon the well lane had a new name for Tamrak: bent-hoe boy.",
    "\"Public mark stays,\" he said.":
        "\"The hoe stays,\" he said.",
    "Hide the bent hoe and the lesson became rumor.":
        "Hide the bent hoe and buyers would hear only a softened version of what happened.",
    "Tamrak watched the argument—adult against adult, not mentor soothing child. The clerk wanted speed. Lohara wanted witness. Tamrak understood which side his failure stood on.":
        "Tamrak watched the clerk tap his clean sheet and Lohara point to the crooked blade. One wanted a closed count; the other wanted the failed iron where buyers could judge it.",
    "Morning heat began with charcoal measure—not romance, numbers.":
        "Morning heat began with three measured scoops of charcoal.",
    "Hot failure sat in chest without pretty name.":
        "The failed blank seemed to tighten every breath in Rupin's chest.",
    "Failure hung where buyers looked; the witness stick waited for the master's mark.":
        "Every buyer saw the bent hoe before reaching the witness stick that still lacked the master's mark.",
    "The elephant ear would face the edict site only if the stone forgave him—and forgiveness here was polish, not speech.":
        "The elephant ear would face the edict site only if the cloud lifted under his cloth. Nothing Megha said could alter the stone.",
    "\n\nYou wear that mark now too.\"":
        "\n\n\"You wear that mark now too.\"",
    "\n\nI smelled it at the melt. You thought I did not.\"":
        "\n\n\"I smelled it at the melt. You thought I did not.\"",
}


CUT_REPAIRS = {
    ("03_elephant_capital.json", 2): (
        "Loha had not shouted.",
        """At the lifting ground, a rope snapped against a practice weight and every head turned. Megha did not. Bhima changed from coarse grit to medium only after the practice stone answered with a clear knock.

When the rice bell sounded, Megha could name the cloth in Bhima's hand by its hiss alone. Bhima covered the jars.

"Now the ear?" Megha asked.

"Now the map."

He returned the wax tablet, not the cloth. Megha knelt beneath the elephant capital and drew a line around the dull patch. The cloud crossed the ear in the exact curve of his hurried wrist. Beyond the crib, the rope crew reset its practice load. Three mornings remained.""",
    ),
    ("03_elephant_capital.json", 3): (
        "The wax map showed what his eyes had finally admitted:",
        """Before the third watch, Megha spoiled a fresh patch on the practice drum. He had changed cloths because the surface looked ready, not because it sounded ready. He scraped the wrong arrow from his wax map and drew it again.

Bhima passed on his way to the rope shed. He tapped the corrected patch, then the spoiled one.

"Which taught you more?"

Megha pointed to the spoiled patch.

Bhima left the coarse and medium jars but carried away the fine cloth. "Earn that tomorrow."

Alone, Megha worked the two grades he had been given. The elephant ear stayed untouched above him. By lamp lighting, his map held fewer arrows, each one tied to a pressure his hand could now recognize without Bhima beside it.""",
    ),
    ("03_elephant_capital.json", 4): (
        "He worked through the third watch without chasing shine.",
        """Bhima did not take the cloth. Instead he moved the lamp so its low flame crossed the ear sideways. The new cloud showed as a faint gray crescent.

"Your mark," he said.

Megha added the crescent to the wax map. He returned the fine cloth to its jar and opened the medium grit again. The slower choice cost him half the night.

When the lifting crew ended its last drill, the crib stopped trembling. Megha pressed his palm to the cool sandstone, waited for stillness, and began at the crescent's outer edge. Bhima went back to the base drum without another instruction.

At dawn the ghost line was smaller but not gone. Loha's measuring stick lay across the crib. Raising day had not moved. Megha washed the used cloth, filled the lamp, and prepared for one more night rather than conceal the remaining cloud with shine.

On his way to the jar shelf, he passed Kala carrying face cloths for a finished lion capital. She glanced at his nearly empty fine-grit jar.

"Still there?"

"A finger's width."

"Then leave a finger's width for tonight."

Megha set the jar on his yoke. For once, another worker's finished stone did not make him hurry his own.""",
    ),
    ("05_ganges_toll_rope.json", 6): (
        "On the fourteenth night Jalini finished coils",
        TAILS["05_ganges_toll_rope.json"],
    ),
    ("07_alms_bowl_count.json", 3): (
        "At the oil-seller",
        """The hall bell sounded before either novice could speak again. Bodhi took his place on the reed mat behind Tissa. His knees ached, his bowl was light, and the chant leader began before his breath had settled.

When the palm leaf reached him, Bodhi read the line once without racing it. Tissa did not turn. Outside, workmen called for another basket of stupa bricks. Soma listened from the doorway and gave neither boy a glance that could be mistaken for pardon.""",
    ),
    ("07_alms_bowl_count.json", 4): (
        "Soma looked at the rows.",
        """Soma lifted a guest bowl with a chipped rim. "Bodhi. Kitchen courtyard after lamps. This one first."

Not praise. Chore.

"Yes, bhante."

"Tissa, rear again tomorrow. The kitchen novice keeps the front."

Tissa's reply came through clenched teeth. "Yes, bhante."

Soma dismissed the hall without explaining either judgment. At the common pot, Tissa ate quickly and left his bowl where Bodhi would have to collect it. Bodhi nearly called after him, then saw the guest bowl in Soma's hand. Its broken lip was sharp enough to draw blood.

After lamps, Bodhi knelt beside the sand jar. He rubbed the chip too hard and made the rim thinner on one side. Soma, crossing the courtyard with a water pot, stopped.

"You are racing the bowl too."

Bodhi held it toward the lamp. The uneven place was plain. "Can I begin again?"

"Clay gives no beginning again. Make this safe without making it weak."

Soma walked on.

Bodhi changed from coarse sand to fine. He turned the bowl a finger's width at a time, testing the rim against his thumb. Through the wall came Tissa's voice leading a recitation line Bodhi knew better. The sound made his hand speed up. The rim rasped.

He stopped, rinsed away the grit, and waited until Tissa's voice passed to the next novice. Then he resumed.

Near midnight the chip no longer caught his skin. A pale flat remained where the rim had once been round. Bodhi placed the bowl on Soma's mat with the flaw facing upward.

At dawn Soma tested it, set it among the guest bowls, and pointed to the rear of the alms line. He offered neither praise nor another lecture. Bodhi took his place behind Tissa with sand still lodged beneath his nails.

The repaired bowl went to an old monk whose hands trembled. At the first doorway, rice struck the pale flat with a small click. Nothing cracked. Bodhi heard it from three places back.

When the line returned, the monk placed the bowl on the washing stone. "Who smoothed this?"

Bodhi looked toward Soma. Soma was helping a novice free a robe hem caught on the gate peg.

"I did, bhante."

The monk rubbed the flat with one finger. "You took too much clay here."

"I know."

"But you left enough rim."

He walked away before Bodhi could decide whether that counted as praise. Tissa dropped two bowls into the wash jar hard enough to splash Bodhi's robe.

"Guest work," Tissa said. "Rear work."

Bodhi lifted the bowls out one at a time. One had a hairline mark near its base. He set it aside rather than stack it where the weight of the others might open the crack.

Soma noticed the separate bowl when he crossed the yard. "Why there?"

"It may split under a full scoop."

Soma added it to the scrape list. "Then it stays empty tomorrow."

The decision cost the line one bowl and gave Bodhi another task after lamps. It also kept a donor's rice off the courtyard floor. He carried the cracked bowl to the sand jar while the dawn line disappeared into the lane.""",
    ),
    ("07_alms_bowl_count.json", 5): (
        "A donor's wife",
        """Before the evening bell, Soma marked another day on the fortnight strip. Bodhi watched the stylus press a dark notch into the leaf.

"Tomorrow, rear again?" he asked.

"Tomorrow is part of a fortnight," Soma said.

Tissa carried the lead bowl rack into the hall. Bodhi followed with the rinse jar, one pace behind, while the stupa builders shook brick dust from their cloths outside.""",
    ),
    ("07_alms_bowl_count.json", 6): (
        "Dawn round began again.",
        """At first light, a traveling monk reached for the bowl Bodhi had repaired. Soma turned the pale flat toward him.

"Safe," the monk said after testing it. "Not pretty."

"Safe is the work," Soma answered.

Bodhi heard the words from the rear of the alms line, but Soma did not look at him.

The lane was cool and nearly empty. Tissa walked second and named no generous doors. At a potter's house, an old woman lifted a ladle heaped high with yesterday's rice. Bodhi saw two children behind her sharing a small cake.

He covered the rim of his bowl. "Half, amba."

"The vihara is building a stupa. Take it."

"The builders need brick. Your house needs breakfast. Half."

She scraped the mound level and tipped it in. Tissa glanced back but kept walking.

At the vihara gate Soma inspected the bowls. The kitchen novice's was full, Tissa's nearly so, Bodhi's light. Soma marked the second day of the fortnight and handed Bodhi the scrape list.

That night Bodhi found Tissa's bowl among the dirty clay. A line of dried rice clung beneath its lip. For a moment he considered leaving it for Tissa to discover at dawn. Then he took the sand, worked the crust loose, and checked the rim with his thumb.

Before dawn, Bodhi hung the last scraped bowl on the rack. Its repaired rim caught against his thumbnail, so he took it down and worked the rough place once more.

Tissa passed with the alms line forming behind him. "Rear place," he said.

Bodhi washed the sand from his bleeding thumb and joined the end. The kitchen novice led; Tissa walked second. Soma inspected the bowls at the threshold and moved on without changing the fortnight notice.

In the first lane, a householder reached for Bodhi's light bowl with a generous ladle. Bodhi covered the rim before it could overflow.

"Enough, amba. The next house must also give."

He left with less rice than she had offered. Behind him, the stupa ropes creaked in the morning wind, and the empty space in his bowl stayed light all the way to the next door.""",
    ),
    ("08_canal_notch_tax.json", 4): (
        "Mother rewrote the store tally",
        """Before sleeping, Dhara's mother copied the loan onto the house pillar: one and a half scoops in, the same owed at half harvest. She pressed hard enough to break the chalk.

Across the boundary, Khet opened his gate to the sealed notch and went home without a greeting. Water moved through both fields under moonlight. The law had made his hand obey; it had not made him stay.""",
    ),
    ("08_canal_notch_tax.json", 5): (
        "Rain one night thickened",
        """The next morning Vira from the potter's lane stopped beside the marked pillar. His own barley had failed on the high ground.

"Your water reached my lower row," he said. "When Bala's clerk asks about another loan, I will put my name beside yours."

It was not grain, but it was credit another household could risk. Dhara's mother gave him one of their remaining onions for the walk home.

At dusk Poori counted the days of Khet's silence on her fingers. Dhara stopped her at nine.

"Let him count his own anger. We have grain to return."

They carried a level scoop to the common store. The clerk lightened the debt line by one mark. Khet's festival fire smoked across the canal; no invitation crossed with it.""",
    ),
    ("08_canal_notch_tax.json", 6): (
        "Inspection week brought Bala's clerk",
        """On the fortnight's last morning, Vira arrived with the witness stick he had promised. The clerk compared the store marks, accepted his name beside Dhara's loan, and reduced the house balance by one scoop.

Khet stood at the upper peg. When the clerk asked whether the fair notch had held, he said, "It held," and nothing more. His answer protected the seal, not the friendship.

At the final inspection, the clerk pressed a fresh seal beside the fair notch. Khet signed the witness leaf without looking at Dhara and walked back along the upper bund.

That evening his festival fire burned bright across the boundary stone. No cup came to Dhara's house. Her mother stirred their thin barley with pepper borrowed from Poori, while the short tax mark remained on the house pillar.

Dhara went once more to the sluice. Water touched every wooden tooth and ran toward the lower plots in an even sheet. Khet stood on the parallel path, close enough to hear but too proud to speak.

She did not call to him. She set the share peg, wiped mud from the wax seal, and followed the sound of water home through fields that would now survive the dry week.""",
    ),
    ("09_mint_assay_fire.json", 3): (
        "Nail hole waited above lintel",
        """The clerk carried the confession leaf to the door but left the nail empty. "Display follows the spoken rule," he said. "Tomorrow, when the mint hears it."

Hiranya set three clean blanks beside Rupin. "Assay these. Do not punch."

On the second heat, the metal's rim darkened sooner than the center. Rupin nearly fed more charcoal to force an even color. Instead he drew the cup away and called Chandra from the die bench.

"Does that edge look wrong?"

She bent close. "It looks dirty."

Together they found a flake from the soft batch stuck beneath the cup. Rupin scraped it out, reheated the blank, and entered the delay on the leaf. The merchant's runner left with one fewer coin.

At closing, Hiranya placed the punch on its hook within Rupin's reach. Rupin covered it with cloth and carried the bent blank to the door. The empty nail waited above him; tomorrow the whole mint would learn why.

Chandra caught up at the threshold and handed him the dirty assay flake wrapped in a scrap of leaf.

"Keep that with the record," she said. "Otherwise everyone will remember only the lead."

Rupin tucked it beside his confession. His shortcut had caused the first failure; the dirty cup could have caused another. One shame belonged to him. The second had been stopped because he asked someone else to look.""",
    ),
    ("09_mint_assay_fire.json", 4): (
        "They nailed the soft blank above the door",
        """Rupin lowered the hammer. Hiranya turned the blank under the lamp. A faint dark line crossed one edge where flux had gathered.

"Clean enough to pass if nobody looks twice," Hiranya said.

The salt merchant's runner appeared in the doorway. "Then look once. We need six before noon."

Rupin could have struck and let the royal marks hide the line. Instead he returned the blank to the assay tray.

"Five today," he said.

The runner laughed. "Yesterday you promised speed."

"Yesterday I bent silver."

The clerk arrived with the confession leaf. He read Rupin's words aloud to the mint workers: lead added for easy striking, assay skipped, royal punch used before the metal proved true. Chandra stopped cleaning her die. Charcoal carriers paused under their baskets.

"Put the bad blank in the store," Rupin said when the reading ended. "It can be melted."

"It will be melted after it has been seen," the clerk replied. He showed Rupin the nail and a small hammer.

Rupin held the blank against the lintel. The first blow glanced away. The second bent the edge farther. On the third, the nail bit wood and fixed the false punch above the entrance.

The runner looked up at it. "Five, then."

Chandra selected five blanks from the clean tray. Hiranya kept the die. Rupin tested each coin's ring and called the result while the clerk wrote. When the fourth gave a dull note, the runner protested.

"Four today," Rupin said.

"Your delay costs us a caravan place."

"A soft coin costs whoever receives it after you."

The runner took four.

Before dusk the clerk posted the new rule beneath the nailed blank: two witness names for every assay batch; no solo punch for Rupin until a month had passed. Chandra received the clean dies for the next orders.

Rupin signed the rule. His hand wanted to ask whether a week of clean work might shorten the month. Hiranya saw the question.

"Do not bargain with a date you earned," he said.

Rupin moved to the witness bench. Above him, the bent silver caught the furnace light. The punch marks looked sharp. The coin beneath them did not.

Near closing, a grain carrier brought back one of yesterday's coins. "The market scale rejected this."

Rupin recognized the die mark but not the batch. Under the old habit he would have defended the mint first. Instead he placed the coin in the assay tray and asked for the merchant's receipt strip.

Chandra compared the mark with her die. "Not mine."

Hiranya checked the edge. "River quarter punch. Similar face."

The carrier had blamed the nearest royal mint because the marks looked alike. Rupin copied the complaint into the witness leaf anyway, then returned the foreign coin with a note for the river assayer.

"You could have sent him away," Chandra said.

"I sent away a bad blank yesterday."

"You tried to send it into a market."

Rupin accepted the correction. He ruled tomorrow's first witness line before covering the ink pot. The nailed coin remained above the door, where nobody could mistake which failure belonged to him.""",
    ),
    ("14_iron_hoe_temper.json", 3): (
        "Fire had taught what hurry would not:",
        """Lohara left Tamrak one unstamped strip and went to bargain with Senap at the lane. The boy measured charcoal alone. On the first heat he called the color too early, heard his own uncertainty, and waited.

The iron deepened from first red to a darker, steadier glow. Tamrak counted four breaths. He moved toward the trough, then stopped with the tongs above the water. No witness stood beside him, and the gate remained locked.

He laid the strip on the anvil instead.

When Lohara returned, he found the metal cooling and Senap still waiting for a blade. "Why no quench?"

"I could name the color. I could not prove the hold alone."

Lohara tested the strip, added one notch to the witness stick, and reopened the charcoal bed. "Then heat it again. I hold the tongs. You call the breaths."
""",
    ),
    ("19_palace_beam_true.json", 4): (
        "Sthapa refused soft words that week",
        """At dawn Sthapa tested three pegs from the rescued bin. Two rang clean. The third had swollen despite the oilcloth and would not pass the gauge.

Anta reached for the rejected peg. "Shave it down. The chamber lintel waits."

"Its center is wet," Anika said. "It may shrink after the joint is closed."

Sthapa snapped the peg across the grain. Damp wood showed inside. He tossed both halves into the break basket.

Anta looked at the full bins Anika had dragged from the leak. "Twelve large pegs by second horn. Dry ones."

He still did not change the wage board. But for the first time, the work order carried Anika's bin marks instead of his guessed count.

She selected twelve, tested each against the wooden gauge, and tied them in two bundles. When the runners lifted them, Anta checked her labels before his own leaf.

That night the storm returned. Anika covered the bins before the first drop crossed the stair. Sthapa inspected once, found the floor dry, and sent her home one horn early. It was not restored pay. It was sleep she had not expected.

At home, amba had kept the barley pot warm. Anika ate before waking her brother for once, then slept until the yard bell instead of the hour before it.""",
    ),
    ("19_palace_beam_true.json", 5): (
        "Truth without warmth sat heavy as sandbags.",
        """While the crew unloaded the proof bags, a second creak sounded from the eastern bay. Sthapa climbed the ladder and drove a thin gauge beside the old peg. It entered too easily.

"Mixed stock," he said. "From before the bins were sorted."

Anta looked toward Anika. "Bring a large peg."

She did not take the nearest one. She went below the stairs, checked three against the gauge, and returned with a dry sal peg marked from the storm-rescued bin. Sthapa cut the old joint open. The removed peg was narrow at one end and swollen at the other.

"That is what hurry stores for later," Anika said.

Anta's jaw tightened. "Fit the new one."

The repair took until afternoon. Anika held the brace while Sthapa seated the peg. Anta canceled a cloth hanging and endured the decorator's complaint rather than hide the open joint. His choice protected the hall, but it did not erase the half wage he had imposed on Anika.

At the second load test, both bays held. Anta signed the proof leaf and added a note beside Anika's bin count: stock reliable.

She pointed to the wage board. "Reliable enough for full chalk?"

"Reliable enough for palace timber," he said. "The lost horn remains."

That evening he ordered the chamber workers to draw only from Anika's labeled bins. She heard her system become yard practice while she ate cold barley beneath an unchanged wage mark.

Sthapa passed on his way home. "Eastern beam would have opened during the next hanging."

"Will you tell Anta the night work found it?"

"He watched it happen."

He did not promise to argue for her pay. Anika carried the lamp back under the west stairs. Above her, two true joints held the hall. On the board outside, half a week's chalk still waited.

A runner arrived with the eastern peg wrapped in cloth. Anta had ordered it kept with the load-test leaf instead of burned as scrap. Anika placed it beside the split storm peg: one had failed from careless sizing, the other from hidden damp.

Deva, the older apprentice, leaned into the doorway. "A shelf of mistakes now?"

"A shelf of reasons to use the gauge."

He chose two pegs for the next repair and tested both before leaving. Anika did not have to tell him twice. The practice had moved from her labels into another worker's hands, even while Anta's chalk refused to move.""",
    ),
    ("19_palace_beam_true.json", 6): (
        "Month was not silence.",
        """Three horns before month-turn, Anta brought the chamber repair leaf to the wage board. The sheet showed no mixed pegs issued since Anika's labels began. It also showed the lost opening horn in his own hand.

He added a quarter mark beside her delayed wage.

"The bins saved one repair," Anika said. "That is worth the other quarter."

"The bins prevented a second delay. They did not return the first."

Sthapa worked at the far bench and did not speak for her. Anta rolled the leaf and left the night roster hanging.

The partial wage bought lamp oil for Anika's mother, not the feast sweets her brother had asked about. After supper Anika returned to the west stairs and found a chamber runner waiting for two large pegs. He reached into the nearest bin.

"Gauge first," she said.

He sighed but obeyed. One peg failed. The second passed.

When the runner had gone, Anika ruled another mark on the stock strip. The remade hall joint carried cloth, lamps, and the weight Anta had wanted hidden. The eastern repair held beside it.

"Full wage?" she asked Sthapa when he checked the bins.

"When the board says it."

He did not speak to the steward for her. Anika relit the store lamp from her own oil and finished the west bin. Outside, feast games scattered through the palace lanes.

Before locking the stairs, she pressed one palm against the sound beam. It gave no answer. On the wage board below, the incomplete chalk mark shone pale in the same lamplight.

She left the failed pegs on their shelf for the morning crew to see before choosing stock.""",
    ),
    ("09_mint_assay_fire.json", 5): (
        "Week closed thick",
        """At the seventh-day count, the clerk spread Rupin's witness leaves beneath the nailed blank. One heat note lacked a second mark. Rupin found Chandra at the punch block and asked her to remember the batch.

"I remember waiting while you chased a bright edge," she said. "I do not remember the heat."

Hiranya would not let Rupin fill the space from guesswork. The blank stayed in the assay tray until they reheated it and heard its ring again. A cloth merchant's runner complained from the doorway that three orders had become two.

"Then take two true coins," Hiranya said, "or wait for the third."

The runner took two. Chandra wrapped them only after the clerk signed. Rupin ruled a new line for the reheated blank and entered both witness names. His thumb cramped around the stylus, but the mark sat where another worker could test it.

At lamp lighting he looked up at the bent silver above the door. Seven careful days had not straightened it, and they had not returned his die.

"Three weeks," Hiranya said before Rupin could ask.

Rupin pulled the next leaf toward him. Beyond the wall, a carrier shouted about delay. He dipped the stylus and began with the batch number.

Before the mint closed, Chandra placed the reheated blank beside the record. Its ring had cleared, but she left the die untouched until Rupin fetched the clerk. Three people stood over one small piece of silver. Only after both names were cut into the leaf did the punch fall.""",
    ),
    ("12_forest_timber_edict.json", 5): (
        "Festival eve arrived",
        """Vanaja rinsed the empty share bowl at the well. Vriksha came for water while she was rubbing ash from its rim. He chose the second rope rather than wait beside her.

"The haul is paid," she said.

"The trees are not returned," he answered. He lifted his jar and left before she could ask whether that was accusation or grief.

At the gate, the headman gave Vanaja the tally stick for the new month. The wrong stump's notch had been cut deeper than the others so no counter could mistake it for ordinary timber. Her brother ran one finger along the groove.

"Will uncle eat with us next feast?"

Vanaja tucked the stick beneath her arm. "He did not say."

The drums continued after their small hearth went dark. Before sleeping, she set the stick beside the unfilled bowl. At first light she would count carts again, and Vriksha would hear every honest notch from the far side of the stack.

Her mother turned the bowl upside down so mice could not reach the last grain stuck to its base. Vanaja lay awake until the festival fire collapsed to red coals. The new tally stick smelled sharp and green beside her mat, untouched except for the one deep warning groove.""",
    ),
    ("12_forest_timber_edict.json", 3): (
        "The headman read the haul roster aloud",
        """Before dawn, the headman read the haul roster beside the stacked rope coils. Vanaja's name headed the tally line because Aranya had placed the stick in her hand. Vriksha's name appeared on the third ox team.

"Three extra days," the headman said. "Then the bund post checks our receipt."

One carter asked whether the animal path could be cut for a shorter turn. Vanaja looked toward the young stump still wet with sap.

"The edict keeps that path," she said. "We take the bend."

The carter spat into the dust, but he moved his yoke to the longer road. Vriksha tightened the third team's rope without helping Vanaja judge the knot.

Her mother brought a strip of cloth for Vanaja's palms. "Your uncle will close his festival pot."

"I know."

"The count is still yours."

Vanaja wrapped the cloth and lifted the new tally stick. The first ox leaned into its harness. Rope fibers tightened, wheels groaned, and the honest count began to collect its price before the sun reached the stack.

At the road bend, one wheel sank into old rain mud. Vriksha put his shoulder beneath the axle. Vanaja joined him, and together they lifted while the driver packed branches under the rim. He accepted her strength but not her water cup. When the cart moved again, he took the rear rope without a word.

Vanaja cut one notch for the delayed cart and another for the longer path. Neither mark excused the labor. Both kept the receipt honest for the officer waiting at the bund.""",
    ),
    ("14_iron_hoe_temper.json", 6): (
        "Senap returned with an order",
        """When Tamrak returned from the well, Lohara had laid the next share across the anvil. It belonged to a farmer who had heard about the bent hoe and ordered only after seeing the witness stick.

"Bellows," Lohara said.

Tamrak took the handles. He called the iron's color in plain words while Lohara turned it: first red, deeper red, hold. At the fourth breath Lohara moved toward the trough. Tamrak's arms wanted to hurry the air, but he eased the bellows instead.

The quench hissed. Lohara tested the edge and set the guild stamp back on the shelf. Review was still two days away.

Above the door, the crooked hoe shifted in the night breeze. Its shadow crossed the fresh order line and the empty spaces where two more orders might once have been. Tamrak swept beneath it, then returned to the bellows before the next heat lost its color.""",
    ),
    ("13_crossroads_crier.json", 6): (
        "He climbed the stool before dawn",
        TAILS["13_crossroads_crier.json"],
    ),
}


FULL_PAGE_REPAIRS = {
    ("09_mint_assay_fire.json", 6): """The last week of Rupin's month began with rain ticking on the mint roof. The nailed blank had darkened at its edges, but the soft bend still caught every worker's eye as they entered.

Rupin sat at the witness bench before the first furnace was lit. He checked the previous day's leaf: heat number, ring note, die face, two names. Chandra brought the first tray of blanks and set it beside him.

"The salt merchant wants four by noon," she said.

"The tray holds three that have passed."

"He wants four."

Hiranya came from the assay corner carrying the fourth blank in tongs. A gray seam ran around its rim.

"Three," he said. "The fourth returns to the cup."

Chandra swore under her breath. "He will buy from the river quarter."

"Then the river quarter may promise what silver cannot do."

She took the three tested blanks to the punch block. Rupin watched her raise the die, but he did not leave the bench. Each strike rang across the room. He entered the note only after the clerk beside him nodded.

At noon the salt merchant arrived himself. He read the leaf, looked at the bent blank above the door, and counted the three finished coins.

"My caravan leaves before dusk."

"Three can leave with it," Hiranya said.

"And the fourth?"

"Tomorrow, if it rings true."

The merchant's mouth tightened. He took the three.

On the thirtieth morning, the clerk unrolled the month's leaves across two benches. The stack held corrections, delayed batches, and one line where Chandra had refused to sign because she had not seen the heat. Rupin had crossed that line out and repeated the assay instead of filling it from memory.

The clerk touched the crossed line. "Who stopped this?"

"Chandra," Rupin said.

Chandra looked surprised, then gave a short nod.

Hiranya unlocked the die chest. Rupin's old punch lay inside, cleaned and wrapped in cloth. His hand moved before he could stop it.

Hiranya closed the lid.

"The month is complete," Rupin said.

"The record is complete. Solo work returns after the next public order, with me watching the first ten blanks."

"That was not the rule."

"The rule barred you for a month. It did not promise that one month would mend my trust."

Rupin wanted to argue. Above Hiranya's shoulder, the bent blank hung in its nail hole. A carrier entering the mint glanced at it before handing over his order strip.

Rupin returned to the witness bench. Chandra struck the first coin of the public order, and he wrote its ring note beside her name. The die chest stayed locked. Outside, rainwater ran from the roof in silver threads; inside, honest orders left three at a time, no faster than the names that followed them.

Near dusk, the fourth salt coin cooled enough to test. Rupin turned it with wooden tongs while Chandra listened. The note came clear.

"Punch it," she said.

He looked toward the closed chest.

"I meant bring it to me."

Rupin carried the blank to her block. Chandra struck the royal marks while he and the clerk watched. The merchant's runner had already left, so the coin went into the morning tray instead of chasing the caravan after dark.

Hiranya checked the leaf, then hung the key beneath his own tunic. "First ten tomorrow. I watch."

It was less freedom than Rupin had expected at the month's end and more than he had possessed that morning. He covered the assay cup, swept silver dust from the bench, and left the delayed coin where the next shift could find it beside three complete signatures.

As he crossed the threshold, its edge flashed beneath the lamp. The bent blank above it flashed too. One would enter a market after another check; the other would remain over the door, keeping the difference visible.""",
    ("12_forest_timber_edict.json", 6): """By the month's final count, Vanaja's tally stick had worn pale where her palm closed around it. The haul ruts were filling with grass. On the animal path, fresh hoofprints crossed between two sal trees the cutters had left standing under the edict.

The village gathered beside the timber stack while the headman checked each notch. Vriksha stood opposite Vanaja with bark dust on his shoulders. He had worked every extra haul day, yet he had not shared a hearth with her family since the false count was exposed.

The headman reached the deep notch for the wrongly felled young tree. "One stump. Three extra carts. Paid."

"Paid in rope burns," Vriksha said.

Vanaja's brother shifted beside her. "She pulled those ropes too."

"She made the mark that called the carts."

"The stump called them," Vanaja said. "My notch only stopped us hiding it."

Vriksha looked past her toward the forest. "The tree is still down."

No one answered. The headman moved to the next notch.

Aranya, the forest officer, had not returned. His wax seal remained on the gate leaf, cracked by heat but still legible. The law had done what it could from a clay mark and a spoken order. It had slowed the axes near nesting ground and made the village pay for the young tree. It could not decide where Vriksha ate his supper.

When the count ended, the headman passed the stick to next month's holder. Vanaja's hand felt empty.

At the well, she found Vriksha drawing water alone. She set down a small sack of barley.

"For the haul days," she said. "Amba measured it."

He did not touch the sack. "Keep it for your thin pot."

"Our pot was thin because you closed your hearth. This is for work you did."

"Work I did because you chose an officer's count over kin."

"I chose the stump we all saw."

Vriksha pulled his jar from the well. Water ran over his wrists. For a moment Vanaja thought he might take the barley. Instead he stepped around it.

"Not yet," he said.

Her brother reached for the sack after he had gone. Vanaja stopped him. They left it beside the well until sunset. Nobody stole it. Nobody claimed it.

On the walk home, deer prints crossed the damp path. Bird calls came from branches that would have been cut if the teams had taken the shorter route. Vanaja paused at the wrong stump. New bark had begun to close around its edge, but the center remained raw and pale.

Her brother kicked a loose chip. "Will he ever eat with us again?"

"I don't know."

That night their porridge was still thin. Across the yard, Vriksha's fire burned among the cousins. The worn tally stick belonged to another hand now, but the empty share bowl remained on Vanaja's shelf. She washed sap from her nails, listened to the forest beyond the huts, and did not pretend that a true count had made every wrong thing right.

At dawn she returned to the stack out of habit. The new counter, an older woman from the charcoal huts, had already missed a cart whose rear axle bore no clay mark. Vanaja pointed to the uncut notch and waited while it was corrected.

Vriksha arrived with the first ox team. He set the barley sack beside Vanaja's feet without looking at her.

"For the haul," he said.

It was not an invitation to his hearth. It was not an apology. Before Vanaja could answer, he took the lead rope and walked toward the forest road.

She carried the barley home after the count. The share bowl stayed empty on its shelf, but that evening their porridge was thick enough for her brother to ask for a second ladle. Across the yard, Vriksha still ate at a different fire.""",
    ("15_sandal_stupa_offer.json", 6): """On the last morning of Nalika's fortnight, the sun stone was already warm when she set down the sandalwood cup. She leveled the powder with one pass of the scraper and tipped it into the common tray. No mound rose above the rim. No donor's name received a richer cloud.

Kesin came through the courtyard carrying the new work chart. Sugandha left the shaded porch to read it first.

"Porch, Sugandha," Kesin said. "Sun grinding, the visiting novice. Nalika, cups and brick tallies."

Nalika wiped powder from her fingers. "Carry duty?"

"You wanted off the stone."

"I wanted my old place back."

Kesin tapped Sugandha's name. "The porch did not wait empty while you learned."

Carry duty was kinder than kneeling at the sun stone, but it was not the shade Nalika had lost. She lifted a tray of washed cups and crossed the courtyard while masons hauled baskets toward the rising stupa. Sandal smoke clung to the brick dust above them.

At the altar, Piyadasa inspected the six measures. He held each cup level with his thumb along the rim.

"The fortnight is finished," Nalika said.

"It is."

"Then may I return to the porch when Sugandha rests?"

The bhante set down the last cup. "No."

Nalika waited for a reason that would make the refusal easier.

"You refused the steward's tip," Piyadasa said. "That was right. You also let him draw you close enough to the wrong measure that another novice had to take your work. Sugandha kept the offerings level while you were on the stone. I will not remove her to reward you."

Across the altar ledge, Sugandha pretended not to listen.

The steward arrived before noon with a patron's list. His finger stopped at the first name.

"A little more sandal for this household. They supplied two brick carts."

Nalika placed the level cup in front of him. "One measure for each name."

"You are carrying cups now, not deciding offerings."

Piyadasa folded the list. "Then ask me. The answer is still one."

The steward looked from bhante to novice, found no opening, and left without dropping a coin in the jar.

At the offering, six thin streams of smoke rose together. The first did not cover the second; the rich household's name vanished into the same air as the mason's. Nalika carried the empty cups to the washing place. Her shoulders ached differently from grinding, and the porch remained occupied.

Near dusk, Sugandha brought her pestle to the rinse jar.

"Your wrists are straighter," she said.

"Your place is still mine in my head."

"In your head, perhaps." Sugandha scrubbed sandal paste from the wood. "On Kesin's chart, it is mine."

Nalika almost laughed. Instead she handed over the clean cloth.

Before leaving, she ground one practice cup at the empty sun stone. The measure settled flat under the scraper. She washed it, lifted tomorrow's tally board, and passed the shaded porch without slowing. The tip jar stayed empty. Sugandha's name stayed on the chart. Nalika's clean measure had become a habit, but it had not become a prize.

The next morning a donor's servant arrived early and placed a copper bit beside the cups. He did not name a household; he only glanced toward Nalika before joining the queue.

Nalika pushed the coin back across the ledge. "The common jar is at the gate."

"This is for carrying so many cups."

"Then help carry one."

The servant snatched up the coin, offended, and took the lightest tray. He walked too quickly; the cups knocked together until Nalika made him slow down.

Sugandha watched from the porch. She did not surrender the shade, but she moved her water jar to the ledge where Nalika could reach it between trips.

Nalika drank once and returned the jar. When Kesin posted the following day's chart, the same three names remained in the same places. She lifted the brick tallies before he could call her and crossed the hot courtyard with both hands steady.""",
}


def word_count(text: str) -> int:
    return len(re.findall(r"\b[\w']+\b", text))


def trim_to_sentence(text: str, target_words: int = 500) -> str:
    words = list(re.finditer(r"\b[\w']+\b", text))
    if len(words) <= target_words:
        return text.rstrip()
    start = words[target_words - 1].end()
    ending = re.search(r"[.!?][\"']?(?=\s|$)", text[start:])
    if ending is None:
        return text[:start].rstrip()
    return text[: start + ending.end()].rstrip()


def reparagraph(text: str, target_words: int = 105) -> str:
    """Split only oversized legacy paragraphs; preserve deliberate short beats."""
    output: list[str] = []
    for source_paragraph in text.strip().split("\n\n"):
        if word_count(source_paragraph) <= target_words * 2:
            output.append(source_paragraph.strip())
            continue
        sentences = re.split(
            r"(?<=[.!?][\"'])\s+|(?<=[.!?])\s+", source_paragraph.strip()
        )
        current: list[str] = []
        current_words = 0
        for sentence in sentences:
            sentence_words = word_count(sentence)
            if current and current_words + sentence_words > target_words:
                output.append(" ".join(current))
                current = []
                current_words = 0
            current.append(sentence)
            current_words += sentence_words
        if current:
            output.append(" ".join(current))
    return "\n\n".join(output)


def replace_tail(content: str, tail: str, target_words: int = 500) -> str:
    """Install a canonical tail without duplicating it on repeated repair runs."""
    clean_tail = tail.strip()
    anchor = clean_tail.split("\n\n", 1)[0]
    anchor_position = content.find(anchor)
    if anchor_position >= 0:
        base = content[:anchor_position].rstrip()
    else:
        base = trim_to_sentence(content, target_words)
    return f"{base}\n\n{clean_tail}"


def main() -> None:
    for filename, tail in TAILS.items():
        path = STORIES / filename
        raw = json.loads(path.read_text())
        page = raw["pages"][-1]
        page["content"] = replace_tail(page["content"], tail)
        page["word_count"] = word_count(page["content"])
        path.write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n")
        print(f"{filename}: {page['word_count']} words")

    for (filename, page_number), tail in MIDDLE_PAGE_TAILS.items():
        path = STORIES / filename
        raw = json.loads(path.read_text())
        page = raw["pages"][page_number - 1]
        page["content"] = replace_tail(page["content"], tail)
        page["word_count"] = word_count(page["content"])
        path.write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n")
        print(f"{filename} page {page_number}: {page['word_count']} words")

    for (filename, page_number), (marker, replacement) in CUT_REPAIRS.items():
        path = STORIES / filename
        raw = json.loads(path.read_text())
        page = raw["pages"][page_number - 1]
        marker_position = page["content"].find(marker)
        if marker_position < 0:
            replacement_start = replacement.strip().split("\n\n", 1)[0]
            marker_position = page["content"].find(replacement_start)
        if marker_position < 0:
            continue
        page["content"] = (
            f"{page['content'][:marker_position].rstrip()}\n\n{replacement.strip()}"
        )
        page["word_count"] = word_count(page["content"])
        path.write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n")
        print(f"{filename} page {page_number}: duplicate scene removed")

    for (filename, page_number), content in FULL_PAGE_REPAIRS.items():
        path = STORIES / filename
        raw = json.loads(path.read_text())
        page = raw["pages"][page_number - 1]
        page["content"] = content.strip()
        page["word_count"] = word_count(page["content"])
        path.write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n")
        print(f"{filename} page {page_number}: looped page replaced")

    for path in sorted(STORIES.glob("[0-9][0-9]_*.json")):
        raw = json.loads(path.read_text())
        changed = False
        for page in raw["pages"]:
            for old, new in TEXT_REPLACEMENTS.items():
                if old in page["content"]:
                    page["content"] = page["content"].replace(old, new)
                    changed = True
            repaired = reparagraph(page["content"])
            if repaired != page["content"]:
                page["content"] = repaired
                changed = True
            actual_words = word_count(page["content"])
            if page.get("word_count") != actual_words:
                page["word_count"] = actual_words
                changed = True
        if changed:
            path.write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n")
            print(f"{path.name}: paragraph spacing repaired")


if __name__ == "__main__":
    main()
