#!/usr/bin/env python3
"""Elevate pallava 17_sandstone_quarry_edge.json from INDEX."""

import json
import re
from pathlib import Path

PAGES = [
    # Page 1 — open on Meenakshi refusal / Bhoopathy rush (dialogue in S1-3)
    '''"Cold face reads false," Meenakshi said, palm flat on the sandstone lip. "Wait for sun on grain."
"We wedge before clouds break," Bhoopathy answered, mallet already lifted. "Perumal's shrine does not wait on your palm."
"Your palm is not grain." Meenakshi traced a hairline with her nail, quartz spectacles speckled with ochre dust. "Seam here runs crosswise to your chalk. Not with it."

Anjali stood at the haul-road tally stone with slate in hand, twelve years old and fast on counts, faster when iron rang wrong. Inland sandstone, warm ochre, not the coastal granite sculptors chased into elephants. This pit fed shrine facing blocks, and grain lied if you rushed the read.

Bhoopathy had drawn his chalk line already—a confident diagonal following last week's good split. Meenakshi's hairline cut across it thin as a rice crack, visible now that dawn sun touched the upper face. Crosswise plane. Stone wanted to break along it, not along hurry.

"Seam is decoration," Bhoopathy said. "Wedge opens true line."

"Seam is seam." Meenakshi did not raise her voice. Quarry voice carried anyway. "Drive on cross grain and the lip groans. Men below hear groan with their legs."

Clouds sat low on the western ridge. Not rain yet, but the smell that came before northeast monsoon pushed inland. Rice pots steamed at camp edge. Oxen stamped in shade. Cotton cloth masks hung on a line for when the face opened.

Bhoopathy lined iron wedges on a skin like teeth. "Block on upper ledge goes today. Cart road must have load by dusk. Kadal's team at noon."

Kadal, haul boss, checked ox harness at the camp lip. "I will not stand under upper ledge if wedge rings wrong," he called, half joke, half habit. Ledge drops had killed a man's leg two seasons back. Everyone remembered sound more than names.

Bhoopathy waved him off. "Wedge rings right because I ring it."

Anjali's rope coiled at her hip—the ledge runner cord that let her swing tally close to the face. Today it felt like a question. She saw the hairline Meenakshi marked. Her stomach tightened. She should speak. She did not yet.

"Anjali, ledge count," Bhoopathy snapped. "Mark upper block as today's pull."

She chalked the board: upper ledge, one block, wedge line Bhoopathy's diagonal. Her hand hovered over the note column. Meenakshi's seam warning had no line on the slate unless Anjali put it there.

"Write the mark," Bhoopathy said. "Not your opinion."

She wrote the block count. Not the seam.

Wedge crew men tested irons on scrap stone, ringing them like bells before use. Good iron sang one note. Dull iron thudded. Bhoopathy's set sang, which made confidence easy and grain reading hard.

Anjali had run this lip six times in dry season. She knew the normal dust color when wedge found honest grain: ochre puff, light, settling fast. She knew the sound when block weight shifted right—a deep settle, not a groan. Her job was to mark those sounds on slate before haul, not to choose wedge lines. Still, her eyes kept returning to Meenakshi's hairline.

Meenakshi wiped dust from her lenses and walked the lip slow, feeling heat not yet in the stone. "Grain wants morning sun. Face still cool. Read false if cold."

"Read while we drive," Bhoopathy said. "Or read at the road."

Iron lifted. First wedge placed on chalk. Anjali's tally slate waited. Sun touched the upper seam. The hairline showed clearer: crosswise grain plane, hidden yesterday in shadow.

Meenakshi looked at Anjali once. Waiting.

Keyed hurry in the camp—mallet ready, clouds low, commission pressure. Bhoopathy refused to wait for Meenakshi's grain read on the face. The seam showed wrong in sun. Iron was about to choose for them all.''',

    # Page 2
    '''The first wedge ring echoed off the quarry bowl like a bell with a crack in it. Anjali felt it in her teeth. Bhoopathy drove iron into chalk line, mallet strokes steady, professional, wrong for the stone if Meenakshi was right.

Dust puffed from the seam—not the clean ochre of good cut, but a gray puff along the hairline crosswise to the wedge. Anjali saw it and stayed quiet one beat too long.

"Second wedge," Bhoopathy called.

Meenakshi stepped closer to the face, palm flat again. "Stop. Crosswise grain takes shear. Your line loads bad weight."

"Load after it splits," Bhoopathy said. "You said that last month on the lower face and block held."

"Lower face grain ran with chalk. This does not."

Anjali's chalk hovered over the tally slate. She could mark delay. She could mark seam risk. Bhoopathy's eyes dared her to slow the day.

Second wedge drove. Ring worse—higher pitch, shorter echo. Dust shifted along the crosswise seam like fine sand pouring from a cracked pot.

Kadal brought ox team to the haul road lip below the ledge, animals blowing, yokes creaking. He looked up at the upper block, then at Anjali. "Sound wrong," he said, not quite a whisper.

"Sound is work," Bhoopathy shouted down.

Kadal did not move the team under the overhang. "I haul when lip holds. Not before."

"Stand clear if you are a coward."

"Stand clear if I am alive." Kadal backed the oxen two lengths. Adult refusal from below: he would not stand under the ledge while doubt hung unspoken in dust.

Anjali's face burned. Kadal refused because she had whispered nothing loud enough to stop wedge. His no mirrored her silence.

Third wedge. Mallet pause between strokes. On the fourth stroke the block lip creaked—a long wooden groan from stone stressed along the wrong plane. Pebbles skittered down the face. A wedge crew man stepped back without being told.

Anjali's sick dread opened cold in her chest. The seam had spoken. Lip creak was language everyone knew.

Bhoopathy raised mallet for fifth stroke.

"Stop." Anjali's voice tore out sharper than she planned. "Crosswise seam. Meenakshi marked it. Lip creak on third wedge."

Silence on the ledge. Bhoopathy's mallet hung midair. "You tally. You do not wedge."

"I tally what falls." Anjali pointed at the hairline now visible as a mouth in the stone. "That falls wrong."

Meenakshi nodded once. "Named plain: shear along cross seam. Block drops in slab, not clean face. Men below die or limp."

Kadal from the road: "I said sound wrong."

Bhoopathy's anger showed in neck veins, not shouting. "We lose day. Shrine commission—"

"We lose men if lip goes," Meenakshi said.

Bhoopathy lowered mallet slow. "You confirm seam risk on record. Then we stop."

"I confirm." Meenakshi put her palm on the cross line. "Risk plain."

Bhoopathy still refused stop until Meenakshi spoke the words he could put on tally—adult gate, pride against pride. Anjali's late speech had opened the pause. Meenakshi's confirmation held it.

Wind shifted. Rain smell on it, faint, northeast coming. Block lip creaked again, softer, as if stone exhaled.

Work halted on the upper ledge. Wedges stayed driven but unmoved. Anjali's rope felt heavier at her hip. She had obeyed in haste by silence; now fear named the cost of haste.

Below, haul road empty of oxen under lip. Kadal had been right to refuse. Anjali had been wrong to wait.

Iron wedge rings left pale marks on the face where dust packed into metal scars. Anjali marked the third wedge stroke on her slate with a shaky chalk line. Not official tally—personal count. She had watched lip creak and still not spoken until the fourth stroke threatened.

Wedge crew men wiped sweat with dust-white arms. Nobody joked. Quarry humor died when lip groaned.

Meenakshi stood with palm on cross seam, eyes closed, reading vibration through stone the way some readers felt temple drums through floor boards. "Still shear," she said quietly. "Still wrong if you drive."

Bhoopathy heard and did not answer. His refusal to stop until she confirmed on record had finally arrived. Anjali's sharp stop had given him a face-saving gate. Pride cost time. Time cost commission pace. Men below stayed alive.

The quarry held breath between mallet and rain.''',

    # Page 3
    '''Bhoopathy's anger filled the ledge like dust—thick, visible, not yet thrown. "You stop my line on a reader's palm and a runner's mouth?"

"A runner's eyes," Anjali said. Her legs shook; she stood anyway. "Seam crosswise. Lip creak. Kadal would not haul under lip."

"Kadal is haul boss, not grain."

"Kadal is alive boss." Meenakshi kept her hand on the seam. "Block holds if we cut along grain truth, not along your hurry chalk."

Bhoopathy pointed mallet at the office post down at camp. "Shrine commission on that board. Late block means late cart. Late cart means foreman answer to Perumal's clerk."

"Late men mean foreman answer to widows," Meenakshi replied.

Rain smell strengthened on the wind. Not drops yet. The threat that turned sandstone slick and wedges loose.

Bhoopathy stared at the cross seam as if will alone could rotate grain. "Safer line where?"

Meenakshi took chalk from Anjali's belt and drew a new curve along the face—shallower, following grain parallel, more waste stone, slower cut. "Here. Slow wedge. Small iron. No fifth stroke today on old line."

"Waste is cost."

"Blood is costlier."

Anjali marked the new line on tally slate, hand finally steady. Ledge runner duty meant carrying truth to the office board as well as to the face.

Wedge crew pulled third and fourth irons from the bad line. Ring of removal almost as ugly as driving. Dust settled ochre on sweat.

Bhoopathy did not apologize. "Slow cut. Anjali, rope to the new chalk. Kadal, team back only when I call."

Kadal's reply from road: "Call when lip silent."

New wedge line marked. First small iron placed. Tap, not drive—grain reader's pace. Stone answered with a clean chip, not a groan.

Anjali swung tally rope to watch the lip from an angle Bhoopathy could not block. Her runner cord brushed the hot face. Sandstone grain glittered in sun, honest lines like wood in a plank.

By midday three small wedges opened the safer seam without creak. Block weight shifted inward, controlled, still one piece. Waste slabs peeled away down the haul chute, ox carts later, not now.

Anjali logged each small wedge stroke on the road tally copy as well as the ledge slate—numbers for clerk someday, proof that slow had replaced rush. Sandstone chips under her sandals felt like warm grit, not the sharp bite of granite dust she had once tasted at a coastal visit. Inland stone, inland rules.

Wedge crew drank buttermilk between strokes. Meenakshi checked grain after each iron removal, palm flat, nodding or frowning. Bhoopathy drove less, watched more. His hurry had nearly bought a slab drop. The safer chalk curve wasted a hand-width of facing stone. Waste sat in the chute, counted later as cost of truth.

Bhoopathy sweat through his cloth. "Tally note," he told Anjali.

"What note?"

"Foreman's rush on upper line stopped by grain read." His voice bitter. "Write it plain. Office post."

Anjali wrote on the quarry tally board at camp: rush line abandoned; safer cut in progress; cross seam confirmed. Public note. Cost to Bhoopathy's pride visible before rain.

Meenakshi signed with a dust thumb beside the note.

Bhoopathy watched and said, "Runner back to ledge tomorrow?"

Meenakshi opened her mouth. Bhoopathy raised hand. "I refuse ledge runner duty for Anjali until rains end." He looked at Anjali, not Meenakshi. "You spoke late. You tally at road only. Rope stays off your hip at the face."

Adult refusal landed like a dropped block. Anjali's ledge rope—the symbol of her place—would hang, not run.

"Rain has not started," she said.

"Rain starts in smell." Bhoopathy pointed at the ridge. "Rope off ledge until dry season returns. Road tally only."

First rain drops speckled the tally board ink. Anjali wiped them with her sleeve, smearing chalk. Strained repair in the quarry air: block holding on safer cut, foreman's rush noted, her ledge duty stripped before the storm.

Meenakshi touched her shoulder once, quick, then withdrew. No sermon. Only fact: grain truth had cost speed and rope both.''',

    # Page 4
    '''Slow cut continued into afternoon, small wedges, small chips, sandstone singing the right note when iron found grain. Anjali worked road tally while oxen waited—counting waste slabs, marking haul times, no ledge rope at her hip.

Kadal loaded lower waste first, keeping team clear until Bhoopathy called lip silent. When the upper block finally eased free on the safer seam, the sound was a satisfied split, not a groan. Men on the road cheered once, then remembered to be ashamed of cheer when fear had almost killed them.

Block sat intact on the ledge lip, ochre face wide enough for shrine facing. Weight true. Grain true. Hours lost.

Bhoopathy ordered chocks and roll bars. "Haul at dusk if rain holds."

Rain did not hold. By late afternoon gray sheet moved across the ridge. Drops thickened. Quarry camp covered rice pots. Iron tools went under skin roofs.

Anjali ran final tally to the office post—a timber frame at camp center where commission boards hung. She wrote haul ready, safer cut complete, block holds. Beside it, foreman's rush note from morning already dried streaked.

Bhoopathy came down from the face dust-white. "Hang her rope here," he told the office boy. "Ledge rope on post until rains pass."

Anjali uncoiled the cord from her hip. Ledge runner rope, braided cotton and hide grip, stained with a season of chalk. She hung it on the office post nail where tools awaiting discipline went.

Public mark. Road tally only until dry season.

Meenakshi reviewed the quarry tally at the post, spectacles speckled with rain. "Block holds. Rush noted. Rope hung."

"Sign her back to ledge when?" Anjali asked.

Meenakshi looked at rain, at rope on post, at Bhoopathy's closed face. "Dry season. Not before audit of face after storms."

"I held block by speaking."

"You spoke after third wedge." Meenakshi's refusal was quiet, not cruel. "Ledge runners must speak at hairline, not at creak. I will not sign you back to ledge before dry season."

Another adult refusal. Anjali swallowed rain taste. Block whole, men unhurt, commission alive on a slower clock—and her rope dripping on a nail.

Ox team hauled the block down the road in rain, chains singing, wheels cutting mud. Kadal walked beside lead ox, hand on yoke, never under lip. Anjali counted turns of the wheel at the tally stone by the camp gate, numbers her new kingdom until rains ended.

The block rode the cart lashed with hide ropes, ochre face forward, rain darkening it to copper. Children at camp edge stared. A facing stone that size was wealth on wheels. It had almost been a tombstone for someone below the lip.

Anjali's tally slate filled: wheel turns, mud depth, chain checks at each pause. Road tally was slower work than ledge swing, more arithmetic, less rope song. Her thighs missed the lip climb. Her hands kept busy anyway.

Quarry tally bore foreman's rush note in chalk under wax skin to protect from wash. Anjali's ledge rope hung on the office post, dripping.

Bhoopathy passed the tally board without greeting Anjali. Refusal of warmth, maybe punishment, maybe his own shame at nearly driving bad iron.

Block rolled toward shrine road, intact. Rain fell. Quarry crews on lower faces drove iron under skin roofs. Anjali's world shrank to road counts and a rope she could see but not wear.

At dusk she stood under a skin roof, watching water run off sandstone dust on her feet. Grain remembered in chalk on the office board. Rush remembered in a public line. Rope remembered on a nail.

Kadal passed with an empty cart returning from shrine road, mud on wheels. He nodded once at Anjali, at the rope on post, at the block story everyone knew. No speech. Quarry men saved each other with sound and refusal, not compliments.

Tomorrow she would tally at road while others ran ledge. Cost visible, block saved, voice bought late.''',

    # Page 5
    '''Dry season returned in name before weather fully obeyed—camp talk said rains had "passed" when mud firmed enough for carts. Anjali had tallied at the haul road through six weeks of reduced duty, counting slabs, never the lip.

Her ledge rope still hung on the office post. Rain had darkened the braid; sun had dried it stiff. Everyone who entered camp saw it.

The upper block from safer cut had reached the shrine commission without crack. Message came back on a palm leaf: facing stone accepted, slow haul forgiven, quarry tally note read by clerk.

Forgiven commission did not mean forgiven runner.

Anjali brought midday tally to the office post. Bhoopathy stood there with mallet calluses freshly cut—lower face work, not upper glory. He read her road counts without looking at her.

"Block holds on shrine wall," he said. Flat.

"Good," Anjali replied.

"Good does not return rope." He touched the hanging cord. "Rains passed by calendar. Meenakshi audits face tomorrow. You stay road until she signs."

"I spoke. Block held."

"You spoke late."

Meenakshi arrived with quartz lenses wiped clean. She walked the upper face audit slow, rain-streaked stone now firm, old cross seam visible like a healed scar. She tapped safer cut line, nodded, chalked approval on the office board.

"Face sound," she told Bhoopathy. "Rush line ghost only in waste chute."

"Runner?" Anjali asked.

Meenakshi looked at the rope on post. "Ledge runner duty stays barred until dry season audit complete. Road tally continues this week."

"I audited face."

"Audit completes at dusk sign-off. Not before." Meenakshi refused the return before Anjali finished hope. "You want ledge, speak at hairline next life. This life, road."

Kadal passed with ox team, nodded at Anjali—respect without rope. "Block on shrine road. Legs still mine."

Thin relief. Block saved. Commission met. Anjali's ledge rope still on nail.

Dusk sign-off came with Meenakshi's dust thumb on the audit line. She did not lift the rope from post. "Road through month end. Ledge review at dry season festival."

Bhoopathy wrote foreman's rush permanently on quarry tally under wax: stopped upper wedge on cross seam; runner late speech; safer cut held. Public record beside Anjali's counted hauls.

Festival week Anjali tallied ox turns while ledge runners swung on fresh ropes above. Her rope hung darker, a label anyone could read without words.

Shrine commission sent a second note: no fine for delay. No bonus for save. Neutral accounting, adult world.

On the last festival day, block story had already traveled camp to camp—lip creak, cross seam, rope on post. Anjali ate rice at the feast edge, jaggery sweet on tongue, dust still in nails from road stone. The feast drums sounded far off, celebration for dry season, not for her.

Bhoopathy passed the tally board where she marked evening counts. He did not say her name. Did not say good work. Refused greeting at the tally board as if speech cost him grain.

She marked the count anyway. Ox carts out. Waste slabs down. Upper face quiet.

Meenakshi came at moonrise, took the rope from post, laid it across Anjali's palms—not wearing it back, only returning object to owner. "Road month ends tomorrow. Ledge review still dry season clerk pass. Rope yours. Hip not yet."

Rope in hand, not on hip. Block holds after safer cut; foreman's rush on quarry tally; ledge rope hung on office post through rains, now returned but not restored.

Anjali coiled the cord slow. Grain remembered in chalk on the board. Rush remembered in wax. Her body remembered lip creak.

Quarry bowls rang with iron on lower faces. She would tally road tomorrow, maybe ledge after clerk pass, maybe not. Cost still visible in barred weeks, public rush note, Bhoopathy's silent refusal at every dusk count.''',

    # Page 6 — ONE living probation beat (Dull Note style)
    '''Clerk pass came on a bright morning that dried mud to pale crust. Perumal's quarry clerk—a small man with iron stylus and no praise—read the rush note on the tally board, read Meenakshi's audit lines, read haul counts from road weeks.

Anjali stood with rope coiled at her side, not her hip.

"Block on shrine," clerk said. "Rush noted. Runner late."

"I spoke before drop."

"Before drop is not at hairline." Clerk scratched palm leaf. "Ledge runner duty: restore with probation. One month road lead on counts, no lip swing."

Probation, not restoration. Cost continuing.

Bhoopathy signed the clerk line with dust thumb. Meenakshi signed. Kadal witnessed. Anjali signed last.

They had written rope hung on office post into the permanent quarry tally wax when rains ended. Memory public even when nail empty.

That afternoon Anjali took her place at the gate tally stone where wheel ruts were measured against last season's cuts. The stone was granite dragged up from a creek bed, flat on top, with three shallow grooves worn by cart wheels in dry years. She knew each groove by touch. Today the deepest rut held rainwater from dawn, brown as strong tea.

Two younger runners swung on fresh ropes above the upper lip—boys she had trained last year, light on the cord, quick with chalk. She heard their irons tap the face and flinched before she could stop herself. Lip creak lived in her shoulders now, a muscle memory that had nothing to do with the safer seam gleaming copper in slant light.

She counted cart wheels instead. One rut deep from last night's rain. Two shallow from waste haul. She pressed a stick into mud and marked depth on her slate while the boys' ropes sang overhead, creaking on the hide grips the way all quarry ropes did when weight shifted.

Meenakshi passed on the audit walk, spectacles on a string, palm brushing the cross seam scar without slowing. She nodded at Anjali's slate numbers and kept walking. No smile. No scolding. Audit complete did not mean forgiveness complete.

Anjali's coiled rope sat in her lap, braid stiff from weeks on the post nail, smelling of rain and old chalk. She uncoiled a hand's width and recoiled it while waiting for the next cart, a habit with no job attached. Hip empty. Arms busy.

Bhoopathy came down from the face at dusk with waste count on his tongue. Dust white to his elbows. He stopped at the tally board, read her numbers, tapped the wax line where foreman's rush sat permanent under fresh skin. He did not look at her.

"Three slabs short in chute," he said to the air between post and stone. "Recount at dawn."

"Recounted twice," Anjali said.

He walked on without answer. Refusal held, daily, ordinary as dust.

She watched him go toward the rice pots, mallet still in hand though the day was done. Above, the younger runners came off the lip, laughing about a chip that had sung true. One glanced at her coiled cord and looked away fast, as if probation were catching.

Kadal rolled an empty cart past the gate stone, mud flaking from wheels in pale curls. He did not stop. He did not need to. Block on shrine road. Legs still his. Her count still honest.

Sunset turned the safer-cut face copper. Cross seam visible like a healed scar in the last light. Anjali wrote final wheel ruts for the day—depth, cart count, mud note—rope heavy in her arms, hip empty, iron still ringing somewhere below where men who had not heard lip creak drove wedge into honest grain.

She walked back to camp with slate tucked under arm and rope coiled against her ribs. Probation month stretched ahead like a haul road: straight, necessary, not yet lip.''',
]


def wc(text: str) -> int:
    return len(text.split())


def main() -> None:
    path = Path("data/agent_stories/pallava/17_sandstone_quarry_edge.json")
    data = json.loads(path.read_text())

    pages_out = []
    for i, content in enumerate(PAGES, 1):
        content = content.strip()
        w = wc(content)
        pages_out.append({"number": i, "content": content, "word_count": w})

    data["pages"] = pages_out
    data["qa_feedback"] = "Elevated by Grok 4.5 INDEX patch; prose by Composer 2.5"
    data["revision_count"] = data.get("revision_count", 0) + 1

    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")

    counts = [p["word_count"] for p in pages_out]
    print(f"Word counts: {counts}")
    bad = [p for p in pages_out if not 620 <= p["word_count"] <= 820]
    if bad:
        for p in bad:
            print(f"  OUT OF RANGE page {p['number']}: {p['word_count']}")
    else:
        print("All pages in 620-820 range")

    full = "\n".join(PAGES)
    for banned in ["Work continued", "Marked caution", "Sir"]:
        n = full.count(banned)
        print(f"{banned!r}: {n}")

    # opening check
    p1 = PAGES[0].strip()
    first_three = " ".join(p1.split("\n\n")[0].split()[:40])
    print(f"Opening: {first_three[:120]}...")


if __name__ == "__main__":
    main()
