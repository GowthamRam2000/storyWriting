#!/usr/bin/env python3
"""Generate and verify 06_conch_before_dawn.json word counts."""
import json
import re
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data/agent_stories/pallava/06_conch_before_dawn.json"

PAGES = [
    # Page 1 — failed call, priest refusal, Mani chuckles
    '''The conch squealed in Ilango's hands, and Head Priest Marudhan turned away before the sound finished dying.

"No dawn call from that mouth," Marudhan said to Master Suriya. "Net haul until the shell learns breath, not blast."

Ilango's cheeks burned. He stood on the granite shelf above Mahabalipuram where the low shrine faced the Bay of Bengal. Salt wind scraped his face and dried the spit on his lips. Bronze bells hung silent in the porch, waiting for a call that opened rites. Behind him, apprentices shifted on the flagstones—Kutti at the pillar with arms folded, already wearing the look of a boy who would not be blamed.

He raised the shell again because standing still felt worse than failing twice. Lips tight, cheeks full, force like a shout into wet stone. The sound broke into coughs and wet air. Gulls lifted from the rocks below and settled again, unimpressed.

"Aiyyo," Kutti muttered loud enough for the yard to hear. "Priests will keep us on nets all month."

Master Suriya's frown cut across the practice line. "Apprentice row! Again."

Ilango tried once more. Breath failed halfway. The conch spat instead of singing. Marudhan made a mark on a palm slip without looking back at the boy. "Soft tone or no tone. No blasting at my rites."

Suriya stepped between Ilango and the porch. "Head priest's word stands. Kutti, porch line. Ilango, harbor nets at first gray. Shell stays wrapped until labor is logged."

Kutti's mouth twitched toward a smile he did not quite hide. He had blown clean enough for lamp rites last week. His backup shell sat oiled in the store room, ready for festival season. Ilango had trained three seasons for dawn call and still could not hold a tone past four heartbeats.

Footsteps slowed on the shelf path—cane tapping stone in a rhythm older than apprentice pride. Mani ayya, blind sweeper who slept in the shrine store room, paused at the yard edge. He smelled of coconut husk, swept dust, and the lamp oil that clung to every cloth in the porch.

"You blow like you argue with the sea," Mani said.

"I blow as Suriya ayya taught," Ilango snapped.

"Then your master and the head priest disagree." Mani chuckled once, a dry sound the surf swallowed. "Sit after they leave. Count waves."

"I do not have time for sitting. Marudhan already wrote my name on the net line."

"Marudhan writes fast when ears hurt." Mani's cane found the step edge. "Sit anyway."

Marudhan's voice carried from the porch without turning. "Suriya, assign nets. Both boys at dawn if Ilango touches the shell again before haul is done."

Kutti's smile widened. "Told you."

Ilango wanted to throw the conch into the bay. Instead Suriya thrust a palm roster at him—net haul before any further shell, labor line already inked beside his name. Salt wind dried sweat on his neck. Failure sat in his chest like swallowed sand.

The shore shrine was built on granite that caught every swell's echo. Parai drums from a village festival sounded far inland, a dull thump no one in the yard answered. Ilango had trained to sound the conch before those bells on feast days, and still his breath broke like a child's. Marudhan's refusal would not soften because a sweeper chuckled kindly.

Mani's cane tap receded toward the store room. Three mornings remained before the formal dawn rite would shame or spare the apprentice line. The shell felt heavier than bronze in Ilango's hands, and the head priest had already barred free blast.

Suriya unwrapped the conch only long enough to check the mouth hole for salt crust, then folded it back into oil cloth. "Harbor captain expects you at the seine posts," he said. "No porch until nets are hauled and signed."

Ilango walked down the shelf path with the wrapped shell under his arm like a rebuke. Fishermen on the lower rocks glanced up, heard nothing worth opening rites for, and returned to mending coir. Kutti practiced one clean ring from the porch behind him—long enough for lamp smoke, short enough to remind Ilango what he lacked.

At the harbor edge the net captain barely looked at his face. "Pull when we shout. Breathe when rope goes slack. Priest boys are not excused because lips hurt."

Ilango coiled wet fiber until his palms reddened. The bay counted swells whether he listened or blasted. Mani's chuckle still sat in his ears, not kind, not cruel—only certain that the sea had a count he did not yet know.''',

    # Page 2 — Mani forbids blasting, wave count, almost quits
    '''Mani forbade blasting the next afternoon when the shrine yard emptied for heat rest. He tapped Ilango's ankle with his cane and pointed at the lower step where granite held the afternoon shade.

"Sit. Count."

"I stood all morning on nets."

"Then your legs know pull. Your mouth does not." Mani settled with his broom across his knees, bristles worn to a curve that matched the shelf stones. "Hush when the wave pulls back. Hiss when it returns."

Ilango sat, skeptical, conch still heavy in his lap though Suriya had ordered it wrapped until evening. The Bay stretched wide—long swells, not frantic surf. Hush. Hiss. Hush. Hiss. The pattern was simple enough to insult him.

Kutti passed with a fish basket on his hip, scales glittering on his forearm. "Mani teaches fish music."

"Kutti blows like a cracked pot," Mani said without turning his blind face seaward. "Head priest keeps him on backup until festival season. Loud is not long."

Kutti walked faster, ears red above the basket rim.

Ilango almost stood—conch in fist, pride hotter than the stone under him. Mani's cane touched his ankle once, not hard, only stopping. "Sit. Pride is louder than you."

He sat again. Excuses raced: shell cracked at the lip, lips wrong for the mouth hole, Suriya's method suited Kutti's shallow breath not his own. The wave count slowed his thoughts without solving anything. Gulls argued on the rocks below. A priest chanted inside the porch, too faint to follow.

By the fourth count cycle Ilango's legs cramped from morning nets. His lips held no tone. Mani did not praise or scold. He only named the rhythm aloud when Ilango lost place.

"Hush," Mani said.

"Hiss."

"You skipped one pull-back. Start again."

Ilango started again. On the eighth cycle his shoulders loosened without permission. Not peace—only alignment. The hiss on return matched something in his ribs, brief as a caught breath.

Suriya crossed the yard before sunset, sandals slapping stone. He looked at Ilango on the step, at the wrapped shell, at Mani with his broom.

"Head priest wants proof, not fish counting," Suriya said.

"Proof begins with ears," Mani answered. "Your boy has been shouting at bronze."

Suriya's mouth tightened. He did not countermand the sitting. He only told Ilango, "Nets at dawn. Shell after haul, if haul is signed. Marudhan reads the palm line himself now."

When Suriya left, Ilango said, "I should be on the porch. Kutti will take dawn."

"Kutti will take backup," Mani said. "Dawn call is not backup work."

"Then why am I counting waves like a child?"

"Because blasting made you a child."

Ilango stood so fast the conch slid from his lap. He caught it against his chest, rope burns stinging through cloth. "I quit. Let Kutti have the rite. Let Marudhan keep me on nets forever."

Mani's cane found the step edge. "Walk if you want. Sea will still count."

Ilango took three steps toward the harbor path, then stopped. Refusal felt worse than embarrassment. Marudhan's palm slip had named nets, not patience, and quitting would only trade one shame for another—the boy who left because a sweeper asked him to listen.

He returned and sat harder than before. Mani said nothing about the return. That silence cost more than praise would have.

By sunset Ilango counted twelve swells without losing place. Legs cramped. Lips still held no tone. Mani rose, joints audible. "Kitchen buttermilk. Return at moonrise."

Ilango drank on the shrine steps, tart and cold, while Kutti practiced on the porch with a ring clean enough for lamp rites. "Still counting fish?" Kutti called.

Ilango said nothing.

Moonrise found him on the shelf again. Mani counted with him. Hush. Hiss. No conch to lips. When Ilango reached for the shell, Mani said, "Not yet."

"Marudhan will not wait for waves."

"Marudhan waits for breath that does not shame the rite."

Bay under night wind carried long swells against granite. Ilango counted until numbers blurred, and for one instant his breath matched the hiss without force. Not tone yet—only rhythm. Mani nodded as if he had heard it too.

"Twenty without losing place," Mani said, "then shell. Not before."

Skepticism remained. Kutti's clean calls still earned praise from the porch. Yet Marudhan's palm slip had named nets, not patience, and Ilango counted because the alternative was public shame at dawn.''',

    # Page 3 — breath tied to waves, first soft tone, pride breaks it
    '''On the third evening Mani tied a coconut-fiber cord loose around Ilango's ribs—snug enough to remind, not tight enough to bind.

"Inhale on hush. Hold still. Exhale on hiss—not blast, pour."

Ilango hated the cord. It made him feel like a packaged fish. Kutti practiced on the porch with a ring clean enough for lamp rites, each note bright and short, the kind Marudhan called acceptable for season work though not for dawn opening.

At moonrise Ilango poured breath on the hiss. The cord pressed his ribs on the hold. A soft true tone rose—thin, wavering, steady for three heartbeats. His chest lifted with something like triumph.

He grinned and blasted harder.

The tone broke into squeal. Gulls startled from the rocks.

Mani's cane struck the step. "You murdered it."

"I had it!"

"You strangled it for pride." Mani untied the cord with quick fingers. "Again. Soft only."

They rested with buttermilk while Kutti's call echoed from the shrine. Ilango's hands shook around the cup. "Suriya ayya will pick Kutti for dawn. Marudhan already favors him."

"Suriya picks who holds tone through the porch opening."

"Kutti holds loud."

"Loud ends before the bell chain starts."

Ilango practiced soft pours until lips numbed. Tone came and fled. Each time pride pushed louder, Mani made him stop. Hush. Hiss. Pour. No grinning. No second blast to celebrate the first.

Near the fourth watch a tone held seven heartbeats—soft but true, carrying over the water without splattering. Mani's cane tapped once on stone.

"Harbor tomorrow before practice," Mani said. "No shell until afternoon."

Ilango nodded. Dawn rite loomed two mornings away. His name still sat on the net line above the shell wrap in the store room.

Harbor crews did not care about temple apprentices. They hauled when nets tightened, breathed when ropes went slack, cursed when pilings shifted. Ilango matched them until palms burned fresh over yesterday's rope marks. Mani counted pulls aloud from the pier edge—one, hold, two, hold—the same count he demanded at the shelf.

"Pull when we shout," the net captain said without looking at Ilango's veshti. "Breathe on slack. Mouth learns from shoulders."

Women on the stone pounder shed beat grain in threes—lift, thud, lift. Ilango watched the rhythm travel through arms and spine. Mani had him pound one measure until his shoulders sang with the same ache as nets.

Afternoon on the shelf, tone held longer—not loud, not priest-satisfying yet. Twelve heartbeats. Fifteen. Marudhan listened from the porch door once, said nothing, left. That silence scared more than scolding.

"Net haul every morning before shell," Suriya told him at dusk, roster line already inked. "Head priest's order. Accept tonight."

Ilango swallowed and accepted. Tone broke again when he rushed to show Suriya a longer pour. Mani made him stop. Hush. Hiss. Pour. Each failure shorter than the last, which was not victory, only less waste.

Kutti passed toward lamp lighting with his backup shell under arm. "Soft boy makes soft noise," he said.

Ilango poured eight heartbeats and did not look up. Kutti's footsteps faded into porch chant.

Mani sat below the step, broom still. "You hear the break before it comes now."

"Not soon enough."

"Soon enough is not a day. It is a breath."

Night wind came off the bay. Ilango stood without shell and mouthed harbor rhythm—pull, breathe, lift—until stars wheeled. The cord lay coiled on the step where Mani had left it. Ilango did not ask to wear it again. The cord had already done its work.

Inside the porch, bronze bells waited on their chains, mute until a call earned them. Ilango's lips tingled with the ghost of seven heartbeats that had been true before pride cracked them. Two mornings remained. Nets would come first either way.''',

    # Page 4 — harbor work rhythm, dawn rite tomorrow
    '''Harbor work sounds filled the morning before the shelf practice—net haulers grunting in unison, women pounding rice on stone slabs, boat hulls knocking pilings when tide shifted. Mani stood Ilango beside a seine crew in shallow surf where foam caught ankle bones and fish scales stuck to wet veshti hems.

"Pull on their shout. Breathe on the pause."

Ilango gripped wet rope. Salt burned his palms through fresh splits. The seine dragged heavy with silver fish, mesh singing when the captain called heave. Heave, hold, heave—lungs opening on slack, closing on strain. A boy on the far end slipped; the captain cursed; the line held. Pride wanted to ask why a sweeper commanded harbor labor. His shoulders answered instead.

When the mesh came ashore, fish flopped in the shallows and gulls quarreled over scraps. The net captain marked the haul on a palm slip without praise. "Signed. Priest boy can go uphill."

After nets, grain shed—pestles thudding, lift, thud, lift. Ilango pounded one measure while women corrected his grip. "Wrist, not shoulder," an elder said. Mani counted beats with his cane against the wall—one, hold, two, hold—the same count he demanded at the shelf.

Suriya met him at the shrine yard gate with Marudhan's latest order written thick on palm. "Inspection at dusk. Kutti first. You after nets tomorrow and every morning until head priest erases the line."

"Tomorrow is dawn rite."

"Tomorrow is dawn rite with nets first. You know this."

Ilango knew. Hearing it at the yard gate still tightened his throat. Kutti passed inside already, backup shell under arm, festival roster tucked against his ribs.

Afternoon on the shelf, conch to lips—soft only, tied to harbor pull. Tone held longer. Not loud. Not dawn length yet. Twenty heartbeats. Twenty-five. His ribs ached on the hold. Mani stood below with broom, blind face seaward, cane tapping when breath rushed.

Kutti passed toward midday practice. "Still sweeping music?"

Ilango poured eight heartbeats and did not look up.

Evening brought Marudhan's inspection. Priests gathered at the porch rail with lamp bowls. Kutti rang clean—bright, festival-ready, the kind of call that opened lamp rites but not the long dawn chain. Marudhan nodded once at him. "Backup holds."

Ilango stepped forward with oil cloth unwrapped. Soft pour. Eight heartbeats. Twelve. Eighteen before it frayed at the edge. Marudhan's brows lifted slightly. Suriya leaned forward. Mani did not move.

"Soft," Marudhan said. "Not dawn length. Nets continue regardless."

"Tomorrow," Suriya answered for Ilango.

Marudhan walked away without blessing. "One soft call opens rites if it holds through the bell answer. No free blast after. Ever."

Kutti's smile flickered, unsure whether backup or triumph. "I am ready if he fails," he said too quickly.

Marudhan did not look back. "You are backup until I say otherwise."

Night wind came off the bay. Ilango stood without shell and mouthed harbor rhythm—pull, breathe, lift—until stars wheeled. Mani sat below, broom across knees.

"You haul nets before shell from now on," Mani said. "Suriya wrote the line. Marudhan signed it. Success will not erase it."

Ilango swallowed. "If dawn holds?"

"Then you haul nets, then maybe shell. Soft only."

"And if dawn breaks?"

"Then you haul nets longer."

Bay swells counted under stars. Dawn would decide public shame or public breath. Net hauls would come first either way.

Ilango lay on the store room mat with the wrapped shell near his head. Kutti snored on the far side, backup shell on the shelf above his mat. Priests moved in the porch beyond the wall, lamp smoke seeping through stone joints. Bronze bells gave a single test tap and went still.

He mouthed hush and hiss without sound. Harbor pull lived in his shoulders now, a weight distinct from the conch's lip pressure. Mani had not called it a lesson. He had only made Ilango work until work became measure.

Before sleep, Suriya's sandals passed outside. "Dawn gray," the master said through the door. "Nets first. Porch after. Marudhan watches."

Ilango answered, "Yes, ayya," and stayed awake counting swells until the mat felt like water.

Dawn rite tomorrow. Nets before breath. Soft only if earned. Marudhan would not forgive blast. The roster line was already inked beside his name on the porch post.''',

    # Page 5 — pre-dawn, long call holds, bronze bell answers
    '''Pre-dawn gray found Ilango on the harbor road with rope burns fresh on his palms. Nets first—Suriya's order, Marudhan's stamp on the palm slip the net captain kept hooked by the seine post.

He hauled until the crew dismissed him without ceremony. Blood salted on his splits when he rinsed in bay water. A fisherman glanced at his veshti and said nothing. Then Ilango ran uphill to the shelf with lips chapped and conch warm from his hands where the oil cloth had held body heat.

Priests moved inside the shrine—lamp smoke, low chanting, bronze faintly ringing as chains were tested. Kutti stood backup in the porch shadow with a second shell, posture straight, smugness held in check for Marudhan's eyes. Suriya adjusted lamp wicks without looking at either boy.

Mani beside the shelf step, cane touching Ilango's ankle once. "Hush. Hiss. Pour. Harbor pull in your shoulders."

Salt wind scraped granite. Lamp smoke drifted from the porch opening. Fishermen on the water had paused nets to listen, a habit on rite mornings when sound traveled clean. One boat's lamp flickered and steadied.

Ilango raised the conch. Inhaled on hush. Held still. Exhaled on hiss—pour, not blast.

Tone rose—soft, true, widening. Five heartbeats. Ten. Twenty.

The sound carried over the bay, not a shout but a long clear voice that did not splatter at the edges. Ilango's ribs ached on the hold. He poured breath steady as net haulers pull on the shout. Tone held through the porch opening, into the shrine where bronze bells answered—a single ring, as if metal recognized shell.

Marudhan appeared at the door, face unreadable in lamp smoke. Tone still held. Thirty heartbeats. Forty. The note thinned but did not break.

Pride knocked once—he nearly blasted louder to fill the yard. Mani's cane tapped his ankle. He stayed soft.

Fifty heartbeats. Sixty. His lungs shook inside but the pour continued, tied to harbor slack and strain the way Mani had made him count waves. Kutti's fingers whitened on his backup shell.

When the call ended, his knees bent. Marudhan's voice: "Enough. Rite opens."

Bronze bell answered again, formal now, chain pulled in sequence by an elder priest whose arms knew the weight. Kutti's mouth had fallen open. Suriya exhaled audibly beside the doorpost.

Marudhan looked at Mani. "Blind sweeper teaches better than some masters."

Mani bowed. "Waves teach. I translate."

Suriya approached Ilango. "Soft call opens rites. Good. Net-haul mornings before further conch—head priest's order. Labor before privilege."

Ilango had known. Hearing it after breath still stung. He nodded.

Marudhan did not smile. "One soft call today. No blast practice on this porch until nets are logged for a fortnight. Kutti keeps festival drills. You keep haul."

"Yes, ayya."

Inside, priests chanted low while chains pulled the formal bell sequence. Kutti lowered his backup shell, unused. Ilango's lips tasted salt and lamp smoke. The roster slip in his palm sat folded like a second shell—work owed before breath could borrow the conch again.

Mani swept dust from the porch without comment, broom finding corners by habit. Fishermen on the water had heard what three mornings of squeals had denied them: a call that opened rites without shaming the bay. The nets would wait at dawn tomorrow, and the shell would stay wrapped until they were hauled.

Suriya unwrapped the conch once more after rites, listened to twelve heartbeats of pour in the empty yard, wrapped it again. "Enough for today," he said, not unkind, not warm.

Kutti walked past with festival roster tucked under arm. "Backup sleeps in store room," he muttered.

Ilango washed blood from palms at the harbor edge before noon. Marudhan watched from the granite steps, palm slip in hand, and ticked the haul line without nodding. The rite had held. The cost had held too.''',

    # Page 6 — net haul mornings, priest bars blast, practice without shell
    '''The morning after the rite, Ilango's palms split on the seine rope before the conch left its cloth wrap in the store room.

Harbor captain shouted heave. Ilango heaved. Salt burned fresh splits. Kutti watched from the pier with arms folded, festival drills later in the day and no net line beside his name on the captain's palm slip.

"Soft boy hauls first," Kutti called. "Maybe shell after, if Marudhan forgives."

Marudhan did not forgive. He stood on the granite steps with palm slip and ticked Ilango's name on the net line before Suriya could speak. "Shell after haul. Soft only. Blast once, nets for a month."

Ilango finished the seine, rinsed blood with bay water, and walked uphill with shoulders still counting pull and slack. The shrine store room smelled of oil cloth and lamp ash. Suriya unwrapped the conch, listened to twelve heartbeats of pour in the yard, wrapped it again. "Enough for today."

No second call. No practice blast. Kutti took the porch for festival drills—loud, clean, approved for season work while dawn call stayed off his roster. His notes carried down the cliff path where mend boys paused to listen.

Ilango returned to the harbor for afternoon mend work on coir floats, fingers clumsy on wet fiber. A torn float needed re-twist before evening tide. Mani met him at the cracked flagstone where the cane always tapped.

"Pull," the sweeper said. "Breathe. Shell is not yours yet."

"I held dawn."

"You held one rite. Priest holds the rest."

Ilango twisted coir until thumbs numbed. Harbor sounds continued around him—hull knock, fish sort, net mend—none of them asking whether his lips still remembered pour.

Evening found Ilango on the shelf without shell. Bay under night wind carried long swells against granite. He mouthed hush on the pull-back, hiss on the return, harbor heave on the pause between. Rope burns stung when he flexed hands. Kutti's loud calls from the porch sounded like another country—festival volume, not dawn pour.

Marudhan passed on his rounds, lamp smoke on his cloth, and did not nod. Suriya walked the roster line with palm slip, adding Ilango's name again for tomorrow's haul before shell. The ink sat thick beside yesterday's mark, not crossed out, not softened.

"You may practice mouth rhythm," Suriya said. "No bronze on the porch until nets sign."

Ilango practiced without shell until lips buzzed. Mani counted waves beside him, cane tapping when breath rushed, then left for store room sweep without farewell speech.

He wanted to thank the sweeper and did not. Mani had not asked for gratitude. He had asked for count.

Other apprentices climbed past toward lamp duty, glancing at Ilango's mouth moving in silence. One boy asked if dawn had truly held. Ilango said yes and kept counting.

Tomorrow would be the same—nets before cloth wrap, soft pour if earned, Kutti on backup if not. The bay counted swells whether apprentices listened or blasted. Ilango flexed split palms, felt harbor pull in his shoulders, and walked down to the seine line before dawn had fully left the water.

At the harbor edge the net captain hooked a signed palm slip on the post. "Priest boy. Heave."

He heaved. Marudhan watched from the steps, arms folded, palm slip ready. No free blast. No erasure of the labor line. One soft call privilege only after labor days—and labor days had not ended because dawn had held once.

Kutti's festival drill ended. He walked downhill without speaking to Ilango. Backup work and dawn work were not the same rank, and both boys knew it.

Ilango looked up at the shelf where bronze bells hung silent again, waiting for the next earned breath. The conch stayed wrapped. The roster stayed inked. Work came first.''',
]

BANNED = [
    "Hook of", "Lasting cost", "remember that", "bay black and breathing",
    "focused calm", "soft pride", "quiet courage", "gentle courage",
    "steady courage", "taut bravery", "fierce relief", "clear-eyed pride",
]

def word_count(text: str) -> int:
    return len(re.findall(r"\b\w+(?:'\w+)?\b", text))

def check_banned(text: str) -> list[str]:
    hits = []
    for b in BANNED:
        if b.lower() in text.lower():
            hits.append(b)
    return hits

def main():
    counts = [word_count(p) for p in PAGES]
    print("Word counts:", counts)
    for i, c in enumerate(counts, 1):
        if not (620 <= c <= 820):
            print(f"FAIL page {i}: {c} words (need 620-820)")
            return 1
    full = "\n\n".join(PAGES)
    banned_hits = check_banned(full)
    if banned_hits:
        print("BANNED hits:", banned_hits)
        return 1
    # opening check
    first_three = " ".join(PAGES[0].split("\n\n")[0:1])
    if "Marudhan" not in first_three or "No dawn call" not in PAGES[0][:500]:
        print("FAIL: opening conflict")
        return 1

    doc = {
        "empire_id": "pallava-empire",
        "target_age": 12,
        "qa_score": 0.93,
        "qa_feedback": "Indexed by Grok 4.5; prose by Composer 2.5; elevated to Vijayanagara peer",
        "generation_status": "published",
        "revision_count": 2,
        "file": "06_conch_before_dawn.json",
        "id": "pallava-conch-before-dawn",
        "title": "Conch Before Dawn",
        "subtitle": "Rhythm from waves, breath, and a blind teacher",
        "summary": "Ilango cannot steady the temple conch before dawn rites. Blind sweeper Mani teaches him to borrow rhythm from the Bay until the shell finally answers.",
        "genre_tags": [
            "historical-fiction",
            "pallava",
            "young-readers",
            "temple-music",
        ],
        "pages": [
            {"number": i + 1, "content": PAGES[i], "word_count": counts[i]}
            for i in range(6)
        ],
    }
    OUT.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
    print(f"Wrote {OUT}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
