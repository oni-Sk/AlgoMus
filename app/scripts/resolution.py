import random

def max_value(dict):
    """
    Cherche le nom associé à la valeur maximale du tableau
    array : tableau de couple (nom, valeur)
    """

    max = list()
    value = -1

    for cle in dict:
        if dict[cle] > value:
            value = dict[cle]
            max = [cle]
        elif dict[cle] == value:
            max.append(cle)

    return random.choice(max)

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
    for sommet in graphe.listeSommets():
        degreSortant[sommet] = len(graphe.suiv[sommet])

    ecartProportions = proportions.copy()

    etiquetage = {}
    for i in range(graphe.nbSommets):

        sommet_tmp = max_value(degreSortant)
        etiq_tmp = max_value(ecartProportions)

        etiquetage[sommet_tmp] = etiq_tmp
        ecartProportions[etiq_tmp] -= (degreSortant[sommet_tmp] / graphe.nbArcs)
        degreSortant[sommet_tmp] = -1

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

def descente2_swap(graphe, etiquetage, c1, c2, seuil, ecartProportions, transitions):
    """
    Descente avec amélioration du critère Transition
    Le critère Proportion ne descend pas sous la valeur seuil

    Voisinage : permutation d'étiquettes de deux sommets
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
                # prop > 0 => moins de etiq(s1) dans graphe apres le swap
                # => ecartProp(etiq(s1)) augmente de prop
                prop = (len(graphe.suiv[s1]) - len(graphe.suiv[s2])) / graphe.nbArcs

                ecartPropS1 = ecartProportions[etiquetage[s1]] + prop
                ecartPropS2 = ecartProportions[etiquetage[s2]] - prop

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
            prop = (len(graphe.suiv[s1Best]) - len(graphe.suiv[s2Best])) / graphe.nbArcs
            ecartProportions[etiquetage[s1Best]] += prop
            ecartProportions[etiquetage[s2Best]] -= prop

            etiquetage[s1Best], etiquetage[s2Best] = etiquetage[s2Best], etiquetage[s1Best]

            c1 = c1_best
            c2 += best

    return c1, c2

def descente2_proj(graphe, etiquetage, c1, c2, seuil, ecartProportions, transitions):
    """
    Descente avec amélioration du critère Transition
    Le critère Proportion ne descend pas sous la valeur seuil

    Voisinage : Un sommet projette une étiquette parmi "transitions" sur un des ses successeurs.
    :return:
    """
    modif = True
    while modif:

        best = 0
        modif = False

        # Changement de l'étiquette de "suivant" en fonction des transitions de l'étiquette de "sommet"
        for sommet in graphe.listeSommets():
            for suivant in graphe.suiv[sommet]:
                for nouvel_etiq_suivant in transitions[etiquetage[sommet]]:

                    arcsImpactes = graphe.ensembleArcsIncidents(suivant)

                    # Changement de l'étiquette
                    etiquetageTmp = etiquetage.copy()
                    etiquetageTmp[suivant] = nouvel_etiq_suivant

                    # Calcul des nouvelles proportions en degré sortant
                    prop = len(graphe.suiv[suivant]) / graphe.nbArcs

                    # ecartProp = propMelodie - propGraphe pour chaque etiquette
                    # si on retire proportion prop dans le graphe d'une etiquette
                    # alors l'ecart prop augmente
                    ecartPropApres1 = ecartProportions[etiquetage[suivant]] + prop
                    ecartPropApres2 = ecartProportions[nouvel_etiq_suivant] - prop

                    c1_nouveau = c1
                    c1_nouveau += abs(ecartPropApres1) - abs(ecartProportions[etiquetage[suivant]])
                    c1_nouveau += abs(ecartPropApres2) - abs(ecartProportions[nouvel_etiq_suivant])

                    # Calcul c2 après permutation
                    c2_ancien, c2_nouveau = 0, 0
                    for arc in arcsImpactes:
                        if etiquetage[arc[1]] not in transitions[etiquetage[arc[0]]]:
                            c2_ancien += 1

                        if etiquetageTmp[arc[1]] not in transitions[etiquetageTmp[arc[0]]]:
                            c2_nouveau += 1

                    if c1_nouveau <= seuil and c2_nouveau - c2_ancien < best:
                        best = c2_nouveau - c2_ancien
                        suivant_best, etiquetage_best = suivant, nouvel_etiq_suivant
                        c1_best = c1_nouveau
                        modif = True

        if modif:
            prop = len(graphe.suiv[suivant_best]) / graphe.nbArcs

            etiquetage_ancien = etiquetage[suivant_best]
            etiquetage[suivant_best] = etiquetage_best

            ecartProportions[etiquetage_ancien] += prop
            ecartProportions[etiquetage_best] -= prop

            c1 = c1_best
            c2 += best

    return c1, c2

def metriques(graphe, etiquetage, proportions, transitions):
    """

    :return:
    """
    ecartProportions = proportions.copy()

    c1 = 0
    for sommet in graphe.listeSommets():
        ecartProportions[etiquetage[sommet]] -= (len(graphe.suiv[sommet]) / graphe.nbArcs)

    for objet in ecartProportions:
        c1 += abs(ecartProportions[objet])

    # Métrique du respect des successeurs dans la séquence
    c2 = 0

    for sommet in graphe.listeSommets():
        for successeur in graphe.suiv[sommet]:
            if etiquetage[successeur] not in transitions[etiquetage[sommet]]:
                c2 += 1

    return c1, c2

def descente2(nbEtapes, graphe, proportions, transitions):
    """
    Solution initiale : fournie par descente1 (approx pareto optimale et bonne pour Proportion
    Critère Proportion : dégradation limitée par un seuil
    Critère Transition : amélioration par une méthode de descente

    Algorithme itératif :
        Proportion compris entre [0, 1]
        On divise l'intervalle en nbEtapes intervalles de même taille
        Le seuil de dégradation à l'itération i est la borne sup de l'intervalle i

    :return:
    """
    # Première solution de la frontière (bonne pour proportion mauvaise pour transition)
    etiquetage, ecart_proportions = heuristiqueProportion(graphe, proportions)
    c1, c2 = metriques(graphe, etiquetage, proportions, transitions)
    c2 = descente1(graphe, etiquetage, transitions, c2)

    # Suite de la frontière
    # On dégrade c1 => on saute les intervalles plus petits que c1
    init = 1
    seuil = 1 / nbEtapes

    while c1 >= init * seuil:
        init += 1

    # une itération = approximation d'une solution de la frontière
    frontiere = [(c1, c2)]

    etiquetages = list()
    etiquetages.append(etiquetage.copy())

    for i in range(init, nbEtapes + 1):
        c1_0, c2_0 = c1, c2

        #c1, c2 = descente2_swap(graphe, etiquetage, c1, c2, i * seuil, ecart_proportions, transitions)
        c1, c2 = descente2_proj(graphe, etiquetage, c1, c2, i * seuil, ecart_proportions, transitions)

        if c1 != c1_0 or c2 != c2_0:
            frontiere.append((c1, c2))
            etiquetages.append(etiquetage.copy())

    return frontiere, etiquetages
