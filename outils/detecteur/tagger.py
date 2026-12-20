# Étiquetage automatique des titres par mots-clés (français). Les tags écrits à la main s'ajoutent à ceux-ci.
import re
REGLES = {
 "regle_absurde": r"dans (cette|ce) (ville|village|monde|cité|tribu)|^(tout le monde|on |chaque|personne|plus tu|si |quand |il est interdit|tu |ton |ta |tes |nos |aucun|une fois par|il y a)",
 "geant": r"géant|baleine|crocodile|hippopotame|t-rex|caméléon|capybara|araignée|mur de 50",
 "monde_impossible": r"on vit|vit dans|vit sur|ce monde|gravité|l'espace|sous terre|qui flotte|planète|la lune|l'océan|la mer|en cube|boule à neige|lave|jamais plu|jamais sorti|de porte|séparée|soleil|vague|maisons pendent|change de monde|jour chez",
 "interdit": r"interdit|le droit|permis|que si|tiré au sort|ne peux pas|ne paie",
 "pouvoir": r"pouvoir|magique|devient vrai|contrôle|ange gardien|aura|un chiffre|s'allument|brillent|ombre|l'animal|reçois un monstre|météo|arrive presque|arrive$|t'arrivent",
 "argent": r"euro|riche|milliard|dette|centime|million|bunker|ticket|rapporte",
 "injustice": r"riches|pauvres|sauf (moi|nino)|le seul|étage qui décide|balance|bascule|séparée en deux|un seul",
 "danger": r"meurs|lave|tempête|catastrophe|arène|labyrinthe|sortie|mur de|escalade",
 "horreur": r"fantôme|monstre|bête|la nuit|minuit|bébé géant|prennent vie",
 "noel": r"noël|père no",
 "ecran": r"scroll|écran|vidéos|texto|télé|toi qui",
 "corps": r"\bcou\b|\bnez\b|jambes|dents|larmes|empreintes|\bpas s'",
 "fete": r"la fête",
 "feuilleton": r"partie 2|partie 1|\(partie",
 "participatif": r"réponse à|ta première lettre|ton prénom|ton chiffre",
 "competition": r"le premier qui|arène|un seul|cherche une aiguille|botte de foin|se referme|devient roi|\bbats\b|bed wars|kart|se gagne",
 "destin_enfance": r"à (dix|10|12) ans|chaque (enfant|bébé)|enfants arrivent",
 "mystere_ecole": r"(lycée|école|classe|collège).*(incident|vibré|sonné|disparu|confinement|alerte|mystère)|(incident|confinement|alerte) au lycée",
 "moque_revanche": r"riaient|se moqu|humili|faux pauvre|revanche|personne ne croyait",
 "public_large": r"tout le monde|sauf moi|téléphone|scroll|écran|parents?|mère|père|cantine|contrôle|moqu|riaient|seul|exclu|personne ne",
 "jeu_video": r"bed wars|kart|jeton pirate|en cube",
}
def tags(titre):
    t = titre.lower().strip()
    return {k for k, rx in REGLES.items() if re.search(rx, t)}
