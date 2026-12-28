#!/usr/bin/env python3
"""Génère l'édition réelle du 28 décembre 2026 (actualités & bourse du 27 décembre 2026)."""

from __future__ import annotations

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from generate_briefing import count_words, render_html_email  # noqa: E402
from generate_podcast import parse_dialogue  # noqa: E402
from pydantic import BaseModel  # noqa: E402


class LocalBriefing(BaseModel):
    subject: str
    preheader: str
    executive_summary: str
    world_news_markdown: str
    france_news_markdown: str
    markets_trend_summary: str
    forward_indicators_markdown: str
    podcast_script: str
    episode_summary: str


BRIEFING = LocalBriefing(
    subject="Tensions à Cuba, fermeture du BHV et marchés sous pression tech",
    preheader="8 min de lecture : Cuba, Ukraine, fermeture définitive du BHV Marais, CAC 40, Nasdaq et perspectives Fed.",
    executive_summary=(
        "La journée d'hier dimanche 27 décembre a été marquée à l'international par la montée des tensions "
        "entre Washington et La Havane — débouchant tôt ce matin sur une frappe de précision américaine contre des installations "
        "militaires cubaines —, par la reprise meurtrière des frappes en Ukraine après la trêve de Noël et par des incidents "
        "maritimes dans le détroit d'Ormuz. En France, l'actualité a été dominée par la fermeture définitive du BHV Marais "
        "après 170 ans d'histoire, sur fond de budget adopté au 49.3 et de grève à l'Opéra de Paris. "
        "En Bourse, après un rallye de Noël haussier avant la trêve (CAC 40 proche des 8 400 pts, S&P 500 à 7 430,93 pts), "
        "la tendance bascule ce matin à la baisse sur la tech asiatique et américaine avant les minutes de la Fed mercredi."
    ),
    world_news_markdown="""### Crise américano-cubaine : escalade militaire et réactions diplomatiques
Tout au long de dimanche 27 décembre, les manœuvres militaires américaines autour de Cuba ont dominé l'actualité internationale. Après le déploiement du navire *USS Hershel « Woody » Williams* au large de l'île et d'une douzaine d'avions ravitailleurs en Floride — et la saisie samedi de 70 000 gallons de diesel destinés à l'île —, le président cubain Miguel Díaz-Canel a affirmé dimanche que La Havane ne voulait pas la guerre mais défendrait son droit légitime sans capituler. La Communauté des Caraïbes (Caricom) a proposé une médiation d'urgence face aux risques humanitaires et économiques, tandis qu'au Congrès américain plusieurs élus démocrates et républicains (dont Hakeem Jeffries, Rand Paul et Bill Cassidy) rappelaient leur opposition à une intervention non autorisée. Tôt ce lundi 28 décembre, Donald Trump a annoncé que des chasseurs F-35 du commandement Sud avaient mené une « frappe de précision » sur des chantiers navals et installations militaires du port de La Havane afin d'éliminer le programme cubain de drones et de missiles — l'action militaire américaine la plus directe contre Cuba depuis 1961. Paris et Pékin ont exprimé leur vive préoccupation et appelé au respect du droit international.

### Ukraine : reprise des frappes russes et première riposte balistique nationale
Au lendemain de l'expiration de la trêve de Noël de 48 heures, une nouvelle vague de frappes russes de drones et de bombes aériennes guidées a fait au moins treize morts dimanche en Ukraine : quatre victimes dans la région de Donetsk (où deux immeubles résidentiels ont été partiellement détruits), quatre dans la région de Kharkiv, une femme enceinte tuée à Mykolaïv dans une attaque ayant touché un tramway, un mort et 26 blessés à Krementchouk (Poltava), ainsi que des victimes à Kiev, Zaporijia et Ivano-Frankivsk. À Odessa, un entrepôt de la Croix-Rouge a été partiellement détruit. Selon Volodymyr Zelensky, Moscou a lancé plus de 1 750 drones et près de 1 000 bombes guidées en une semaine. En riposte, Kiev a revendiqué dimanche soir sa première frappe sur une usine russe de composants de missiles Iskander et Kinzhal réalisée exclusivement avec des missiles balistiques de fabrication ukrainienne. Des débris de drones ont également chuté en Moldavie et en Pologne. Parallèlement, Vladimir Poutine a déclaré dimanche à la télévision russe être prêt à « restaurer des relations complètes avec l'Europe » et espérer une paix rapide grâce au dialogue avec Washington.

### Moyen-Orient : Liban, manifestations à Tel-Aviv et détroit d'Ormuz
Au Liban, le Hezbollah a juré dimanche de poursuivre le combat après la mort de son commandant Abu Issa lors d'une frappe israélienne près de Beyrouth, tandis que d'autres frappes israéliennes visaient la plaine de la Bekaa. En Israël, des milliers de manifestants convoqués par l'ancien Premier ministre Benjamin Netanyahu contre le gouvernement de Gadi Eisenkot ont affronté la police à Tel-Aviv samedi soir, faisant 31 blessés parmi les forces de l'ordre. À Gaza, la panne de générateurs électriques hospitaliers faute de maintenance aggrave la crise humanitaire. Sur le front énergétique, le détroit d'Ormuz est sous haute tension après l'attaque d'un pétrolier au nord-est d'Oman et des informations iraniennes évoquant plusieurs navires touchés par des mines, éclipsant les espoirs de pourparlers directs entre Washington et Téhéran.

### Monde : Serbie, Cameroun, El Niño et tensions sur les puces IA
- **Serbie :** Radomir Saicic, candidat issu du mouvement étudiant « contre la mafia », a remporté dimanche l'élection présidentielle, portée par une forte demande de lutte anticorruption.
- **Cameroun :** Au moins 21 personnes ont péri dans une bousculade avant un concert du rappeur français Tiakola ; les organisateurs ont été interpellés par les autorités.
- **Amérique latine :** Les intempéries liées à El Niño ont poussé le Paraguay à évacuer une localité entière cernée par les crues, après 17 morts dans un glissement de terrain en Équateur et 13 décès liés aux chaleurs extrêmes en Bolivie.
- **Tech & Cyber :** Donald Trump va laisser entrer en vigueur dans dix jours, sans la signer, la loi votée à l'unanimité par le Congrès interdisant l'exportation des puces Nvidia Blackwell vers la Chine et imposant un suivi de localisation ; Pékin prépare sa riposte, possiblement sur les terres rares. Dans la sphère crypto, Coinbase a confirmé qu'une faille avait permis le détournement de fonds issus de sa trésorerie.
""",
    france_news_markdown="""### Paris : fermeture définitive et émotionnelle du BHV Marais
Une page de 170 ans d'histoire commerciale parisienne s'est tournée dimanche 27 décembre. Le Bazar de l'Hôtel de Ville (BHV), ouvert en 1856 face à l'Hôtel de Ville, a fermé définitivement ses portes à 17 heures — avec deux heures d'avance sur l'horaire prévu — sous surveillance policière, après des débordements et des vols dans des rayons déjà largement vidés. Le magasin de Parly 2, dans les Yvelines, a également baissé le rideau dimanche soir. Près de 650 salariés attendent désormais avec inquiétude l'audience du tribunal des affaires économiques prévue le 11 janvier pour statuer sur une éventuelle liquidation. La direction de Karl-Stéphane Cottendin et le repreneur potentiel Cédric Meston imputent l'échec du sauvetage au blocage sur les loyers avec le propriétaire des murs, le fonds canadien Brookfield, qui conteste et fait valoir 26 millions d'euros de loyers impayés ou de sommes versées, tandis que 29 entreprises et la Fédération du prêt-à-porter féminin ont porté plainte pour 2,9 millions d'euros d'impayés. Le maire de Paris Emmanuel Grégoire a dénoncé un gâchis et exigé des garanties concrètes pour l'emploi.

### Politique et diplomatie : l'après-49.3 et la réaction sur Cuba
La France a appelé dimanche au strict respect du droit international et de la souveraineté des États face aux menaces puis aux frappes américaines contre Cuba, alors que les oppositions de gauche pressaient l'exécutif de réagir fermement. Sur le plan intérieur, cette trêve des confiseurs intervient après un mois de décembre parlementaire particulièrement tendu : pour adopter les budgets 2027 de l'État et de la Sécurité sociale au sein d'une Assemblée fragmentée à quatre mois de la présidentielle, le Premier ministre Sébastien Lecornu a actionné dix fois l'article 49.3 en 2026 (dont sept fois en décembre), échappant aux motions de censure faute d'alliance entre la gauche et le Rassemblement national.

### Culture, consommation, épargne et sport
- **Opéra de Paris :** La grève se poursuit en cette fin d'année, entraînant une 17e annulation de représentation ce week-end sur fond de revendications salariales.
- **Épargne & Consommation :** Les épargnants préparent 2027 en s'intéressant au dispositif permettant le déblocage jusqu'à 7 500 € d'épargne salariale en 2027 sur les primes placées avant le 1er janvier. Côté restauration, une étude Sunday portant sur 3 000 établissements entre le 19 et le 27 décembre place la région PACA en tête de la satisfaction client, malgré des repas plus courts et moins de pourboires.
- **Météo :** Après un week-end de chassé-croisé jugé mitigé, les prévisions pour la semaine du Nouvel An annoncent un temps nettement plus frais et perturbé sur l'Hexagone.
- **Top 14 (Boxing Day) :** Dimanche 27 décembre, la Section paloise a validé son titre de champion d'automne devant le Stade Toulousain, large vainqueur bonifié de Toulon (grâce à Antoine Dupont et aux doublés de Julien Marchand et Célian Pouzelgues) pour revenir à trois points de Pau, tandis que Castres reste lanterne rouge. En hippisme, le jockey basque Ioritz Mendizabal a annoncé sa prochaine retraite après un doublé à Pau.
""",
    markets_trend_summary="""### Tendance globale : du rallye de Noël au repli technologique ce lundi matin
Deux mouvements opposés caractérisent la transition entre la dernière séance complète et l'ouverture de ce lundi 28 décembre :

1. **Dernière clôture occidentale (24 décembre) — Tendance À LA HAUSSE :**
   Les marchés avaient fini dans le vert avant Noël lors d'une séance écourtée aux volumes réduits, portés par la prolongation de six mois de la trêve commerciale sino-américaine annoncée par le secrétaire au Trésor Scott Bessent :
   - **Wall Street :** **Dow Jones +0,86 %** à 50 539,15 pts (+1,95 % sur la semaine), **S&P 500 +0,71 %** à 7 430,93 pts (+1,78 % sur la semaine, soit plus de 7 % de gain sur l'année), **Nasdaq +0,63 %** à 25 187,15 pts (+1,20 % sur la semaine). Les onze secteurs du S&P 500 ont progressé, emmenés par les mégacapitalisations comme Meta et Alphabet.
   - **Europe :** Le **CAC 40** a aligné une **6e séance consécutive de hausse** (+0,32 % à 8 382,20 pts), tout en demeurant l'un des grands indices européens les moins performants de 2026.

2. **Reprise asiatique et préouverture ce lundi 28 décembre — Tendance À LA BAISSE sur la Tech :**
   La nouvelle loi américaine sur les puces IA, la riposte promise par Pékin, la frappe américaine à Cuba et les incidents dans le détroit d'Ormuz pèsent sur le sentiment :
   - **Asie :** Recul généralisé des semi-conducteurs — **KOSPI -2,0 %**, **Hang Seng -1,1 %** (bouclant 2026 autour de -13 %), **Nikkei 225 -0,49 %** à 59 947,27 pts.
   - **Europe & Futures US :** L'ouverture européenne reste hésitante et dispersée (**CAC 40 +0,12 %** vers 8 392 pts, **DAX +0,21 %** à 26 361 pts, **Euro Stoxx 50 -0,09 %**, Bourse de Londres fermée pour jour férié). Les valeurs technologiques souffrent (**ASML -1,87 %**, **Soitec -1,14 %**), tandis que l'énergie et la défense progressent (**TotalEnergies +1,00 %**, **Rheinmetall +2,62 %**, **Nanobiotix +1,97 %**). Les futures US reculent (**Nasdaq 100 -0,60 % à -1,04 %**, **S&P 500 -0,30 % à -0,50 %**), alors que Singapour poursuit Megaspeed (ex-client de Nvidia) pour le transfert illicite de 576 serveurs H800 d'une valeur de 161,8 millions de dollars vers la Chine.
""",
    forward_indicators_markdown="""### Les 5 indicateurs clés de l'évolution probable des marchés
Dans une semaine de fin d'année écourtée (Francfort fermée jeudi 31 décembre, toutes les places mondiales fermées vendredi 1er janvier) et marquée par une faible liquidité qui amplifie les mouvements :

1. **Fed et taux américains (catalyseur n°1) :** Relevée le 9 décembre à **4,00 % – 4,25 %** face à une inflation PCE encore élevée à **3,8 %** (3,4 % hors éléments volatils), la Fed présidée par Kevin Warsh pourrait encore relever ses taux de **+25 pb en janvier (probabilité intégrée à 85 %)** malgré les attaques verbales de Donald Trump. Les **minutes du FOMC mercredi 30 décembre à 20h00 (heure de Paris)** seront décisives.
2. **Taux US à 10 ans et Dollar :** Le rendement souverain américain à 10 ans campe autour de **5 %**, soutenant le dollar (**DXY à 106,0**, **EUR/USD sous 1,07** à 1,0688) et pesant sur les valeurs de croissance et l'or (**~3 603 $/once**, -0,81 %).
3. **BCE et Banque du Japon :** La **BCE** reste en pause à **2,75 %** (statu quo probable en février), tandis que la **Banque du Japon** a porté son taux directeur à **1,5 %** (plus haut depuis 31 ans) face à un yen faible à **162,4 USD/JPY**, zone propice à une intervention de Tokyo.
4. **Pétrole et cryptomonnaies :** Le **Brent dépasse 90,80 $** sur les tensions dans le détroit d'Ormuz ; le **Bitcoin** recule vers **48 330 $** (-45 % sur 2026), pénalisé par l'aversion au risque et le piratage de Coinbase.
5. **Calendrier macroéconomique :** Lundi, balance commerciale US ; mardi, prix immobiliers S&P/Case-Shiller (15h00) ; mercredi, inflation espagnole (3,8 % attendu), **PMI de Chicago (56,0 attendu)** et stocks EIA ; jeudi, **PMI officiels chinois** (02h30) et inscriptions au chômage US (14h30).

**Scénario probable :** À très court terme, volatilité élevée sur de faibles volumes, biais prudent voire baissier sur les semi-conducteurs et la tech américaine jusqu'aux minutes de la Fed mercredi soir, et rotation relative vers l'énergie, la santé et les valeurs de défense européennes.
""",
    episode_summary=(
        "Édition du 28 décembre 2026 : escalade à Cuba, reprise des frappes en Ukraine, "
        "fermeture historique du BHV Marais à Paris, bilan boursier entre rallye de Noël et repli tech, "
        "et les 5 indicateurs clés avant les minutes de la Fed."
    ),
    podcast_script="""Claire: Bonjour à toutes et à tous, et bienvenue dans La Matinale Éco et Monde du lundi vingt-huit décembre deux mille vingt-six. Je suis Claire.
Thomas: Bonjour Claire, bonjour à tous, ici Thomas. En huit minutes ce matin, l'essentiel de l'actualité internationale et française de dimanche vingt-sept décembre, suivi du point boursier complet et des indicateurs à surveiller cette semaine.
Claire: Nous ouvrons cette édition à l'international avec la brusque escalade entre les États-Unis et Cuba.
Thomas: Toute la journée d'hier dimanche, la tension est montée dans les Caraïbes après le déploiement d'un navire de guerre américain près de Cuba et d'avions ravitailleurs en Floride. Le président cubain Miguel Diaz-Canel a prévenu que son pays ne voulait pas la guerre mais se défendrait, tandis que la Caricom proposait une médiation.
Claire: Et tôt ce lundi matin, Donald Trump a annoncé que des chasseurs F-35 américains avaient mené une frappe de précision sur des chantiers navals et installations militaires du port de La Havane pour détruire le programme cubain de drones et de missiles. Une opération critiquée au Congrès américain comme à Paris, où la France a appelé au respect du droit international.
Thomas: En Ukraine, la trêve de Noël de quarante-huit heures a laissé place dimanche à une nouvelle vague de frappes russes de drones et de bombes guidées, faisant au moins treize morts à travers le pays et touchant un entrepôt de la Croix-Rouge à Odessa. Selon Volodymyr Zelensky, plus de mille sept cent cinquante drones ont visé l'Ukraine en une semaine.
Claire: Mais Kiev a aussi frappé hier soir pour la première fois une usine russe de composants de missiles Iskander et Kinzhal exclusivement avec des missiles balistiques de fabrication ukrainienne. Pendant ce temps, des débris de drones ont chuté en Moldavie et en Pologne, alors que Vladimir Poutine affirmait à la télévision russe vouloir restaurer des relations complètes avec l'Europe et espérer une paix rapide.
Thomas: Au Moyen-Orient, le Hezbollah a juré de poursuivre la lutte après la mort de son commandant Abou Issa près de Beyrouth. En Israël, des milliers de manifestants appelés par Benjamin Netanyahu contre le gouvernement de Gadi Eisenkot ont affronté la police à Tel-Aviv, faisant trente-et-un blessés parmi les forces de l'ordre. Et dans le détroit d'Ormuz, l'attaque d'un pétrolier près d'Oman et des navires touchés par des mines ravivent les tensions énergétiques.
Claire: Trois autres faits marquants d'hier dimanche : en Serbie, le candidat issu de la mobilisation étudiante Radomir Saicic a remporté la présidentielle ; au Cameroun, au moins vingt-et-une personnes ont péri dans une bousculade avant un concert du rappeur Tiakola ; enfin au Paraguay, des évacuations massives sont en cours face aux crues liées à El Niño.
Thomas: En France maintenant, dimanche vingt-sept décembre restera marqué par la fermeture définitive du B-H-V Marais à Paris.
Claire: Oui, ouvert en mille huit cent cinquante-six face à l'Hôtel de Ville, le grand magasin a fermé définitivement ses portes hier à dix-sept heures, deux heures plus tôt que prévu, sous escorte policière après des débordements et des vols dans des rayons vidés. Le magasin de Parly Deux dans les Yvelines a aussi fermé. Près de six cent cinquante salariés attendent l'audience du tribunal des affaires économiques le onze janvier, sur fond de conflit sur les loyers avec le propriétaire Brookfield et de plaintes de vingt-neuf marques pour près de deux millions neuf cent mille euros d'impayés.
Thomas: Sur le plan politique et social, la fin d'année reste tendue après l'adoption des budgets deux mille vingt-sept par dix recours à l'article quarante-neuf trois en deux mille vingt-six — dont sept en décembre — et la poursuite de la grève à l'Opéra de Paris qui a provoqué une dix-septième annulation ce week-end.
Claire: Côté quotidien, les épargnants s'intéressent au déblocage jusqu'à sept mille cinq cents euros d'épargne salariale en deux mille vingt-sept, la météo annonce une semaine du Nouvel An fraîche et perturbée, et en rugby le Boxing Day du Top quatorze a sacré hier Pau champion d'automne juste devant le Stade Toulousain d'Antoine Dupont, large vainqueur de Toulon.
Thomas: Passons à la Bourse. Quelle est la tendance ce matin ?
Claire: Nous sommes à un tournant entre la dernière séance avant Noël, très positive, et le refroidissement de ce lundi matin. Le vingt-quatre décembre, Wall Street avait clôturé à la hausse grâce à la prolongation de six mois de la trêve commerciale sino-américaine : plus zéro virgule quatre-vingt-six pour cent pour le Dow Jones à cinquante mille cinq cent trente-neuf points, plus zéro virgule soixante-et-onze pour cent sur le S-and-P cinq cents à sept mille quatre cent trente points, et plus zéro virgule soixante-trois pour cent pour le Nasdaq. À Paris, le CAC quarante avait aligné sa sixième hausse d'affilée à huit mille trois cent quatre-vingt-deux points.
Thomas: Mais ce matin vingt-huit décembre, la tech et l'Asie repartent à la baisse. Donald Trump laisse entrer en vigueur la loi interdisant d'exporter les puces Nvidia Blackwell vers la Chine, et Pékin promet une riposte. Conséquence : le KOSPI sud-coréen perd deux pour cent, le Hang Seng un peu plus d'un pour cent, le Nikkei cède zéro virgule quarante-neuf pour cent, et les contrats à terme américains sur le Nasdaq cent reculent de zéro virgule six à un pour cent. En Europe, le CAC quarante hésite vers huit mille trois cent quatre-vingt-douze points avec les valeurs de puces comme A-S-M-L et Soitec en repli, alors que TotalEnergies et la défense progressent.
Claire: Et pour la suite de la semaine, quatre indicateurs clés dominent. D'abord la Fed : malgré les critiques de Donald Trump, les marchés anticipent quatre-vingt-cinq pour cent de chances d'une nouvelle hausse des taux en janvier après le passage à quatre virgule vingt-cinq pour cent en décembre et une inflation P-C-E à trois virgule huit pour cent. Les minutes de la Fed mercredi trente décembre à vingt heures seront déterminantes.
Thomas: Deuxième repère : le taux américain à dix ans campe autour de cinq pour cent, ce qui renforce le dollar face à l'euro sous un virgule zéro sept et pèse sur l'or autour de trois mille six cents dollars l'once et sur le bitcoin vers quarante-huit mille dollars, déjà fragilisé par le piratage chez Coinbase.
Claire: Troisième point : la B-C-E reste en pause à deux virgule soixante-quinze pour cent, tandis que la Banque du Japon a relevé son taux à un virgule cinq pour cent avec un yen sous surveillance à cent soixante-deux. Enfin, le pétrole Brent dépasse quatre-vingt-dix dollars et demi sur les tensions d'Ormuz, avant un calendrier macro centré sur le P-M-I de Chicago mercredi et les P-M-I chinois jeudi, dans une semaine écourtée aux faibles volumes.
Thomas: En bref, prudence à court terme sur la tech jusqu'aux minutes de la Fed mercredi soir, et biais plus résilient sur l'énergie et la défense. C'était La Matinale Éco et Monde, excellente journée et à demain !
""",
)


def main() -> None:
    out_dir = ROOT / "output"
    out_dir.mkdir(parents=True, exist_ok=True)

    markets = [
        {"name": "CAC 40 (Paris)", "last_price": 8392.26, "change_pct": 0.12, "trend": "HAUSSE", "unit": "pts"},
        {"name": "DAX 40 (Francfort)", "last_price": 26360.97, "change_pct": 0.21, "trend": "HAUSSE", "unit": "pts"},
        {"name": "Euro Stoxx 50", "last_price": 6251.00, "change_pct": -0.09, "trend": "BAISSE", "unit": "pts"},
        {"name": "S&P 500 (clôt. 24/12)", "last_price": 7430.93, "change_pct": 0.71, "trend": "HAUSSE", "unit": "pts"},
        {"name": "Nasdaq Composite (clôt.)", "last_price": 25187.15, "change_pct": 0.63, "trend": "HAUSSE", "unit": "pts"},
        {"name": "Dow Jones (clôt.)", "last_price": 50539.15, "change_pct": 0.86, "trend": "HAUSSE", "unit": "pts"},
        {"name": "Nasdaq 100 (Futures 28/12)", "last_price": 28076.20, "change_pct": -0.60, "trend": "BAISSE", "unit": "pts"},
        {"name": "Nikkei 225 (Tokyo)", "last_price": 59947.27, "change_pct": -0.49, "trend": "BAISSE", "unit": "pts"},
        {"name": "EUR / USD", "last_price": 1.0688, "change_pct": -0.05, "trend": "BAISSE", "unit": "$"},
        {"name": "Or (Once)", "last_price": 3603.41, "change_pct": -0.81, "trend": "BAISSE", "unit": "$"},
        {"name": "Pétrole Brent", "last_price": 90.84, "change_pct": 0.44, "trend": "HAUSSE", "unit": "$"},
        {"name": "Taux US 10 ans", "last_price": 5.00, "change_pct": 0.00, "trend": "STABLE", "unit": "%"},
        {"name": "Indice VIX", "last_price": 17.19, "change_pct": 0.00, "trend": "STABLE", "unit": "pts"},
        {"name": "Bitcoin / USD", "last_price": 48332.40, "change_pct": -2.31, "trend": "BAISSE", "unit": "$"},
    ]

    wc_email = count_words(BRIEFING)
    wc_podcast = len(re.findall(r"\b[\wÀ-ÿ'-]+\b", BRIEFING.podcast_script))
    turns = parse_dialogue(BRIEFING.podcast_script)

    html_body = render_html_email(
        briefing=BRIEFING,
        markets=markets,
        edition_date="2026-12-28",
        youtube_music_url="https://music.youtube.com/podcasts",
    )
    html_path = out_dir / "2026-12-28_newsletter.html"
    script_path = out_dir / "2026-12-28_script.txt"
    html_path.write_text(html_body, encoding="utf-8")
    script_path.write_text(BRIEFING.podcast_script.strip() + "\n", encoding="utf-8")

    print(f"E-mail : {wc_email} mots (~{wc_email / 225:.1f} min de lecture)")
    print(f"Podcast : {wc_podcast} mots ({len(turns)} prises de parole, ~{wc_podcast / 155:.1f} min à l'oral)")
    print(f"HTML écrit : {html_path}")
    print(f"Script écrit : {script_path}")


if __name__ == "__main__":
    main()
