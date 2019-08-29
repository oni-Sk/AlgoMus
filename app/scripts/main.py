from pprint import pprint
from collections import deque
import random

# Lecture d'un fichier "graphe"
# Stockage dans un dictionnaire

nomFichierGraphe = "OnOff50"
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

    return max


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

                colTmp = coloration.copy()
                colTmp[s1], colTmp[s2] = colTmp[s2], colTmp[s1]
                for arc in ens:
                    if coloration[arc[1]] not in conditionsSeq[coloration[arc[0]]]["s"]:
                        sommeSancien += 1

                    if colTmp[arc[1]] not in conditionsSeq[colTmp[arc[0]]]["s"]:
                        sommeSnouveau += 1

                if sommeSnouveau - sommeSancien < best:
                    best = sommeSnouveau - sommeSancien
                    s1Best = s1
                    s2Best = s2
                    modif = True

    if modif:
        coloration[s1Best], coloration[s2Best] = coloration[s2Best], coloration[s1Best]
        sommeS += best
        print(sommeS)

# Bicritère : c1 = sommeN on recalcule c2 avec un voisinnage
# Sur les graphes irréguliers on va pouvoir autoriser une dégradation de c1, epsilon
# Le but est d'approcher le nouveau c2 en fonction du nouveau c1

c1 = sommeN
epsilon = 0.01

for x in range(1, 50):
    modif = True
    degradationC1 = x * epsilon * sommeN
    print(str(degradationC1) + "\t" + str(sommeN + x * epsilon * sommeN) + "\t" + str(c1) + "\t" + str(sommeS))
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
                #coloration[s1] perp prop en proportion pour le critère 1 car il aura moins d'arcs sortants
                #coloration[s2] gagne prop

                    c1_tmp += abs(nCouleurs[coloration[s1]] + prop) - abs(nCouleurs[coloration[s1]])
                    c1_tmp += abs(nCouleurs[coloration[s2]] - prop) - abs(nCouleurs[coloration[s2]])
                else:
                    c1_tmp += abs(nCouleurs[coloration[s2]] + prop) - abs(nCouleurs[coloration[s2]])
                    c1_tmp += abs(nCouleurs[coloration[s1]] - prop) - abs(nCouleurs[coloration[s1]])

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
            print("Here", c1, c1_new)
            coloration[s1Best], coloration[s2Best] = coloration[s2Best], coloration[s1Best]
            degradationC1 -= c1_new - c1

            prop = abs(len(graphe[s1Best]) - len(graphe[s2Best])) / nbArcs
            if len(graphe[s1Best]) > len(graphe[s2Best]):
                nCouleurs[coloration[s1Best]] -= prop
                nCouleurs[coloration[s2Best]] += prop
            else:
                nCouleurs[coloration[s2Best]] -= prop
                nCouleurs[coloration[s1Best]] += prop

            c1 = c1_new
            sommeS += best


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
    marquageSommets.add(res[0])
    res = recherche_arc_euler(graphe, marquageSommets)

# Anti-arborescence par Parcours, non utilisé, bug, on utilise le code au-dessus
def parcours(graphe):
    """
    À corriger

    :param graphe:
    :return:
    """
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


# Passage au plugin Generation MuseScore

circuitFile = open("/home/sonny/Documents/Stage-AlgoMus/app/data/circuitsEuleriens/" + nomFichierGraphe + "-" + nomFichierSequence, "wt")
for i in range(len(circuit) - 1):
    circuitFile.write(circuit[i] + ',')
circuitFile.write(circuit[-1])