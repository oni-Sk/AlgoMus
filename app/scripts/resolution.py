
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

def heuristiqueProportion(graphe, proportions):
    """
    Algorithme : Tant que tous les sommets ne sont pas étiquetés
    1. Choisir le sommet non étiqueté de plus haut degré sortant
    2. Choisir l'objet de plus grand écart
    3. Étiqueter le sommet avec l'objet
    4. Mettre à jour l'écart

    :return:
    """

    degreSortant = {}
    for noeud in graphe.listeSommets():
        degreSortant[noeud] = len(graphe.suiv[noeud])

    ecartProportions = {}
    for objet in proportions:
        ecartProportions[objet] = proportions[objet]

    etiquetage = {}
    for i in range(graphe.nbSommets):
        tmp1 = max_value(degreSortant)
        tmp2 = max_value(ecartProportions)
        etiquetage[tmp1] = tmp2
        ecartProportions[tmp2] -= (degreSortant[tmp1] / graphe.nbArcs)
        degreSortant[tmp1] = -1

    return etiquetage, ecartProportions

def descente1(graphe, etiquetage, transitions, c2):
    """
    Solution initiale : fournie par l'heuristique (Bonne pour les proportions)
    Voisinage : permutation d'étiquettes de deux sommets de même degré sortant
    Critère Proportion : constant
    Critère Transition : amélioration par une méthode de descente

    SWAP symétrique : à optimiser
    :return:
    """
    modif = True
    while modif:

        best = 0
        modif = False

        for s1 in graphe.listeSommets():
            for s2 in graphe.listeSommets():

                # Permutation d'étiquettes sur sommets de même degré sortant
                if len(graphe.suiv[s1]) == len(graphe.suiv[s2]):

                    arcsImpactes = graphe.ensembleArcsIncidents(s1).\
                        union(graphe.ensembleArcsIncidents(s2))

                    # Permutation des étiquettes
                    etiquetageTmp = etiquetage.copy()
                    etiquetageTmp[s1], etiquetageTmp[s2] = etiquetageTmp[s2], etiquetageTmp[s1]

                    # Calcul c2 après permutation
                    c2_ancien, c2_nouveau = 0, 0
                    for arc in arcsImpactes:
                        if etiquetage[arc[1]] not in transitions[etiquetage[arc[0]]]:
                            c2_ancien += 1

                        if etiquetageTmp[arc[1]] not in transitions[etiquetageTmp[arc[0]]]:
                            c2_nouveau += 1

                    # On conserve la solution qui réduit le plus le nombre de transitions "illégales"
                    if c2_nouveau - c2_ancien < best:
                        best = c2_nouveau - c2_ancien
                        s1Best, s2Best = s1, s2
                        modif = True

        # On est pas dans un optimum local, on bascule vers la meilleure solution
        if modif:
            etiquetage[s1Best], etiquetage[s2Best] = etiquetage[s2Best], etiquetage[s1Best]
            c2 += best

    return c2

def descente2_iteration(graphe, etiquetage, c1, c2, seuil, ecartProportions, transitions):
    """
    Descente avec amélioration du critère Transition
    Le critère Proportion ne descend pas sous la valeur seuil

    :return:
    """
    modif = True
    while modif:

        best = 0
        modif = False

        for s1 in graphe.listeSommets():
            for s2 in graphe.listeSommets():

                arcsImpactes = graphe.ensembleArcsIncidents(s1). \
                    union(graphe.ensembleArcsIncidents(s2))

                # Permutation des étiquettes
                etiquetageTmp = etiquetage.copy()
                etiquetageTmp[s1], etiquetageTmp[s2] = etiquetageTmp[s2], etiquetageTmp[s1]

                # Calcul c1 après permutation
                # si d-(s1) != d-(s2) alors les étiquettes de s1 et s2 vont gagner et perdre dans les ecarts de proportion
                prop = (len(graphe.suiv[s1]) - len(graphe.suiv[s2])) / graphe.nbArcs

                ecartPropS1 = ecartProportions[etiquetage[s1]] - prop
                ecartPropS2 = ecartProportions[etiquetage[s2]] + prop

                c1_nouveau = c1
                c1_nouveau += abs(ecartPropS1) - abs(ecartProportions[etiquetage[s1]])
                c1_nouveau += abs(ecartPropS2) - abs(ecartProportions[etiquetage[s2]])

                # Calcul c2 après permutation
                c2_ancien, c2_nouveau = 0, 0
                for arc in arcsImpactes:
                    if etiquetage[arc[1]] not in transitions[etiquetage[arc[0]]]:
                        c2_ancien += 1

                    if etiquetageTmp[arc[1]] not in transitions[etiquetageTmp[arc[0]]]:
                        c2_nouveau += 1

                if c1_nouveau <= seuil and c2_nouveau - c2_ancien < best:
                    best = c2_nouveau - c2_ancien
                    s1Best, s2Best = s1, s2
                    c1_best = c1_nouveau
                    modif = True

        if modif:
            etiquetage[s1Best], etiquetage[s2Best] = etiquetage[s2Best], etiquetage[s1Best]

            prop = (len(graphe.suiv[s1]) - len(graphe.suiv[s2])) / graphe.nbArcs
            ecartProportions[etiquetage[s1Best]] -= prop
            ecartProportions[etiquetage[s2Best]] += prop

            c1 = c1_best
            c2 += best

    return c1, c2

def descente2(nbEtapes, graphe, etiquetage, c1, c2, ecartProportions, transitions):
    """
    Solution initiale : fournie par descente1 (approx pareto optimale et bonne pour Proportion
    Voisinage : permutation d'étiquettes de deux sommets
    Critère Proportion : dégradation limitée par un seuil
    Critère Transition : amélioration par une méthode de descente

    Algorithme itératif :
        Proportion compris entre [0, 1]
        On divise l'intervalle en nbEtapes intervalles de même taille
        Le seuil de dégradation à l'itération i est la borne sup de l'intervalle i

    :return:
    """

    # On dégrade c1 => on saute les intervalles plus petits que c1
    init = 1
    seuil = 1 / nbEtapes

    while c1 >= init * seuil:
        init += 1

    # une itération = approximation d'une solution de la frontière
    frontiere = [(c1, c2)]

    for i in range(init, nbEtapes + 1):

        c1, c2 = descente2_iteration(graphe, etiquetage, c1, c2, i * seuil, ecartProportions, transitions)
        frontiere.append((c1, c2))
        print(str(c1)[0:5] + "\t" + str(c2 / graphe.nbArcs)[0:5])

    return frontiere
