#!/usr/bin/env python3
"""Pad Maurya 07-09 pages to 620-820 words with new beats."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAURYA = ROOT / "data/agent_stories/maurya"

PADS = {
    "07_alms_bowl_count.json": {
        3: '''
At the oil-seller's door a merchant's wife tried to press two scoops into Tissa's bowl because her husband had profited on the highway that week. Tissa accepted one and returned the second with joined palms. "House first," he said, and the words sounded noble until Bodhi remembered Tissa had wanted to trade bowls an hour ago.

Soma stopped the line at the canal steps where washerwomen beat cloth on stone. "Sit," he told the novices. "Count breath, not grain."

Bodhi sat. His knees complained. Tissa fidgeted. Soma watched the canal water slide past without sermon. When they rose, rear place felt heavier—not the bowl, the rank.

By the time they reached the vihara gate, sun had burned brick dust into every crease of Bodhi's feet. Tissa's bowl held honest plenty. Bodhi's held honest little. Soma inspected without restoring second place. "Hall," he said. Scraped ego was not a lesson title Bodhi would speak aloud, but his throat still held the mid-round quarrel like a fish bone.''',
        4: '''
Novices copied lines while mosquitoes found ankles. Bodhi's hand shook on the stylus. He wanted Soma to call his name for correction that sounded like praise. Soma called other names instead—missed syllable, flat tone, hurry in the breath.

After lamps, Bodhi returned to the scrape list. Three more bowls had arrived from traveling monks who had cracked rims on road stones. Sand hissed. Water jar sweated in heat. From the stupa scaffold, mortar boys shouted counts in a rhythm that mocked his counting habit.

Soma returned once more before full dark. "You still want words?"

"I want to know if refusal was enough."

"Enough for the thin house. Not enough for your pride. Scrape until the list is clean. Then sleep if bell allows."

He left. Bodhi scraped until moonlight made clay gleam like wet skin. Praise words had not come. Chore list had. The hall behind him held Tissa's even breathing and the kitchen novice's snore. Bodhi's mat would wait. Rear place at dawn would wait. Fortnight had not officially started in speech, but his hands already knew the count.''',
        5: '''
A donor's wife came to the kitchen with a question about which novice had refused her cousin's second scoop yesterday. Cook pointed at Bodhi without ceremony. The woman bowed. "My cousin slept with a full pot because of you," she said. "She asked me to say that."

Bodhi joined palms, unsure if the sentence was gratitude or test. "Tell her the rule held."

"She knows." The woman left a small bundle of tamarind on the bench—not for Bodhi alone, for the common pot. No triumph. No tally. Just sour fruit for everyone.

Afternoon round repeated the loop. Thin house. One scoop. Smile. Pass. Tissa withheld front tips and accidentally taught Bodhi more than speed ever had: which doors gave from fear, which from faith, which from competition with the house next door. Bodhi stopped caring about Tissa's scoops by the fourth door. His own bowl's honesty became the only measure that did not shame him.

When inspection came at gate, Soma's eyes lingered on Bodhi's light bowl one breath longer than on Tissa's. Still no restore. Still no speech. Light bowl weight in palm. Sand under nails. Fortnight counting in bones.''',
        6: '''
The guest monk whose bowl Bodhi scraped at night left before dawn with a cracked rim mended smooth. He touched Bodhi's shoulder once. "Clay remembers hurry," he said, and walked into lane mist without waiting for answer.

Fortnight notice came on palm-leaf strip nailed beside the scrape list—names, dates, duties. Bodhi's name sat under lead barred. Tissa's under second place held. Kitchen novice's under temporary lead until river journey. No speech about fairness. Just ink.

Bodhi carried water jars, swept brick dust, scraped clay, walked rear on the dawn round, ate from common pot, copied palm-leaf lines with sore thumbs, and slept when bell allowed—which was later than Tissa, earlier than Soma, exactly where rear place put him.

On the fourth morning a mortar boy dropped lime near the gate and cursed novices for blocking path. Soma made Bodhi carry the lime load up scaffold stairs as extra chore—not punishment, labor. Bodhi's shoulders burned. From height he saw Magadhan lanes like palm-leaf lines—houses, canal glint, market smoke. Alms route was a small thread in a large cloth. His count had made it smaller still.

Tissa passed below with bowl at second rank, not looking up. Bodhi set lime where mason pointed and descended without calling down. Lead place gone. Fortnight begun. Scrape sand under nails. Light bowl at inspection. Soma silent on restore. Tissa asleep early in hall while Bodhi finished scrape list by lamplight.

When the last bowl rang clean under his thumb, Bodhi hung it on the rack and stood in dark vihara courtyard listening to stupa ropes creak. Alms walk ended light. Cost stayed visible—rear rank, barred lead, sore hands, no praise speech. He went to mat when bell finally said stop, and slept with empty palms closed like bowls that had learned stop.''',
    },
    "08_canal_notch_tax.json": {
        1: '''
Dhara's mother joined at the bund with a coil of marked rope—the same rope Bala used at inspection, fibers stiff from canal water and sun. She did not shout at Khet. She laid rope along the board notch and let the gap speak.

Khet looked at the rope and at his peg. "Rope stretches in wet."

"Wax does not," mother said. "Your seal sits above fair."

Poori's twins dragged a basket of cut reeds uphill, bare feet slipping. Downstream wheat leaves curled like closed hands. Dhara thought of tax grain in the store jar at home—measured at dawn, already feeling light—and of Bala's chalk waiting on the pillar if harvest failed.

"We can argue wax until Bala walks," Dhara said. "Or we can clear jam and open fair."

Khet tapped his boot on bund clay. "Clear without opening my notch."

"Cannot clear without flow."

"Then fail."

He left them at the feeder mouth with reeds and anger. Dhara waded in. Mud cold on calves. Iron hook caught reed root. Pressure built behind jam like breath held too long. Fields wilted with each minute. Tax tally stick waited in Bala's belt somewhere on the path. Contested fear sharpened into work—hooks, scoops, sun climbing, neighbor refusal hard as peg wood.''',
        4: '''
Mother rewrote the store tally on the pillar foot—scoops in, scoops owed, common loan balance—in chalk small enough to read up close and blunt enough to shame from lane distance. Children from other houses passed on the way to the well and read the marks without asking.

Poori brought twins to help carry store grain home. One scoop each, cloth slung on shoulders. "Payback starts now," Poori said. "Before feast, before pride."

Khet's wife brewed at her plot edge without sharing steam. Festival barley talk at the well went on without Dhara's mother in the circle. Someone mentioned new moon song. Someone else glanced at Khet's fire and lowered voice. Bitter order had a sound—compliance in water, silence in greeting.

Bala's runner returned at dusk to check seal wax. Intact. He chalked a tick on store door. Khet signed witness leaf with stiff wrist. When runner asked him to carry word to Dhara's house about loan credit, Khet sent a boy. Himself he kept at field edge, eyes on fair flow, mouth shut.

Dhara carried her scoop home past the short mark. Moon rose on canal water that finally shared because clay forced it. She ate barley gruel thin and honest. Cost had landed—pillar cut, store debt, neighbor cold. Fields drank. Peace did not.''',
        5: '''
Rain one night thickened common store smell—wet thatch, grain breath, clay floor—but did not refill slats. Dhara's mother counted jars twice by lamplight. Father's highway strip said work extended, wages fair, home later. Short mark on pillar looked darker when wet.

Poori tried speaking to Khet's wife at the well. Got a nod without words. Festival barley brew plans moved house to house like gossip with steam. Khet's lane fire burned bright. No cup crossed to Poori's stone. No sack appeared at Dhara's door.

Bala's clerk posted loan schedule on store post—half harvest payback, short pillars first. Dhara's house name third. Each returned scoop made chalk smudge lighter on debt line and heavier on memory. Vira from potter's lane said at the bund, "You paid fair in bad season. My loan trust notes that." Small comfort. Not warmth.

Dhara worked plot until shoulders burned. Fair water made honest mud. Wheat heads filled enough to eat, not feast. She smiled at store bench when carrying tax grain because fear had loosened—not joy, survival. Khet passed on bund path, peg at wax, eyes forward. Silent pass. Fortnight counting. Common store lighter. Festival barley withheld without speech needed.''',
        6: '''
Inspection week brought Bala's clerk, not Bala—wax compared, notch measured, seal ticked on store door. Khet signed witness leaf without looking at Dhara. When clerk asked him to pass loan credit word, he sent a boy again. Himself he kept at field edge.

New moon eve, other lanes brewed festival barley. Laughter carried. Khet's fire bright. No cup crossed boundary stone. Poori counted fortnight on fingers at canal mouth—two days left by her reckoning, cold already settled like silt.

Dhara carried last tax scoop honest. Clerk chalked return on pillar. Short mark smudged but legible. Debt down. Greeting still withheld. She walked home through fair water sound—wooden teeth murmuring, wheat rustling, Khet's silent boots on parallel path.

Mother stirred thin brew with pepper borrowed from Vira. Father's mat empty. Stars caught wax on notch board. Share held because seal forced it. Neighbor cold held because pride could afford it. Dhara washed mud from elbows, touched pillar cut line once, and slept knowing unfinished peace was the only peace on offer—fields green enough, store lighter, short mark visible, Khet's festival barley gone elsewhere, fortnight almost done, healing not promised.''',
    },
    "09_mint_assay_fire.json": {
        1: '''
Charcoal boys crossed the yard with baskets on their shoulders, eyes flicking to the punch block and away. Rupin's uncle had died with honest ring still in his ears; Rupin wanted that sound today, not clerk delay. Hiranya had smelled lead at the melt—Rupin knew now—and had still let him reach for die to test whether pride would confess before fire did.

Market quarter noise drifted over mint wall—ox bell, measure shout, cloth seller arguing fold count. Chandra tapped foot. "Merchant pays tax with our coin or river coin. His choice if we nap."

"Mint does not nap," Hiranya said. "Mint assays."

Rupin heard refusal in every syllable. Hiranya would not stamp. Chandra would not wait forever. Fire waited with open bed. Rupin lifted die anyway—contested pride made his wrist fast. One strike. Soft thud. Mark deep. Lie visible.

Assay cup took the punched blank. Glow climbed. Metal bent at lip. Slump followed. Hiranya took punch to hook. Chandra's face closed. Clerk footsteps would come next. Rupin stood with empty hands and full consequence, watching true silver hold shape in the next cup while his ruined piece cooled like accusation on stone.''',
        2: '''
Mint yard smelled charcoal, oil, and the sharp edge of clerk ink. Boys whispered when they passed assay corner—soft blank story traveled faster than bellows air. Rupin's ears burned. Hiranya made him read assay color aloud until voice stopped shaking.

"Pale cherry."

"Deeper."

"Straw along face."

"Assay."

Cup glowed. Hold. Ring when cool. Again. Again. Merchant runner arrived twice—message, threat, message. Hiranya sent the same answer: honest or waiting.

Clerk wrote soft failure on palm leaf with reed scratch that sounded like wasp. "Display above door," he said. Rupin wanted to hide ruined blank in back store. Clerk refused. "Door teaches."

Chandra loaded charcoal with slam that said what mouth would not. "River quarter wins if we teach slow."

"River quarter eats soft coin and loses fingers in market rope," Hiranya replied.

Afternoon assay practice blurred—glow, hold, ring, log line in head before log book existed. Rupin's wrists ached from watching. Hot failure sat in chest without pretty name. Punch stayed on hook. Merchant waited. Confession and nail waited too.''',
        3: '''
Ledger bench held palm leaves stacked like accusations—out-orders, witness proposals, merchant names in clerk hand sharp as die edge. Hiranya signed while Rupin melted second blank alone. Temptation returned with each charcoal breath: punch quiet, deliver, erase morning mistake.

He fed measure honest instead. Third blank. Fourth. Ring true on each. Between heats he wrote color notes on a scrap palm strip the way uncle had—cherry, straw, hold—so hands would not lie when eyes tired.

Hiranya returned, assayed without praise, grunted at hold. Chandra paced the door counting merchant footsteps on packed earth outside. A charcoal boy paused to stare at ruined blank cooling on stone, then ran when Hiranya looked.

"Confession on leaf," clerk said.

Rupin spoke lead pinch, early punch, bent silver. Reed scratched. Chandra watched from door with merchant anger still boiling in stance. Full afternoon lesson refused again—tomorrow witness log, today nail.

Hiranya hung punch on hook within Rupin's reach and did not comment. Test without speech. Rupin left die untouched.

Lamps lit. Rupin carried ruined blank to door. Nail hole waited above lintel where warnings hung for every carrier to read. Solo punch already barred in speech if not yet in ink. Assay alone had almost been enough. Almost was how soft coin happened.''',
        4: '''
Dawn hammer freeze lived in wrist memory—die aligned, Hiranya's hand on bone, stop before strike. Taut choice repeated at each blank stack. Rush temptation visited and lost.

Clerk read witness rule cold: two signatures, weekly log, no solo punch. Merchant came himself—cloth stick in belt, guards at lane mouth—looked up at nailed soft blank, cursed, left without coin. River quarter whisper followed his sandals.

Rupin logged first line under bent silver—heat number, ring true, names. Hand shook. Hiranya refused soft restore when month asked early. "Log means log."

Chandra punched clean dies under watch—steady ring, true mark, out-orders still held to clerk pace. Careful blank cooled beside ruined one. Cool edge fogged breath. Public mark taught carriers more than sermon could.

Afternoon re-melt of bad batch into store ingot—honest charcoal, no punch for Rupin. He stopped mid-hammer twice when alone, set tools down, breathed. Clerk would not hide soft blank in back room. Door display stayed. Confession done. Month clock started.''',
        5: '''
Week closed thick on clerk bench—palm leaves, wax seals, witness lines in Rupin's hand learning uncle's slant. Hiranya signed first each day. Rupin signed second until thumb cramped. Soft blank stayed nailed. Solo punch stayed barred.

Merchant sent third threat—amatya clerk mention. Hiranya sent assay report and nail location. Threat returned silent. Chandra worked clean dies with strokes Rupin used to own—ring true, mint mark biting, out-orders leaving in ones and twos under witness eye.

Each out-order required two names on the leaf before coin left the bench. Rupin wrote heat numbers until numbers blurred. Clerk initial sat beside each line like a second nail.

"Solo restore?" Rupin asked at week end.

"Month means month," Hiranya said. "Log does not lie for friendship."

Salt lane merchant read witness leaf, looked at nail, nodded once. "Slow coin beats soft coin." Waited without praising Rupin. Business only.

Rain on mint roof packed earth smell through vents. Assay hissed. Rupin cooled stacks, logged heats, watched Chandra punch while wrists itched for die. Itch went to log lines. Sticky debt shape—work continuing, trust partial, nail staying, out-orders trickling honest while river quarter whispered.''',
        6: '''
Month midpoint. Witness book thick. Soft blank bent in lamplight above door. Solo punch barred three weeks more by Hiranya's count. Chandra took clean dies for salt merchant—two coins witnessed, one held for next assay window. Out-orders trickled. Honest delay taught carriers to read nail before complaining.

Cloth merchant's runner stopped looking angry and started looking tired. He read witness leaf, touched nail once, left without coin. River quarter gained nothing from mint delay except gossip.

Rupin logged line six as rain eased—heat number, ring note, clerk initial. Early solo restore refused again when he asked at dusk. "Log," Hiranya said. Month not done.

Hiranya refused the next three out-orders until weekly assay witnesses were logged clean—a rule spoken cold at bench while Chandra stood with empty carry cloth. Orders held. Market waited. Nail stayed.

Second merchant waited without threat. Amatya office received delay report and assay strip. No punishment yet. No praise either. Mint air tasted charcoal and true ring.

Rupin sat at log bench, opened witness book, wrote while Chandra's dies sang at block Hiranya guarded. Nailed blank caught firelight. Wrists remembered stop. Silver had confessed in cup. Punch would wait until log and month said otherwise. Sticky debt continued—visible, earned, public.''',
    },
}


def pad_page(content: str, extra: str) -> str:
    return content.strip() + "\n\n" + extra.strip()


def main():
    for fname, page_pads in PADS.items():
        path = MAURYA / fname
        data = json.loads(path.read_text(encoding="utf-8"))
        for pg in data["pages"]:
            n = pg["number"]
            if n in page_pads:
                pg["content"] = pad_page(pg["content"], page_pads[n])
            w = len(re.findall(r"\b[\w']+\b", pg["content"]))
            pg["word_count"] = w
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        counts = [pg["word_count"] for pg in data["pages"]]
        print(fname, counts)


if __name__ == "__main__":
    main()
