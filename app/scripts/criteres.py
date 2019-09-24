def generer(nomMelodie):
    """
    Erreur dans le dictionnaire si le fichier fait 2 lignes
    Ne marche qu'avec un fichier d'une ligne

    :param nomMelodie:
    :return:
    """
    sequenceFile = open(nomMelodie, "rt")
    sequence = sequenceFile.readline().split(',')
    sequenceFile.close()

    proportions = {}
    transitions = {}

    for i in range(0, len(sequence) - 1):
        # Nouvel objet rencontré
        if sequence[i] not in proportions:
            proportions[sequence[i]] = 1
            transitions[sequence[i]] = set()
        else:
            proportions[sequence[i]] += 1
            transitions[sequence[i]].add(sequence[i + 1])

    # Traitement du dernier objet
    if sequence[len(sequence) - 1] not in proportions:
        proportions[sequence[len(sequence) - 1]] = 1
        transitions[sequence[len(sequence) - 1]] = set()
    else:
        proportions[sequence[len(sequence) - 1]] += 1

    # Proportions entre 0 et 1
    for objet in proportions.keys():
        proportions[objet] = proportions[objet] / len(sequence)

    return proportions, transitions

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
