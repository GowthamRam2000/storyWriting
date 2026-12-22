# Mughal Empire (`mughal-empire`) — Final 18-Story L4 Literary & Period Audit

**Audit Date:** 2026-12-19  
**Batch Folder:** `data/agent_stories/mughal/` (`01`–`18`, completing a 20-story Mughal shelf alongside live stories *The Flaw in the Stone* and *The Word Left Open*)  
**Target Age:** `14` (`620–820` words/page; Classical Mughal period `1556–1658 CE`)  
**Mechanical Gate (`scripts/gate_agent_stories.py --empire mughal-empire --expect 18 --allow-images`):** `18/18 PASS` (`0` hard detector hits, `0` advisory detector hits, `0` name collisions across all 90 character tokens + 12 reserved live-story tokens, all `76` local Nano Banana `.jpg` files verified)  
**L4 Adversarial Literary & Visual Verdict (`Gate PASS ≠ Literary PASS`):** `18/18 PASS` (`0 FAIL`, `0 REVISE`, `0 WATCH` remaining; `76/76` watercolor-and-gouache illustrations visually audited — `5` images per 8-page story, `4` images per 7-page story)

---

## 1. Pack-Wide Craft & Anti-Formula Verification

1. **Zero Repeated Premise / Spine (`18/18` distinct `(conflict_engine, protagonist_role, moral_shape)` triples):**
   - None of the 18 stories repeats the banned *"corrupt broker/official → public technical demonstration → villain humiliated → costless win"* spine.
   - Across the pack:
     - **Protagonist is the culprit / rule-breaker (`06`, `07`, `13`, `17`, `18`):** Thermal shortcut cracking carnelian (`06`), unauthorized midnight Burhanpur engraving missing pre-dawn delivery (`07`), simplifying a two-branch Upanishadic gloss to buy foundation stone (`13`), falling asleep at fourth-watch cohobation (`17`), overriding an older sister's bodily consent by opening river vents (`18`).
     - **Protagonist is complicit in a family/bench cover-up (`04`, `10`, `14`, `16`):** Hiding an injured cousin's undersized three-strand rabab gut (`04`), boosting a hip-lame mahout onto a half-blind tusker (`10`), step-calling altered carpet *talim* knots to bury a feverish weaver's slip (`14`), burning damp-cored pollard willow charcoal in a frost loft (`16`).
     - **Lawful / honest duty colliding with human or economic ruin (`01`, `02`, `03`, `05`, `08`, `09`, `11`, `12`, `15`):** Refusing green hydraulic lime in a Sikri cistern (`01`), soaking grey rock out of ground lapis paste (`02`), cutting loose a drowned Sirmur ice-mule (`03`), auctioning a dead carrier's mule one day before his brother arrives on foot (`05`), customary *darya-burd* river-chain survey splitting manured melon rows (`08`), quenching copper-adulterated *kalabattu* wire to save a dead father's die-mark at the cost of the second draw-bench (`09`), leaving twenty-one unbridged mango grafts uncut (`11`), burning roof rafters to repay borrowed dry weavers' stalks after double-boiling nitre (`12`), washing numbing glacier-clay off an old benefactor's splint-lame cavalry mare at Attock muster (`15`).
2. **Classical Mughal Period Discipline (`1556–1658 CE`):**
   - Zero Aurangzeb/communal framing; everyday Hindu–Muslim craft, revenue, and caravan interdependence across Fatehpur Sikri, Agra, Lahore, Delhi, Sirmur–Pinjore, Sarai Nurmahal, Burhanpur, Darbhanga, Patna, Benares, Attock, Pampur (Kashmir), and Kannauj.
   - Zero New World crops or anachronistic beverages (`chili`, `potato`, `tomato`, `maize`, `tea`/`chai`, `coffee`); zero `palm-leaf` or `quill` (uses *kaghaz*, *wasli*, birch-bark *bhojpatra*, and reed *qalam*); zero modern metrics/optics/medical terms (`tons`, `celsius`, `<number> degrees`, `spectacles`, `microscopic`, `mercury poisoning`, `tarpaulin`).
   - Diverse regional timekeeping: urban *karkhanas* settle on *Jum'ah* / Friday, while Benares Sanskrit scholars (`13`), Tirhut orchardists (`11`), Yamuna *kachhis* (`08`), and Patna *nunias* (`12`) track *Ekadashi / Purnima* lunar *tithis* and Hindavi bazaar days.
3. **Ending Test (`18/18` verified):**
   - Every final page closes on concrete physical residue of `lasting_cost` — chipped lime mortar, grey rock paste washed out of a rag, a torn brass bridle-tag, a white chalk line dividing flagstones, shaved tally notches, a sunken corundum mortar, an upright brass lathe pin on a cold anvil, a bamboo stake-line between two river paths, gouged doorway plaster beside four empty floor-holes, an un-asked question in a dark harness shed, dismantled scaffolds cut for firewood, two last roof rafters cut down with a sickle, an iron chest-key pocketed inside a wool shawl, coarse goat-hair selvedge whipped in silence, white resale chalk marked double across a pawned Turki saddle, seven willow sieves counted down a loft ladder before the trapdoor shuts, grey *multani* clay chipped off an empty cold hearth ring, and five plain glass-scorer's coppers swept into a dupatta without a glance.

---

## 2. Story-by-Story Scorecard

| # | File | Title | Setting & Year | Pages & Word Counts | L4 Polish Applied | Verdict |
|---|------|-------|----------------|---------------------|-------------------|---------|
| 01 | `01_the_cistern_at_fatehpur.json` | *The Cistern at Fatehpur* | Fatehpur Sikri waterworks, 1579 | 8p (`[814, 739, 781, 806, 779, 796, 741, 759]`) | Trimmed masonry noun clusters on P2/P5; cut P7 simile; synced P3/P8 visual details | **PASS** |
| 02 | `02_lapis_by_weight.json` | *Lapis by Weight* | Imperial *taswirkhana*, 1594 | 7p (`[770, 799, 782, 800, 775, 785, 738]`) | Tightened final sentence on P7 to end flat on washing gum out of grey rock paste | **PASS** |
| 03 | `03_ice_from_sirmur.json` | *Ice from Sirmur* | Sirmur hills to Lahore relay, 1609 | 7p (`[752, 739, 710, 735, 721, 736, 779]`) | Clean on first pass | **PASS** |
| 04 | `04_the_string_on_the_rabab.json` | *The String on the Rabab* | Agra *kalawant* courtyard, 1592 | 7p (`[738, 796, 770, 796, 765, 756, 773]`) | Clean on first pass | **PASS** |
| 05 | `05_four_kos_to_sarai_nurmahal.json` | *Four Kos to Sarai Nurmahal* | Punjab highway caravanserai, 1622 | 8p (`[778, 754, 798, 761, 768, 731, 726, 720]`) | Fixed 1622 coin reference (`full-weight Jahangiri silver`) | **PASS** |
| 06 | `06_cornelian_for_the_border.json` | *Cornelian for the Border* | Agra *parchinkari* dock shed, 1641 | 7p (`[702, 782, 696, 693, 751, 678, 750]`) | Clean on first pass | **PASS** |
| 07 | `07_the_zero_mark_on_the_ring.json` | *The Zero Mark on the Ring* | Lahore *usturlab* foundry, 1645 | 7p (`[727, 796, 772, 732, 786, 785, 784]`) | Clean on first pass | **PASS** |
| 08 | `08_two_bighas_of_melon.json` | *Two Bighas of Melon* | Yamuna *kachhar* sandbar, 1601 | 7p (`[712, 712, 677, 726, 734, 731, 703]`) | Upgraded English weekdays to spring *tithis* (*Ashtami / Navami / Dashami*) | **PASS** |
| 09 | `09_lead_in_the_zari.json` | *Lead in the Zari* | Burhanpur *kalabattu* house, 1634 | 8p (`[730, 795, 777, 771, 792, 771, 727, 725]`) | Replaced `microscopic` / `captured sunlight` with tactile metal terms | **PASS** |
| 10 | `10_what_the_mahout_forgot.json` | *What the Mahout Forgot* | Agra *fil-khana* meadow, 1618 | 7p (`[702, 794, 776, 660, 740, 786, 681]`) | Clean on first pass | **PASS** |
| 11 | `11_mango_grafts_at_darbhanga.json` | *Mango Grafts at Darbhanga* | Darbhanga mango nursery, 1597 | 7p (`[724, 694, 639, 693, 704, 720, 708]`) | Replaced `Alfonso`/`petioles`/`transpiration`; upgraded calendar to *Navami / Dashami / Ekadashi / Purnima* | **PASS** |
| 12 | `12_saltpetre_after_rain.json` | *Saltpetre After Rain* | Patna *shora* boiling yard, 1631 | 7p (`[678, 684, 686, 741, 693, 694, 661]`) | Replaced `tarpaulin` -> `rain-mat`; upgraded calendar to Hindavi bazaar days | **PASS** |
| 13 | `13_the_translated_sloka.json` | *The Translated Sloka* | Benares ghat verandah, 1656 | 8p (`[682, 708, 714, 696, 700, 729, 633, 661]`) | Upgraded calendar to Kartik *tithis* (*Ekadashi*–*Purnima*) | **PASS** |
| 14 | `14_carpet_knots_by_call.json` | *Carpet Knots by Call* | Lahore *qalin* loom hall, 1625 | 7p (`[718, 797, 743, 719, 759, 802, 687]`) | Replaced `two tons` -> `forty maunds`, `horn spectacles` -> `narrowed old eyes` | **PASS** |
| 15 | `15_one_horse_at_attock.json` | *One Horse at Attock* | Attock Indus *dagh* yard, 1589 | 7p (`[672, 673, 693, 692, 729, 727, 753]`) | Replaced `tin ration-pan` -> `copper ration-pan` | **PASS** |
| 16 | `16_saffron_at_pampur.json` | *Saffron at Pampur* | Pampur *karewa* terraces, 1620 | 7p (`[726, 767, 704, 699, 758, 770, 706]`) | Clean on first pass | **PASS** |
| 17 | `17_rosewater_in_the_alembic.json` | *Rosewater in the Alembic* | Kannauj *deg-and-bhapka* yard, 1615 | 7p (`[774, 726, 740, 740, 743, 728, 678]`) | Replaced `tin funnel` -> `brass funnel`, `Big Dipper` -> `Seven Stars`, `going broke` -> `losing silver` | **PASS** |
| 18 | `18_glass_for_the_shish_mahal.json` | *Glass for the Shish Mahal* | Agra *shish-kari* workshop, 1636 | 7p (`[714, 769, 730, 742, 768, 774, 714]`) | Replaced `chamois` -> `buckskin`, removed duplicate `limewashed` in final sentence | **PASS** |
