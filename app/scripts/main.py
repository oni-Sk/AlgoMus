from pprint import pprint
from collections import deque
import random

# Lecture d'un fichier "graphe"
# Stockage dans un dictionnaire

nomFichierGraphe = "Hypercube4"
nomFichierSequence = "HappyBirthday"
grapheFile = open("/home/sonny/Documents/Stage-AlgoMus/app/data/graphes/" + nomFichierGraphe, "rt")

nbSommets = int(grapheFile.readline())
nbArcs = int(grapheFile.readline())

graphe = {}

for ligne in grapheFile.read().splitlines():
    # fichier format ligne : idSommet, nbSuccesseurs, idSucc1, idSucc2, ...
    tmp = ligne.split()
    graphe[tmp[0]] = set()
    for i in range(2, 2 + int(tmp[1])):
        graphe[tmp[0]].add(tmp[i])

pprint(graphe)
grapheFile.close()



# Lecture d'un fichier "séquence"
# Stockage dans une liste
# Construction de ConditionsSeq dictionnaire dont les clés sont les objets de la séquence
# Pour chaque objet (clé) un deuxième dictionnaire
# condition1 pour le nombre d'appartition des objets dans la séquence
# condition2 pour l'ensemble des successeurs

sequenceFile = open("/home/sonny/Documents/Stage-AlgoMus/app/data/sequences/" + nomFichierSequence, "rt")

sequence = sequenceFile.readline().split(',')
print(sequence)
sequenceFile.close()

conditionsSeq = {}

# Erreur dans le dictionnaire si le fichier fait 2 lignes
# Ne marche qu'avec un fichier d'une ligne
for i in range(0, len(sequence)):
    if sequence[i] not in conditionsSeq:
        conditionsSeq[sequence[i]] = {}
        conditionsSeq[sequence[i]]["n"] = 1
        conditionsSeq[sequence[i]]["s"] = set()
    else:
        conditionsSeq[sequence[i]]["n"] += 1
        conditionsSeq[sequence[i - 1]]["s"].add(sequence[i])



# graphe, sequence, conditionsSeq exploitables
# graphe et conditinosSeq sont les deux variables nécessaires à la coloration

# Adaptation dans conditionsSeq du nombre d'apparition des objets à la taille du graphe
# Ainsi la somme des apparitions des objets est égale au nombre d'arc du graphe

for obj in conditionsSeq:
    conditionsSeq[obj]["n"] *= (nbArcs / len(sequence))

# Problème : obtient-on des meilleurs solutions avec des valeurs flottantes
# ou bien si l'on arrondit à des valeurs entières (tout en gardant égalité au nb arcs)

pprint(conditionsSeq)



# Résolution heuristique du problème de coloration

degreSortant = {}
for noeud in graphe:
    degreSortant[noeud] = len(graphe[noeud])

nCouleurs = {}
for couleur in conditionsSeq:
    nCouleurs[couleur] = conditionsSeq[couleur]["n"]


def max_value(dict):
    """
    Cherche le nom associé à la valeur maximale du tableau
    array : tableau de couple (nom, valeur)
    """

    max = ""
    value = -1

    for cle in dict:
        if dict[cle] > value:
            value = dict[cle]
            max = cle

    return max


coloration = {}
for i in range(len(graphe)):
    tmp1 = max_value(degreSortant)
    tmp2 = max_value(nCouleurs)
    coloration[tmp1] = tmp2
    nCouleurs[tmp2] -= degreSortant[tmp1]
    degreSortant[tmp1] = -1



# Circuit eulérien et création d'une séquence
# On sait qu'un tel circuit existe car on traite des graphes orientés symétriques
# Les valeurs de la séquence sont les couleurs des sommets parcourus

racine = random.choice(list(graphe.keys()))
marquageSommets = set([racine])

antiArborescence = {racine: set()}

# Recherche un arc d'un sommet non-marque vers un sommet marque
def recherche_arc_euler(graphe, marquage):
    for noeud in graphe:
        if noeud not in marquage:
            for successeur in graphe[noeud]:
                if successeur in marquage:
                    return noeud, successeur
    return False


# Construction de l'anti-arborescence
res = recherche_arc_euler(graphe, marquageSommets)
while res:
    antiArborescence[res[0]] = set([res[1]])
    print(marquageSommets)
    marquageSommets.add(res[0])
    res = recherche_arc_euler(graphe, marquageSommets)

# Anti-arborescence par Parcours
def parcours(graphe):

    aTraiter = deque()
    traites = []

    racine = random.choice(list(graphe.keys()))
    aTraiter.append(racine)

    antiArborescence = {racine: set()}

    while aTraiter != deque():
        enCours = aTraiter.popleft() # FIFO : Largeur
        #enCours = aTraiter.pop() # LIFO : profondeur

        if enCours not in traites:
            traites.append(enCours)
            for noeud, voisins in graphe.items():
                if enCours in voisins:
                    if noeud not in antiArborescence:
                        aTraiter.append(noeud)
                        antiArborescence[noeud] = set(enCours)

    pprint(antiArborescence)

pprint(antiArborescence)
parcours(graphe)

# Parcours des arcs en priorité arcs non inclus dans l'anti-arborescence
circuit = [coloration[racine]]
tmp = racine
for i in range(nbArcs):
    succNonMarquesNonUtilises = graphe[tmp] - antiArborescence[tmp]
    if succNonMarquesNonUtilises != set():
        new = random.choice(list(succNonMarquesNonUtilises))
        circuit.append(coloration[new])
        graphe[tmp].remove(new)
    else:
        new = graphe[tmp].pop()
        circuit.append(coloration[new])
    tmp = new

print(circuit)



# Calcul des métriques

# Métrique du respect du nombre d'apparition
sommeN = 0
for couleur in nCouleurs:
    sommeN += abs(nCouleurs[couleur])

# Métrique du respect des succésseurs dans la séquence
sommeS = 0
for i in range(1, len(circuit)):
    if circuit[i] not in conditionsSeq[circuit[i - 1]]["s"]:
        sommeS += 1

print(sommeN)
print(sommeS)



# Passage au plugin Generation MuseScore

circuitFile = open("/home/sonny/Documents/Stage-AlgoMus/app/data/circuitsEuleriens/" + nomFichierGraphe + "-" + nomFichierSequence, "wt")
for i in range(len(circuit) - 1):
    circuitFile.write(circuit[i] + ',')
circuitFile.write(circuit[-1])