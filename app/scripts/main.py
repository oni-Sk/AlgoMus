import random
from pprint import pprint
import parcours
import resolution
import criteres
import digraph

nomFichierGraphe = "/home/sonny/Documents/Stage-AlgoMus/app/data/graphes/DeBruijn-2-6"
nomFichierSequence = "/home/sonny/Documents/Stage-AlgoMus/app/data/sequences/Invention13"

# Récupération des données, 1 graphe et 1 mélodie
# Construction des critères à partir d'une mélodie
# proportions : pour chaque objet, la proportion d'apparition dans la séquence
# transitions : pour chaque objet, l'ensemble des successeurs autorisés (type oython Set)
graphe = digraph.Digraph()
graphe.importer(nomFichierGraphe)
proportions, transitions = criteres.generer(nomFichierSequence)

pprint(transitions)
# Résolution heuristique du problème d'étiquetage mono-critère (Proportion)
# etiquetage : pour chaque sommet, l'objet qui l'étiquette
# ecartProportions : pour chaque objet, (proportion visée - proportion degré sortant dans l'étiquetage)
etiquetage, ecartProportions = resolution.heuristiqueProportion(graphe, proportions)

# Calcul des métriques : c1 proportions, c2 transitions
# c1 : somme des ecarts en valeur absolue
# c2 : nombre de transitions dans le graphe qui n'existent pas dans les transitions de la séquence
c1, c2 = criteres.metriques(graphe, etiquetage, proportions, transitions)
print("Heuristique Proportion")
print(str(c1)[0:5] + "\t" + str(c2/graphe.nbArcs)[0:5])

# Approximation 1ère solution pareto
# Voisinage 1, proportions constantes, amélio transitions moi,
c2 = resolution.descente1(graphe, etiquetage, transitions, c2)
print("Début frontière approchée")
print(str(c1)[0:5] + "\t" + str(c2/graphe.nbArcs)[0:5])

# Marche Aléatoire
marche = parcours.marcheAleatoire(graphe, etiquetage, graphe.nbArcs)
parcours.export("/home/sonny/Documents/Stage-AlgoMus/app/data/parcours/DeBruijn-2-6-Invention13-1", marche)

# Déplacement sur la frontière de pareto (approx.)
# Voisinage 2, dégradation proportions, amélio transitions
frontiere = resolution.descente2(100, graphe, etiquetage, c1, c2, ecartProportions, transitions)

# Marche Aléatoire
marche = parcours.marcheAleatoire(graphe, etiquetage, graphe.nbArcs)
parcours.export("/home/sonny/Documents/Stage-AlgoMus/app/data/parcours/DeBruijn-2-6-Invention13-2", marche)
