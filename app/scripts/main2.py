from pprint import pprint
from collections import deque
import random

# Lecture d'un fichier "graphe"
# Stockage dans un dictionnaire

nomFichierGraphe = "Chemin44"
nomFichierSequence = "AuClairdelaLune"
grapheFile = open("/home/sonny/Documents/Stage-AlgoMus/app/data/graphes/" + nomFichierGraphe, "rt")

nbSommets = int(grapheFile.readline())
nbArcs = int(grapheFile.readline())

graphe = {}
graphePrec = {}

for ligne in grapheFile.read().splitlines():
    # fichier format ligne : idSommet, nbSuccesseurs, idSucc1, idSucc2, ...
    tmp = ligne.split()
    graphe[tmp[0]] = set()
    for i in range(2, 2 + int(tmp[1])):
        graphe[tmp[0]].add(tmp[i])
        if tmp[i] not in graphePrec:
            graphePrec[tmp[i]] = set()
        graphePrec[tmp[i]].add(tmp[0])

grapheFile.close()

# Lecture d'un fichier "séquence"
# Stockage dans une liste
# Construction de ConditionsSeq dictionnaire dont les clés sont les objets de la séquence
# Pour chaque objet (clé) un deuxième dictionnaire
# condition1 pour le nombre d'appartition des objets dans la séquence
# condition2 pour l'ensemble des successeurs

sequenceFile = open("/home/sonny/Documents/Stage-AlgoMus/app/data/sequences/" + nomFichierSequence, "rt")

sequence = sequenceFile.readline().split(',')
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

    maxs = []
    for cle in dict:
        if dict[cle] == value:
            maxs.append(cle)

    return random.choice(maxs)


pprint(conditionsSeq)

coloration = {}
degTmp = degreSortant.copy()
for i in range(len(graphe)):
    tmp1 = max_value(degTmp)
    tmp2 = max_value(nCouleurs)
    coloration[tmp1] = tmp2
    nCouleurs[tmp2] -= degTmp[tmp1]
    degTmp[tmp1] = -1

# Calcul des métriques
# Métrique du respect du nombre d'apparition
sommeN = 0
for couleur in nCouleurs:
    sommeN += abs(nCouleurs[couleur])

# Métrique du respect des successeurs dans la séquence
sommeS = 0

for sommet in graphe:
    for successeur in graphe[sommet]:
        if coloration[successeur] not in conditionsSeq[coloration[sommet]]["s"]:
            sommeS += 1

print(sommeN)
print(sommeS)

cheminFile = open(
    "/home/sonny/Documents/Stage-AlgoMus/app/data/chemins/" + nomFichierSequence + "-c1",
    "wt")
for i in range(len(sequence) - 1):
    cheminFile.write(coloration[str(i)] + ',')
cheminFile.write(coloration[str(len(sequence) - 1)])

#Test avec les chemins pour régler un petit bug
graphePrec["0"] = list()

# Méthode de voisinage
# coloration : dict sommet -> couleur (element musical)
# degreSortant : dict sommet -> degre sortant

# On swap éléments de même degré et on vérifie la 2e métrique
# Parcours de tous les couples de sommets
# Swap symétrique donc prendre que la moitié : à implem
modif = True
while modif:
    best = 0
    modif = False
    for s1 in graphe:
        for s2 in graphe[s1]:

            # On construit l'ensemble des arcs impactés par l'échange
            # Successeurs et prédécesseurs des deux sommets
            if len(graphe[s1]) == len(graphe[s2]):
                ens = set()
                for i in graphe[s1]:
                    ens.add((s1, i))

                for i in graphePrec[s1]:
                    ens.add((i, s1))

                for i in graphe[s2]:
                    ens.add((s2,i))

                for i in graphePrec[s2]:
                    ens.add((i, s2))

                sommeSancien = 0
                sommeSnouveau = 0


                #On compte combien d'arcs sont violés avant et après
                colTmp = coloration.copy()
                colTmp[s1], colTmp[s2] = colTmp[s2], colTmp[s1]
                for arc in ens:
                    if coloration[arc[1]] not in conditionsSeq[coloration[arc[0]]]["s"]:
                        sommeSancien += 1

                    if colTmp[arc[1]] not in conditionsSeq[colTmp[arc[0]]]["s"]:
                        sommeSnouveau += 1

                #On garde la solution qui en viole le moins
                if sommeSnouveau - sommeSancien < best:
                    best = sommeSnouveau - sommeSancien
                    s1Best = s1
                    s2Best = s2
                    modif = True

    # On fait le SWAP pour le couple de sommets qui minimise le critère 2
    if modif:
        coloration[s1Best], coloration[s2Best] = coloration[s2Best], coloration[s1Best]
        sommeS += best
        print(sommeS)


cheminFile = open(
    "/home/sonny/Documents/Stage-AlgoMus/app/data/chemins/" + nomFichierSequence + "-c1c2",
    "wt")
for i in range(len(sequence) - 1):
    cheminFile.write(coloration[str(i)] + ',')
cheminFile.write(coloration[str(len(sequence) - 1)])



# Bicritère : c1 = sommeN on recalcule c2 avec un voisinnage
# Sur les graphes irréguliers on va pouvoir autoriser une dégradation de c1, epsilon
# Le but est d'approcher le nouveau c2 en fonction du nouveau c1

c1 = sommeN
epsilon = 0.1



for x in range(1, 100):
    print(str(sommeN + x * epsilon * sommeN) + "\t" + str(c1) + "\t" + str(sommeS))
    modif = True
    degradationC1 = x * epsilon * sommeN
    while modif:
        best = 0
        modif = False
        for s1 in graphe:
            for s2 in graphe[s1]:

            # Echange s1, s2, calcul si améliore les critères

                #Arcs impactés par un potentiel SWAP
                ens = set()
                for i in graphe[s1]:
                    ens.add((s1, i))

                for i in graphePrec[s1]:
                    ens.add((i, s1))

                for i in graphe[s2]:
                    ens.add((s2,i))

                for i in graphePrec[s2]:
                    ens.add((i, s2))

                c1_tmp = c1
                prop = abs(len(graphe[s1]) - len(graphe[s2])) / nbArcs
                if len(graphe[s1]) > len(graphe[s2]):
                #coloration[s1] gagne prop en proportion pour le critère 1
                #coloration[s2] perd prop
                    c1_tmp += abs(nCouleurs[coloration[s1]] - prop) - abs(nCouleurs[coloration[s1]])
                    c1_tmp += abs(nCouleurs[coloration[s2]] + prop) - abs(nCouleurs[coloration[s2]])
                elif len(graphe[s1]) < len(graphe[s2]):
                    c1_tmp += abs(nCouleurs[coloration[s2]] - prop) - abs(nCouleurs[coloration[s2]])
                    c1_tmp += abs(nCouleurs[coloration[s1]] + prop) - abs(nCouleurs[coloration[s1]])

                sommeSancien = 0
                sommeSnouveau = 0

                colTmp = coloration.copy()
                colTmp[s1], colTmp[s2] = colTmp[s2], colTmp[s1]
                for arc in ens:
                    if coloration[arc[1]] not in conditionsSeq[coloration[arc[0]]]["s"]:
                        sommeSancien += 1

                    if colTmp[arc[1]] not in conditionsSeq[colTmp[arc[0]]]["s"]:
                        sommeSnouveau += 1

                if c1_tmp - c1 < degradationC1 and sommeSnouveau - sommeSancien < best:
                    best = sommeSnouveau - sommeSancien
                    c1_new = c1_tmp
                    s1Best = s1
                    s2Best = s2
                    modif = True

        if modif:
            coloration[s1Best], coloration[s2Best] = coloration[s2Best], coloration[s1Best]
            degradationC1 -= c1_new - c1

            prop = abs(len(graphe[s1Best]) - len(graphe[s2Best])) / nbArcs
            if len(graphe[s1Best]) > len(graphe[s2Best]):
                nCouleurs[coloration[s1Best]] -= prop
                nCouleurs[coloration[s2Best]] += prop
            else:
                nCouleurs[coloration[s2]] -= prop
                nCouleurs[coloration[s1]] += prop

            c1 = c1_new
            sommeS += best

cheminFile = open(
    "/home/sonny/Documents/Stage-AlgoMus/app/data/chemins/" + nomFichierSequence + "-epsi",
    "wt")
for i in range(len(sequence) - 1):
    cheminFile.write(coloration[str(i)] + ',')
cheminFile.write(coloration[str(len(sequence) - 1)])