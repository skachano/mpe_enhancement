# Global 867 CE `h_` / `e_` Historical Audit & Provenance Report

- **Start Date Horizon:** `867-01-01` (1 January 867 CE)
- **Baseline Source:** `patches/macro_h_e_skeleton.json` (`49` `h_` + `226` `e_` = `275` baseline titles, `24,709` landable `c_` provinces)
- **Post-Audit Totals:** `50` `h_` (`39` landed + `11` titular, `7` true hegemonies) + `256` `e_` (`0` orphan `e_`), `1,148` `k_`, `5,652` `d_`, `24,709` landable `c_` provinces (`554` titles with `continuity_parent`)

## 1. Executive Summary

### 1.1 Macro-Region Reconciliation Summary

| Macro-Region | Baseline `h_` | Baseline `e_` | Post-Audit `h_` (Landed / Titular) | Post-Audit `e_` | Post-Audit `k_` | Post-Audit `d_` | Post-Audit `c_` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `western_europe` | 4 | 19 | 4 (3 / 1) | 18 | 121 | 680 | 3531 |
| `central_northern_europe` | 4 | 19 | 4 (4 / 0) | 28 | 155 | 886 | 3981 |
| `mediterranean_mena` | 9 | 38 | 9 (5 / 4) | 49 | 219 | 1298 | 6275 |
| `eastern_europe_steppe` | 8 | 37 | 8 (8 / 0) | 37 | 189 | 765 | 2781 |
| `east_se_asia` | 15 | 63 | 16 (11 / 5) | 66 | 269 | 1224 | 5057 |
| `india` | 4 | 24 | 4 (3 / 1) | 30 | 85 | 370 | 1607 |
| `africa` | 5 | 26 | 5 (5 / 0) | 28 | 110 | 429 | 1477 |
| **Global Total** | **49** | **226** | **50 (39 / 11)** | **256** | **1148** | **5652** | **24709** |

### 1.2 Baseline Disposition Breakdown (`49 h_` + `226 e_` = `275`)

| Disposition | `h_` Count | `e_` Count | Total |
| :--- | :---: | :---: | :---: |
| `locked_hegemony` | 7 | 0 | 7 |
| `merged` | 0 | 1 | 1 |
| `renamed` | 10 | 50 | 60 |
| `reparented` | 0 | 12 | 12 |
| `retained` | 30 | 149 | 179 |
| `retired` | 1 | 5 | 6 |
| `split` | 1 | 9 | 10 |
| **Total** | **49** | **226** | **275** |

## 2. R3 Locked-In Hegemony Verification

| Key | Macro-Region | `is_titular` | `is_true_hegemony` | Children | Status |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `h_carolingian` | `western_europe` | `True` | `True` | `0` | Locked titular super-hegemony |
| `h_china` | `east_se_asia` | `False` | `True` | `24` `e_` | Locked de jure flattened true hegemony (`k_=87`, `d_=387`, `c_=1719`) |
| `h_dar_al_islam` | `mediterranean_mena` | `True` | `True` | `0` | Locked titular super-hegemony |
| `h_eastern_roman_empire` | `mediterranean_mena` | `True` | `True` | `0` | Locked titular super-hegemony |
| `h_india` | `india` | `True` | `True` | `0` | Locked titular super-hegemony |
| `h_roman_empire` | `mediterranean_mena` | `True` | `True` | `0` | Locked titular super-hegemony |
| `h_roman_republic` | `mediterranean_mena` | `True` | `True` | `0` | Locked titular super-hegemony |
| `h_zhongyuan` | `east_se_asia` | `True` | `False` | `0` | Locked Chinese division-era titular `h_` |
| `h_yongliang` | `east_se_asia` | `True` | `False` | `0` | Locked Chinese division-era titular `h_` |
| `h_jingyang` | `east_se_asia` | `True` | `False` | `0` | Locked Chinese division-era titular `h_` |
| `h_liangyi` | `east_se_asia` | `True` | `False` | `0` | Locked Chinese division-era titular `h_` |
| `h_lingnan` | `east_se_asia` | `True` | `False` | `0` | Locked Chinese division-era titular `h_` |

## 3. Complete Baseline Disposition Register (`49 h_` + `226 e_` = `275`)

| # | Baseline Key | Tier | Baseline Region | Disposition | Target Key(s) | Target Region(s) | 867 Rationale |
| :---: | :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| 1 | `h_britannia` | `h` | `western_europe` | `retained` | `h_britannia` | `western_europe` | Insular macro-sphere of Great Britain and Ireland at 1 Jan 867 CE; all 4 constituent e_ realms retained with k_-level 867 refinements. |
| 2 | `h_carolingian` | `h` | `western_europe` | `locked_hegemony` | `h_carolingian` | `western_europe` | Locked R3 decision-formed titular super-hegemony representing the Carolingian imperial claim after Verdun (843) and Prüm (855). |
| 3 | `h_france` | `h` | `western_europe` | `retained` | `h_france` | `western_europe` | West Frankish realm under Charles the Bald (Regnum Francorum Occidentalium, 867) plus temporarily retained Middle Frankish e_provence/e_upper_burgundy pending M8 cross-region transfer. |
| 4 | `h_spain` | `h` | `western_europe` | `retained` | `h_spain` | `western_europe` | Iberian Peninsula macro-sphere (Umayyad Emirate of Córdoba & Christian realms of Asturias and Pamplona on 1 Jan 867 CE). |
| 5 | `e_england` | `e` | `western_europe` | `retained` | `e_england` | `western_europe` | Anglo-Saxon Heptarchy (Wessex, Mercia, East Anglia, Kent/Sussex) & Great Heathen Army frontier (Jórvík captured Nov 866) at 1 Jan 867 CE. |
| 6 | `e_ireland` | `e` | `western_europe` | `retained` | `e_ireland` | `western_europe` | Ériu / High Kingship of Tara under Áed Findliath (Cenél nEógain) and Irish provincial overkingdoms plus coastal Norse enclaves on 1 Jan 867 CE. |
| 7 | `e_scotland` | `e` | `western_europe` | `renamed` | `e_scotland` | `western_europe` | Kingdom of the Picts (Fortriu/Pictland) under Constantine I (862-876), British Alt Clut (Strathclyde), and Norse-Gaelic Suðreyjar at 1 Jan 867 CE, prior to post-900 Alba/Scotia terminology. |
| 8 | `e_wales` | `e` | `western_europe` | `retained` | `e_wales` | `western_europe` | Welsh kingdoms of Gwynedd & Powys (Rhodri Mawr), Seisyllwg, Dyfed, Glywysing, and Gwent on 1 Jan 867 CE. |
| 9 | `e_aquitaine` | `e` | `western_europe` | `retained` | `e_aquitaine` | `western_europe` | Carolingian Kingdom of Aquitaine (Regnum Aquitaniae, held by Charles the Bald / Louis the Stammerer in 867, including Berry/Bourges). |
| 10 | `e_brittany` | `e` | `western_europe` | `retained` | `e_brittany` | `western_europe` | Independent Kingdom of Brittany under King Salomon (reigned 857-874, holding Rennes and Nantes since 851 Treaty of Angers) on 1 Jan 867 CE. |
| 11 | `e_burgundy` | `e` | `western_europe` | `split` | `e_provence`, `e_upper_burgundy` | `central_northern_europe`, `mediterranean_mena` | On 1 Jan 867 CE the Kingdom of Arles (933) did not exist: Provence was ruled by Emperor Louis II of Italy (since 863), while Upper & Transjurane Burgundy and Lyon/Vienne were Middle Frankish lands under Lothair II. |
| 12 | `e_france` | `e` | `western_europe` | `retained` | `e_france` | `western_europe` | Kingdom of West Francia under Charles the Bald (bounded by the Saône-Rhône on the east per 843 Treaty of Verdun) on 1 Jan 867 CE. |
| 13 | `e_gascony` | `e` | `western_europe` | `retained` | `e_gascony` | `western_europe` | Autonomous Duchy/Regnum of Vasconia (Gascony, Armagnac, Bigorre/Béarn, Comminges) under Sancho III Mitarra on 1 Jan 867 CE. |
| 14 | `e_gothia` | `e` | `western_europe` | `retained` | `e_gothia`, `e_upper_march` | `western_europe` | West Frankish March of Gothia (Septimania, Narbonne) and Marca Hispanica (Barcelona, Girona, Urgell, Cerdanya, Pallars-Ribagorza) on 1 Jan 867 CE. |
| 15 | `e_andalusia` | `e` | `western_europe` | `retained` | `e_andalusia` | `western_europe` | Core and Middle March of the Umayyad Emirate of Córdoba under Emir Muhammad I (reigned 852-886) on 1 Jan 867 CE. |
| 16 | `e_aragon` | `e` | `western_europe` | `retired` | `e_upper_march`, `e_navarra`, `e_gothia` | `western_europe` | Kingdom of Aragon did not exist until 1035; in 867 the Ebro basin (Zaragoza, Lleida, Tortosa, Tudela, Rioja) was the Banu Qasi / Umayyad Upper March (al-Thaghr al-A'la), while Aragon/Sobrarbe was a small county in Pamplona's orbit. |
| 17 | `e_badajoz` | `e` | `western_europe` | `renamed` | `e_marida` | `western_europe` | Umayyad Lower March (al-Thaghr al-Adna / Gharb al-Andalus) governed from Mérida (Māridah) on 1 Jan 867 CE prior to Ibn Marwan's 875 fortification of Badajoz and Alfonso III's 878 conquest of Coimbra. |
| 18 | `e_castille` | `e` | `western_europe` | `retired` | `e_asturias`, `e_andalusia`, `e_leon`, `e_galicia`, `e_castilla` | `western_europe` | Castile did not become a kingdom until 1035/1065; on 1 Jan 867 CE Count Rodrigo held Castile/Bardulia as the eastern march of the Kingdom of Asturias. |
| 19 | `e_leon` | `e` | `western_europe` | `retired` | `e_asturias`, `e_marida` | `western_europe` | Kingdom of León did not exist until the 910 partition of Alfonso III's realm; on 1 Jan 867 CE Alfonso III reigned from Oviedo as King of Asturias. |
| 20 | `e_navarra` | `e` | `western_europe` | `retained` | `e_navarra`, `e_upper_march` | `western_europe` | Kingdom of Pamplona under García Íñiguez (851-882) and allied County of Aragon on 1 Jan 867 CE (prior to 923 Rioja and 1119 Tudela conquests from the Banu Qasi). |
| 21 | `e_portugal` | `e` | `western_europe` | `retired` | `e_asturias`, `e_marida` | `western_europe` | Kingdom of Portugal did not exist until 1139; in 867 Porto/Braga was an Asturian frontier (repopulated 868 by Vímara Peres) while Coimbra remained under Umayyad Lower March rule until 878. |
| 22 | `e_spanish_galicia` | `e` | `western_europe` | `merged` | `e_asturias` | `western_europe` | Galicia was an integral province of the Kingdom of Asturias under Alfonso III on 1 Jan 867 CE (separate Kingdom of Galicia arose briefly only in 910-914 and 1065-1072). |
| 23 | `e_valencia` | `e` | `western_europe` | `retained` | `e_valencia` | `western_europe` | Sharq al-Andalus (Balansiya, Daniyya, Kura of Tudmir/Murcia, and Balearic maritime frontier) at 1 Jan 867 CE. |
| 24 | `h_germany` | `h` | `central_northern_europe` | `retained` | `h_germany` | `central_northern_europe` | East Francia (Louis the German) and Lotharingia (Lothar II) accurately frame the 867 East/Middle Frankish realms. |
| 25 | `e_alemania` | `e` | `central_northern_europe` | `retained` | `e_alemania` | `central_northern_europe` | Stem Duchy of Alemania (Charles the Fat's 867 Alamannian sub-kingdom). |
| 26 | `e_bavaria` | `e` | `central_northern_europe` | `retained` | `e_bavaria` | `central_northern_europe` | Regnum Bavariae under Carloman in 867; post-867 k_osterreich and k_tyrol scrubbed to 867 march/pagus names. |
| 27 | `e_carinthia` | `e` | `central_northern_europe` | `retained` | `e_carinthia` | `central_northern_europe` | March/Duchy of Carantania in 867; post-1056 k_steyermark renamed k_carantanian_march. |
| 28 | `e_franconia` | `e` | `central_northern_europe` | `retained` | `e_franconia` | `central_northern_europe` | Stem Duchy of Franconia & Thuringia under Louis the Younger in 867. |
| 29 | `e_lotharingia` | `e` | `central_northern_europe` | `retained` | `e_lotharingia` | `central_northern_europe` | Kingdom of Lotharingia (855-869) under Lothar II, including Alsace and Frisia. |
| 30 | `e_saxony` | `e` | `central_northern_europe` | `retained` | `e_saxony` | `central_northern_europe` | Stem Duchy of Saxony in 867; 12th-century k_anhalt renamed k_nordthuringgau. |
| 31 | `h_scandinavia` | `h` | `central_northern_europe` | `retained` | `h_scandinavia` | `central_northern_europe` | Retained as the 867 Norse, Sámi, and Finnic northern sphere. |
| 32 | `e_denmark` | `e` | `central_northern_europe` | `retained` | `e_denmark` | `central_northern_europe` | Danish kingdom and petty realms (Zealand, Scania, Jutland, Slesvig/Hedeby, North Frisia) in 867. |
| 33 | `e_finland` | `e` | `central_northern_europe` | `retained` | `e_finland` | `central_northern_europe` | Finnic, Tavastian, Kven, and Karelian tribal lands (Suomi & Karelia) in 867. |
| 34 | `e_norway` | `e` | `central_northern_europe` | `retained` | `e_norway` | `central_northern_europe` | Norwegian fylki petty kingdoms and Norse North Atlantic islands in 867. |
| 35 | `e_sapmi` | `e` | `central_northern_europe` | `retained` | `e_sapmi` | `central_northern_europe` | Sámi siida territories across northern Fennoscandia and Kola in 867. |
| 36 | `e_sweden` | `e` | `central_northern_europe` | `retained` | `e_sweden` | `central_northern_europe` | Svear and Götar petty kingdoms centered on Uppland/Birka in 867. |
| 37 | `h_wendish_empire` | `h` | `central_northern_europe` | `retired` | `h_baltia`, `h_west_slavia` | `central_northern_europe` | Retired late-medieval/fantasy 'Wendish/Baltic Empire' that conflated West Slavic Polabians/Pomeranians with Baltic and Finnic tribes. |
| 38 | `e_esthonia` | `e` | `central_northern_europe` | `reparented` | `e_esthonia` | `central_northern_europe` | Estonian (Eistland/Chud) and Livonian tribal sphere reparented from retired h_wendish_empire to h_baltia; scrubbed 1228 Bishopric k_osel_wiek. |
| 39 | `e_lithuania` | `e` | `central_northern_europe` | `split` | `e_lithuania`, `e_prussia`, `e_curonia`, `e_latgalia` | `central_northern_europe` | Split post-1230s Grand Duchy scope into 867 Old Prussians (e_prussia), Lithuanians/Samogitians (e_lithuania), and Curonians/Latgalians (e_curonia_latgalia). |
| 40 | `e_pomerania` | `e` | `central_northern_europe` | `split` | `e_pomerania`, `e_polabia` | `central_northern_europe` | Split western Polabian confederations (Obodrites, Veleti, Hevelli, Rani) into e_polabia and reparented both under h_west_slavia. |
| 41 | `h_west_slavia` | `h` | `central_northern_europe` | `retained` | `h_west_slavia` | `central_northern_europe` | Unified West Slavic macro-sphere in 867 uniting Polabians, Pomeranians, Sorbs, Bohemians, Great Moravia, Lekhitic tribes, and Volhynia/White Croatia. |
| 42 | `e_bohemia` | `e` | `central_northern_europe` | `retained` | `e_bohemia` | `central_northern_europe` | Bohemian tribal dukes / early Přemyslid sphere in 867. |
| 43 | `e_galicia-volhynia` | `e` | `central_northern_europe` | `retired` | `e_volhynia` | `central_northern_europe` | Retired 1199 dynastic union anachronism e_galicia-volhynia; replaced with 867 Volhynians (Buzhane), Lendians (Cherven), and White Croats. |
| 44 | `e_moravia` | `e` | `central_northern_europe` | `retained` | `e_moravia` | `central_northern_europe` | Principality of Great Moravia under Rastislav in 867; cross-region proposal submitted to absorb e_nitra/k_nyitra from h_carpathia. |
| 45 | `e_poland` | `e` | `central_northern_europe` | `split` | `e_polania`, `e_vistulania`, `e_silesia`, `e_mazovia` | `central_northern_europe` | Split anachronistic Kingdom of Poland into 867 Lekhitic tribal spheres: Polania & Mazovia, Vistulania (Wiślanie), and Silesia. |
| 46 | `e_sorbia` | `e` | `central_northern_europe` | `retained` | `e_sorbia` | `central_northern_europe` | Sorbian tribal confederation (Limes Sorabicus) in 867; renamed 929 German fortress k_meissen to Daleminzia & Milcenia. |
| 47 | `h_arabia` | `h` | `mediterranean_mena` | `retained` | `h_arabia` | `mediterranean_mena` | Abbasid Caliphate Core, Bilad al-Sham, Egypt, and Arabian Peninsula in 867 CE. |
| 48 | `e_arabia` | `e` | `mediterranean_mena` | `retained` | `e_arabia` | `mediterranean_mena` | Hijaz, Najd, and Bedouin tribes of interior Arabia (Banu Tayy', Medina, Mecca) in 867 CE. |
| 49 | `e_egypt` | `e` | `mediterranean_mena` | `retained` | `e_egypt` | `mediterranean_mena` | Abbasid Province of Misr (al-Fustat) and Barqa/Cyrenaica in 867 CE (prior to Ahmad ibn Tulun's 868 arrival). |
| 50 | `e_jerusalem` | `e` | `mediterranean_mena` | `renamed` | `e_filastin` | `mediterranean_mena` | Replaced Crusader Kingdom of Jerusalem (est. 1099) with 867 Abbasid Jund Filastin & Jund al-Urdunn (capital al-Ramla). |
| 51 | `e_oman` | `e` | `mediterranean_mena` | `split` | `e_oman`, `e_bahrayn` | `mediterranean_mena` | Second Ibadi Imamate of Oman (Imam al-Salt ibn Malik) grouped with al-Hajar and al-Bahrayn in 867 CE. |
| 52 | `e_syria` | `e` | `mediterranean_mena` | `retained` | `e_syria`, `e_aleppo` | `mediterranean_mena` | Abbasid Bilad al-Sham (Junds of Dimashq, Hims, and Qinnasrin) including coastal Tarabulus in 867 CE. |
| 53 | `e_yemen` | `e` | `mediterranean_mena` | `retained` | `e_yemen` | `mediterranean_mena` | Yu'firids of San'a', Ziyadids of Zabid, Hadramawt, Mahra, and Socotra in 867 CE. |
| 54 | `h_byzantium` | `h` | `mediterranean_mena` | `retained` | `h_byzantium` | `mediterranean_mena` | Basileia Rhomaion (Byzantine Empire & Balkan-Caucasian Sphere) in 867 CE. |
| 55 | `e_anatolia` | `e` | `mediterranean_mena` | `retained` | `e_anatolia` | `mediterranean_mena` | Byzantine Themes of Anatolikon, Kappadokia, Charsianon, Seleukeia, and Kibyrrhaiotai in 867 CE. |
| 56 | `e_antioch` | `e` | `mediterranean_mena` | `renamed` | `e_thughur` | `mediterranean_mena` | Replaced Crusader Principality of Antioch (est. 1098) with 867 Abbasid frontier march al-Thughur wa-l-Awasim (Tarsus, Antioch, Malatya) under h_arabia. |
| 57 | `e_armenia` | `e` | `mediterranean_mena` | `retained` | `e_armenia`, `e_syunik` | `mediterranean_mena` | Bagratid Principality of Armenia (Ashot I) and Abbasid Ostikanate of Dvin in 867 CE. |
| 58 | `e_bulgaria` | `e` | `mediterranean_mena` | `retained` | `e_bulgaria` | `mediterranean_mena` | First Bulgarian Empire under Knyaz Boris I Michael centered at Pliska in 867 CE. |
| 59 | `e_croatia` | `e` | `mediterranean_mena` | `retained` | `e_croatia` | `mediterranean_mena` | Duchy of Croatia (Duke Domagoj) and Byzantine Dalmatian cities in 867 CE. |
| 60 | `e_cyprus` | `e` | `mediterranean_mena` | `retained` | `e_cyprus` | `mediterranean_mena` | Byzantine-Abbasid Condominium of Cyprus (688–965 CE) in 867 CE. |
| 61 | `e_epirus` | `e` | `mediterranean_mena` | `retained` | `e_epirus` | `mediterranean_mena` | Byzantine Themes of Dyrrhachion, Kephallenia, and Nikopolis in 867 CE. |
| 62 | `e_georgia` | `e` | `mediterranean_mena` | `retained` | `e_georgia` | `mediterranean_mena` | Kingdom of Abkhazia, Bagratid Tao-Klarjeti, Kakheti, and Emirate of Tbilisi in 867 CE. |
| 63 | `e_hellas` | `e` | `mediterranean_mena` | `retained` | `e_hellas` | `mediterranean_mena` | Byzantine Themes of Hellas and Peloponnesos in 867 CE. |
| 64 | `e_krete` | `e` | `mediterranean_mena` | `retained` | `e_krete` | `mediterranean_mena` | Andalusi Emirate of Crete (Iqritish, est. c. 824) in 867 CE. |
| 65 | `e_nikaea` | `e` | `mediterranean_mena` | `split` | `e_opsikion`, `e_thrakesion` | `mediterranean_mena` | Eliminated post-1204 Empire of Nicaea anachronism; split into 867 Byzantine thematic commands of Opsikion (Nikaea, Optimatoi, Boukellarion) and Thrakesion (Thrakesion, Samos). |
| 66 | `e_pontus` | `e` | `mediterranean_mena` | `renamed` | `e_armeniakon` | `mediterranean_mena` | Eliminated post-1204 Empire of Trebizond ('Pontus') anachronism; renamed to 867 Theme of Armeniakon (with Chaldia, Paphlagonia, Koloneia, and Cherson/Klimata). |
| 67 | `e_serbia` | `e` | `mediterranean_mena` | `retained` | `e_serbia` | `mediterranean_mena` | Principality of Serbia (Mutimir Vlastimirovic) with Duklja and Travunia in 867 CE. |
| 68 | `e_sicily` | `e` | `mediterranean_mena` | `split` | `e_sicily`, `e_langobardia` | `mediterranean_mena` | Split post-1130 Norman Kingdom of Sicily into island Sicily + Byzantine Calabria (Thema Sikelias & Aghlabid Siqilliya) and mainland e_langobardia in 867 CE. |
| 69 | `e_thessalonika` | `e` | `mediterranean_mena` | `split` | `e_thessalonika`, `e_thrace` | `mediterranean_mena` | Fixed baseline bug where e_thessalonika owned Constantinople; split imperial Thrace/Adrianopolitan Macedonia/Aegean Straits into e_thrace and kept Theme of Thessalonika/Strymon/Thessaly in e_thessalonika. |
| 70 | `e_venice` | `e` | `mediterranean_mena` | `retained` | `e_venice` | `mediterranean_mena` | Autonomous Byzantine Duchy of Venice under Doge Orso I Participazio in 867 CE. |
| 71 | `h_dar_al_islam` | `h` | `mediterranean_mena` | `locked_hegemony` | `h_dar_al_islam` | `mediterranean_mena` | Locked R3 titular super-hegemony preserved intact. |
| 72 | `h_eastern_roman_empire` | `h` | `mediterranean_mena` | `locked_hegemony` | `h_eastern_roman_empire` | `mediterranean_mena` | Locked R3 titular super-hegemony preserved intact. |
| 73 | `h_italy` | `h` | `mediterranean_mena` | `retained` | `h_italy` | `mediterranean_mena` | Carolingian Kingdom of Italy (Louis II), Patrimony of St. Peter, and Sardinian Giudicati in 867 CE. |
| 74 | `e_italy` | `e` | `mediterranean_mena` | `retained` | `e_italy` | `mediterranean_mena` | Carolingian Kingdom of Italy (Regnum Italiae) under Emperor Louis II at Pavia in 867 CE. |
| 75 | `e_romagna` | `e` | `mediterranean_mena` | `retained` | `e_romagna` | `mediterranean_mena` | Patrimony of St. Peter (Pope Nicholas I), Exarchate of Ravenna, and Duchy of Spoleto in 867 CE. |
| 76 | `e_sardinia` | `e` | `mediterranean_mena` | `retained` | `e_sardinia` | `mediterranean_mena` | Emerging Sardinian Giudicati (Cagliari, Arborea, Logudoro, Gallura) and Tuscan-defended Corsica in 867 CE. |
| 77 | `h_maghreb` | `h` | `mediterranean_mena` | `retained` | `h_maghreb` | `mediterranean_mena` | Aghlabid Ifriqiya, Rustamid Tahert, Idrisid Maghreb, and Sanhaja-Saharan confederations in 867 CE. |
| 78 | `e_africa` | `e` | `mediterranean_mena` | `retained` | `e_africa` | `mediterranean_mena` | Aghlabid Emirate of Ifriqiya (Muhammad II ibn Ahmad) centered at Kairouan in 867 CE. |
| 79 | `e_anbiya` | `e` | `mediterranean_mena` | `retained` | `e_anbiya` | `mediterranean_mena` | Sanhaja (Lamtuna/Gudala) western Saharan nomadic confederations in 867 CE. |
| 80 | `e_maghreb` | `e` | `mediterranean_mena` | `retained` | `e_maghreb` | `mediterranean_mena` | Idrisid Emirate of Fes, Barghawata Confederacy, and Midrarid Sijilmasa in 867 CE. |
| 81 | `e_sahara` | `e` | `mediterranean_mena` | `retained` | `e_sahara` | `mediterranean_mena` | Tuareg, Ibadi Fezzan (Zawila), Kawar, and Saharan oasis confederations in 867 CE. |
| 82 | `e_tahert` | `e` | `mediterranean_mena` | `retained` | `e_tahert` | `mediterranean_mena` | Rustamid Ibadi Imamate of Tahert, Kutama Berbers, and Aghlabid Zab in 867 CE. |
| 83 | `h_persia` | `h` | `mediterranean_mena` | `retained` | `h_persia` | `mediterranean_mena` | Abbasid Iraq/Jibal/Jazira, Tahirid Khorasan, Saffarid Sistan, Alid Tabaristan, and Shirvanshah sphere in 867 CE. |
| 84 | `e_daylam` | `e` | `mediterranean_mena` | `retained` | `e_daylam` | `mediterranean_mena` | Zaydi Alids of Tabaristan (al-Hasan ibn Zayd, est. 864), Daylamite highlands, and Abbasid Azerbaijan in 867 CE. |
| 85 | `e_jazira` | `e` | `mediterranean_mena` | `retained` | `e_jazira`, `e_diyarbakr` | `mediterranean_mena` | Abbasid al-Jazira (Diyar Rabi'a, Diyar Mudar, Diyar Bakr) and Shahrazur Kurdish highlands in 867 CE. |
| 86 | `e_kabulistan` | `e` | `mediterranean_mena` | `retained` | `e_kabulistan`, `e_ghazna` | `mediterranean_mena` | Hindu Shahis of Kabulistan and Rutbil/Saffarid frontier in Zabulistan in 867 CE. |
| 87 | `e_khorasan` | `e` | `mediterranean_mena` | `retained` | `e_khorasan` | `mediterranean_mena` | Tahirid Governorate of Khorasan centered at Nishapur in 867 CE. |
| 88 | `e_makran` | `e` | `mediterranean_mena` | `renamed` | `e_sistan` | `mediterranean_mena` | Renamed key e_makran -> e_sistan and shifted capital to Zaranj to reflect Ya'qub ibn al-Layth al-Saffar's Sistan-centered emirate in 867 CE. |
| 89 | `e_mesopotamia` | `e` | `mediterranean_mena` | `retained` | `e_mesopotamia` | `mediterranean_mena` | Abbasid Iraq (Sawad) and Samarra Caliphate core (836–892 CE) on 1 January 867 CE. |
| 90 | `e_persia` | `e` | `mediterranean_mena` | `retained` | `e_persia`, `e_hormuz` | `mediterranean_mena` | Western and Southern Iran (Abbasid Jibal, Fars, Kirman, and Khuzestan) in 867 CE. |
| 91 | `e_shirvan` | `e` | `mediterranean_mena` | `retained` | `e_shirvan`, `e_arran` | `mediterranean_mena` | Shirvanshah principality (est. 861 at Shamakhi) and Abbasid Arran in 867 CE. |
| 92 | `h_roman_empire` | `h` | `mediterranean_mena` | `locked_hegemony` | `h_roman_empire` | `mediterranean_mena` | Locked R3 titular super-hegemony preserved intact. |
| 93 | `h_roman_republic` | `h` | `mediterranean_mena` | `locked_hegemony` | `h_roman_republic` | `mediterranean_mena` | Locked R3 titular super-hegemony preserved intact. |
| 94 | `h_carpathia` | `h` | `eastern_europe_steppe` | `retained` | `h_carpathia` | `eastern_europe_steppe` | Retained Carpathian Basin & Lower Danube macro-zone for 867 CE; constituent e_ titles updated to pre-Magyar and pre-Principality 867 spheres. |
| 95 | `e_dacia` | `e` | `eastern_europe_steppe` | `retained` | `e_dacia` | `eastern_europe_steppe` | Retained Transylvanian Basin & Carpathian Passes sphere for 867 CE Slavic-Vlach-Bulgarian salt-road polities. |
| 96 | `e_hungary` | `e` | `eastern_europe_steppe` | `renamed` | `e_pannonia` | `eastern_europe_steppe` | Renamed to e_pannonia ('Pannonia') because in 1 January 867 CE the Magyars had not yet crossed the Carpathians (895 CE); Lower Pannonia was a Frankish-Slavic march under Kocel. |
| 97 | `e_moldavia` | `e` | `eastern_europe_steppe` | `renamed` | `e_prut_dniester` | `eastern_europe_steppe` | Replaced post-1350 Principality of Moldavia with 867 Prut-Dniester East Slavic Tivertsi-Ulichi and Bulgar frontier sphere. |
| 98 | `e_nitra` | `e` | `eastern_europe_steppe` | `reparented` | `e_nitra` | `central_northern_europe` | Retained 867 Principality of Nitra (Svatopluk I) within shard; cross-region transfer to Great Moravia (h_west_slavia in central_northern_europe) proposed in cross_region_proposals. M8 reconciliation executed transfer to central_northern_europe (h_west_slavia). |
| 99 | `e_wallachia` | `e` | `eastern_europe_steppe` | `renamed` | `e_lower_danube` | `eastern_europe_steppe` | Replaced post-1300 Principality of Wallachia with 867 Lower Danube northern plain under First Bulgarian Empire influence. |
| 100 | `h_caspian-pontic_steppe` | `h` | `eastern_europe_steppe` | `retained` | `h_caspian-pontic_steppe` | `eastern_europe_steppe` | Retained Khazar Khaganate macro-zone (Itil, Sarkel, Alania, Dagestan, and Magyar Etelkoz-Levedia) for 867 CE. |
| 101 | `e_caspian_steppe` | `e` | `eastern_europe_steppe` | `retained` | `e_caspian_steppe` | `eastern_europe_steppe` | Retained Khazar metropolitan Itil delta and Trans-Volga Pecheneg (Kangly-Bajanak) Caspian Steppe sphere for 867 CE. |
| 102 | `e_caucasus` | `e` | `eastern_europe_steppe` | `retained` | `e_caucasus` | `eastern_europe_steppe` | Retained 867 North Caucasus sphere uniting Khazar Sarkel/Samander/Tamatarkha, Kingdom of Alania, Zichia, Sarir, Simsir, and Derbent. |
| 103 | `e_pontic_steppe` | `e` | `eastern_europe_steppe` | `renamed` | `e_pontic_steppe` | `eastern_europe_steppe` | Replaced early-modern Cossack 'Zaporizhia' display name and anachronistic cultural_names (cn_zaporizhia, cn_dzikie_pola, cn_dykra, cn_new_england) with 867 Magyar Etelkoz & Levedia. |
| 104 | `h_mongolia` | `h` | `eastern_europe_steppe` | `renamed` | `h_mongolia` | `eastern_europe_steppe` | Updated english_name to 'Ötüken-Kyrgyz Steppe' reflecting post-840 Yenisei Kyrgyz Khaganate hegemony and Tatar-Mongolic plateau confederations in 867 CE. |
| 105 | `e_angara` | `e` | `eastern_europe_steppe` | `retained` | `e_angara` | `eastern_europe_steppe` | Retained 867 Angara-Lena taiga-river sphere of the Turkic Kurykans (Uch-Quryqan) and Tungusic Evenki. |
| 106 | `e_buryatia` | `e` | `eastern_europe_steppe` | `renamed` | `e_bargujin` | `eastern_europe_steppe` | Replaced post-867 ethnonym e_buryatia with 867 Bargujin-Baikal sphere (Bargut/Bayegu, Khori-Tumed, and Kurykan). |
| 107 | `e_gobi` | `e` | `eastern_europe_steppe` | `retained` | `e_gobi` | `eastern_europe_steppe` | Retained 867 Gobi steppe sphere of the Nine Tatars (Otuz-Tatar), Wuguguo, and Shatuo-Ongi corridors. |
| 108 | `e_khakassia` | `e` | `eastern_europe_steppe` | `renamed` | `e_yenisei_kyrgyz` | `eastern_europe_steppe` | Replaced modern Soviet-revived ethnonym e_khakassia with 867 Yenisei Kyrgyz Khaganate metropolitan heartland. |
| 109 | `e_naimania` | `e` | `eastern_europe_steppe` | `renamed` | `e_khangai` | `eastern_europe_steppe` | Replaced post-10th/11th-c. e_naimania with 867 Khangai / Sekiz-Oghuz & Yenisei Kyrgyz western Mongolian sphere. |
| 110 | `e_otuken` | `e` | `eastern_europe_steppe` | `retained` | `e_otuken` | `eastern_europe_steppe` | Retained 867 Orkhon-Selenga imperial steppe sphere under Yenisei Kyrgyz control; scrubbed post-916 Khitan cn_great_liao cultural_name. |
| 111 | `e_tuva` | `e` | `eastern_europe_steppe` | `retained` | `e_tuva` | `eastern_europe_steppe` | Retained 867 Tuva (Tang-attested Dubo/Tuba) and Upper Yenisei Kyrgyz mountain-steppe sphere. |
| 112 | `h_russia` | `h` | `eastern_europe_steppe` | `renamed` | `h_russia` | `eastern_europe_steppe` | Updated english_name from early-modern 'Russia' to 867 'Rus'' (Gardariki & Finnic-Slavic forest zone). |
| 113 | `e_bjarmaland` | `e` | `eastern_europe_steppe` | `retained` | `e_bjarmaland` | `eastern_europe_steppe` | Retained 867 Bjarmaland (Zavolochye Chud & Northern Dvina Finnic sphere attested in 9th-c. Norse accounts). |
| 114 | `e_novgorod` | `e` | `eastern_europe_steppe` | `renamed` | `e_novgorod` | `eastern_europe_steppe` | Updated english_name to 867 'Northern Rus'' (Ilmen Slavs, Ladoga, Ves, and Pskov-Izborsk Krivichs), avoiding duplicate 'Novgorod' with k_novgorod. |
| 115 | `e_opolye` | `e` | `eastern_europe_steppe` | `retained` | `e_opolye` | `eastern_europe_steppe` | Retained 867 Volga-Oka Finnic-Slavic sphere (Merya, Muroma, Oka-Pronya, and Moskva-Oka Vyatichs). |
| 116 | `e_ruthenia` | `e` | `eastern_europe_steppe` | `renamed` | `e_ruthenia` | `eastern_europe_steppe` | Updated english_name from Latin exonym 'Ruthenia' to 867 'Southern Rus'' (Polians of Kyiv, Drevlians, Severians, and Upper Oka Vyatichs). |
| 117 | `e_white_rus` | `e` | `eastern_europe_steppe` | `renamed` | `e_polotsk` | `eastern_europe_steppe` | Replaced late-medieval 'White Rus'' (e_white_rus) with 867 Polotsk-Krivich & Dregovich East Slavic tribal confederation sphere. |
| 118 | `h_siberia` | `h` | `eastern_europe_steppe` | `renamed` | `h_siberia` | `eastern_europe_steppe` | Updated english_name from post-15th-c. 'Siberia' to 867 'Ob-Irtysh' cultural-geographic taiga-steppe sphere. |
| 119 | `e_ob` | `e` | `eastern_europe_steppe` | `retained` | `e_ob` | `eastern_europe_steppe` | Retained 867 Upper Ob Samoyed-Kimek-Altai hydronym and steppe-foothill sphere. |
| 120 | `e_sibir` | `e` | `eastern_europe_steppe` | `renamed` | `e_irtysh_tobol` | `eastern_europe_steppe` | Replaced 15th-century Siberian Khanate title e_sibir with 867 Irtysh-Tobol Kimek-Ugrian forest-steppe sphere. |
| 121 | `e_yugra` | `e` | `eastern_europe_steppe` | `retained` | `e_yugra` | `eastern_europe_steppe` | Retained 867 Yugra Ob-Ugrian (Khanty-Mansi) sphere on the Lower Ob, Konda, Pelym, and Kazym. |
| 122 | `h_tartaria` | `h` | `eastern_europe_steppe` | `renamed` | `h_kimakia` | `eastern_europe_steppe` | Replaced critical post-867 exonym fossil h_tartaria ('Tartaria') with 867 h_kimakia ('Kimäkia': Kimek Khaganate, Karluk Yabgu, and Qocho-Beiting Uyghurs). |
| 123 | `e_cuman` | `e` | `eastern_europe_steppe` | `renamed` | `e_turgay` | `eastern_europe_steppe` | Replaced 11th-century e_cuman ('Cumania') and scrubbed cn_cumania with 867 Western Kimek-Kipchak Turgay Steppe sphere. |
| 124 | `e_dzungaria` | `e` | `eastern_europe_steppe` | `renamed` | `e_qocho` | `eastern_europe_steppe` | Replaced 17th-century Oirat fossil e_dzungaria ('Dzungaria') with 867 Kingdom of Qocho & Beshbalik (Beiting) Uyghur sphere (consolidated 866 CE). |
| 125 | `e_kipchak` | `e` | `eastern_europe_steppe` | `renamed` | `e_kimek` | `eastern_europe_steppe` | Replaced post-1050 e_kipchak with 867 Kimek Khaganate metropolitan Irtysh heartland (e_kimek). |
| 126 | `e_qara_dala` | `e` | `eastern_europe_steppe` | `retained` | `e_qara_dala` | `eastern_europe_steppe` | Retained 867 Kimek-Kipchak Tobol-Ishim geographic steppe sphere; scrubbed post-867 cn_black_cumania cultural_names. |
| 127 | `e_saryarka` | `e` | `eastern_europe_steppe` | `retained` | `e_saryarka` | `eastern_europe_steppe` | Retained 867 Central Kimek Saryarka-Betpak geographic steppe sphere. |
| 128 | `e_zhetysu` | `e` | `eastern_europe_steppe` | `renamed` | `e_zhetysu` | `eastern_europe_steppe` | Updated english_name to 'Karluk Yabgu' and united Ili-Zhetysu with the 867 Karluk Yabgu capital at Balasaghun/Suyab. |
| 129 | `h_turan` | `h` | `eastern_europe_steppe` | `retained` | `h_turan`, `e_khwarazm` | `eastern_europe_steppe` | Retained 867 Turan macro-zone encompassing Samanid Transoxiana, Afrighid Khwarazm, Oghuz Yabgu, and Tarim Basin oases. |
| 130 | `e_khotan` | `e` | `eastern_europe_steppe` | `retained` | `e_khotan` | `eastern_europe_steppe` | Retained 867 Tarim Basin sphere of the Vijaya Saka Kingdom of Khotan, Kashgar, Kucha/Karashar, and Lop Nur. |
| 131 | `e_oghuz_il` | `e` | `eastern_europe_steppe` | `retained` | `e_oghuz_il` | `eastern_europe_steppe` | Retained 867 Oghuz Yabgu Confederation across Mangyshlak, Emba, and Aral-Caspian steppes. |
| 132 | `e_syr_darya` | `e` | `eastern_europe_steppe` | `retained` | `e_syr_darya` | `eastern_europe_steppe` | Retained 867 Syr Darya Oghuz-Samanid frontier sphere (Lower Syr Darya, Chach/Isfijab, and Muyunkum). |
| 133 | `e_transoxiana` | `e` | `eastern_europe_steppe` | `retained` | `e_transoxiana` | `eastern_europe_steppe` | Retained 867 Sogdia / Samanid Transoxiana, Afrighid Khwarazm, Ushrusana, Khuttal, and Badakhshan sphere. |
| 134 | `h_volga-ural` | `h` | `eastern_europe_steppe` | `retained` | `h_volga-ural` | `eastern_europe_steppe` | Retained 867 Volga-Ural forest-steppe macro-zone (Volga Bulgars, Burtas-Mordvins, Great Perm, and Bashkirs). |
| 135 | `e_bashkiria` | `e` | `eastern_europe_steppe` | `retained` | `e_bashkiria` | `eastern_europe_steppe` | Retained 867 Bashkir (Bashgird, attested in 9th-c. Arabic sources) and Southern Ural Ugrian sphere. |
| 136 | `e_mordvinia` | `e` | `eastern_europe_steppe` | `retained` | `e_mordvinia` | `eastern_europe_steppe` | Retained 867 Burtas & Mordvin (Erzya-Moksha) Middle Volga-Sura-Don sphere. |
| 137 | `e_permia` | `e` | `eastern_europe_steppe` | `retained` | `e_permia` | `eastern_europe_steppe` | Retained 867 Great Perm (Komi-Permyak and Udmurt) Upper Kama-Vyatka sphere. |
| 138 | `e_volga_bulgaria` | `e` | `eastern_europe_steppe` | `retained` | `e_volga_bulgaria` | `eastern_europe_steppe` | Retained 867 Volga-Kama Bulgar confederation sphere (Bolghar, Suar, Kazan, Jalmat). |
| 139 | `h_amur` | `h` | `east_se_asia` | `retained` | `h_amur` | `east_se_asia` | Authentic 867 frontier sphere covering Heishui Mohe / Lower Amur, Ainu-Satsumon (Aynumosir), and Emishi-Heian Hitakami. |
| 140 | `e_amur` | `e` | `east_se_asia` | `retained` | `e_amur` | `east_se_asia` | Authentic 867 historical unit (Heishui Mohe & Lower Amur River Tribes (867)); retained under h_amur. |
| 141 | `e_aynumosir` | `e` | `east_se_asia` | `retained` | `e_aynumosir` | `east_se_asia` | Authentic 867 historical unit (Ainu / Satsumon & Okhotsk Coastal Sphere (867)); retained under h_amur. |
| 142 | `e_hitakami` | `e` | `east_se_asia` | `retained` | `e_hitakami` | `east_se_asia` | Authentic 867 historical unit (Hitakami / Mutsu-Dewa Emishi-Heian March (867)); retained under h_amur. |
| 143 | `h_andong` | `h` | `east_se_asia` | `retained` | `h_andong` | `east_se_asia` | Tang-rooted Andong Northeast sphere covering Balhae (at its 867 zenith under King Dae Geonhwang), Khitan Yaolian, Kumo Xi (Raole), Mohe, and Shiwei. |
| 144 | `e_balhae` | `e` | `east_se_asia` | `retained` | `e_balhae` | `east_se_asia` | Authentic 867 Kingdom of Balhae under King Dae Geonhwang; absorbs k_salsu (ex-k_yukju) from e_goguryeo and renames k_LIAO_dongjing to k_yodong. |
| 145 | `e_khitan` | `e` | `east_se_asia` | `retained` | `e_khitan` | `east_se_asia` | Authentic 867 Khitan Yaolian Khaganate; post-867 Liao k_ keys renamed k_xar_moron and k_yaolian. |
| 146 | `e_luzhen` | `e` | `east_se_asia` | `renamed` | `e_balhae` | `east_se_asia` | Luzhen/Jurchen ethnonym is post-867 (10th c.); renamed to e_mohe covering Mohe tribes and Balhae's northeastern provinces (Dongpyeong, Cheolli, Hoewon, Solbin, Anwon). |
| 147 | `e_raole` | `e` | `east_se_asia` | `retained` | `e_raole` | `east_se_asia` | Authentic 867 Kumo Xi (Raole) confederation; post-867 k_LIAO_zhongjing renamed k_kumo_xi. |
| 148 | `e_shiwei` | `e` | `east_se_asia` | `retained` | `e_shiwei` | `east_se_asia` | Authentic 867 historical unit (Shiwei Forest-Steppe Confederation (867)); retained under h_andong. |
| 149 | `h_china` | `h` | `east_se_asia` | `locked_hegemony` | `h_china` | `east_se_asia` | R3 locked de jure true hegemony (Great Tang Empire under Emperor Yizong, 867 CE) with flattened 5-macro-circuit intermediate layer and 25 direct e_ circuits. |
| 150 | `e_daibei` | `e` | `east_se_asia` | `retained` | `e_daibei` | `east_se_asia` | Authentic 867 historical unit (Datong / Daibei & Northern Frontier Commands (867)); retained under h_china. |
| 151 | `e_dali` | `e` | `east_se_asia` | `renamed` | `e_nanzhao` | `east_se_asia` | Dali was not founded until 937 CE; renamed to e_nanzhao (Kingdom of Nanzhao under Shilong, 867 CE), k_dali renamed k_taihe, and Yongchang-Tengchong Yunnan duchies transferred from e_pagan. |
| 152 | `e_dongchuan` | `e` | `east_se_asia` | `retained` | `e_dongchuan` | `east_se_asia` | Authentic 867 historical unit (Jiannan East (Dongchuan) Jiedushi (867)); retained under h_china. |
| 153 | `e_fujian` | `e` | `east_se_asia` | `retained` | `e_fujian` | `east_se_asia` | Authentic 867 historical unit (Fujian Observation Circuit (867)); retained under h_china. |
| 154 | `e_guannei` | `e` | `east_se_asia` | `retained` | `e_guannei` | `east_se_asia` | Authentic 867 historical unit (Guannei Imperial Core & Fengxiang-Binning Circuits (867)); retained under h_china. |
| 155 | `e_hebei` | `e` | `east_se_asia` | `retained` | `e_hebei` | `east_se_asia` | Authentic 867 historical unit (Hebei Autonomous Fanzhen (Weibo, Chengde, Youzhou, 867)); retained under h_china. |
| 156 | `e_hedong` | `e` | `east_se_asia` | `retained` | `e_hedong` | `east_se_asia` | Authentic 867 historical unit (Hedong & Hezhong Circuits (867)); retained under h_china. |
| 157 | `e_henan` | `e` | `east_se_asia` | `retained` | `e_henan` | `east_se_asia` | Authentic 867 historical unit (Henan / Dongdu-Biansong Circuits (867)); retained under h_china. |
| 158 | `e_hexi` | `e` | `east_se_asia` | `retained` | `e_hexi` | `east_se_asia` | Authentic 867 historical unit (Hexi / Guiyi Circuit (Zhang Yichao, 867)); retained under h_china. |
| 159 | `e_huainan` | `e` | `east_se_asia` | `retained` | `e_huainan` | `east_se_asia` | Authentic 867 historical unit (Huainan Jiedushi (867)); retained under h_china. |
| 160 | `e_hunan` | `e` | `east_se_asia` | `retained` | `e_hunan` | `east_se_asia` | Authentic 867 historical unit (Hunan Observation Circuit (867)); retained under h_china. |
| 161 | `e_jiangdong` | `e` | `east_se_asia` | `retained` | `e_jiangdong` | `east_se_asia` | Authentic 867 historical unit (Zhexi / Jiangdong & Xuan-She Circuits (867)); retained under h_china. |
| 162 | `e_jiangxi` | `e` | `east_se_asia` | `retained` | `e_jiangxi` | `east_se_asia` | Authentic 867 historical unit (Jiangnan West (Jiangxi) Observation Circuit (867)); retained under h_china. |
| 163 | `e_kuizhou` | `e` | `east_se_asia` | `retained` | `e_kuizhou` | `east_se_asia` | Authentic 867 historical unit (Kuizhou & Qianzhong Circuits (867)); retained under h_china. |
| 164 | `e_liangzhe` | `e` | `east_se_asia` | `retained` | `e_liangzhe` | `east_se_asia` | Authentic 867 historical unit (Zhedong & Zhexi (Liangzhe) Circuits (867)); retained under h_china. |
| 165 | `e_lingnan_circuit` | `e` | `east_se_asia` | `retained` | `e_lingnan_circuit` | `east_se_asia` | Authentic 867 historical unit (Lingnan East (Guangzhou) Jiedushi (867)); retained under h_china. |
| 166 | `e_lingxi` | `e` | `east_se_asia` | `retained` | `e_lingxi` | `east_se_asia` | Authentic 867 historical unit (Lingnan West (Guiguan, Rongguan, Yongguan) Circuits (867)); retained under h_china. |
| 167 | `e_qianzhong` | `e` | `east_se_asia` | `retained` | `e_qianzhong` | `east_se_asia` | Authentic 867 historical unit (Qianzhong & Southwest Jimi Prefectures (867)); retained under h_china. |
| 168 | `e_qingxu` | `e` | `east_se_asia` | `retained` | `e_qingxu` | `east_se_asia` | Authentic 867 historical unit (Pinglu / Ziqing & Yanhai Circuits (867)); retained under h_china. |
| 169 | `e_shannan` | `e` | `east_se_asia` | `retained` | `e_shannan` | `east_se_asia` | Authentic 867 historical unit (Shannan East & Jingnan Circuits (867)); retained under h_china. |
| 170 | `e_viet` | `e` | `east_se_asia` | `renamed` | `e_annan` | `east_se_asia` | Independent Dai Co Viet did not exist in 867 CE; renamed to e_annan (Tang Jinghai Jiedushi / Annan Protectorate under Gao Pian at Dai La, 867 CE), k_thang_long renamed k_jiaozhi. |
| 171 | `e_xia` | `e` | `east_se_asia` | `retained` | `e_xia` | `east_se_asia` | Authentic 867 historical unit (Shuofang, Xiasui & Tangut Ordos Marches (867)); retained under h_china. |
| 172 | `e_xichuan` | `e` | `east_se_asia` | `retained` | `e_xichuan` | `east_se_asia` | Authentic 867 historical unit (Jiannan West (Xichuan) Jiedushi (867)); retained under h_china. |
| 173 | `e_xingyuan` | `e` | `east_se_asia` | `retained` | `e_xingyuan` | `east_se_asia` | Authentic 867 historical unit (Shannan West (Xingyuan) Jiedushi (867)); retained under h_china. |
| 174 | `e_youji` | `e` | `east_se_asia` | `retained` | `e_youji` | `east_se_asia` | Authentic 867 historical unit (Lulong / Youzhou & Yiwu Circuits (867)); retained under h_china. |
| 175 | `h_goryeo` | `h` | `east_se_asia` | `renamed` | `h_samhan` | `east_se_asia` | Goryeo was not founded until 918 CE; reframed as Unified Silla (Samhan) under King Gyeongmun (867 CE), with k_yukju transferred to e_balhae as k_salsu and post-867 Goryeo k_ titles renamed. |
| 176 | `e_baekje` | `e` | `east_se_asia` | `reparented` | `e_baekje` | `east_se_asia` | Reparented from retired h_goryeo to h_samhan (southwestern Unified Silla provinces Ungju, Jeonju, Muju and autonomous Tamna in 867 CE). |
| 177 | `e_goguryeo` | `e` | `east_se_asia` | `reparented` | `e_goguryeo` | `east_se_asia` | Reparented from retired h_goryeo to h_samhan (northern Unified Silla Hanju, Sakju, Paegangjin in 867 CE); k_yukju transferred to e_balhae as k_salsu. |
| 178 | `e_silla` | `e` | `east_se_asia` | `reparented` | `e_silla` | `east_se_asia` | Reparented from retired h_goryeo to h_samhan (Unified Silla royal core in 867 CE; k_donggye renamed k_myeongju). |
| 179 | `h_japan` | `h` | `east_se_asia` | `retained` | `h_japan`, `e_chrysanthemum_throne` | `east_se_asia` | Authentic 867 Heian Ritsuryo state under Emperor Seiwa and Fujiwara no Yoshifusa. |
| 180 | `e_azuma` | `e` | `east_se_asia` | `retained` | `e_azuma` | `east_se_asia` | Authentic 867 historical unit (Tokaido, Tosando & Hokurikudo Eastern Circuits (867)); retained under h_japan. |
| 181 | `e_tsukushi` | `e` | `east_se_asia` | `retained` | `e_tsukushi` | `east_se_asia` | Authentic 867 historical unit (Saikaido Circuit & Dazaifu Viceroyalty (867)); retained under h_japan. |
| 182 | `e_yamato` | `e` | `east_se_asia` | `retained` | `e_yamato` | `east_se_asia` | Authentic 867 historical unit (Kinai, Nankaido, San'indo & San'yodo Western Circuits (867)); retained under h_japan. |
| 183 | `h_jingyang` | `h` | `east_se_asia` | `retained` | `h_jingyang` | `east_se_asia` | R3 locked Chinese Division-era titular hegemony in titular_hegemonies.json. |
| 184 | `h_kambuja` | `h` | `east_se_asia` | `retained` | `h_kambuja` | `east_se_asia` | Authentic 867 Angkorian Kambuja (Jayavarman III at Hariharalaya), Mekong-Khorat Sikhottabong, and Indrapura Champa. |
| 185 | `e_champa` | `e` | `east_se_asia` | `retained` | `e_champa` | `east_se_asia` | Authentic 867 historical unit (Kingdom of Champa (Panduranga-Indrapura Coastal Principalities, 867)); retained under h_kambuja. |
| 186 | `e_chenla` | `e` | `east_se_asia` | `renamed` | `e_sikhottabong` | `east_se_asia` | Chenla ended by 802 CE; renamed to e_sikhottabong (Sri Gotapura, Canasapura & Middle Mekong/Khorat polities in 867 CE). |
| 187 | `e_funan` | `e` | `east_se_asia` | `renamed` | `e_angkor` | `east_se_asia` | Funan collapsed in the 6th c. CE; renamed to e_angkor with 867 capital at Hariharalaya (Jayavarman III's Angkorian Kambuja core). |
| 188 | `h_liangyi` | `h` | `east_se_asia` | `retained` | `h_liangyi` | `east_se_asia` | R3 locked Chinese Division-era titular hegemony in titular_hegemonies.json. |
| 189 | `h_lingnan` | `h` | `east_se_asia` | `retained` | `h_lingnan` | `east_se_asia` | R3 locked Chinese Division-era titular hegemony in titular_hegemonies.json. |
| 190 | `h_nusantara` | `h` | `east_se_asia` | `split` | `h_nusantara`, `h_lusung` | `east_se_asia` | Authentic macro-sphere for 867 Eastern Nusantara maritime polities and Austronesian tribal confederations. |
| 191 | `e_kabisay-an` | `e` | `east_se_asia` | `retained` | `e_kabisay-an` | `east_se_asia` | Authentic 867 historical unit (Visayan & Mindanao Kedatuan / Rajahnates (Butuan, Sugbu, Maguindanao, 867)); retained under h_nusantara. |
| 192 | `e_liuqiu` | `e` | `east_se_asia` | `retained` | `e_liuqiu` | `east_se_asia` | Authentic 867 historical unit (Formosan Austronesian Tribal Confederations (867)); retained under h_nusantara. |
| 193 | `e_lusung` | `e` | `east_se_asia` | `retained` | `e_lusung` | `east_se_asia` | Authentic 867 historical unit (Luzon & Mindoro Barangay Polities (Tondo, Ma-i, Pangasinan, 867)); retained under h_nusantara. |
| 194 | `e_maluku` | `e` | `east_se_asia` | `retained` | `e_maluku` | `east_se_asia` | Authentic 867 historical unit (Maluku Spice Islands, Lesser Sunda, Timor & Papua Chiefdoms (867)); retained under h_nusantara. |
| 195 | `e_ruucuu` | `e` | `east_se_asia` | `retained` | `e_ruucuu` | `east_se_asia` | Authentic 867 historical unit (Ryukyu & Amami Island Chiefdoms (867)); retained under h_nusantara. |
| 196 | `e_sulawesi` | `e` | `east_se_asia` | `retained` | `e_sulawesi` | `east_se_asia` | Authentic 867 historical unit (Sulawesi Bugis-Makassar, Luwu & Minahasa Chiefdoms (867)); retained under h_nusantara. |
| 197 | `e_tanjungnagara` | `e` | `east_se_asia` | `retained` | `e_tanjungnagara` | `east_se_asia` | Authentic 867 historical unit (Borneo Maritime & Dayak Interior Polities (Kutai, Vijayapura/Brunei, Tanjungpura, Nan Sarunai, 867)); retained under h_nusantara. |
| 198 | `h_srivijaya` | `h` | `east_se_asia` | `retained` | `h_srivijaya` | `east_se_asia` | Authentic 867 Srivijayan thalassocracy and Sanjaya-Sailendra Mataram. |
| 199 | `e_hujung_medini` | `e` | `east_se_asia` | `renamed` | `e_langkasuka` | `east_se_asia` | Hujung Medini is a 15th-century Johor/Malacca term; renamed to e_langkasuka (Langkasuka, Tambralinga & Kataha Malay Peninsula polities in 867 CE). |
| 200 | `e_malayadvipa` | `e` | `east_se_asia` | `retained` | `e_malayadvipa` | `east_se_asia` | Authentic 867 Srivijayan Sumatran core; post-867 k_SUM_aceh renamed k_lamuri. |
| 201 | `e_yavakadvipa` | `e` | `east_se_asia` | `retained` | `e_yavakadvipa` | `east_se_asia` | Authentic 867 Mataram (Medang) Java & Sunda-Bali; post-867 k_janggala_java (1045 CE) renamed k_kanjuruhan. |
| 202 | `h_suvarnabhumi` | `h` | `east_se_asia` | `retained` | `h_suvarnabhumi` | `east_se_asia` | Authentic 867 Mainland SE Asia sphere (early Pagan & Pyu city-states, Mon Dvaravati-Ramannadesa, Vesali Arakan). |
| 203 | `e_arakan` | `e` | `east_se_asia` | `retained` | `e_arakan` | `east_se_asia` | Authentic 867 historical unit (Kingdom of Arakan / Candra Vesali (867)); retained under h_suvarnabhumi. |
| 204 | `e_dvaravati` | `e` | `east_se_asia` | `retained` | `e_dvaravati` | `east_se_asia` | Authentic 867 Mon Dvaravati, Haripunjaya & Muang Sua sphere; post-867 k_sukhothai renamed k_chaliang. |
| 205 | `e_pagan` | `e` | `east_se_asia` | `retained` | `e_pagan` | `east_se_asia` | Retained for early Pagan (est. c. 849) & Pyu city-states + Mon Ramannadesa (867); Yunnanese Yongchang-Tengchong duchies moved to e_nanzhao, Shan/Wa split into k_kengtung, and Upper Irrawaddy renamed k_hukawng. |
| 206 | `h_tibet` | `h` | `east_se_asia` | `retained` | `h_tibet` | `east_se_asia` | Authentic 867 Post-Imperial Tibetan sphere during the Era of Fragmentation (Silbu'i Du, post-842 CE). |
| 207 | `e_amdo` | `e` | `east_se_asia` | `retained` | `e_amdo` | `east_se_asia` | Authentic 867 Amdo / Kokonor Tuyuhun & Tibetan-Tangut frontier; post-867 k_xining (1104 CE) renamed k_huangzhong. |
| 208 | `e_guge` | `e` | `east_se_asia` | `renamed` | `e_ngari`, `e_purang` | `east_se_asia` | Kingdom of Guge was not founded until the 10th c. CE; renamed to e_ngari (Ngari / post-imperial Zhangzhung & Purang principalities in 867 CE). |
| 209 | `e_gyalrong` | `e` | `east_se_asia` | `retained` | `e_gyalrong` | `east_se_asia` | Authentic 867 historical unit (Gyalrong & Qiangic-Tibetan Highland Chiefdoms (867)); retained under h_tibet. |
| 210 | `e_kham` | `e` | `east_se_asia` | `retained` | `e_kham` | `east_se_asia` | Authentic 867 historical unit (Kham / Eastern Tibetan Clan & Valley Polities (867)); retained under h_tibet. |
| 211 | `e_lhomon` | `e` | `east_se_asia` | `retained` | `e_lhomon` | `east_se_asia` | Authentic 867 historical unit (Lhomon / Monpa-Bhutan-Arunachal Highland Principalities (867)); retained under h_tibet. |
| 212 | `e_maryul` | `e` | `east_se_asia` | `retained` | `e_maryul`, `e_zanskar` | `east_se_asia` | Authentic 867 historical unit (Maryul / Ladakh-Baltiyul Himalayan Kingdoms (867)); retained under h_tibet. |
| 213 | `e_tsang` | `e` | `east_se_asia` | `retained` | `e_tsang` | `east_se_asia` | Authentic 867 Tsang central Tibetan principalities; post-867 k_sagya (1073 CE) renamed k_ponpori. |
| 214 | `e_u` | `e` | `east_se_asia` | `retained` | `e_u` | `east_se_asia` | Authentic 867 historical unit (U / Central Tibetan Yarlung-Lhasa Rival Factions (Osung vs. Yumtan, 867)); retained under h_tibet. |
| 215 | `h_yongliang` | `h` | `east_se_asia` | `retained` | `h_yongliang` | `east_se_asia` | R3 locked Chinese Division-era titular hegemony in titular_hegemonies.json. |
| 216 | `h_zhongyuan` | `h` | `east_se_asia` | `retained` | `h_zhongyuan` | `east_se_asia` | R3 locked Chinese Division-era titular hegemony in titular_hegemonies.json. |
| 217 | `h_rajastan` | `h` | `india` | `renamed` | `h_pratihara` | `india` | 'Rajastan' is an 18th-19th c. colonial coinage; in 867 CE Northern India's imperial sphere was dominated by the Gurjara-Pratihara Empire of Mihira Bhoja I centered at Kanyakubja. |
| 218 | `h_bengal` | `h` | `india` | `renamed` | `h_gauda` | `india` | Pala emperors in 867 CE (Narayanapala) styled themselves Gaudeshvara ('Lord of Gauda'); renaming h_bengal -> h_gauda eliminates post-medieval framing and duplication with e_bengal. |
| 219 | `h_deccan` | `h` | `india` | `renamed` | `h_deccan`, `e_tondai_nadu` | `india` | Reframed english_name from 'Deccan Empire' to authentic 867 Sanskrit 'Dakshinapatha' for the Rashtrakuta imperial sphere (Amoghavarsha I at Manyakheta) and Dravidian realms. |
| 220 | `h_india` | `h` | `india` | `locked_hegemony` | `h_india` | `india` | Preserved untouched per R3 as decision-formed titular true hegemony of Bharatavarsha / Chakravartin India. |
| 221 | `e_kosala` | `e` | `india` | `renamed` | `e_kanyakubja`, `e_jejakabhukti` | `india` | In 867 CE, Kanyakubja (Kannauj) was the Gurjara-Pratihara imperial capital of Madhyadesha, whereas Kosala (k_saryupara) was only its eastern province. |
| 222 | `e_delhi` | `e` | `india` | `renamed` | `e_kuru` | `india` | Delhi / Lal Kot was founded in the 11th century by the Tomaras; in 867 CE the upper Yamuna-Sarasvati realm was Kuru-Indraprastha. |
| 223 | `e_rajputana` | `e` | `india` | `renamed` | `e_marudesa`, `e_medapata` | `india` | 'Rajputana' is a post-medieval/colonial label; in 867 CE the Mandore Pratiharas, Shakambhari Chahamanas, and Medapata Guhilas inhabited Marudesa / Maru-Sapadalaksha. |
| 224 | `e_gujarat` | `e` | `india` | `renamed` | `e_gurjaratra` | `india` | Renamed to 9th-century Sanskrit Gurjaratra (attested 861 CE Ghatiyala inscription / Arabic al-Jurz), encompassing Chavda Gurjara-Mandala, Saindhava Saurashtra, Anartta, and Rashtrakuta Lata. |
| 225 | `e_malwa` | `e` | `india` | `renamed` | `e_malwa` | `india` | Reframed english_name to authentic 867 Sanskrit 'Malava' (Avanti-Malava & Akara-Dasarna). |
| 226 | `e_punjab` | `e` | `india` | `split` | `e_takka`, `e_gandhara` | `india` | 'Punjab' is a post-867 Persian exonym; in 867 CE Takka-Desha (with Trigarta & Banu Munabbih Multan) and Kallar's Hindu Shahi Kingdom of Gandhara were distinct realms. |
| 227 | `e_sindh` | `e` | `india` | `retained` | `e_sindh` | `india` | Retained for the Habbari Emirate of al-Mansura & Sindhu (867 CE). |
| 228 | `e_kashmir` | `e` | `india` | `retained` | `e_kashmir` | `india` | Retained for the Utpala Kingdom of Kashmir under Avantivarman (r. 855-883 CE) and adjacent cis-Karakoram Bolor. |
| 229 | `e_himalaya` | `e` | `india` | `retained` | `e_himalaya` | `india` | Retained as 867 geographic sphere encompassing Katyuri Kartikeyapura (Kurmanchal), Khasa-Desha, Licchavi-Thakuri Nepalamandala, and Kirata Limbuwan. |
| 230 | `e_bengal` | `e` | `india` | `retained` | `e_bengal`, `e_vanga` | `india` | Retained under h_gauda for the Pala Bengal Delta (Gauda, Varendra, Vanga, Radha, Suhma & Tripura/Harikela, 867). |
| 231 | `e_bihar` | `e` | `india` | `renamed` | `e_magadha` | `india` | 'Bihar' is a 12th-century Turko-Islamic name from Buddhist viharas; in 867 CE this Pala imperial core was Magadha. |
| 232 | `e_gondwana` | `e` | `india` | `renamed` | `e_dahala` | `india` | 'Gondwana' is late medieval; in 867 CE this region was Dahala-Mandala (Chedi), ruled by Kalachuri Kokalla I from Tripuri. |
| 233 | `e_orissa` | `e` | `india` | `renamed` | `e_utkala` | `india` | Renamed from colonial/modern 'Orissa' to 867 Sanskrit Utkala (Bhauma-Kara Tosali/Utkala, Somavamshi Daksina Kosala & Eastern Ganga Kalinga). |
| 234 | `e_kamarupa` | `e` | `india` | `retained` | `e_kamarupa` | `india` | Retained for the Mlechchha (Salastambha) Kingdom of Kamarupa at Haruppeswara in 867 CE. |
| 235 | `e_jaintia` | `e` | `india` | `retained` | `e_jaintia` | `india` | Retained for 867 Srihatta and the Khasi-Jaintia-Garo tribal hills. |
| 236 | `e_manipur` | `e` | `india` | `retained` | `e_manipur` | `india` | Retained for 867 Kangleipak / Meitei valley and hill confederacies. |
| 237 | `e_karnata` | `e` | `india` | `retained` | `e_karnata` | `india` | Retained for the Rashtrakuta core of Karnata (Amoghavarsha I at Manyakheta) and Western Gangas of Talakad in 867 CE. |
| 238 | `e_maharastra` | `e` | `india` | `retained` | `e_maharastra` | `india` | Retained for Rashtrakuta Maharashtra, Vidarbha, and Silahara Konkana in 867 CE. |
| 239 | `e_andhra` | `e` | `india` | `retained` | `e_andhra` | `india` | Retained for the Eastern Chalukya Kingdom of Vengi under Gunaga Vijayaditya III (848-892 CE). |
| 240 | `e_telingana` | `e` | `india` | `renamed` | `e_sabbinadu` | `india` | Kakatiya Warangal rose in the 12th century and Rachakonda in 1365 CE; in 867 CE Telangana was Sabbinadu under the Vemulavada and Mudigonda Chalukyas. |
| 241 | `e_kanara` | `e` | `india` | `retained` | `e_kanara` | `india` | Retained for 867 coastal Haiva and Alupa Alvakheda. |
| 242 | `e_tamilakam` | `e` | `india` | `retained` | `e_tamilakam`, `e_chola_nadu` | `india` | Retained for 867 Pallava Tondaimandalam, Early Chola Tanjavur (Vijayalaya), Pandya Madurai (Varaguna II), Kulasekhara Chera, and Ay/Venadu. |
| 243 | `e_lanka` | `e` | `india` | `retained` | `e_lanka` | `india` | Retained for the Anuradhapura Kingdom of Sri Lanka under Sena II (r. 853-887 CE). |
| 244 | `e_maldives` | `e` | `india` | `retained` | `e_maldives` | `india` | Retained for pre-Islamic Diva Mahal maritime atoll chiefdoms (attested in 9th-c. Arab accounts). |
| 245 | `h_abyssinia` | `h` | `africa` | `retained` | `h_abyssinia` | `africa` | Post-Aksumite Abyssinia, Christian Nubia, Beja, and Horn of Africa macro-zone; valid for 867. |
| 246 | `e_abyssinia` | `e` | `africa` | `retained` | `e_abyssinia`, `e_showa` | `africa` | Post-Aksumite Christian Ethiopian kingdom attested by al-Ya'qubi (872 CE) at Ku'bar and Aksum. |
| 247 | `e_adal` | `e` | `africa` | `renamed` | `e_zeila` | `africa` | Adal Sultanate emerged c. 1415; replaced with 867 Zeila-Awdal (al-Ya'qubi 872 CE) & Afar-Harla sphere. |
| 248 | `e_blemmyia` | `e` | `africa` | `renamed` | `e_blemmyia` | `africa` | Updated display name from classical Greco-Roman 'Blemmyia' to contemporary 867 Arabic/Nubian ethnonym 'Beja' (Naqis, Baqlin, Bazin). |
| 249 | `e_damot` | `e` | `africa` | `renamed` | `e_ennarea` | `africa` | Kingdom of Damot rose in 11th–12th c.; replaced with 867 Sidama-Ennarea & Omotic Highland chiefdoms. |
| 250 | `e_nubia` | `e` | `africa` | `retained` | `e_nubia`, `e_abwab` | `africa` | Christian Nubian kingdoms of Makuria-Nobatia (Old Dongola) and Alodia/Alwa (Soba) in 867. |
| 251 | `h_azania` | `h` | `africa` | `retained` | `h_azania` | `africa` | Swahili Zanj coast, Benadir ports, and Shabelle-Bale interior; valid for 867 (scrubbed anachronistic e_ajuraan cultural_names entry). |
| 252 | `e_ajuraan` | `e` | `africa` | `renamed` | `e_benadir` | `africa` | Ajuran Sultanate emerged in the 13th c.; renamed key and realm to 867 Benadir (Maqdishu-Marka-Barawa coastal sphere). |
| 253 | `e_bale` | `e` | `africa` | `renamed` | `e_bale` | `africa` | Updated display name to 'Shabelle-Bale' to reflect the 867 Upper Shabelle, Hadiya-Bali, and Cushitic pastoral frontier prior to the medieval Bale sultanate. |
| 254 | `e_zanj` | `e` | `africa` | `retained` | `e_zanj` | `africa` | Land of Zanj (Bilad al-Zanj) attested in 9th-c. Arabic sources and archaeologically at Pate, Shanga, Tumbe, and Unguja Ukuu. |
| 255 | `h_guinea` | `h` | `africa` | `retained` | `h_guinea` | `africa` | Lower and Upper Guinea forest and savanna polities (Ile-Ife, Igodomigodo, Igbo-Ukwu, Bono-Akan, Borgu, Voltaic-Gur, Kru); valid for 867. |
| 256 | `e_akan` | `e` | `africa` | `renamed` | `e_akan` | `africa` | Updated to 'Bono-Akan' (capital Bono Manso) to reflect 867 proto-Akan goldfield urban centers. |
| 257 | `e_borgu` | `e` | `africa` | `retained` | `e_borgu` | `africa` | Bariba/Borgu and Aja-Ewe chiefdoms between the Niger Bend and Slave Coast; valid for 867. |
| 258 | `e_guinea` | `e` | `africa` | `renamed` | `e_guinea` | `africa` | Updated display name to 'Upper Guinea' to distinguish the Temne/Mel/Kru coastal sphere from macro-zone h_guinea. |
| 259 | `e_gur` | `e` | `africa` | `renamed` | `e_gur` | `africa` | Updated display name to 'Voltaic-Gur' for pre-1000 Gur, Gurunsi, and Guan chiefdoms prior to Mossi-Dagomba consolidation. |
| 260 | `e_igbo-benue` | `e` | `africa` | `retained` | `e_igbo-benue` | `africa` | 9th-c. Igbo-Ukwu/Nri bronze-working sacred polity alongside Nupe, Igala, and Kwararafa/Jukun; valid for 867. |
| 261 | `e_kong` | `e` | `africa` | `renamed` | `e_worodugu` | `africa` | Kong Empire was founded c. 1710 CE; replaced with 867 Worodugu-Comoé (Senufo, Lobi, and Mandé-Dyula savanna-forest chiefdoms). |
| 262 | `e_yorubaland` | `e` | `africa` | `retained` | `e_yorubaland` | `africa` | Sacred Yoruba center of Ile-Ife and Ogiso-era Edo kingdom of Igodomigodo (Benin); valid for 867. |
| 263 | `h_kanem_bornu` | `h` | `africa` | `renamed` | `h_kanem` | `africa` | Bornu only became the Sayfawa seat after their late-14th c. migration across Lake Chad; reframed to 867 Duguwa-dynasty Kanem (h_kanem). |
| 264 | `e_darfur` | `e` | `africa` | `reparented` | `e_darfur` | `africa` | 867 Daju highland chiefdoms of Jebel Marra/Kordofan and Zaghawa confederations of Wadai; reparented under h_kanem. |
| 265 | `e_hausaland` | `e` | `africa` | `reparented` | `e_hausaland` | `africa` | Early Hausa Bakwai (Daura-Kano-Katsina) walled towns and Ader marches; reparented under h_kanem. |
| 266 | `e_kanem` | `e` | `africa` | `reparented` | `e_kanem` | `africa` | 867 Duguwa Kingdom of Kanem (attested by al-Ya'qubi 872 CE); reparented under h_kanem. |
| 267 | `e_sao` | `e` | `africa` | `reparented` | `e_sao` | `africa` | 1st-millennium Sao walled mound civilization of the Chari-Logone basin; reparented under h_kanem. |
| 268 | `h_mali` | `h` | `africa` | `renamed` | `h_wagadu` | `africa` | Mali Empire rose in the 13th century; reframed to 867 Soninke Empire of Wagadu (Ghana, capital Kumbi), dominant Sahelian hegemon. |
| 269 | `e_ghana` | `e` | `africa` | `reparented` | `e_ghana` | `africa` | Wagadu (Ghana) Soninke royal core of Awkar and Sanhaja Awdaghost corridor; reparented under h_wagadu. |
| 270 | `e_gurma` | `e` | `africa` | `reparented` | `e_gurma` | `africa` | Gurma, Kurumba, Sorko, and Bandiagara escarpment chiefdoms; reparented under h_wagadu. |
| 271 | `e_jenne` | `e` | `africa` | `renamed` | `e_jenne` | `africa` | Updated display name to 'Jenne-Jeno' (archaeological urban zenith c. 800–1000 CE) and reparented under h_wagadu. |
| 272 | `e_kaabu` | `e` | `africa` | `renamed` | `e_bainuk` | `africa` | Kaabu Empire rose in the 16th c.; replaced with 867 Bainuk (Bainuk, Kasanga, Serer, and Gambia-Casamance riverine chiefdoms). |
| 273 | `e_mali` | `e` | `africa` | `renamed` | `e_manding` | `africa` | Mali Empire rose in the 13th c.; replaced with 867 Manding (Upper Niger Mandé kafu confederations and Bambuk goldfields). |
| 274 | `e_songhay` | `e` | `africa` | `renamed` | `e_kawkaw` | `africa` | Songhay Empire rose in the 15th c.; replaced with 867 Kingdom of Kawkaw (Gao, attested by al-Ya'qubi 872 CE) and Kukiya. |
| 275 | `e_takrur` | `e` | `africa` | `reparented` | `e_takrur` | `africa` | 867 Senegal River kingdoms of Takrur and Silla alongside early Wolof-Serer chiefdoms; reparented under h_wagadu. |

## 4. Complete Post-Audit Revised Titles Register (`50 h_` + `256 e_` = `306`)

### 4.1 `western_europe`

- **`h_britannia`** — Britannia (`western_europe/h_britannia.json`, origin=`baseline_retained`, capital=`c_london`, `e_=4`, `k_=46`, `d_=224`, `c_=1119`)
  - **`e_england`** — England (origin=`baseline_modified`, capital=`c_london`, `k_=12`, `d_=76`, `c_=505`): `k_bedford`, `k_northumberland`, `k_lancaster`, `k_york`, `k_norfolk`, `k_mercia_west`, `k_gloucester`, `k_canterbury`, `k_sussex`, `k_somerset`, `k_cornwall`, `k_east_mercia`
  - **`e_ireland`** — Ireland (origin=`baseline_retained`, capital=`c_dublin`, `k_=13`, `d_=62`, `c_=267`): `k_meath`, `k_ulster`, `k_oriel`, `k_ailech`, `k_connacht`, `k_iar_connacht`, `k_breifne`, `k_leinster`, `k_ossory`, `k_munster`, `k_ormond`, `k_desmond`, `k_brega`
  - **`e_scotland`** — Pictland (origin=`baseline_modified`, capital=`c_st_johnston`, `k_=12`, `d_=54`, `c_=244`): `k_albany`, `k_atholl`, `k_the_isles`, `k_strathclyde`, `k_galloway`, `k_western_isles`, `k_argyll`, `k_hebrides`, `k_lothian`, `k_moray`, `k_sutherland`, `k_aberdeen`
  - **`e_wales`** — Wales (origin=`baseline_retained`, capital=`c_ceredigion`, `k_=9`, `d_=32`, `c_=103`): `k_gwynedd`, `k_powys`, `k_deheubarth`, `k_morgannwg`, `k_dyfed`, `k_cardiganshire`, `k_gwent`, `k_brecknockshire`, `k_radnor`
- **`h_carolingian`** — Carolingian Empire (`western_europe/titular_hegemonies.json`, titular, `is_true_hegemony=True`)
- **`h_france`** — West Francia (`western_europe/h_france.json`, origin=`baseline_retained`, capital=`c_paris`, `e_=5`, `k_=44`, `d_=286`, `c_=1451`)
  - **`e_aquitaine`** — Aquitaine (origin=`baseline_modified`, capital=`c_bordeaux`, `k_=16`, `d_=94`, `c_=457`): `k_berry`, `k_bordeaux`, `k_saintonge`, `k_agenais`, `k_perigord`, `k_toulouse`, `k_albi`, `k_rouergue`, `k_gevaudan`, `k_limousin`, `k_poitou`, `k_auvergne`, `k_bourbon`, `k_la_marche`, `k_quercy`, `k_foix`
  - **`e_brittany`** — Brittany (origin=`baseline_retained`, capital=`c_vannes`, `k_=5`, `d_=28`, `c_=120`): `k_brittany`, `k_cornouaille`, `k_nantes`, `k_dumnonia`, `k_rennes`
  - **`e_france`** — West Francia (origin=`baseline_modified`, capital=`c_paris`, `k_=15`, `d_=117`, `c_=629`): `k_ile_de_france`, `k_valois`, `k_tours`, `k_blois`, `k_anjou`, `k_maine`, `k_orleans`, `k_archreims`, `k_champagne`, `k_burgundy`, `k_nevers`, `k_flanders`, `k_artois`, `k_neustria`, `k_sens`
  - **`e_gascony`** — Vasconia (origin=`baseline_modified`, capital=`c_tursan`, `k_=4`, `d_=22`, `c_=95`): `k_gascogne`, `k_armagnac`, `k_bigorre`, `k_comminges`
  - **`e_gothia`** — Gothia (origin=`baseline_modified`, capital=`c_montseret`, `k_=4`, `d_=25`, `c_=150`): `k_septimania`, `k_narbonne`, `k_barcelona`, `k_urgell`
- **`h_spain`** — Hispania (`western_europe/h_spain.json`, origin=`baseline_retained`, capital=`c_toledo`, `e_=9`, `k_=31`, `d_=170`, `c_=961`)
  - **`e_andalusia`** — Al-Andalus (origin=`baseline_modified`, capital=`c_cordoba`, `k_=10`, `d_=48`, `c_=250`): `k_toledo`, `k_march_middle`, `k_cordoba`, `k_sevilla`, `k_jaen`, `k_granada`, `k_malaga`, `k_huelva`, `k_almeria`, `k_sidonia`
  - **`e_asturias`** — Asturias (origin=`newly_composed`, capital=`c_oviedo`, `k_=2`, `d_=6`, `c_=42`): `k_cantabria`, `k_asturias`
  - **`e_castilla`** — Castile (origin=`newly_composed`, capital=`c_burgos`, `k_=1`, `d_=10`, `c_=58`): `k_castilla`
  - **`e_galicia`** — Galicia (origin=`newly_composed`, capital=`c_corunna`, `k_=2`, `d_=18`, `c_=109`): `k_galicia`, `k_porto`
  - **`e_leon`** — León (origin=`newly_composed`, capital=`c_leon`, `k_=1`, `d_=12`, `c_=59`): `k_leon`
  - **`e_marida`** — Mérida (origin=`baseline_modified`, capital=`c_merida`, `k_=5`, `d_=26`, `c_=154`): `k_beja`, `k_algarve`, `k_ribatejo`, `k_coimbra`, `k_marida`
  - **`e_navarra`** — Pamplona (origin=`baseline_modified`, capital=`c_pamplona`, `k_=3`, `d_=9`, `c_=48`): `k_aragon`, `k_navarra`, `k_viscaya`
  - **`e_upper_march`** — Zaragoza (origin=`newly_composed`, capital=`c_zaragoza`, `k_=3`, `d_=19`, `c_=116`): `k_zaragoza`, `k_najera`, `k_larida`
  - **`e_valencia`** — Valencia (origin=`baseline_retained`, capital=`c_valencia`, `k_=4`, `d_=22`, `c_=125`): `k_valencia`, `k_denia`, `k_murcia`, `k_mallorca`

### 4.2 `central_northern_europe`

- **`h_baltia`** — Baltia (`central_northern_europe/h_baltia.json`, origin=`newly_composed`, capital=`c_kernave`, `e_=5`, `k_=18`, `d_=66`, `c_=264`)
  - **`e_curonia`** — Curonia (origin=`newly_composed`, capital=`c_alsvanga`, `k_=3`, `d_=11`, `c_=43`): `k_courland`, `k_semigallia`, `k_ceklis`
  - **`e_esthonia`** — Estonia (origin=`baseline_modified`, capital=`c_reval`, `k_=5`, `d_=17`, `c_=66`): `k_esthonia`, `k_livonia`, `k_saare_laane`, `k_virumaa`, `k_ugandi`
  - **`e_latgalia`** — Latgalia (origin=`newly_composed`, capital=`c_turaida`, `k_=3`, `d_=8`, `c_=31`): `k_latgalians`, `k_selonia`, `k_jersika`
  - **`e_lithuania`** — Lithuania (origin=`baseline_modified`, capital=`c_kernave`, `k_=3`, `d_=13`, `c_=49`): `k_lithuanians`, `k_samogitia`, `k_upyte`
  - **`e_prussia`** — Prussia (origin=`split_from_baseline`, capital=`c_elblag`, `k_=4`, `d_=17`, `c_=75`): `k_sudovia`, `k_prussia`, `k_galindia`, `k_bartia`
- **`h_germany`** — Germania (`central_northern_europe/h_germany.json`, origin=`baseline_retained`, capital=`c_frankfurt`, `e_=7`, `k_=54`, `d_=414`, `c_=1759`)
  - **`e_alemania`** — Alemania (origin=`baseline_retained`, capital=`c_ulm`, `k_=5`, `d_=47`, `c_=188`): `k_breisgau`, `k_swabia`, `k_ulm`, `k_thurgau`, `k_currezia`
  - **`e_bavaria`** — Bavaria (origin=`baseline_modified`, capital=`c_regensburg`, `k_=10`, `d_=69`, `c_=325`): `k_bavaria`, `k_bavaria_alpin`, `k_nordgau`, `k_salzburg`, `k_traungau`, `k_augsburg`, `k_marcha_orientalis`, `k_norital`, `k_passau`, `k_cham`
  - **`e_carinthia`** — Carantania (origin=`baseline_modified`, capital=`c_sankt_veit`, `k_=3`, `d_=24`, `c_=116`): `k_carinthia`, `k_krain`, `k_carantanian_march`
  - **`e_franconia`** — Franconia (origin=`baseline_retained`, capital=`c_frankfurt`, `k_=7`, `d_=67`, `c_=263`): `k_mainz`, `k_west_franconia`, `k_neckarfranken`, `k_east_franconia`, `k_rangau`, `k_hesse`, `k_thuringia`
  - **`e_lotharingia`** — Lotharingia (origin=`baseline_retained`, capital=`c_aachen`, `k_=17`, `d_=111`, `c_=455`): `k_upper_lorraine`, `k_bar`, `k_luxembourg`, `k_trier`, `k_lower_lorraine`, `k_brabant`, `k_julich`, `k_cleves`, `k_koln`, `k_holland`, `k_utrecht`, `k_gelre`, `k_frisia`, `k_alsace`, `k_liege`, `k_maasgau`, `k_salland`
  - **`e_saxony`** — Saxony (origin=`baseline_modified`, capital=`c_minden`, `k_=7`, `d_=66`, `c_=261`): `k_holstein`, `k_bremen`, `k_westfalen`, `k_angria`, `k_luneburg`, `k_ostfalen`, `k_nordthuringgau`
  - **`e_upper_burgundy`** — Upper Burgundy (origin=`split_from_baseline`, capital=`c_besancon`, `k_=5`, `d_=30`, `c_=151`): `k_upper_burgundy`, `k_transjurania`, `k_geneva`, `k_savoie`, `k_valais`
- **`h_scandinavia`** — Scandinavia (`central_northern_europe/h_scandinavia.json`, origin=`baseline_retained`, capital=`c_lund`, `e_=5`, `k_=43`, `d_=190`, `c_=839`)
  - **`e_denmark`** — Denmark (origin=`baseline_retained`, capital=`c_lejre`, `k_=6`, `d_=35`, `c_=166`): `k_sjaelland`, `k_skane`, `k_jylland`, `k_slesvig`, `k_nordfriesland`, `k_halland`
  - **`e_finland`** — Finland (origin=`baseline_modified`, capital=`c_turku`, `k_=6`, `d_=21`, `c_=75`): `k_finland`, `k_savo`, `k_pohjanmaa`, `k_karelia`, `k_viena_karelia`, `k_tavastia`
  - **`e_norway`** — Norway (origin=`baseline_retained`, capital=`c_nidaros`, `k_=15`, `d_=69`, `c_=314`): `k_trondelag`, `k_viken`, `k_agder`, `k_rogaland`, `k_hordalandi`, `k_vestlandi`, `k_trandalog`, `k_dalir`, `k_halogaland`, `k_iceland`, `k_northern_isles`, `k_jamtland`, `k_vestfirdingafjordungur`, `k_nordlendingafjordungur`, `k_austfirdingafjordungur`
  - **`e_sapmi`** — Sápmi (origin=`baseline_retained`, capital=`c_biton`, `k_=5`, `d_=24`, `c_=79`): `k_aarjetje`, `k_vuovdisamieana`, `k_duortnoseatnu`, `k_giemajohka`, `k_guoldat`
  - **`e_sweden`** — Sweden (origin=`baseline_retained`, capital=`c_vendel`, `k_=11`, `d_=41`, `c_=205`): `k_svealand`, `k_sodermannaland`, `k_bergslagen`, `k_vastergotland`, `k_varmland`, `k_ostergotland`, `k_smaland`, `k_norrland`, `k_gotland`, `k_dalarna`, `k_tioharad`
- **`h_west_slavia`** — West Slavia (`central_northern_europe/h_west_slavia.json`, origin=`baseline_modified`, capital=`c_velingrad`, `e_=11`, `k_=40`, `d_=216`, `c_=1119`)
  - **`e_bohemia`** — Bohemia (origin=`baseline_retained`, capital=`c_praha`, `k_=5`, `d_=29`, `c_=168`): `k_bohemia`, `k_lucany`, `k_plzen`, `k_doudleby`, `k_libice`
  - **`e_mazovia`** — Mazovia (origin=`newly_composed`, capital=`c_plock`, `k_=2`, `d_=14`, `c_=48`): `k_mazovia`, `k_czersk`
  - **`e_moravia`** — Great Moravia (origin=`baseline_retained`, capital=`c_velingrad`, `k_=3`, `d_=9`, `c_=69`): `k_moravia`, `k_olomouc`, `k_znojmo`
  - **`e_nitra`** — Nitra (origin=`baseline_modified`, capital=`c_nyitra`, `k_=4`, `d_=20`, `c_=115`): `k_nyitra`, `k_ungvar`, `k_transcarpathia`, `k_zolyom`
  - **`e_polabia`** — Polabia (origin=`split_from_baseline`, capital=`c_mecklemburg`, `k_=6`, `d_=27`, `c_=118`): `k_wagria`, `k_rugen`, `k_polabia`, `k_hevellia`, `k_veletia`, `k_obodritia`
  - **`e_polania`** — Polania (origin=`split_from_baseline`, capital=`c_gniezno`, `k_=3`, `d_=17`, `c_=113`): `k_polania`, `k_kuyavia`, `k_leczyca`
  - **`e_pomerania`** — Pomerania (origin=`baseline_modified`, capital=`c_szczecin`, `k_=5`, `d_=19`, `c_=95`): `k_pommerania`, `k_kolobrzeg`, `k_slawno`, `k_pomerelia`, `k_lubusz`
  - **`e_silesia`** — Silesia (origin=`split_from_baseline`, capital=`c_breslau`, `k_=4`, `d_=24`, `c_=101`): `k_upper_silesia`, `k_lower_silesia`, `k_glogow`, `k_ratibor`
  - **`e_sorbia`** — Sorbia (origin=`baseline_modified`, capital=`c_dresden`, `k_=3`, `d_=23`, `c_=110`): `k_lausitz`, `k_serimunt`, `k_daleminzia`
  - **`e_vistulania`** — Vistulania (origin=`split_from_baseline`, capital=`c_krakow`, `k_=2`, `d_=12`, `c_=84`): `k_vistulania`, `k_sandomierz`
  - **`e_volhynia`** — Volhynia (origin=`newly_composed`, capital=`c_cherven_VOL`, `k_=3`, `d_=22`, `c_=98`): `k_volhynia`, `k_cherven_cities`, `k_white_croatia`

### 4.3 `mediterranean_mena`

- **`h_arabia`** — Arabia (`mediterranean_mena/h_arabia.json`, origin=`baseline_modified`, capital=`c_damascus`, `e_=9`, `k_=39`, `d_=201`, `c_=997`)
  - **`e_aleppo`** — Aleppo (origin=`newly_composed`, capital=`c_halab`, `k_=1`, `d_=6`, `c_=35`): `k_aleppo`
  - **`e_arabia`** — Arabia (origin=`baseline_modified`, capital=`c_al-madina`, `k_=8`, `d_=40`, `c_=228`): `k_jawf`, `k_amman`, `k_medina`, `k_mecca`, `k_asir`, `k_najd`, `k_yamama`, `k_tayy`
  - **`e_bahrayn`** — Bahrayn (origin=`newly_composed`, capital=`c_al-hasa`, `k_=2`, `d_=10`, `c_=41`): `k_al-hasa`, `k_bahrain`
  - **`e_egypt`** — Egypt (origin=`baseline_modified`, capital=`c_fustat`, `k_=8`, `d_=39`, `c_=219`): `k_cyrenaica`, `k_alexandria`, `k_delta`, `k_al-wahat`, `k_al-said`, `k_eastern_desert`, `k_sinai`, `k_fustat`
  - **`e_filastin`** — Filastin (origin=`baseline_modified`, capital=`c_ar-ramla`, `k_=4`, `d_=22`, `c_=90`): `k_sidon`, `k_palestine`, `k_urdunn`, `k_sharat`
  - **`e_oman`** — Oman (origin=`baseline_modified`, capital=`c_muscat`, `k_=3`, `d_=18`, `c_=66`): `k_oman`, `k_hajar`, `k_mazun`
  - **`e_syria`** — Syria (origin=`baseline_modified`, capital=`c_damascus`, `k_=4`, `d_=18`, `c_=85`): `k_homs`, `k_damascus`, `k_palmyra`, `k_lebanon`
  - **`e_thughur`** — Cilicia (origin=`baseline_modified`, capital=`c_tarsus`, `k_=3`, `d_=19`, `c_=102`): `k_melitene`, `k_cilicia`, `k_antioch`
  - **`e_yemen`** — Yemen (origin=`baseline_modified`, capital=`c_sanaa`, `k_=6`, `d_=29`, `c_=131`): `k_sanaa`, `k_jawf-al-yamani`, `k_taizz`, `k_hadramawt`, `k_mahra`, `k_socotra`
- **`h_byzantium`** — Rhomania (`mediterranean_mena/h_byzantium.json`, origin=`baseline_modified`, capital=`c_constantinople`, `e_=19`, `k_=79`, `d_=512`, `c_=2575`)
  - **`e_anatolia`** — Anatolia (origin=`baseline_modified`, capital=`c_amorion`, `k_=6`, `d_=36`, `c_=232`): `k_seleukeia`, `k_elbistan`, `k_cibyrrhaeot`, `k_anatolia`, `k_cappadocia`, `k_charsianon`
  - **`e_armenia`** — Armenia (origin=`baseline_modified`, capital=`c_dvin`, `k_=7`, `d_=40`, `c_=161`): `k_mesopotamia`, `k_dzopk`, `k_vaspurakan`, `k_taron`, `k_greater_armenia`, `k_artsakh`, `k_tashir`
  - **`e_armeniakon`** — Armeniakon (origin=`baseline_modified`, capital=`c_amaseia`, `k_=6`, `d_=33`, `c_=164`): `k_paphlagonia`, `k_klimata`, `k_armeniac`, `k_sebasteia`, `k_chaldia`, `k_coloneia`
  - **`e_bulgaria`** — Bulgaria (origin=`baseline_modified`, capital=`c_pliska`, `k_=9`, `d_=65`, `c_=330`): `k_vidin`, `k_branicevo`, `k_turnovo`, `k_sredets`, `k_dobrudja`, `k_bulgaria`, `k_prilep`, `k_philippopolis`, `k_syrmia`
  - **`e_croatia`** — Croatia (origin=`baseline_modified`, capital=`c_knin`, `k_=8`, `d_=71`, `c_=352`): `k_dalmatia`, `k_croatia`, `k_slavonia`, `k_bosna`, `k_lower_bosna`, `k_realusora`, `k_usora`, `k_ragusa`
  - **`e_cyprus`** — Cyprus (origin=`baseline_modified`, capital=`c_larnaka`, `k_=1`, `d_=7`, `c_=33`): `k_cyprus`
  - **`e_epirus`** — Epirus (origin=`baseline_modified`, capital=`c_dyracchion`, `k_=3`, `d_=22`, `c_=103`): `k_epirus`, `k_dyrrachion`, `k_cephalonia`
  - **`e_georgia`** — Georgia (origin=`baseline_modified`, capital=`c_tbilisi`, `k_=8`, `d_=27`, `c_=123`): `k_tao-klarjeti`, `k_kartli`, `k_abkhazia`, `k_imeretia`, `k_racha`, `k_georgia`, `k_kakheti`, `k_hereti`
  - **`e_hellas`** — Hellas (origin=`baseline_modified`, capital=`c_athens`, `k_=2`, `d_=22`, `c_=122`): `k_athens`, `k_achaia`
  - **`e_krete`** — Krete (origin=`baseline_modified`, capital=`c_iraklio`, `k_=1`, `d_=7`, `c_=32`): `k_krete`
  - **`e_langobardia`** — Langobardia (origin=`split_from_baseline`, capital=`c_benevento`, `k_=7`, `d_=40`, `c_=164`): `k_benevento`, `k_capua`, `k_gaeta`, `k_napoli`, `k_amalfi`, `k_apulia`, `k_salerno`
  - **`e_opsikion`** — Opsikion (origin=`baseline_modified`, capital=`c_nikaea`, `k_=3`, `d_=15`, `c_=108`): `k_opsikion`, `k_optimatoi`, `k_bucellaria`
  - **`e_serbia`** — Serbia (origin=`baseline_modified`, capital=`c_raska`, `k_=4`, `d_=31`, `c_=150`): `k_rashka`, `k_duklja`, `k_travunia`, `k_srem`
  - **`e_sicily`** — Sicily (origin=`baseline_modified`, capital=`c_palermo`, `k_=4`, `d_=27`, `c_=123`): `k_calabria`, `k_val_di_mazara`, `k_val_demone`, `k_val_di_noto`
  - **`e_syunik`** — Syunik (origin=`newly_composed`, capital=`c_kapan`, `k_=1`, `d_=4`, `c_=16`): `k_suenik`
  - **`e_thessalonika`** — Thessalonika (origin=`baseline_modified`, capital=`c_thessaloniki`, `k_=3`, `d_=18`, `c_=102`): `k_strymon`, `k_thessalonika`, `k_thessaly`
  - **`e_thrace`** — Thrace (origin=`split_from_baseline`, capital=`c_constantinople`, `k_=3`, `d_=26`, `c_=136`): `k_thrace`, `k_makedonia`, `k_aegean_islands`
  - **`e_thrakesion`** — Thrakesion (origin=`split_from_baseline`, capital=`c_smyrna`, `k_=2`, `d_=17`, `c_=107`): `k_ephese`, `k_thracesia`
  - **`e_venice`** — Venice (origin=`baseline_modified`, capital=`c_venezia`, `k_=1`, `d_=4`, `c_=17`): `k_venice`
- **`h_dar_al_islam`** — Dar Al Islam (`mediterranean_mena/titular_hegemonies.json`, titular, `is_true_hegemony=True`)
- **`h_eastern_roman_empire`** — Eastern Roman Empire (`mediterranean_mena/titular_hegemonies.json`, titular, `is_true_hegemony=True`)
- **`h_italy`** — Italia (`mediterranean_mena/h_italy.json`, origin=`baseline_modified`, capital=`c_roma`, `e_=4`, `k_=28`, `d_=205`, `c_=884`)
  - **`e_italy`** — Italia (origin=`baseline_modified`, capital=`c_pavia`, `k_=13`, `d_=99`, `c_=430`): `k_friuli`, `k_verona`, `k_piedmonte`, `k_lombardia`, `k_trent`, `k_genoa`, `k_emilia`, `k_pisa`, `k_toscana`, `k_istria`, `k_cispadana`, `k_asti_tanaro`, `k_upper_lombardy`
  - **`e_provence`** — Provence (origin=`split_from_baseline`, capital=`c_arles`, `k_=5`, `d_=34`, `c_=170`): `k_provence`, `k_provence_march`, `k_forcalquier`, `k_dauphine`, `k_lyon`
  - **`e_romagna`** — Romagna (origin=`baseline_modified`, capital=`c_vaticano`, `k_=5`, `d_=49`, `c_=186`): `k_romagna`, `k_ancona`, `k_spoleto`, `k_perugia`, `k_latium`
  - **`e_sardinia`** — Sardinia (origin=`baseline_modified`, capital=`c_cagliari`, `k_=5`, `d_=23`, `c_=98`): `k_corsica`, `k_sardinia`, `k_arborea`, `k_logudoro`, `k_gallura`
- **`h_maghreb`** — Maghreb (`mediterranean_mena/h_maghreb.json`, origin=`baseline_modified`, capital=`c_kairouan`, `e_=5`, `k_=29`, `d_=132`, `c_=532`)
  - **`e_africa`** — Ifriqiya (origin=`baseline_modified`, capital=`c_kairouan`, `k_=7`, `d_=35`, `c_=166`): `k_kairouan`, `k_tunis`, `k_kroumerie`, `k_gabes`, `k_jerid`, `k_tripolitania`, `k_syrte`
  - **`e_anbiya`** — Sanhaja (origin=`baseline_modified`, capital=`c_wadan`, `k_=4`, `d_=10`, `c_=29`): `k_zammour`, `k_adrar`, `k_touat`, `k_taghaza`
  - **`e_maghreb`** — Maghreb (origin=`baseline_modified`, capital=`c_fes`, `k_=7`, `d_=41`, `c_=152`): `k_sous`, `k_tafilalt`, `k_fes`, `k_rif`, `k_canarias`, `k_tamasna`, `k_madeira`
  - **`e_sahara`** — Sahara (origin=`baseline_modified`, capital=`c_zawila`, `k_=5`, `d_=14`, `c_=46`): `k_tadmekka`, `k_ghat`, `k_air`, `k_kawar`, `k_fezzan`
  - **`e_tahert`** — Tahert (origin=`baseline_modified`, capital=`c_tahart`, `k_=6`, `d_=32`, `c_=139`): `k_tlemcen`, `k_tahert`, `k_alger`, `k_zab`, `k_mzab`, `k_kutama`
- **`h_persia`** — Persia (`mediterranean_mena/h_persia.json`, origin=`baseline_modified`, capital=`c_isfahan`, `e_=12`, `k_=44`, `d_=248`, `c_=1287`)
  - **`e_arran`** — Arran (origin=`newly_composed`, capital=`c_barda`, `k_=1`, `d_=4`, `c_=18`): `k_albania`
  - **`e_daylam`** — Daylam (origin=`baseline_modified`, capital=`c_daylam`, `k_=5`, `d_=29`, `c_=132`): `k_daylam`, `k_tabaristan`, `k_gurgan`, `k_azerbaijan`, `k_norshirakan`
  - **`e_diyarbakr`** — Diyar Bakr (origin=`newly_composed`, capital=`c_amid`, `k_=1`, `d_=6`, `c_=28`): `k_diyarbakr`
  - **`e_ghazna`** — Ghazna (origin=`newly_composed`, capital=`c_ghazna`, `k_=1`, `d_=10`, `c_=46`): `k_zabulistan`
  - **`e_hormuz`** — Hormuz (origin=`newly_composed`, capital=`c_hormuz`, `k_=1`, `d_=5`, `c_=30`): `k_hormuz`
  - **`e_jazira`** — Jazira (origin=`baseline_modified`, capital=`c_mosul`, `k_=5`, `d_=24`, `c_=132`): `k_diyarrabia`, `k_diyarmudar`, `k_korduk`, `k_euphrates`, `k_shahrazur`
  - **`e_kabulistan`** — Kabulistan (origin=`baseline_modified`, capital=`c_kabul`, `k_=1`, `d_=8`, `c_=45`): `k_kabul`
  - **`e_khorasan`** — Khorasan (origin=`baseline_modified`, capital=`c_nishapur`, `k_=9`, `d_=42`, `c_=233`): `k_nishapur`, `k_kumis`, `k_merv`, `k_guzgan`, `k_ghur`, `k_herat`, `k_balkh`, `k_nasa`, `k_kohestan`
  - **`e_mesopotamia`** — Mesopotamia (origin=`baseline_modified`, capital=`c_samarra`, `k_=5`, `d_=28`, `c_=147`): `k_samarra`, `k_wasit`, `k_kufa`, `k_basra`, `k_baghdad`
  - **`e_persia`** — Persia (origin=`baseline_modified`, capital=`c_isfahan`, `k_=9`, `d_=60`, `c_=316`): `k_isfahan`, `k_kirman`, `k_yazd`, `k_rayy`, `k_hamadan`, `k_fars`, `k_khuzestan`, `k_kermanshah`, `k_darabgerd`
  - **`e_shirvan`** — Shirvan (origin=`baseline_modified`, capital=`c_shemakha`, `k_=1`, `d_=7`, `c_=32`): `k_shirvan`
  - **`e_sistan`** — Sistan (origin=`baseline_modified`, capital=`c_zaranj`, `k_=5`, `d_=25`, `c_=128`): `k_makran`, `k_turan`, `k_jabal_kufs`, `k_sistan`, `k_paradan`
- **`h_roman_empire`** — Roman Empire (`mediterranean_mena/titular_hegemonies.json`, titular, `is_true_hegemony=True`)
- **`h_roman_republic`** — Roman Republic (`mediterranean_mena/titular_hegemonies.json`, titular, `is_true_hegemony=True`)

### 4.4 `eastern_europe_steppe`

- **`h_carpathia`** — Carpathia (`eastern_europe_steppe/h_carpathia.json`, origin=`baseline_retained`, capital=`c_visegrad_hun`, `e_=4`, `k_=14`, `d_=92`, `c_=493`)
  - **`e_dacia`** — Transylvania (origin=`baseline_retained`, capital=`c_feher`, `k_=2`, `d_=16`, `c_=82`): `k_transylvania`, `k_szekelyfold`
  - **`e_lower_danube`** — Lower Danube (origin=`baseline_modified`, capital=`c_giurgiu`, `k_=3`, `d_=15`, `c_=87`): `k_transylvanian_alps`, `k_muntenia`, `k_oltenia`
  - **`e_pannonia`** — Pannonia (origin=`baseline_modified`, capital=`c_visegrad_hun`, `k_=6`, `d_=42`, `c_=246`): `k_visegrad`, `k_gyor`, `k_somogy`, `k_bacs`, `k_bihar`, `k_temes`
  - **`e_prut_dniester`** — Prut-Dniester (origin=`baseline_modified`, capital=`c_suceava`, `k_=3`, `d_=19`, `c_=78`): `k_bukovina`, `k_tivertsi`, `k_bugeac`
- **`h_caspian-pontic_steppe`** — Khazaria (`eastern_europe_steppe/h_caspian-pontic_steppe.json`, origin=`baseline_retained`, capital=`c_itil`, `e_=3`, `k_=23`, `d_=105`, `c_=333`)
  - **`e_caspian_steppe`** — Caspian Steppe (origin=`baseline_retained`, capital=`c_itil`, `k_=7`, `d_=30`, `c_=82`): `k_khazaria`, `k_itil`, `k_pecheneg`, `k_mugodzhar_hills`, `k_aqtobe`, `k_atyrau`, `k_manatau`
  - **`e_caucasus`** — Caucasus (origin=`baseline_retained`, capital=`c_samander`, `k_=9`, `d_=39`, `c_=130`): `k_tmutarakan`, `k_azov`, `k_alania`, `k_ossetia`, `k_zichia`, `k_ciscaucasia`, `k_sarir`, `k_simsir`, `k_derbent`
  - **`e_pontic_steppe`** — Pontic Steppe (origin=`baseline_modified`, capital=`c_okachiv`, `k_=7`, `d_=36`, `c_=121`): `k_yedisan`, `k_kizilyedisan`, `k_levedia`, `k_red_levedia`, `k_don_valley`, `k_tana`, `k_crimea`
- **`h_kimakia`** — Kimäkia (`eastern_europe_steppe/h_kimakia.json`, origin=`baseline_modified`, capital=`c_semey`, `e_=6`, `k_=28`, `d_=103`, `c_=275`)
  - **`e_kimek`** — Irtysh (origin=`baseline_modified`, capital=`c_semey`, `k_=5`, `d_=17`, `c_=43`): `k_semey`, `k_jinghiz`, `k_degelen`, `k_kentarlau`, `k_akaltay`
  - **`e_qara_dala`** — Qara Dala (origin=`baseline_retained`, capital=`c_atbasar`, `k_=5`, `d_=15`, `c_=37`): `k_ulytau`, `k_atbasar`, `k_kurgan`, `k_kush-murun`, `k_tobol-ishim`
  - **`e_qocho`** — Qocho (origin=`baseline_modified`, capital=`c_kara_khoja`, `k_=5`, `d_=21`, `c_=58`): `k_kara_khoja`, `k_beshbalik`, `k_altay`, `k_gurbantunggut`, `k_barkol_gobi`
  - **`e_saryarka`** — Saryarka (origin=`baseline_retained`, capital=`c_karkaraly`, `k_=4`, `d_=14`, `c_=33`): `k_karkaraly`, `k_tokumbay`, `k_karabas`, `k_betpa`
  - **`e_turgay`** — Turgay (origin=`baseline_modified`, capital=`c_turgay`, `k_=4`, `d_=14`, `c_=35`): `k_turgay`, `k_kokturgay`, `k_saryarka`, `k_qyzylsaryarka`
  - **`e_zhetysu`** — Zhetysu (origin=`baseline_modified`, capital=`c_balasaghun`, `k_=5`, `d_=22`, `c_=69`): `k_zhetysu`, `k_alakol`, `k_tarbagatai`, `k_ili-alatau`, `k_talas_alatau`
- **`h_mongolia`** — Ötüken (`eastern_europe_steppe/h_mongolia.json`, origin=`baseline_modified`, capital=`c_karabalgasun`, `e_=7`, `k_=36`, `d_=123`, `c_=367`)
  - **`e_angara`** — Angara (origin=`baseline_retained`, capital=`c_krasnoyarsk`, `k_=4`, `d_=15`, `c_=46`): `k_yenisei_kan`, `k_chuna_valley`, `k_lena`, `k_angara`
  - **`e_bargujin`** — Bargujin (origin=`baseline_modified`, capital=`c_ulan_ude`, `k_=5`, `d_=15`, `c_=47`): `k_uda_valley`, `k_dauria`, `k_bargujin_tukum`, `k_baigaluuls`, `k_tsagaanbaigal`
  - **`e_gobi`** — Gobi (origin=`baseline_retained`, capital=`c_mong_zhen`, `k_=5`, `d_=18`, `c_=49`): `k_em_tataria`, `k_em_wuguguo`, `k_gobi_dadaels`, `k_gobi_shatuoguo`, `k_gobi_ongi`
  - **`e_khangai`** — Khangai (origin=`baseline_modified`, capital=`c_tovkhon`, `k_=7`, `d_=23`, `c_=66`): `k_ovorkhangai`, `k_arkhangai`, `k_khovsgol`, `k_gobi_altai`, `k_ubsunur_hollow`, `k_zavkhan`, `k_khovd`
  - **`e_otuken`** — Orkhon (origin=`baseline_retained`, capital=`c_karabalgasun`, `k_=6`, `d_=25`, `c_=83`): `k_orkhon`, `k_ogrash`, `k_selenga_valley`, `k_EM_onon`, `k_EM_yujuelu`, `k_EM_wajiezi`
  - **`e_tuva`** — Tuva (origin=`baseline_retained`, capital=`c_arzhan`, `k_=4`, `d_=11`, `c_=28`): `k_togina`, `k_tannu_ola`, `k_katu_yaryk`, `k_western_sayan`
  - **`e_yenisei_kyrgyz`** — Yenisei (origin=`baseline_modified`, capital=`c_abakan`, `k_=5`, `d_=16`, `c_=48`): `k_khakass_hollow`, `k_blue_khakassia`, `k_shoria`, `k_kargassia`, `k_eastern_sayan`
- **`h_russia`** — Rus' (`eastern_europe_steppe/h_russia.json`, origin=`baseline_modified`, capital=`c_kiev`, `e_=5`, `k_=30`, `d_=122`, `c_=563`)
  - **`e_bjarmaland`** — Bjarmaland (origin=`baseline_retained`, capital=`c_kholmogory`, `k_=4`, `d_=15`, `c_=53`): `k_biarmia`, `k_chudia`, `k_vologda`, `k_ustyug`
  - **`e_novgorod`** — Northern Rus' (origin=`baseline_modified`, capital=`c_novgorod`, `k_=5`, `d_=21`, `c_=86`): `k_novgorod`, `k_vepsia`, `k_luki`, `k_pskov`, `k_vodi`
  - **`e_opolye`** — Opolye (origin=`baseline_retained`, capital=`c_timerovo`, `k_=7`, `d_=25`, `c_=104`): `k_opolye`, `k_ryazan`, `k_murom`, `k_nizhny_novgorod`, `k_moskva_oka`, `k_vladimir_suzdal`, `k_tver`
  - **`e_polotsk`** — Polotsk (origin=`baseline_modified`, capital=`c_polotsk`, `k_=6`, `d_=27`, `c_=140`): `k_grodno`, `k_pinsk`, `k_minsk`, `k_polotsk`, `k_smolensk`, `k_radimich`
  - **`e_ruthenia`** — Southern Rus' (origin=`baseline_modified`, capital=`c_kiev`, `k_=8`, `d_=34`, `c_=180`): `k_kiev`, `k_turov`, `k_pereyaslavl`, `k_chernigov`, `k_karachev`, `k_drevlians`, `k_novgorod_seversky`, `k_novosil`
- **`h_siberia`** — Ob-Irtysh (`eastern_europe_steppe/h_siberia.json`, origin=`baseline_modified`, capital=`c_tyumen`, `e_=3`, `k_=16`, `d_=55`, `c_=175`)
  - **`e_irtysh_tobol`** — Tobol (origin=`baseline_modified`, capital=`c_sibir`, `k_=4`, `d_=12`, `c_=42`): `k_tobol_irtysh`, `k_ishim`, `k_tara`, `k_lanikaz`
  - **`e_ob`** — Ob (origin=`baseline_retained`, capital=`c_ob`, `k_=8`, `d_=31`, `c_=99`): `k_salair`, `k_aley`, `k_altaishan`, `k_ala_tau`, `k_vasyugan_mire`, `k_baraba_steppe`, `k_kulyndy_steppe`, `k_narym`
  - **`e_yugra`** — Yugra (origin=`baseline_retained`, capital=`c_tyumen`, `k_=4`, `d_=12`, `c_=34`): `k_ostyaki`, `k_konda`, `k_pelym`, `k_kazym`
- **`h_turan`** — Turan (`eastern_europe_steppe/h_turan.json`, origin=`baseline_retained`, capital=`c_bukhara`, `e_=5`, `k_=22`, `d_=99`, `c_=370`)
  - **`e_khotan`** — Khotan (origin=`baseline_retained`, capital=`c_khotan`, `k_=5`, `d_=22`, `c_=85`): `k_khotan`, `k_kashgar`, `k_karashar`, `k_charkliq`, `k_loulan`
  - **`e_khwarazm`** — Khwarazm (origin=`newly_composed`, capital=`c_kath`, `k_=2`, `d_=7`, `c_=33`): `k_khorezm`, `k_gurganj`
  - **`e_oghuz_il`** — Oghuz il (origin=`baseline_retained`, capital=`c_yangikent`, `k_=7`, `d_=28`, `c_=68`): `k_transcaspiana`, `k_garabogazkol`, `k_jemba`, `k_aral_il`, `k_barsuki`, `k_aral_karakum`, `k_uzboy`
  - **`e_syr_darya`** — Syr Darya (origin=`baseline_modified`, capital=`c_chah`, `k_=3`, `d_=11`, `c_=38`): `k_syr_darya`, `k_chah`, `k_muyunkum`
  - **`e_transoxiana`** — Sogdia (origin=`baseline_retained`, capital=`c_bukhara`, `k_=5`, `d_=31`, `c_=146`): `k_soghd`, `k_badakhshan`, `k_khuttal`, `k_osrushana`, `k_ferghana`
- **`h_volga-ural`** — Volga-Ural (`eastern_europe_steppe/h_volga-ural.json`, origin=`baseline_retained`, capital=`c_bolghar`, `e_=4`, `k_=20`, `d_=66`, `c_=205`)
  - **`e_bashkiria`** — Bashkiria (origin=`baseline_retained`, capital=`c_ufa`, `k_=5`, `d_=15`, `c_=42`): `k_bugurslan`, `k_bashkiria`, `k_sakmara`, `k_uraltau`, `k_vogulia`
  - **`e_mordvinia`** — Mordvinia (origin=`baseline_retained`, capital=`c_cheboksary`, `k_=7`, `d_=20`, `c_=63`): `k_mordvinia`, `k_saran`, `k_voronezh`, `k_chuvashia`, `k_khopyor`, `k_tambov`, `k_oskol`
  - **`e_permia`** — Permia (origin=`baseline_retained`, capital=`c_perm`, `k_=3`, `d_=12`, `c_=42`): `k_perm`, `k_ural`, `k_udmurtia`
  - **`e_volga_bulgaria`** — Volga Bulgaria (origin=`baseline_retained`, capital=`c_bolghar`, `k_=5`, `d_=19`, `c_=58`): `k_volga_bulgaria`, `k_kazan`, `k_jalmat`, `k_martyuba`, `k_bersula`

### 4.5 `east_se_asia`

- **`h_amur`** — Amur (`east_se_asia/h_amur.json`, origin=`baseline_modified`, capital=`c_eman_nurgan`, `e_=3`, `k_=12`, `d_=49`, `c_=175`)
  - **`e_amur`** — Amur (origin=`baseline_modified`, capital=`c_eman_boli`, `k_=6`, `d_=22`, `c_=65`): `k_eman_boli`, `k_eman_sikhotebei`, `k_eman_samagero`, `k_eman_nivkhia`, `k_eman_amar`, `k_eman_bureya`
  - **`e_aynumosir`** — Aynumosir (origin=`baseline_retained`, capital=`c_kusunkotan`, `k_=3`, `d_=11`, `c_=38`): `k_sahaliyan`, `k_menas`, `k_sum`
  - **`e_hitakami`** — Hitakami (origin=`baseline_retained`, capital=`c_koganeyama_taga`, `k_=3`, `d_=16`, `c_=72`): `k_hitakami`, `k_nushiro`, `k_isawa`
- **`h_andong`** — Andong (`east_se_asia/h_andong.json`, origin=`baseline_modified`, capital=`c_Liao_Shangjing`, `e_=4`, `k_=24`, `d_=101`, `c_=333`)
  - **`e_balhae`** — Balhae (origin=`baseline_modified`, capital=`c_Liao_Shangjing`, `k_=12`, `d_=47`, `c_=154`): `k_BAL_parhae`, `k_BAL_moe_su`, `k_BAL_buyeo`, `k_BAL_amnok_jangryeong`, `k_BAL_southern_balhae`, `k_BAL_dongpyeong`, `k_BAL_cheolli`, `k_BAL_hoewon`, `k_BAL_anwon`, `k_salsu`, `k_yodong`, `k_BAL_solbin`
  - **`e_khitan`** — Khitan (origin=`baseline_modified`, capital=`c_Liao_Linhuang`, `k_=2`, `d_=11`, `c_=39`): `k_xar_moron`, `k_yaolian`
  - **`e_raole`** — Raole (origin=`baseline_modified`, capital=`c_Liao_Dading`, `k_=3`, `d_=14`, `c_=44`): `k_liaoxi`, `k_yanyun_yuyi`, `k_kumo_xi`
  - **`e_shiwei`** — Shiwei (origin=`baseline_modified`, capital=`c_FIC_Amur_Jiahuangtou`, `k_=7`, `d_=29`, `c_=96`): `k_SW_qingxingan`, `k_SW_lingxiguo`, `k_SW_ruzheguo`, `k_SW_puyudao`, `k_SW_sushenguo`, `k_SW_heicheziguo`, `k_SW_dashiweiguo`
- **`h_china`** — China (`east_se_asia/h_china.json`, origin=`locked_hegemony`, capital=`c_changan`, `e_=24`, `k_=87`, `d_=387`, `c_=1719`)
  - **`e_annan`** — Annan (origin=`baseline_modified`, capital=`c_thang_long`, `k_=4`, `d_=21`, `c_=77`): `k_hai_dong`, `k_nghe_an`, `k_lam_tay`, `k_jiaozhi`
  - **`e_daibei`** — Daibei (origin=`baseline_retained`, capital=`c_yunzhong`, `k_=3`, `d_=14`, `c_=42`): `k_yunshuo`, `k_sanggan`, `k_xinan`
  - **`e_dongchuan`** — Dongchuan (origin=`baseline_retained`, capital=`c_qi_1`, `k_=2`, `d_=13`, `c_=56`): `k_dongchuan`, `k_wuxin`
  - **`e_fujian`** — Fujian (origin=`baseline_retained`, capital=`c_min`, `k_=3`, `d_=9`, `c_=45`): `k_weiwu`, `k_pinghai`, `k_jianning`
  - **`e_guannei`** — Guannei (origin=`baseline_retained`, capital=`c_changan`, `k_=8`, `d_=27`, `c_=123`): `k_yongxing`, `k_fengxiang`, `k_jinshang`, `k_binning`, `k_fufang`, `k_jingyuan`, `k_qincheng`, `k_xingfeng`
  - **`e_hebei`** — Hebei (origin=`baseline_retained`, capital=`c_guixiang_weizhou`, `k_=5`, `d_=15`, `c_=111`): `k_weibo`, `k_xingming`, `k_chengde`, `k_cangjing`, `k_heyang`
  - **`e_hedong`** — Hedong (origin=`baseline_retained`, capital=`c_yuci_taiyuan`, `k_=4`, `d_=16`, `c_=99`): `k_hedong`, `k_yanmen`, `k_hezhong`, `k_zelu`
  - **`e_henan`** — Henan (origin=`baseline_retained`, capital=`c_luoyang`, `k_=5`, `d_=16`, `c_=101`): `k_dongji`, `k_biansong`, `k_shanguo`, `k_zhenghua`, `k_chenxu`
  - **`e_hexi`** — Hexi (origin=`baseline_retained`, capital=`c_guzang`, `k_=5`, `d_=24`, `c_=76`): `k_hexi`, `k_longyou`, `k_qilian`, `k_gansu`, `k_guasha`
  - **`e_huainan`** — Huainan (origin=`baseline_retained`, capital=`c_guangling_jiangdu`, `k_=2`, `d_=10`, `c_=51`): `k_huainan`, `k_huaixi`
  - **`e_hunan`** — Hunan (origin=`baseline_retained`, capital=`c_changsha`, `k_=2`, `d_=10`, `c_=36`): `k_hunan`, `k_lingling`
  - **`e_jiangdong`** — Jiangdong (origin=`baseline_retained`, capital=`c_jiangning`, `k_=2`, `d_=9`, `c_=54`): `k_jiangdong`, `k_xuanshe`
  - **`e_jiangxi`** — Jiangxi (origin=`baseline_retained`, capital=`c_aicheng_jiangxi`, `k_=3`, `d_=14`, `c_=57`): `k_jiangxi`, `k_dingjiang`, `k_zhaoxin`
  - **`e_kuizhou`** — Kuizhou (origin=`baseline_retained`, capital=`c_fengjie`, `k_=3`, `d_=17`, `c_=58`): `k_kuizhong`, `k_qianzhong`, `k_wuxi`
  - **`e_liangzhe`** — Liangzhe (origin=`baseline_retained`, capital=`c_haiyan`, `k_=2`, `d_=12`, `c_=59`): `k_zhexi`, `k_zhedong`
  - **`e_lingnan_circuit`** — Lingnan (origin=`baseline_retained`, capital=`c_nanhai`, `k_=4`, `d_=23`, `c_=95`): `k_lingnan`, `k_huixun`, `k_gaoliang`, `k_qiongguan`
  - **`e_lingxi`** — Lingxi (origin=`baseline_retained`, capital=`c_lingui`, `k_=4`, `d_=21`, `c_=69`): `k_guiguan`, `k_jingjiang`, `k_rongguan`, `k_yongguan`
  - **`e_qianzhong`** — Qianzhong (origin=`baseline_retained`, capital=`c_shian`, `k_=5`, `d_=18`, `c_=54`): `k_luodian`, `k_luoshi`, `k_shimen`, `k_zangke`, `k_xiyuan`
  - **`e_qingxu`** — Qingxu (origin=`baseline_retained`, capital=`c_yidu_2`, `k_=4`, `d_=19`, `c_=133`): `k_ziqing`, `k_yanhai`, `k_xusi`, `k_yuncao`
  - **`e_shannan`** — Shannan (origin=`baseline_retained`, capital=`c_xiangyang`, `k_=3`, `d_=20`, `c_=101`): `k_xiangdeng`, `k_jingnan`, `k_eyue`
  - **`e_xia`** — Xia (origin=`baseline_retained`, capital=`c_huile`, `k_=6`, `d_=24`, `c_=72`): `k_shuofang`, `k_xiasui`, `k_tiande`, `k_langshan`, `k_xiutu`, `k_juyan`
  - **`e_xichuan`** — Xichuan (origin=`baseline_retained`, capital=`c_chengdu`, `k_=2`, `d_=12`, `c_=43`): `k_xichuan`, `k_qiongnan`
  - **`e_xingyuan`** — Xingyuan (origin=`baseline_retained`, capital=`c_nanzheng`, `k_=3`, `d_=13`, `c_=48`): `k_xingyuan`, `k_lilang`, `k_baqu`
  - **`e_youji`** — Youji (origin=`baseline_retained`, capital=`c_ji`, `k_=3`, `d_=10`, `c_=59`): `k_youzhou`, `k_yideng`, `k_yingmo`
- **`h_japan`** — Japan (`east_se_asia/h_japan.json`, origin=`baseline_retained`, capital=`c_kyo`, `e_=4`, `k_=9`, `d_=68`, `c_=476`)
  - **`e_azuma`** — Azuma (origin=`baseline_retained`, capital=`c_fuwa`, `k_=3`, `d_=28`, `c_=199`): `k_tokaido`, `k_tosando`, `k_hokurikudo`
  - **`e_ruucuu`** — Ruucuu (origin=`baseline_retained`, capital=`c_simajiri`, `k_=1`, `d_=2`, `c_=9`): `k_ruucuu`
  - **`e_tsukushi`** — Tsukushi (origin=`baseline_retained`, capital=`c_dazaifu`, `k_=1`, `d_=11`, `c_=86`): `k_saikaido`
  - **`e_yamato`** — Yamato (origin=`baseline_retained`, capital=`c_kyo`, `k_=4`, `d_=27`, `c_=182`): `k_kinai`, `k_nankaido`, `k_sanindo`, `k_sanyodo`
- **`h_jingyang`** — Jingyang (`east_se_asia/titular_hegemonies.json`, titular, `is_true_hegemony=False`)
- **`h_kambuja`** — Kambuja (`east_se_asia/h_kambuja.json`, origin=`baseline_modified`, capital=`c_hariharalaya`, `e_=3`, `k_=13`, `d_=74`, `c_=302`)
  - **`e_angkor`** — Angkor (origin=`baseline_modified`, capital=`c_hariharalaya`, `k_=8`, `d_=45`, `c_=186`): `k_baigaur`, `k_vyadhapura`, `k_angkor`, `k_ratanakiri`, `k_angkor_borey`, `k_sreshtapura`, `k_chandhrapura`, `k_isanapura`
  - **`e_champa`** — Champa (origin=`baseline_modified`, capital=`c_dong_duong`, `k_=2`, `d_=12`, `c_=42`): `k_indrapura`, `k_vijaya`
  - **`e_sikhottabong`** — Sikhottabong (origin=`baseline_modified`, capital=`c_sikhottabong`, `k_=3`, `d_=17`, `c_=74`): `k_muang_phuan`, `k_canasapura`, `k_sikhottabong`
- **`h_liangyi`** — Liangyi (`east_se_asia/titular_hegemonies.json`, titular, `is_true_hegemony=False`)
- **`h_lingnan`** — Lingnan (`east_se_asia/titular_hegemonies.json`, titular, `is_true_hegemony=False`)
- **`h_lusung`** — Lusung (`east_se_asia/h_lusung.json`, origin=`newly_composed`, capital=`c_PHI_Tondo`, `e_=3`, `k_=8`, `d_=37`, `c_=124`)
  - **`e_kabisay-an`** — Kabisay-an (origin=`baseline_modified`, capital=`c_PHI_Irong_Irong`, `k_=3`, `d_=14`, `c_=50`): `k_PHI_visayas`, `k_PHI_maguindanao`, `k_PHI_butuan`
  - **`e_liuqiu`** — Liuqiu (origin=`baseline_retained`, capital=`c_taiwan_changhua`, `k_=1`, `d_=10`, `c_=28`): `k_liuqiu`
  - **`e_lusung`** — Lusung (origin=`baseline_modified`, capital=`c_PHI_Tondo`, `k_=4`, `d_=13`, `c_=46`): `k_PHI_tondo`, `k_PHI_ilocana`, `k_PHI_cagayan`, `k_PHI_sandao`
- **`h_nusantara`** — Nusantara (`east_se_asia/h_nusantara.json`, origin=`baseline_modified`, capital=`c_JAV_Mataram`, `e_=4`, `k_=23`, `d_=103`, `c_=371`)
  - **`e_maluku`** — Maluku (origin=`baseline_modified`, capital=`c_MAL_Ternate`, `k_=5`, `d_=16`, `c_=50`): `k_SuMa_halmahera`, `k_SuMa_maluku`, `k_IDO_lesser_sunda`, `k_IDO_timor`, `k_papua`
  - **`e_sulawesi`** — Sulawesi (origin=`baseline_modified`, capital=`c_SUL_Malangke`, `k_=6`, `d_=30`, `c_=93`): `k_SuMa_luwu`, `k_SuMa_konawe`, `k_SuMa_minahasa`, `k_SuMa_tompotika`, `k_gowa_talloq`, `k_bone`
  - **`e_tanjungnagara`** — Tanjungnagara (origin=`baseline_modified`, capital=`c_BOR_Sambas`, `k_=5`, `d_=21`, `c_=64`): `k_BOR_tanjungpura`, `k_BOR_barune`, `k_BOR_santubong`, `k_BOR_nan_sarunai`, `k_BOR_kutai`
  - **`e_yavakadvipa`** — Yavakadvipa (origin=`baseline_modified`, capital=`c_JAV_Mataram`, `k_=7`, `d_=36`, `c_=164`): `k_JAV_mataram`, `k_kalingga_java`, `k_lumajang_java`, `k_JAV_taruma`, `k_galuh_java`, `k_IDO_bali`, `k_kanjuruhan`
- **`h_samhan`** — Samhan (`east_se_asia/h_samhan.json`, origin=`baseline_modified`, capital=`c_Goryeo_Gyeongsang_Gyeongju`, `e_=3`, `k_=13`, `d_=46`, `c_=242`)
  - **`e_baekje`** — Baekje (origin=`baseline_modified`, capital=`c_geumma_korea`, `k_=4`, `d_=14`, `c_=76`): `k_chungju`, `k_tamna`, `k_jeonju`, `k_muju`
  - **`e_goguryeo`** — Goguryeo (origin=`baseline_modified`, capital=`c_Goryeo_Bukgye_Seogyeong`, `k_=5`, `d_=17`, `c_=84`): `k_haeju`, `k_paegang`, `k_sakju`, `k_hanju`, `k_songak`
  - **`e_silla`** — Silla (origin=`baseline_modified`, capital=`c_Goryeo_Gyeongsang_Gyeongju`, `k_=4`, `d_=15`, `c_=82`): `k_gyeongju`, `k_jinju`, `k_myeongju`, `k_sangju`
- **`h_srivijaya`** — Srivijaya (`east_se_asia/h_srivijaya.json`, origin=`baseline_modified`, capital=`c_SUM_Palembang`, `e_=2`, `k_=12`, `d_=69`, `c_=271`)
  - **`e_langkasuka`** — Langkasuka (origin=`baseline_modified`, capital=`c_MAL_Patani`, `k_=3`, `d_=20`, `c_=89`): `k_MAL_langkasuka`, `k_MAL_pahang`, `k_tambralinga`
  - **`e_malayadvipa`** — Malayadvipa (origin=`baseline_modified`, capital=`c_SUM_Palembang`, `k_=9`, `d_=49`, `c_=182`): `k_SUM_palembang`, `k_SUM_jambi`, `k_SUM_riau`, `k_SUM_minangkabau`, `k_nias`, `k_handumans`, `k_lamuri`, `k_pannai`, `k_tulangbawang`
- **`h_suvarnabhumi`** — Suvarnabhumi (`east_se_asia/h_suvarnabhumi.json`, origin=`baseline_modified`, capital=`c_pagan`, `e_=4`, `k_=26`, `d_=141`, `c_=615`)
  - **`e_arakan`** — Arakan (origin=`baseline_retained`, capital=`c_vaisali`, `k_=3`, `d_=7`, `c_=27`): `k_arakan`, `k_ramu`, `k_sandoway`
  - **`e_dvaravati`** — Dvaravati (origin=`baseline_modified`, capital=`c_lavo_thai`, `k_=6`, `d_=48`, `c_=206`): `k_lop_buri`, `k_muang_sua`, `k_tun_sun`, `k_haripunjaya`, `k_chaliang`, `k_mengle`
  - **`e_nanzhao`** — Nanzhao (origin=`baseline_modified`, capital=`c_dali_1`, `k_=7`, `d_=26`, `c_=151`): `k_jianchuan`, `k_huichuan`, `k_yinsheng`, `k_tuodong`, `k_tonghai`, `k_taihe`, `k_yongchang`
  - **`e_pagan`** — Pagan (origin=`baseline_modified`, capital=`c_pagan`, `k_=10`, `d_=60`, `c_=231`): `k_pagan`, `k_tagaung`, `k_sriksetra`, `k_ramannadesa`, `k_mongnai`, `k_kengtung`, `k_hukawng`, `k_ava`, `k_hanthawaddy`, `k_hsenwi`
- **`h_tibet`** — Tibet (`east_se_asia/h_tibet.json`, origin=`baseline_modified`, capital=`c_potala`, `e_=10`, `k_=42`, `d_=149`, `c_=429`)
  - **`e_amdo`** — Amdo (origin=`baseline_modified`, capital=`c_rusar_huangzhong`, `k_=7`, `d_=27`, `c_=69`): `k_tuyuhun`, `k_nagormo`, `k_amdo`, `k_zadoi`, `k_qumarleb`, `k_aksay`, `k_huangzhong`
  - **`e_gyalrong`** — Gyalrong (origin=`baseline_retained`, capital=`c_barkam`, `k_=5`, `d_=19`, `c_=57`): `k_gyalrong`, `k_chakla`, `k_golog`, `k_malho`, `k_gainlho`
  - **`e_kham`** — Kham (origin=`baseline_retained`, capital=`c_qamdo`, `k_=9`, `d_=27`, `c_=73`): `k_qamdo`, `k_boyul`, `k_nyingchi`, `k_nangqen`, `k_lhatok`, `k_lingtsang`, `k_dege`, `k_batang`, `k_litang`
  - **`e_lhomon`** — Lhomon (origin=`baseline_retained`, capital=`c_bumthang`, `k_=5`, `d_=18`, `c_=48`): `k_bumthang`, `k_paro`, `k_monyul`, `k_lhoyul`, `k_dzayul`
  - **`e_maryul`** — Maryül (origin=`baseline_retained`, capital=`c_leh`, `k_=4`, `d_=11`, `c_=33`): `k_ladakh`, `k_baltiyul`, `k_aksai_chin`, `k_rutog`
  - **`e_ngari`** — Ngari (origin=`baseline_modified`, capital=`c_tsaparang`, `k_=2`, `d_=8`, `c_=23`): `k_ngari`, `k_kinnaur`
  - **`e_purang`** — Purang (origin=`newly_composed`, capital=`c_teglakar`, `k_=1`, `d_=6`, `c_=19`): `k_purang`
  - **`e_tsang`** — Tsang (origin=`baseline_modified`, capital=`c_xigaze`, `k_=4`, `d_=13`, `c_=42`): `k_xigaze`, `k_ngamring`, `k_nyima`, `k_ponpori`
  - **`e_u`** — Ü (origin=`baseline_retained`, capital=`c_zetang`, `k_=4`, `d_=17`, `c_=55`): `k_yarlung`, `k_lhasa`, `k_nagchu`, `k_conyi`
  - **`e_zanskar`** — Zanskar (origin=`newly_composed`, capital=`c_padum`, `k_=1`, `d_=3`, `c_=10`): `k_zanskar`
- **`h_yongliang`** — Yongliang (`east_se_asia/titular_hegemonies.json`, titular, `is_true_hegemony=False`)
- **`h_zhongyuan`** — Zhongyuan (`east_se_asia/titular_hegemonies.json`, titular, `is_true_hegemony=False`)
- **`e_chrysanthemum_throne`** — Chrysanthemum Throne (`east_se_asia/h_japan.json`, titular `e_`, capital=`c_kyo`)
- **`e_yongson_throne`** — Yongson Throne (`east_se_asia/h_samhan.json`, titular `e_`, capital=`c_Goryeo_Gaeseong_Gaeseong`)

### 4.6 `india`

- **`h_deccan`** — Dakshinapatha (`india/h_deccan.json`, origin=`baseline_modified`, capital=`c_manyakheta`, `e_=10`, `k_=28`, `d_=119`, `c_=520`)
  - **`e_andhra`** — Andhra (origin=`baseline_retained`, capital=`c_vengipura`, `k_=2`, `d_=7`, `c_=33`): `k_vengi`, `k_pakanadu`
  - **`e_chola_nadu`** — Chola Nadu (origin=`newly_composed`, capital=`c_tanjavur`, `k_=1`, `d_=8`, `c_=33`): `k_chola_nadu`
  - **`e_kanara`** — Kanara (origin=`baseline_retained`, capital=`c_honnore`, `k_=2`, `d_=4`, `c_=14`): `k_kanara`, `k_alupa`
  - **`e_karnata`** — Karnata (origin=`baseline_retained`, capital=`c_manyakheta`, `k_=5`, `d_=20`, `c_=96`): `k_gangavadi`, `k_nulambavadi`, `k_renandu`, `k_manyakheta`, `k_ededore`
  - **`e_lanka`** — Lanka (origin=`baseline_retained`, capital=`c_anuradhapura`, `k_=3`, `d_=16`, `c_=74`): `k_dakhina_desa`, `k_ruhunu`, `k_sinhala`
  - **`e_maharastra`** — Maharastra (origin=`baseline_retained`, capital=`c_pratishthana`, `k_=5`, `d_=25`, `c_=108`): `k_vidharba`, `k_konkana`, `k_nasikya`, `k_rattapadi`, `k_mulaka`
  - **`e_maldives`** — Maldives (origin=`baseline_retained`, capital=`c_mahal`, `k_=1`, `d_=3`, `c_=15`): `k_maldives`
  - **`e_sabbinadu`** — Sabbinadu (origin=`baseline_modified`, capital=`c_balkonda`, `k_=3`, `d_=12`, `c_=45`): `k_sabbinadu`, `k_nalgonda`, `k_mudigonda`
  - **`e_tamilakam`** — Tamilakam (origin=`baseline_retained`, capital=`c_madurai`, `k_=4`, `d_=17`, `c_=72`): `k_pandya_nadu`, `k_kongu_nadu`, `k_chera_nadu`, `k_venadu`
  - **`e_tondai_nadu`** — Tondaimandalam (origin=`newly_composed`, capital=`c_pallavaram`, `k_=2`, `d_=7`, `c_=30`): `k_tondai_nadu`, `k_tagadur`
- **`h_gauda`** — Gauda (`india/h_gauda.json`, origin=`baseline_modified`, capital=`c_gaur`, `e_=8`, `k_=24`, `d_=98`, `c_=385`)
  - **`e_bengal`** — Bengal (origin=`baseline_retained`, capital=`c_gaur`, `k_=4`, `d_=14`, `c_=56`): `k_gauda`, `k_varendra`, `k_suhma`, `k_radha`
  - **`e_dahala`** — Dahala (origin=`baseline_modified`, capital=`c_tripuri`, `k_=2`, `d_=6`, `c_=22`): `k_dahala`, `k_tummana`
  - **`e_jaintia`** — Jaintia (origin=`baseline_retained`, capital=`c_srihatta`, `k_=1`, `d_=4`, `c_=12`): `k_jaintia`
  - **`e_kamarupa`** — Kamarupa (origin=`baseline_retained`, capital=`c_haruppeswara`, `k_=4`, `d_=14`, `c_=57`): `k_kamarupanagara`, `k_para_lauhitya`, `k_naga`, `k_haruppeswara`
  - **`e_magadha`** — Magadha (origin=`baseline_modified`, capital=`c_pataliputra`, `k_=4`, `d_=21`, `c_=92`): `k_magadha`, `k_tirabhukti`, `k_kasi`, `k_jharkand`
  - **`e_manipur`** — Manipur (origin=`baseline_retained`, capital=`c_manipur`, `k_=1`, `d_=2`, `c_=7`): `k_manipur`
  - **`e_utkala`** — Utkala (origin=`baseline_modified`, capital=`c_katak`, `k_=6`, `d_=28`, `c_=100`): `k_tosali`, `k_daksina_kosala`, `k_kalinga`, `k_dandakaranya`, `k_suvarnapura`, `k_khijjinga`
  - **`e_vanga`** — Vanga (origin=`newly_composed`, capital=`c_bikrampur`, `k_=2`, `d_=9`, `c_=39`): `k_vanga`, `k_tripura`
- **`h_india`** — India (`india/titular_hegemonies.json`, titular, `is_true_hegemony=True`)
- **`h_pratihara`** — Aryavarta (`india/h_pratihara.json`, origin=`baseline_modified`, capital=`c_kanyakubja`, `e_=12`, `k_=33`, `d_=153`, `c_=702`)
  - **`e_gandhara`** — Gandhara (origin=`split_from_baseline`, capital=`c_udabhanda`, `k_=2`, `d_=9`, `c_=44`): `k_gandhara`, `k_nandana`
  - **`e_gurjaratra`** — Gurjaratra (origin=`baseline_modified`, capital=`c_anahilapataka`, `k_=4`, `d_=15`, `c_=72`): `k_gurjara_mandala`, `k_anartta`, `k_saurashtra`, `k_lata`
  - **`e_himalaya`** — Himalaya (origin=`baseline_retained`, capital=`c_kathmandu`, `k_=4`, `d_=16`, `c_=57`): `k_kurmanchal`, `k_khasa`, `k_nepal`, `k_limbuwan`
  - **`e_jejakabhukti`** — Jejakabhukti (origin=`newly_composed`, capital=`c_mahoba`, `k_=1`, `d_=5`, `c_=20`): `k_jejakabhukti`
  - **`e_kanyakubja`** — Kanyakubja (origin=`baseline_modified`, capital=`c_kanyakubja`, `k_=3`, `d_=15`, `c_=63`): `k_kanyakubja`, `k_saryupara`, `k_antarvedi`
  - **`e_kashmir`** — Kashmir (origin=`baseline_retained`, capital=`c_srinagara`, `k_=2`, `d_=11`, `c_=39`): `k_kasmira`, `k_bolor`
  - **`e_kuru`** — Kuru (origin=`baseline_modified`, capital=`c_indraprastha`, `k_=4`, `d_=16`, `c_=79`): `k_kuru`, `k_haritanaka`, `k_mathura`, `k_vodamayutja`
  - **`e_malwa`** — Malava (origin=`baseline_modified`, capital=`c_ujjayini`, `k_=3`, `d_=12`, `c_=57`): `k_dadhipadra`, `k_akara_dasarna`, `k_anupa`
  - **`e_marudesa`** — Marudesa (origin=`baseline_modified`, capital=`c_shakambhari`, `k_=4`, `d_=18`, `c_=79`): `k_maru`, `k_jangladesh`, `k_stravani`, `k_sapadalaksha`
  - **`e_medapata`** — Medapata (origin=`newly_composed`, capital=`c_aghata`, `k_=1`, `d_=3`, `c_=16`): `k_medapata`
  - **`e_sindh`** — Sindh (origin=`baseline_retained`, capital=`c_mansura`, `k_=2`, `d_=12`, `c_=65`): `k_sauvira`, `k_aror`
  - **`e_takka`** — Takka (origin=`baseline_modified`, capital=`c_lahur`, `k_=3`, `d_=21`, `c_=111`): `k_multan`, `k_lahore`, `k_trigarta`

### 4.7 `africa`

- **`h_abyssinia`** — Abyssinia (`africa/h_abyssinia.json`, origin=`baseline_retained`, capital=`c_aksum`, `e_=7`, `k_=26`, `d_=103`, `c_=390`)
  - **`e_abwab`** — Al-Abwab (origin=`newly_composed`, capital=`c_al-abwab`, `k_=1`, `d_=6`, `c_=25`): `k_abwab`
  - **`e_abyssinia`** — Abyssinia (origin=`baseline_modified`, capital=`c_aksum`, `k_=6`, `d_=20`, `c_=77`): `k_aksum`, `k_dahlaks`, `k_gojjam`, `k_dembiya`, `k_roha`, `k_amhara`
  - **`e_blemmyia`** — Beja (origin=`baseline_modified`, capital=`c_aydhab`, `k_=4`, `d_=16`, `c_=60`): `k_naqis`, `k_bazin`, `k_baqlin`, `k_qataa`
  - **`e_ennarea`** — Ennarea (origin=`baseline_modified`, capital=`c_gambo`, `k_=3`, `d_=12`, `c_=39`): `k_kaffa`, `k_sharka`, `k_innarya`
  - **`e_nubia`** — Nubia (origin=`baseline_modified`, capital=`c_old_dongola`, `k_=5`, `d_=26`, `c_=107`): `k_nobatia`, `k_makuria`, `k_shamir`, `k_alwa`, `k_upper_alodia`
  - **`e_showa`** — Showa (origin=`newly_composed`, capital=`c_katata`, `k_=1`, `d_=4`, `c_=15`): `k_showa`
  - **`e_zeila`** — Adal (origin=`baseline_modified`, capital=`c_zaila`, `k_=6`, `d_=19`, `c_=67`): `k_dawaro`, `k_mora`, `k_danakil`, `k_zaila`, `k_sanaag`, `k_harla`
- **`h_azania`** — Azania (`africa/h_azania.json`, origin=`baseline_modified`, capital=`c_mogadishu`, `e_=3`, `k_=12`, `d_=40`, `c_=130`)
  - **`e_bale`** — Bale (origin=`baseline_modified`, capital=`c_dumali`, `k_=3`, `d_=9`, `c_=30`): `k_shabelle`, `k_bali`, `k_samalo`
  - **`e_benadir`** — Benadir (origin=`baseline_modified`, capital=`c_mogadishu`, `k_=3`, `d_=14`, `c_=46`): `k_hafun`, `k_mogadishu`, `k_upper_benadir`
  - **`e_zanj`** — Zanj (origin=`baseline_retained`, capital=`c_unguja_ukuu`, `k_=6`, `d_=17`, `c_=54`): `k_pate`, `k_mombasa`, `k_bonde_la_ufa`, `k_zanzibar`, `k_pemba`, `k_mrima`
- **`h_guinea`** — Guinea (`africa/h_guinea.json`, origin=`baseline_retained`, capital=`c_ile-ife`, `e_=7`, `k_=31`, `d_=125`, `c_=407`)
  - **`e_akan`** — Akan (origin=`baseline_modified`, capital=`c_bono_manso`, `k_=5`, `d_=17`, `c_=57`): `k_adiukru`, `k_gyaman`, `k_brong`, `k_eweland`, `k_twifo_adanse`
  - **`e_borgu`** — Borgu (origin=`baseline_retained`, capital=`c_nikki`, `k_=2`, `d_=9`, `c_=28`): `k_borgu`, `k_savalu`
  - **`e_guinea`** — Upper Guinea (origin=`baseline_modified`, capital=`c_benna`, `k_=6`, `d_=21`, `c_=66`): `k_sapi`, `k_kono`, `k_bassa`, `k_toro`, `k_wenyon`, `k_kru`
  - **`e_gur`** — Volta (origin=`baseline_modified`, capital=`c_bawku`, `k_=3`, `d_=8`, `c_=27`): `k_dagomba`, `k_mamprusi`, `k_gurunsi`
  - **`e_igbo-benue`** — Benue (origin=`baseline_retained`, capital=`c_igbo-ukwu`, `k_=7`, `d_=31`, `c_=106`): `k_igboland`, `k_nupe`, `k_kwararafa`, `k_igala`, `k_cross_river`, `k_nok_plateau`, `k_ogbia`
  - **`e_worodugu`** — Comoé (origin=`baseline_modified`, capital=`c_worodugu`, `k_=3`, `d_=12`, `c_=43`): `k_worodugu`, `k_lobi`, `k_senufo`
  - **`e_yorubaland`** — Yoruba (origin=`baseline_modified`, capital=`c_ile-ife`, `k_=5`, `d_=27`, `c_=80`): `k_oyo`, `k_ife`, `k_benin`, `k_egba`, `k_ijebu`
- **`h_kanem`** — Kanem (`africa/h_kanem.json`, origin=`baseline_modified`, capital=`c_manan`, `e_=4`, `k_=18`, `d_=77`, `c_=265`)
  - **`e_darfur`** — Darfur (origin=`baseline_modified`, capital=`c_el_fasher`, `k_=4`, `d_=17`, `c_=57`): `k_darfur`, `k_west_darfur`, `k_wadai`, `k_kordofan`
  - **`e_hausaland`** — Hausa (origin=`baseline_modified`, capital=`c_kano`, `k_=6`, `d_=17`, `c_=69`): `k_kano`, `k_katsina`, `k_kebbi`, `k_gobir`, `k_zazzau`, `k_daura`
  - **`e_kanem`** — Kanem (origin=`baseline_modified`, capital=`c_kanem`, `k_=4`, `d_=25`, `c_=87`): `k_kanem`, `k_kagha`, `k_komadugu`, `k_tibesti`
  - **`e_sao`** — Sao (origin=`baseline_modified`, capital=`c_massenya`, `k_=4`, `d_=18`, `c_=52`): `k_baguirmi`, `k_salamat`, `k_wandala`, `k_kotoko`
- **`h_wagadu`** — Wagadu (`africa/h_wagadu.json`, origin=`baseline_modified`, capital=`c_kumbi`, `e_=7`, `k_=23`, `d_=84`, `c_=285`)
  - **`e_bainuk`** — Bainuk (origin=`baseline_modified`, capital=`c_kasa`, `k_=3`, `d_=9`, `c_=27`): `k_wuli`, `k_kasa`, `k_gabou`
  - **`e_ghana`** — Ghana (origin=`baseline_modified`, capital=`c_kumbi`, `k_=5`, `d_=16`, `c_=51`): `k_wagadu`, `k_mema`, `k_tagant`, `k_diafunu`, `k_kaniaga`
  - **`e_gurma`** — Gurma (origin=`baseline_modified`, capital=`c_bilanga`, `k_=3`, `d_=11`, `c_=40`): `k_lower_gurma`, `k_upper_gurma`, `k_bandiagara`
  - **`e_jenne`** — Jenne-Jeno (origin=`baseline_modified`, capital=`c_jenne-jeno`, `k_=2`, `d_=6`, `c_=21`): `k_jenne`, `k_bobo`
  - **`e_kawkaw`** — Kawkaw (origin=`baseline_modified`, capital=`c_gao`, `k_=3`, `d_=9`, `c_=34`): `k_kawkaw`, `k_dendi`, `k_tirakka`
  - **`e_manding`** — Manding (origin=`baseline_modified`, capital=`c_niani`, `k_=4`, `d_=16`, `c_=65`): `k_manding`, `k_bambuk`, `k_futa_jalon`, `k_loma`
  - **`e_takrur`** — Takrūr (origin=`baseline_modified`, capital=`c_takrur`, `k_=3`, `d_=17`, `c_=47`): `k_takrur`, `k_silla`, `k_kayor`
