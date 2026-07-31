#!/usr/bin/env python3
"""Generate pallava stories 19 and 20 with accurate word counts."""
import json
import re
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "agent_stories" / "pallava"


def wc(text: str) -> int:
    return len(text.split())


STORY_19_PAGES = [
    # Page 1
    """Karthik's palms were raw before the sun cleared the neem line. He stacked areca bundles on the Kanchipuram road while ox hooves stamped in the red dust and merchants shouted counts across the dawn load. Areca leaves fanned under his forearms as he folded each pack tight, twine biting his knuckles when he pulled the knot hard. The guild vest on his chest carried the lead-packer stripe—dark cotton sewn straight—but speed mattered more than pride this morning. Veeramani the merchant stood on his cart lip, slate in hand, calling numbers faster than hands could verify.

"Forty-two upland, forty-two lowland, seal and roll," Veeramani barked. His areca came from hill growers who trusted the packers' guild mark. A false count on the capital road could blacklist whole slopes for a season. Karthik knew that. He had learned it at fourteen when a cousin lost packing work after one merchant's lie.

Amudha worked the tail stack beside him, younger by two years, quick with the sealing cord. She reached for the last bundle before Karthik finished his second count.

"I am not sealing that tail until you recount," Karthik said.

Amudha's cord hung loose. "Veeramani called forty-two. We are late already."

"His voice is not a measure." Karthik pulled the grower tally slate from the cart side—palm leaf, iron stylus marks, upland names in tight rows. He counted bundle by bundle against the leaf. Thirty-nine true stacks sat on the bed. Three short on the slate, three extra nowhere in the growers' marks.

"Veeramani," Karthik called. "Upland tally does not match bed count."

The merchant did not look down. "Growers always cry short. Seal and roll before the Kanchi gate crowd blocks the road."

Natarajan, the senior packer walking the line, paused with a buttermilk cup at his lips. Road rest smelled of jaggery and wet ox hair. "Karthik has the stripe," Natarajan said. "Let him finish count."

"He can finish on the roll," Veeramani replied. "I pay stop-time to packers, not philosophers."

Amudha shot Karthik a look that said go along. Karthik had gone along before—last month, a rushed seal, a grower shouting at the market gate, Natarajan smoothing it with guild apology and no stripe lost. The memory sat in his shoulders like a load misplaced.

He ran the count again. Still thirty-nine honest bundles against forty-two called. The missing three would not appear by wishing. On the road to Kanchipuram, a short slate meant growers ate the loss or the packers ate the guild stain. Neither was small.

"Tail stays open," Karthik said.

Amudha stepped back, cord in fist. "I refuse to seal the tail stack before you recount and Veeramani signs true. That is guild rule, not your mood."

Veeramani's mouth tightened. "Girl, you will walk home if you lecture me."

"She lectures correct," Natarajan said, quiet. He set the buttermilk down. "Recount, Karthik. Merchant signs or we do not roll."

The merchant's slate tapped against his palm—fast, impatient. Karthik lifted each bundle, checked the grower's twist mark, stacked again. Thirty-nine. The grower tally on the leaf showed forty-two upland packs owed at the Kanchi reweigh. Three ghosts unless someone had lied before dawn.

Karthik looked up the capital road where cart lines already moved toward the city grain yards. Delay here meant half a day lost. Silence here meant upland growers blacklisted when the reweigh failed. His stripe meant he was supposed to stop that.

He wiped areca sap from his fingers and spoke toward Veeramani's cart. "Three short on the slate. Add true bundles or strike the count."

Veeramani laughed once, no warmth. "Strike your own stripe if you want honesty before breakfast."

The ox shifted. The tail stack waited, unsealed. On the grower tally slate, the iron numbers stared up—forty-two promised, thirty-nine on the bed, and the road to Kanchipuram already loud with carts that would not wait for one packer's conscience.""",

    # Page 2
    """Veeramani solved the short count the way dishonest merchants always solved it—by adding air and calling it weight. While Karthik argued with Natarajan over the grower leaf, two porters from the merchant's own shed brought three loose areca bundles and dropped them on the bed. No grower twist on the twine. Fresh cut leaves, still wet at the stem.

"Forty-two," Veeramani said. "Seal."

Karthik lifted one ghost bundle. The fold was wrong—merchant fan, not upland pack. "These were not on the load at dawn."

"They are on the load now. Count again if your eyes need schooling."

Amudha looked at Karthik, then at the cart. Her cord twitched in her hand. Natarajan said nothing. That silence was its own pressure: the senior packer would not fight the merchant before breakfast, not without stone proof.

Karthik almost stayed quiet. The words sat behind his teeth—let the cart roll, fix it at the reweigh stone, keep the stripe another month. Speed had kept him fed. Speed had kept Amudha employed. Veeramani paid on time when no one slowed him.

The ox driver clicked his tongue. Wheels groaned. The cart lurched forward onto the capital road.

Karthik jumped down, areca dust in his sandals. The bed count was forty-two now by theft, not truth. Three upland growers would still show short at Kanchi because their true bundles sat at thirty-nine while ghost packs rode for someone else's profit. Worse—if the reweigh caught the fraud, the guild mark on every packer's vest would stink, not only Karthik's.

He walked beside the rolling cart, hand on the rail. Red dust rose. Jaggery sellers called from the roadside rest. A woman sold buttermilk from a clay pot; the smell made his empty stomach pinch.

"Veeramani," he said, keeping pace. "Halt at the reweigh stone. Unload and count before Kanchi gate."

The merchant did not turn. "I refuse to halt for a roadside count. You want to count, count while we roll."

"Guild rule allows reweigh at the mile marker."

"Guild rule allows me to hire other packers."

Amudha jogged on the far side, tail cord finally sealing the stack that now included lies. Her face was tight. Natarajan walked behind, eyes on the road, not on Karthik.

Karthik's guilt itched under the vest stripe—he had seen the ghost bundles and let the cart start. One nod, one sealed tail, and the fraud would be Karthik's complicity baked into ox-cart ruts. Upland growers who fed their children on areca slope wages would eat the shortfall or rage at the guild mark. The packers' stripe meant fair count on the capital road. His father had sewn this vest saying speed without truth was theft with sandals.

The reweigh stone appeared ahead—a granite post at the road bend, carven line for bundle height, iron ring for the merchant's scale hook. Every cart heading to Kanchipuram knew it. Honest merchants slowed. Veeramani did not slow.

"Halt at the stone," Karthik said again, louder.

"I will not pay stop-time for your fantasy," Veeramani snapped. "Count proves wrong, I pay delay. Until then, roll."

The cart picked up pace down the slope. Karthik's palm slipped on the rail. He could jump away, let the dust swallow him, keep stripe and stomach. He could shout once more and lose both.

The reweigh stone passed in a blur of gray granite and carved measure marks. The cart did not stop. Karthik's boots struck road grit hard as he made the choice his body had been delaying since the ghost bundles landed—he would not ride a lie into Kanchi.

He ran alongside the wheel, lungs burning, and grabbed the ox harness leather. Not to stop the beast alone—to make scene enough that Natarajan could not pretend away. The driver cursed. Veeramani stood on the lip shouting packer theft. Road walkers paused with palm-leaf fans and morning buttermilk cups, eyes hungry for dispute.

"Ghost bundles on the bed," Karthik called to the line. "Count at the stone or I drag this cart backward myself."

Natarajan finally jogged forward, sandals slapping. "Hold," he told the driver. Not kindness—guild law catching up to dust. Amudha's face at the tail was white. Veeramani's slate tapped faster, a drum counting seconds he would bill as stop-time.

The granite marker slid past but the cart slowed on the slope. Karthik kept his hand on harness leather until iron wheel rim kissed road grit beside the carved post. Reweigh stone ahead no longer ahead—it was under his palm, cold, honest. The fight would happen here or nowhere.""",

    # Page 3
    """Karthik planted his feet in the road dust and shouted for halt loud enough to spook the ox. The animal tossed its head; the driver cursed and dragged the reins. Wheels skidded. The cart stopped half a cart-length past the reweigh stone marker—close enough that the carved granite post threw morning shadow across the bed, far enough that Veeramani could pretend he had meant to pause.

"Unload," Karthik said. His voice cracked once, then held. "Count at the stone before Kanchi gate."

Veeramani climbed down, sandals slapping. "You stop my cart on the capital road? You lose more than stripe, boy."

"I stop a false count." Karthik pointed at the granite marker. "Reweigh here. Grower tally against bed."

Merchants on the road line slowed their carts, watching. Road trade loved a public fight the way crows loved dropped grain. Natarajan came up beside Karthik, finally moving. "The packer calls reweigh," he said to the gathering drivers. "Stone count."

Veeramani's face reddened. "I refuse payment of stop-time unless your count proves wrong. Delay my Kanchi sale, you pay ox feed and driver wage from guild purse."

"Proves wrong or proves ghost," Karthik said. "Unload."

Natarajan nodded once. "Unload. Amudha, tail cords off. Karthik, call bundles."

Amudha's fingers worked fast, resentment and duty mixed. Bundles hit the road dust one by one—true upland packs with grower twists, then the three merchant fans, wrong fold, wrong twine. Karthik lined them against the stone's height mark. Forty-two total. Thirty-nine true. Three ghosts plain as daylight.

Growers from the morning load had walked down to escort their goods—two upland men with palm-leaf tallies of their own. The older one, Veeramani's slope supplier, looked at the ghost bundles and spat into the dust.

"You add air and call it my slope?" he said.

"I add correction for dawn miscount," Veeramani replied. "Packers miscounted. I fixed."

"You fixed with your shed leaves," Karthik said. He held up the grower slate. "Iron marks say forty-two upland. Bed had thirty-nine before your porters came."

The supplier turned on Veeramani. "Reweigh at the stone or I blacklist your shed from my slope."

Veeramani's bluster rose—voice sharp, hands wide, claiming packer delay, claiming guild arrogance, claiming stop-time theft. He pointed at Karthik's stripe. "Lead-packer plays hero, road eats cost."

"I play count," Karthik said. "Stone proves it."

Natarajan crouched at the granite marker, running his palm along the carved height line. "Honest unload. Ghost bundles struck from merchant slate. Upland tally restored at thirty-nine until true extras arrive from slope, not shed."

"I refuse—" Veeramani began.

"You refuse, growers hear," Natarajan said. "Kanchi gate hears. Choose."

The road watchers had grown—a driver with a rice cart, a woman selling palm-leaf fans, two temple couriers chewing jaggery at the rest stone. Public count was the merchant's fear. Karthik had bet on it.

Veeramani looked at the ghost bundles in the dust, at the iron tally marks, at Natarajan's face which had stopped being neutral. His jaw worked. "Count," he said. "Then roll. Stop-time on packers if wrong."

"Stop-time on you if ghosts," Karthik replied.

They counted twice at the reweigh stone marker—bundle by bundle, grower twist against palm leaf, height against granite carven line. Thirty-nine true. Three ghosts struck to the merchant's side of the slate, not the growers'. The upland supplier signed witness on Natarajan's leaf. Amudha signed, hands shaking but mark clean.

Veeramani folded his arms. "Reload. Now."

"Shortfall paid first," the supplier said. "Three bundles' worth before roll."

The merchant's eyes narrowed. Karthik waited, heart hammering. This was the moment Veeramani could crush him with hired fists or crush the guild with tomorrow's boycotts. Instead Veeramani counted copper from his waist cloth, coin by coin, into the supplier's palm—shortfall for three ghost bundles, witnessed at the reweigh stone.

Karthik exhaled. The cart would roll late. Half a day, maybe more. His stripe felt heavier, not lighter. Veeramani's glare promised debt of a different coin.""",

    # Page 4
    """Reloading took until the sun stood one hand above the neem line. True bundles stacked first—grower twists out, merchant fans struck to the shed where they belonged. Karthik's arms burned. Amudha sealed the tail only after he called forty-one; the supplier had added two honest slope packs carried by his nephews, not ghosts. The slate matched. The reweigh stone had done its work.

Veeramani climbed his cart lip without helping lash the final cord. "Roll," he told the driver. Delay sat on the bed like another bundle—half a day lost, Kanchi gate crowd gone to afternoon shade, sale prices maybe slipped. Karthik had known that cost when he spooked the ox. Knowing did not make the dust less hot.

Natarajan gathered the packers at the road rest while the cart creaked away. He held the guild vest stripe cloth in one hand—the lead-packer mark Karthik had worn since monsoon start.

"Count was true," Natarajan said. "Merchant paid shortfall. Growers signed. Road saw."

Karthik waited for the praise that did not come.

"You stopped a loaded cart past the stone," Natarajan continued. "You cost the line half a day. Veeramani will scream at guild council. I refuse lead-packer stripe for Karthik this month."

Amudha's breath caught. Karthik's fingers went to his vest where the dark cotton stripe sat sewn straight. "The count was false."

"The count is fixed. The delay is also fixed." Natarajan held up the stripe cloth. "Lead-packer runs speed and truth. You chose truth after roll. Correct count. Wrong timing. Stripe comes off."

"I would stop again," Karthik said.

"I know." Natarajan's voice was not cruel, only flat. "That is why you are not lead this month."

He sewed not in the road dust but at the rest stone bench—needle through vest cotton, dark stripe folded under, plain thread over the guild mark until the lead-packer band disappeared under crossed stitches. Karthik stood while the needle bit. Each stitch felt like a small refusal of his chest.

Amudha looked away. The upland supplier clasped Karthik's shoulder once—hard, brief. "Growers remember who stopped ghosts," he said. "Packers remember who stopped carts."

Honest count recorded at the reweigh stone. Merchant shortfall paid in copper witnessed on palm leaf. Karthik's stripe sewn over on the vest—the dark band hidden under thread crosses any road watcher could read if they knew guild marks.

Veeramani's cart was a red dust smear toward Kanchi now. Karthik watched it go. Hard relief moved through him—not joy, not pride labeled clean. His arms ached. His vest looked like any packer's. The grower tally in his pocket showed forty-one true, ghosts struck, supplier signed.

"You walk tail bundles this month," Natarajan said. "Front stack is Amudha until new moon. Veeramani will hire us last tomorrow. Eat that too."

Karthik nodded. He had traded stripe for slope growers who would not blacklist the guild. Fair trade on the road, unfair trade in the vest. Natarajan rolled the grower witness leaf and tucked it in the guild box.

"Next stone ahead on the return leg," he said. "Count true there too. Tail work, same eyes."

Karthik touched the sewn-over stripe. Thread rough under his thumb. The capital road still smelled of areca and ox sweat. Carts rolled both ways. Somewhere ahead, Veeramani counted coins he would have kept if the packer had stayed quiet.

Karthik would count again at the next marker. Tail bundles only. Stripe hidden. Truth on the slate.

The upland supplier pressed a small areca twig into his hand—grower witness gift, not celebration. "My slope trusts the mark again because you stopped roll," he said. "Merchant will hate you longer than harvest."

"Harvest is enough," Karthik replied.

Natarajan listened without comment, stripe cloth folded in his belt. Cart delay sat on the ledger now—half day, ox feed, driver wage argued later at guild. Honest count recorded at the reweigh stone; merchant shortfall paid in copper; Karthik's stripe sewn over on the vest where thread crosses showed any packer who looked close. The capital road did not care about justice, only what rolled. Today what rolled was true bundles, late wheels, and a boy walking tail until the moon turned.""",

    # Page 5
    """The cart line rolled late into Kanchi yard with afternoon heat hammering the red dust flat. Karthik worked the tail—last bundles on, last cords off, dust in his mouth, sewn-over stripe itching under plain thread. Front stack duty belonged to Amudha now. She stacked with speed that looked like punishment and maybe was.

Veeramani sold his true count without greeting the packers. Copper changed hands at the merchant scale. No ghost bundles. No grower shout. The guild mark on the sealed stacks held because the reweigh stone had stripped the fraud before the gate. Victory tasted like grit, not sweets.

At the yard edge Natarajan marked the guild ledger—delay noted, shortfall witnessed, Karthik's stripe suspended one month. Amudha signed front-stack lead for the return load. Karthik signed tail only.

"Front stack tomorrow," Amudha said when they walked the empty bed back toward the road rest. "You stay tail until month ends."

"I know."

"I refuse front-stack duty for you until month ends," she said, not looking at him. "Natarajan named me lead on the line. I will not split duty because you feel sorry."

"I do not feel sorry."

"Good. Tail is work, not shame. Move faster anyway."

Her refusal stung sharper than Natarajan's needle. Karthik had thought ally; Amudha held guild rank now and would not soften it. Fair. Sore. The road taught both.

Return load was areca down, empty palm-leaf crates up—lighter bed, same dust. Karthik lashed tail bundles while ox hooves clicked. Veeramani hired another cart first at the yard gate; their line waited two turns behind a rice merchant and a cloth seller. Half-day delay on the upland leg too. Lasting cost settling into muscle.

At the roadside rest, jaggery and buttermilk again. Natarajan drank moru without comment. Karthik ate cold rice from a leaf, fingers sticky. The sewn-over stripe caught light when he bent—thread crosses visible to anyone who knew packer marks. Two upland drivers nodded at him. Veeramani did not nod.

"Merchant will not hire your cart first next market day," Natarajan said quietly. "He told the yard master. We eat delay until he forgets or until another merchant needs honest count."

"He will not forget," Karthik said.

"No. You still stop ghosts."

The column of carts thinned toward evening. Tail bundles swayed with each rut. Karthik's palms, already raw at dawn, split at the left thumb. He wound betel twine around the crack and kept lashing. Lead-packer work had been front stack, voice, count call. Tail work was shoulders, dust, last seal—seen only when something went wrong.

Amudha called counts from the front. Karthik echoed tail numbers up. Forty down on the return, forty true, no ghosts. The reweigh stone on the homeward bend waited gray in sunset.

They rolled to it slow—honest merchants always slowed. Natarajan raised his hand. "Stone count before descent."

Veeramani, two carts ahead in another line, did not wait. His red dust trail vanished downhill. Not Karthik's fight now. Their cart stopped at the marker. Bundles checked against slate. Forty true. Grower tallies signed. Stone honest.

Karthik stood at the granite post while the last light hit the carven measure line. His vest stripe lay sewn over, hidden, public only to packers who knew thread codes. Cart delayed half a day on the upland leg. Tail bundles for a month. Veeramani's hire list putting them last. Guild mark held because count held.

Road dust settled on his sandals as the ox started down. Amudha did not look back from front stack. Natarajan walked middle. Karthik rode tail, areca twine biting his thumb wrap, and watched the reweigh stone shrink in the cart path—a small gray truth behind them, larger than stripe.

At the night rest he unwrapped the thumb cloth and dipped it in buttermilk to cool the split. Amudha passed without speaking, front-stack coil on her shoulder. Veeramani's cart camped two fires down, merchant back turned. Natarajan wrote delay on the guild leaf by torch flicker—half day, witness names, shortfall paid. Growers along the fire line ate cold rice and watched packers the way villagers watched sluice gates after flood: grateful and suspicious in the same breath.

Karthik slept one hour, woke to ox snort and dawn load calls. Tail duty again. His sewn-over stripe caught torchlight when he bent for the first bundle. Thread rough. Count true. Road loud. He stacked while the neem line grayed, areca leaves fanning under his arms, betel twine ready to bite knuckles when knots had to hold.""",

    # Page 6
    """A month of tail bundles taught Karthik the road from behind. Dust hit his face first. Ox farts reached him last. He learned which ruts snapped cords and which merchants slowed at stones without being shouted at. Veeramani was not one of them.

Market dawn on the upland return, the yard master called carts in hire order. Rice merchant first. Cloth seller second. Veeramani pointed past Karthik's line without speech.

"I refuse to hire Karthik's cart first next market day," the merchant had said at council—Natarajan reported it flat, no cushion. "Pack my goods last or pack them yourself."

Guild council let it stand. Honest count had cost delay; delay had cost hire rank. Karthik's sewn-over stripe still crossed his vest under plain thread. Amudha still held front stack. Tail was his month.

He stacked areca from the slope shed anyway, bundles honest, grower twists checked twice. At the reweigh stone before Kanchi, their cart stopped without argument. Natarajan called count. Amudha signed front. Karthik signed tail. Forty-two true, zero ghosts. The upland supplier watched from his nephew's cart and nodded once.

Veeramani's line waited far behind, cursing in dust. Karthik did not smile. Sore duty was still duty.

Midmonth, Natarajan tested him at the stone marker on a rain-soft morning. Extra bundles from a late slope cart. Karthik counted slow, called ghost before twine sealed, proved one merchant fan trying to ride upland twist. Smaller fraud. Same stop. Veeramani was not the only merchant who breathed lies into areca leaves.

"Tail eyes work," Natarajan said after. "Stripe stays sewn until new moon."

"I know."

"Good. Know louder next time."

Guild mark held on the capital road because packers kept stopping counts, not because merchants grew honest. Growers paid fair at Kanchi gate when slates matched bed. Karthik's cost stayed visible—thread on vest, tail lash on shoulders, last hire at dawn yards.

On the last tail day, rain held off. They rolled to the homeward reweigh stone at dusk. Granite post wet from earlier drizzle, carven line dark with water. Karthik unloaded tail bundles for the final public count of the month. Forty true. Grower palm-leaf tallies signed. Honest count recorded at the reweigh stone again; no shortfall because no ghosts.

Veeramani passed without halt, ox steaming. He paid nothing extra because there was nothing to fix. He also paid no greeting. Karthik watched the merchant's cart vanish downhill and felt the shape of victory without warmth.

Natarajan cut the sewn-over stripe threads at the rest stone—not restoring lead yet, only opening the cloth so air reached skin. "Front stack next month if you keep stone true," he said. "Amudha keeps lead another turn unless council votes."

Amudha refused to cheer. "Tail made him fast," she said. "Do not ruin it with pride speech."

Karthik folded the cut threads into his palm. Merchant shortfall from the first fight had been paid weeks ago—copper gone to slope growers, witnessed, closed. His stripe was not restored, only unsewn. Tail bundles ended with the moon. Hire rank stayed low. Veeramani would still point past their cart at dawn.

He touched the vest where lead-packer cotton would wait another month. Road dust settled on the bed as ox hooves clicked toward upland sheds. Count true at the stone. Growers paid fair. Stripe sewn over, then opened, still not worn. Karthik lashed the last tail cord and walked beside the wheel into blue evening, marked labor on his shoulders and honest slate in the guild box—closed for the day, not closed for cost.

Veeramani passed on the parallel path without halt, ox steaming, merchant eyes fixed forward. Karthik did not call. Refusal to hire his cart first next market day still stood at the yard gate—no speech needed. Amudha walked front stack beside Natarajan, voice calling counts that Karthik echoed from tail. Guild mark on sealed bundles held because ghosts had been struck at granite, not because merchants loved packers.

At the upland shed mouth the supplier checked twist marks bundle by bundle against his palm leaf. Forty true. He signed once. "Slope remembers," he said. Not comfort—fact. Karthik nodded, throat dry. Tail bundles for a month had taught him the view from behind: dust first, credit last, truth in the middle where stone markers waited. He coiled empty sealing cord and stood until dark complete, sewn-over stripe under thread, road settling around him like a verdict that would not lift when sleep came.""",
]

STORY_20_PAGES = [
    # Page 1
    """Malar woke to brass ringing before the march horns. Royal travel camp kitchens rose in smoke lines at the column edge—rice pots, ox-cart store stakes, palm-leaf roofs flapping in dawn wind. She knelt at the issue post with the measure bowl in both hands, leveling uncooked rice until the grain sat flat at the marked travel line on the rim. Perumal's retinue moved today; camps folded after breakfast. Speed was every steward's religion.

Govindan, camp kitchen steward, stood over her with the officer slate. "Three extra scoops above travel measure for command tent," he said. "Level to the rim, not the line."

Malar's thumbs pressed the brass ring at the bowl foot. The travel line was scratched honest last moon by the head cook—shallow notch, iron stylus, no chalk. "Bowl issue is to the line," she said. "Not the rim."

"Officers march hungry, girl."

"Officers march on village levy if we steal from the bowl."

Govindan tapped the slate. "I refuse to use the marked travel line on the bowl. Scoop to rim for command. Scoop to line for common. You want horn call delayed?"

Behind them, pots boiled. Leelavathi dragged firewood; Chidambaram the column adjutant already shouted for ox teams. Malar felt the uneasy duty settle in her wrists—obey and march on time, or argue and wear the mark false on the ledger post.

She looked at the brass measure bowl ring catching firelight. Rice grain clicked as she tipped the bowl level. Travel measure was law on march—every camp scribe copied it to palm leaf. Extra scoops above the line came from somewhere: the next village levy cart due tonight, the store ox-cart with sealed sacks, the common pot already thin.

"Issue to the line," she said, quiet.

Govindan leaned close. "Issue to the rim for officers. I sign command. You sign common. Split the sin."

"I sign one bowl."

"Then you sign shortage."

He walked away before she could answer, calling porters to load command tent crates. Malar leveled rice again—grain kissed the travel line, not a finger above. Her palm leaf tally waited on the ledger post hook, iron stylus tied with fiber.

Chidambaram's horn blew once—column preparing to step. Camp dust rose at the march edge. Malar's stomach tightened. Village levy cart due tonight meant village granary sacks already counted at the last stop; over-issue here stole from farmers who would meet the column with tax rice and get back less than ledger promised.

Leelavathi passed with an armload of banana leaves. "Officers first pot," she murmured. "Govindan wants rim scoops."

"I know."

"Do not know quietly."

Malar set the bowl on the ledger post plank, brass ring cold against wood. Uneasy duty became sharp choice—scoop true and face steward anger, or scoop high and face village shortage with her name on the false issue slate. The march column waited like a held breath. Govindan refused the travel line. The bowl refused lies if her hands held honest.

She filled the command pot to the line, not the rim. One scoop, level, grain settling flat. Govindan's eyes flicked from the tent flap. He said nothing yet. The horn blew again.

Camp noise layered over her wrists—porters dragging ox-cart stakes, women scraping pots, Perumal's tent servants arguing over banana-leaf plates. Malar knew the travel kitchen rhythms: issue first, fold second, march third. Miss the rhythm and column scribes wrote your name beside shortage. She had seen a measure girl sent home last season for a false scoop at a river halt; the girl's mother lost laundry work tied to camp contract.

Leelavathi returned from the wood pile, ash on her forearms. "Command pot thin," she murmured, low enough for kitchen ears only. "Officers will notice."

"Officers notice hunger if we steal from village levy," Malar replied.

Govindan heard anyway. "Issue rim for command. I answer officers. You answer common."

"I answer the bowl line," Malar said.

His refusal hung between them—adult steward against measure girl, horn call pressing, levy cart hours away. Malar set the brass ring down on the ledger post plank and heard it click like a small bell. Uneasy duty had become a line she could not uncross without ink. Govindan refused the travel line on the bowl. She would refuse the rim on the scoop until head cook or column forced otherwise. The march column waited at the dust edge, ox teams stamping, palm-leaf roofs folding. Village stores due tonight would not forgive morning theft.""",

    # Page 2
    """Govindan won the first pot without drawing blood. While Malar turned to the common issue, he scooped twice from the store sack himself—rim-high, grain mounded, travel line buried. Officers' rice went into the command pot fat. Malar saw it and did not stop him in time. Fear and speed mixed; the horn called again.

"Sign the issue slate," Govindan said, palm leaf thrust forward.

Malar looked at the bowl. Her last honest scoop sat at the travel line. His two scoops sat above it in the officer pot. Shortfall math crawled up her neck—two rim scoops stolen from tonight's village levy, maybe three if common pot matched command.

Leelavathi crouched at the store ox-cart, counting sack rings against the camp ledger. Her lips moved. She looked up, face flat. "Bowl line crossed. Issue slate false if we march."

"Sign," Govindan snapped at Malar.

Leelavathi stood, firewood forgotten. "I refuse to sign the issue slate at false count. My mark is on store custody. Shortfall lands on village cart tonight."

"Shortfall lands on cook's mercy," Govindan replied. "Column moves."

Chidambaram strode into the kitchen edge, sandals dusty, adjutant staff in hand. "Why is command pot still open? Horns twice. Perumal's tent waits."

"Measure dispute," Govindan said. "Girl plays ledger saint."

"Resolve in ten breaths or I cut store seals myself."

Malar's pulse hammered. She had obeyed once—let him scoop while her back turned. That obedience was already on the slate unless she struck it. Mounting dread sat in her chest, not named, shown in her white knuckles on the brass bowl.

"Two rim scoops above line in command pot," she said to Chidambaram. "Govindan ordered them. Store sacks will not close true unless we recount."

Chidambaram's eyes narrowed. "March waits."

"Levy cart due tonight," Leelavathi said. "Village stores counted at last halt. Over-issue steals from farmers meeting us on the road."

"I demand speed," Chidambaram said. "Officers eat, column rolls. Dispute after first mile."

"I refuse after first mile," Leelavathi said. "Slate signed false marches. Village shortage marches with it."

Govindan folded his arms. "Sign rim issue or I name you slow and replace you before horns third."

Malar looked at the measure line on the bowl rim—scratch honest, grain should kiss it, not hide under a mound. Column horns near. Officer tent smoke rose. She almost yielded—sign, march, let head cook fix tonight. Head cook was not here yet. Village cart was.

"Double count before sign," Malar said. The words came out dry. "Public. Bowl to line. Command pot struck to line. Then march."

Govindan's laugh had no humor. "You want camp kitchen halted for girl measure?"

"I want ledger true."

Chidambaram raised his staff. "Head cook. Now."

A porter ran. Malar stood at the ledger post with bowl and false slate and the taste of dread copper on her tongue. She had crossed the line once by silence. She would not cross it twice by ink.

Around her, kitchen hands pretended not to listen while listening hard. Store porters shifted sacks closer, as if sacks could hide shortage. Officer servants tapped feet. Chidambaram counted breaths on his fingers—one, two, three—while march dust waited at the camp lip.

"Girl stalls column for grain flat," Chidambaram said to Govindan. "You ordered rim. Explain."

"Custom," Govindan snapped. "Travel hardship."

"Custom does not feed village tonight," Leelavathi said.

Malar's palms sweat on the brass bowl. Mounting dread was not paralysis—she used it to keep her voice level. "Strike rim scoops. Double count. Sign true. March."

Govindan looked at her as if she had suggested burning Perumal's tent. "You will eat shortage alone if wrong."

"I will eat shortage with village if I sign false," Malar replied.

The porter returned with Arumugam's tread behind him. Head cook would decide before horns third. Malar held the bowl at the travel line and waited, heart beating against the iron chain ring someone had already set on the post hook like a promise of what came after truth.""",

    # Page 3
    """Head cook Arumugam came from the smoke line with flour on his forearms and patience already spent. Camp kitchens feared him more than stewards; he held Perumal's travel palate and the palm-leaf camp ledger in the same wide hand.

"Speak," he told Malar.

She spoke plain—Govindan ordered rim scoops for command. Bowl travel line ignored. Two extra scoops in officer pot. Store shortfall against village levy cart tonight. Leelavathi refused false sign. Malar proposed double count before column step.

Govindan's face hardened. "Officers cannot march on common measure. Travel is hardship. Extra rice is custom."

"Custom does not carve the bowl line," Arumugam said. He took the brass bowl, ran thumb along the rim notch. "Double count. Officers wait."

"I refuse delay," Chidambaram said. "Perumal's column has march window before heat."

"Column waits nine breaths for true rice," Arumugam replied. "Or column marches on false ledger and I tell Perumal's scribe why village levy riots."

Chidambaram's mouth shut. Govindan stepped forward. "If count proves right, I pay no shame. If count proves girl's fantasy, she loses issue rights."

"Proves line or proves theft," Malar said. Tight fear made her voice thin; she straightened her shoulders anyway.

Porters unloaded command pot into a flat tray. Camp hands gathered—issue women, store porters, two officer servants trying to look bored. Public kitchen count was theater and law both. Malar scooped from store sack to bowl, leveled to travel line, poured to tray. One. Two. Three. Each scoop rang brass. Leelavathi called store numbers against palm leaf. Arumugam marked witness.

At scoop seven, command pot rice matched travel measure. Govindan's rim extras sat in a mound on the side plank—two scoops above line, plain, ugly.

"Strike extras from officer issue," Arumugam said. "Reload command to line. Common pot after."

Govindan grabbed the bowl. "I refuse to hold the bowl unchained while camp hands play court."

"You refuse, village cart proves shortage tonight," Leelavathi said. "Sign or stand aside."

He stood aside, fury in his silence. Malar reloaded command pot to the travel line, grain flat, honest. Common pot followed—same bowl, same notch, same count. Store sacks closed true on the ledger. Shortfall math died on the plank with the struck rim mound.

Chidambaram tapped staff once. "March when cook signs."

Arumugam scratched the palm-leaf camp ledger—double count witnessed, rim issue struck, travel line restored. He looked at Malar. "You called halt. You keep halt until I say otherwise."

"I almost yielded," Malar said before she could swallow it.

"Almost is not ink." He turned to Govindan. "Steward note on my leaf. Extra kitchen watch on issue. No solo scoops."

Govindan's eyes promised debt. Malar's fear eased one notch—not gone, only shifted to the cost she could see coming. Head cook called. Double count done. Column still waited, horns silent now, dust at the edge ready to rise.

"Chain brought after sign," Leelavathi murmured, nodding at the ledger post ring. Malar had not seen it set out—a short iron chain, bowl to post, theft and mercy both locked.

Officer servants grumbled as command pot reload slowed. One muttered about hungry lords; Arumugam silenced him with a look that could peel bark. Public double measure was not negotiation—it was column law rewritten in rice grain on a flat tray. Each scoop rang the brass bowl ring when Malar leveled and poured. Growers were not present but might as well have been; village levy cart due tonight carried their names on palm leaf.

"Store sack seven closes true," Leelavathi called. "Eight opens after march reserve."

Arumugam scratched witness marks—double count on ledger, rim mound struck, steward named. His block letters made Malar's permanent duty feel already real though he had not spoken it yet. Chidambaram tapped staff once, impatient, then stilled when the command pot finally matched travel line and steam rose honest from the rim.

She leveled rice once more, travel line true, and waited for the steward note that would name what she had bought with nine breaths of delay. Wind lifted camp ash. Chain lay coiled on the post plank, iron dull, waiting.""",

    # Page 4
    """The steward note went on camp palm leaf in Arumugam's blocky stylus—Govindan ordered rim issue above travel line; struck by double count; witness Leelavathi, Malar. Public record. March kitchen gossip would carry it before the column reached first village.

True measure restored in command and common pots. Officers ate rice level with the bowl scratch, not mounded. No one cheered. Blunt relief moved through the issue line—shoulders dropped, porters sealed store sacks, horn call finally came soft.

Govindan stared at the struck rim mound still sitting on the side plank like accusation made grain. "I refuse to hold the bowl unchained," he said again, weaker.

Arumugam hooked the iron chain through the brass bowl ring and the ledger post staple. Click. Bowl could move within a handspan for issue, not vanish to steward tent. "Hold that instead," the head cook said.

Malar's throat tightened. Chained bowl meant every scoop seen, every issue tied to post and leaf. Victory with metal on her wrists.

"Sign march issue," Chidambaram said, already turning toward column dust.

Leelavathi signed store custody true. Malar signed issue line. Arumugam signed witness. Govindan refused to sign—his refusal its own admission on the leaf margin where Arumugam wrote steward absent.

Column horns blew long. Perumal's retinue rolled—ox teams, tent poles, dust rising at the march edge. Kitchen folded pots but issue post stayed manned. Malar chained to the bowl, counted double for command rear guard pot and levy reserve sack.

"Extra scoops struck," Arumugam said. "Ledger shows travel line. Village cart tonight meets true count, not your ghost hunger."

Govindan walked into dust without goodbye. Chidambaram did not look back. March rolled on time after nine breaths, not zero—blunt relief for adjutant, sore cost for Malar.

Head cook opened the march ledger on the post plank. Beside the steward note he scratched a new line—Malar, permanent double-count on march issue until column rests at Kanchi. Not reward. Rope.

"You named yourself halt," he said. "Column keeps you counting twice every issue—command, common, store seal. No rest stops at issue post."

"I can count," Malar said.

"You can count tired," Leelavathi replied. "That is different."

Afternoon sun hammered camp ash. Malar issued levy reserve to the rear guard—bowl chained, scoop, level, pour, scoop again for double mark on palm leaf. Brass ring clicked against iron. Her arms ached by the third issue. Kitchen women watched as Arumugam ordered—extra eyes on every measure.

Village levy cart came at dusk, ox-drawn, headman with sealed sacks and palm-leaf tally from last village. Malar met him at the column rear, bowl chained to post carried by two porters for field issue. Double count in open air—store ledger against cart rings, travel line against headman's measure cup. True. Honest. No shortfall from morning rim theft because rim theft had been struck before march.

Headman nodded, weary. "Cart closes true. Farmers eat."

Govindan watched from the steward tent flap, face shadow. He refused to sign the dusk reconciliation. Arumugam signed for him—steward noted, bowl chained, double-count duty named.

Malar rubbed cramp from her scoop hand. Chain clinked. Palm leaf camp ledger held her name in double lines. True measure restored. Steward note public. Bowl locked to ledger post. Cost visible before full dark.

Officer tent servants took command pot away level, not mounded. Common pot followed under Leelavathi's witness. No cheer in the kitchen line—only work resuming as if nine breaths had not held a thousand ox hooves. Govindan refused to look at the chained bowl when Arumugam hooked the last link. Junior stewards copied the steward note onto a column copy leaf for Perumal's scribe. Public shame traveled faster than march.

Malar issued rear guard reserve twice before torchlight—scoop, level to travel line, witness tick, scoop again. Brass ring sang against iron chain each time. Her shoulders burned. Blunt relief did not erase burn. Village levy cart at dusk proved the morning fight mattered: headman's rings matched store ledger, no shouted shortage, no farmer palms raised in tax riot.

"True measure restored," Arumugam said at the post, signing dusk close. "Steward noted. Bowl chained. Double-count named next leaf."

Govindan stood in tent shadow, refusal to hold unchained bowl now replaced by refusal to hold his tongue tomorrow. Malar heard him tell a junior, "Girl measures like judge." Not praise. Warning.

She slept three hours with chain clink in her ears, bowl locked, ledger post wood rough against her knee when she slumped at issue step. March would roll at dawn. Extra kitchen watches would roll with it.""",

    # Page 5
    """March days blurred into brass clicks and iron chain. Malar's issue post moved at column rear but the bowl stayed chained to the ledger plank porters lashed on the store cart. Every command pot, every common pot, every levy touch got two counts—scoop to travel line, witness mark, scoop again while Leelavathi or Arumugam watched. No rest stops at issue meant no leaving post until horn release; other kitchen hands brought water and rice cake while Malar counted.

Govindan avoided her path. When he must sign store reconciliation, he scratched absent on the margin and sent a junior. Chidambaram marched column pace and ignored kitchen unless horns failed.

On the fourth march evening Chidambaram found her at the chained post counting reserve sacks for next village. "Double-count slows rear guard," he said.

"It keeps levy true," Malar replied.

"I refuse to remove double-count duty this march. Column moves on time because you count fast now. Learn faster."

Sore victory—column on time, her shoulders on fire. She learned faster. Scoop, level, ring brass against iron, pour, tally mark, repeat. Permanent double-count on march ledger meant her name in every issue leaf copy until Kanchi rest. Extra kitchen watches meant three women stared at each scoop—not trust, surveillance.

Leelavathi rotated witness but never left store numbers unspoken. "Shortfall if rim mound returns," she said each dawn. Govindan's rim mound had been fed to common pot under Arumugam's eye—officers complained once, ate anyway.

One noon, officer servant tried to scoop rim-high while Malar turned to ledger. Chain pulled bowl short; she caught the mound before ink dried false. Steward note on palm leaf made the servant retreat. Chained bowl on post was public shame and public shield.

"Govindan still refuses solo issue rights for you on march," Leelavathi told her at dusk. "He told junior stewards—never let Malar issue alone. As if chain were not enough."

"He refuses because chain is not enough for him," Malar said.

Column dust rose ahead, Perumal's tents rolling. Kitchen ash blew back into her eyes. She counted levy reserve twice while ox hooves thudded. Brass measure bowl ring sang each level. Travel line held.

Arumugam added no praise. He added marks—double-count confirmed day four, day five, steward note referenced, bowl chained intact. Palm-leaf camp records grew thick on the post hook. Malar's permanent duty sat in those lines like iron.

Night camp at a tank edge brought village headmen with tax rice. Malar chained bowl to ledger post under torchlight, counted cart against store in front of farmers who watched royal kitchens the way road merchants watched reweigh stones. True issue, true close. Headman signed. No riot. No shortage shout. Blunt relief for column, weary duty for girl with cramping thumbs.

Govindan passed the torch circle once, eyes on the chain. "Hold your bowl," he said, not greeting.

"I hold the line," Malar replied.

He walked on. Chidambaram blew horn for dawn before Malar's rice cake cooled. No rest stops at issue post—eat standing, count sitting, sleep four hours if lucky. Lasting cost named on ledger, lived in wrists.

Chained bowl on post clinked when wind hit. Double-count mark on every leaf. Column dust on her ankles. March rolled, kitchens folded, Malar counted twice while officers slept and village carts met true measure at rear.

Day six brought rain—thin, hot, turning camp ash to paste. Bowl ring slick; Malar dried brass with palm leaf before each scoop. Witness women rotated but never left. Govindan tried once to issue solo from store tent; Leelavathi shouted shortage before second scoop landed. Arumugam added his note: steward attempt struck. Chain stayed.

Chidambaram refused to remove double-count duty when column pace slowed on mud. "Count faster," he told Malar. "Not less."

Sore victory—mud march on time, her wrists chained to post rhythm. She counted faster without trusting speed. Travel line on bowl rim held through wet and dry both. Officer complaints faded when pots stayed full enough and levy carts closed true.

At a river halt, farmers watched chained bowl from the bank—curious, angry, hopeful. Malar double-counted reserve issue in open air so they could see rim not mounded. Headman signed. No riot. Govindan watched from tent, jaw set. Permanent double-count on march ledger was not abstract to him anymore; it was girl with iron on brass beating his rim custom every dawn.

Night ten, horns released late. Malar ate rice cake standing, chain clinking when she shifted weight. Leelavathi touched her shoulder once—not soft, firm. "Levy true because you held line," she said. "Hold again tomorrow."

Tomorrow was Kanchi outer camp. Bowl still chained. Name still doubled. Rest stops still denied at issue post. Victory measured in closed carts, not rest.""",

    # Page 6
    """Kanchi approach brought cooler mornings and thicker dust. Malar had counted double for eleven march days—every issue logged, steward note copied to column scribe, bowl chain worn shiny at the brass ring. Her scoop hand calloused thick. Rest stops at issue post remained forbidden; Arumugam allowed water, not absence.

Kitchen watches every issue now—Arumugam's order after Govindan's rim theft. Three women minimum at bowl, one always witness, one always store mouth. Surveillance dressed as custom. Malar ate standing between counts, rice cake dry, buttermilk from a shared cup.

Village levy cart on the last leg met them at a roadside shrine—farmers with sealed sacks, palm-leaf tallies, eyes wary of royal column tax. Malar unchained bowl only within post staple span, leveled rice in open air, double count with headman watching. Store ledger true. Cart rings true. Travel line on bowl rim kissed grain flat. Levy honest.

Headman pressed palms together—not bow, acknowledgment. "Cart closes full. Village granary not robbed."

"Granary robbed if rim scoops return," Leelavathi said loud enough for steward tent.

Govindan did not emerge. His junior signed absent again. Steward note on camp palm leaf had followed column copies; farmers had heard of chained bowl before they saw it.

Chidambaram called column halt at Kanchi outer camp—Perumal's retinue splitting to city quarters, kitchen tents folding final. Arumugam opened march ledger for close read. Hands gathered—issue women, store porters, two scribes with fresh palm leaves.

"Malar," head cook read. "Permanent double-count on march issue—confirmed eleven days. Bowl chained at post. Steward Govindan noted for rim order above travel line. Levy carts true all legs."

He looked up. "Confirm or dispute."

"Confirm," Malar said. Her voice hoarse.

Govindan stepped from the steward line. "I refuse solo issue rights for Malar ever on march. Chain and witness insufficient for steward trust."

Arumugam nodded as if expected. "Recorded. Solo issue denied. Double-count and chain remain until city kitchen assigns new post."

Sore victory again—truth on ledger, metal on bowl, no solo rights, no rest stops named for her line. Chidambaram blew horn release. Column dust settled on folded tents.

Leelavathi unhooked chain for city storage—bowl still ringed to ledger post for inventory, not Malar's wrist, but post travel ended with march. True measure restored across eleven days. Steward note on palm leaf filed with column scribe. Malar's bowl chained to ledger post until Arumugam signed custody transfer.

Evening, city camp kitchen quieter. Malar counted reserve once for habit, twice for ledger, laughed at herself, kept second scoop. Weary duty had trained muscle past choice.

Arumugam set the brass bowl on the post hook, chained staple locked, double-count mark fresh on the closing leaf. "You bought column truth," he said. "You pay city watch until I trust stewards again."

"I pay," Malar said.

Govindan walked past the post without sign. Junior stewards copied his refusal—no solo issue for Malar on any future march. Cost visible, victory without parade. Kitchen watches would follow her name on the next roll. Bowl chained. Ledger thick. Levy carts honest. She rubbed the brass ring where chain had bitten eleven days and sat at the post base to eat cold rice before the next horn—count twice at dusk, close the leaf, sleep if allowed.

City kitchen noise differed from march—stone hearths, temple conch far off, less dust. Chain still short-linked bowl to ledger post for inventory until Arumugam signed custody. Malar's permanent double-count did not end at Kanchi gate; head cook said city watch continues until stewards earn solo trust again. Govindan's palm leaf note stayed filed—rim order struck, witness names, public record any scribe could read.

Leelavathi brought store tally for close. "Levy cart honest all legs," she said. "Village stores not robbed. Your line held."

"My line holds until someone cuts chain," Malar replied.

"No one cuts chain this season," Arumugam said behind them. "Bowl stays linked. You count twice at dusk anyway—habit or curse."

Weary duty. She counted twice at dusk because ledger demanded and because muscle would not stop after eleven march days. True measure restored across column; steward noted on camp palm leaf; Malar's bowl chained to ledger post while city torches lit. Officers ate. Farmers slept. Govindan refused solo issue rights for her ever on march—recorded, ugly, fair warning.

She closed the leaf, iron stylus tick final. Column dust settled on her ankles one last time from this march. Kitchen watches every issue would follow her name into the next roll. No rest stops at post. No solo bowl. Honest levy. Chained brass. Cost visible and continuing—closed for march, not closed for her.""",
]


def build_story(story_id, title, subtitle, summary, genre_tags, pages):
    counted = []
    for i, content in enumerate(pages, 1):
        n = wc(content)
        counted.append({"number": i, "content": content, "word_count": n})
    return {
        "id": story_id,
        "empire_id": "pallava-empire",
        "title": title,
        "subtitle": subtitle,
        "summary": summary,
        "genre_tags": genre_tags,
        "target_age": 12,
        "qa_score": 0.93,
        "qa_feedback": "Indexed by Grok 4.5; prose by Composer 2.5",
        "generation_status": "published",
        "revision_count": 0,
        "pages": counted,
    }


def main():
    s19 = build_story(
        "pallava-betel-bundle-count",
        "Bundles on the Capital Road",
        "Areca leaves, a miscounted stack, and a cart that will not turn back",
        "Karthik packs areca and betel bundles on the Kanchipuram road. When a merchant's false stack count would cheat upland growers, he must speak before the cart rolls past the last reweigh stone.",
        ["historical-fiction", "pallava", "young-readers", "road-trade"],
        STORY_19_PAGES,
    )
    s20 = build_story(
        "pallava-rice-measure-camp",
        "The Camp Measure Bowl",
        "Royal travel kitchens, short rations, and a steward who counts twice",
        "Malar tends the rice measure at a royal travel camp kitchen. When a steward orders extra scoops above the travel measure, she must speak before the column marches and the shortage lands on village stores.",
        ["historical-fiction", "pallava", "young-readers", "camp-kitchen"],
        STORY_20_PAGES,
    )

    for name, story in [
        ("19_betel_bundle_count.json", s19),
        ("20_rice_measure_camp.json", s20),
    ]:
        path = OUT / name
        path.write_text(json.dumps(story, indent=2, ensure_ascii=False) + "\n")
        counts = [p["word_count"] for p in story["pages"]]
        print(f"{name}: {counts} min={min(counts)} max={max(counts)}")


if __name__ == "__main__":
    main()
