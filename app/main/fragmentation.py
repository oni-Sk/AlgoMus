import music21
import matplotlib.pyplot as plt
import numpy as np
import math

import ioMelodie

from pprint import pprint

# Refaire avec abscisses, ordonnées absolus "hline et vline"
def plot_subsequence(x, y):

    plt.axhline(y[0], xmin=0, xmax=(x[0] / x[-1]))

    for i in range(1, len(x1)):

        plt.axhline(y[i], xmin=x[i - 1], xmax=x[i])
        #plt.axvline(x[i - 1], ymin=y[i - 1], ymax=y[i])

    plt.show()


# Refaire avec abscisses, ordonnées absolus "hline et vline"
def plot_2_subsequences(x1, y1, x2, y2):

    color1, color2 = 'b', 'r'

    plt.axhline(y1[0], xmin=0, xmax=x1[0], color=color1)
    for i in range(1, len(x1)):
        plt.axhline(y1[i], xmin=x1[i - 1], xmax=x1[i], color=color1)
        #plt.axvline(x1[i - 1], ymin=y1[i - 1], ymax=y1[i], color=color1)

    plt.axhline(y2[0], xmin=0, xmax=x2[0], color=color2)
    for i in range(1, len(x2)):
        plt.axhline(y2[i], xmin=x2[i - 1], xmax=x2[i], color=color2)
        #plt.axvline(x2[i - 1], ymin=y2[i - 1], ymax=y2[i], color=color2)

    plt.show()


def norm(durees, duree_tot):

    return [di / duree_tot for di in durees]


def interpolation_silence(hauteurs, i, taille):

    if i == 0:
        #Silence au début du bloc
        return hauteurs[1]
    elif i == taille - 1:
        #Silence à la fin du bloc
        return hauteurs[-2]
    else:
        #Silence entre deux notes
        return (hauteurs[i - 1] + hauteurs[i + 1]) / 2


def weighted_median(diffs, weights):
    """
    lower weighted median
    """

    diffs_np, weights_np = np.array(diffs), np.array(weights)

    ind_sorted = np.argsort(diffs_np)
    sorted_data = diffs_np[ind_sorted]
    sorted_weights = weights_np[ind_sorted]

    cumul_sw = np.cumsum(sorted_weights)

    return sorted_data[min(np.searchsorted(cumul_sw, 0.5, 'left'),
                           np.searchsorted(cumul_sw, 0.5, 'right'))]


def distance_L1(hauteurs1, durees1, hauteurs2, durees2):
    """
    Avec interpolation des silence
    hsplit, hauteurs après découpage des rectangles
    i_silences indice des silences dans h_split
    """
    i1, i2, i_split = 0, 0, 0
    diffs, poids = list(), list()

    h_split1, h_split2 = list(), list()
    i_silences1, i_silences2 = list(), list()
    ajustement_pre1, ajustement_post1 = dict(), dict()
    ajustement_pre2, ajustement_post2 = dict(), dict()

    taille1, taille2 = len(hauteurs1), len(hauteurs2)
    avancement_1, avancement_2 = 0, 0

    while i1 < taille1 and i2 < taille2:

        #Calcul différence des hauteurs
        h_split1.append(hauteurs1[i1])
        h_split2.append(hauteurs2[i2])

        #Si silence on interpole
        if hauteurs1[i1] == 0:
            h_split1[i_split] = interpolation_silence(hauteurs1, i1, taille1)
            i_silences1.append(i_split)
            if i1 != 0 and i1 != (len(hauteurs1) - 1):
                ajustement_pre1[i_split] = hauteurs1[i1 - 1]
                ajustement_post1[i_split] = hauteurs1[i1 + 1]
        if hauteurs2[i2] == 0:
            h_split2[i_split] = interpolation_silence(hauteurs2, i2, taille2)
            i_silences2.append(i_split)
            if i2 != 0 and i2 != (len(hauteurs2) - 1):
                ajustement_pre2[i_split] = hauteurs2[i2 - 1]
                ajustement_post2[i_split] = hauteurs2[i2 + 1]

        diffs.append(h_split1[i_split] - h_split2[i_split])

        #Calcul combien de temps la différence de hauteurs se poursuit
        if durees1[i1] - avancement_1 < durees2[i2] - avancement_2:
            poids.append(durees1[i1] - avancement_1)
            avancement_2 += durees1[i1] - avancement_1
            avancement_1 = 0
            i1 += 1
        elif durees1[i1] - avancement_1 > durees2[i2] - avancement_2:
            poids.append(durees2[i2] - avancement_2)
            avancement_1 += durees2[i2] - avancement_2
            avancement_2 = 0
            i2 += 1
        else: #durees
            poids.append(durees1[i1] - avancement_1)
            avancement_1, avancement_2 = 0, 0
            i1 += 1
            i2 += 1

        i_split += 1

    #Calcul de la transposition optimale
    transpo = weighted_median(diffs, poids)

    #Ajustement des silences et calcul de la somme des aires des rectangles
    res = abs(h_split1[0] - (h_split2[0] + transpo)) * poids[0] +\
          abs(h_split1[-1] - (h_split2[-1] + transpo)) * poids[-1]

    if 0 in i_silences1: i_silences1.remove(0)
    if len(h_split1) - 1 in i_silences1: i_silences1.remove(len(h_split1) - 1)
    if 0 in i_silences2: i_silences2.remove(0)
    if len(h_split2) - 1 in i_silences2: i_silences2.remove(len(h_split2) - 1)

    is1, is2 = 0, 0
    for i in range(1, len(h_split1) - 1):

        if i == i_silences1[is1] and i == i_silences2[is2]:

            res += poids[i] * \
                   min(abs(ajustement_pre1[i] - (ajustement_pre2[i] + transpo)),
                       abs(ajustement_post1[i] - (ajustement_post2[i] + transpo)),
                       abs(ajustement_pre1[i] - (ajustement_post2[i] + transpo)),
                       abs(ajustement_post1[i] - (ajustement_pre2[i] + transpo)))
            if is1 < len(i_silences1) - 1: is1 += 1
            if is2 < len(i_silences2) - 1: is2 += 1

        elif i == i_silences1[is1] and i != i_silences2[is2]:

            res += poids[i] *\
                   min(abs(ajustement_pre1[i] - (h_split2[i] + transpo)),
                       abs(ajustement_post1[i] - (h_split2[i] + transpo)))
            if is1 < len(i_silences1) - 1: is1 += 1

        elif i != i_silences1[is1] and i == i_silences2[is2]:

            res += poids[i] *\
                   min(abs(h_split1[i] - (ajustement_pre2[i] + transpo)),
                       abs(h_split1[i] - (ajustement_post2[i] + transpo)))
            if is2 < len(i_silences2) - 1: is2 += 1
        else:
            res += abs(h_split1[i] - (h_split2[i] + transpo)) * poids[i]

    return res


def distance_L2(hauteurs1, durees1, hauteurs2, durees2):
    """
    Avec interpolation des silence
    hsplit, hauteurs après découpage des rectangles
    i_silences indice des silences dans h_split
    """
    i1, i2, i_split = 0, 0, 0
    diffs, poids = list(), list()

    h_split1, h_split2 = list(), list()
    i_silences1, i_silences2 = list(), list()
    ajustement_pre1, ajustement_post1 = dict(), dict()
    ajustement_pre2, ajustement_post2 = dict(), dict()

    taille1, taille2 = len(hauteurs1), len(hauteurs2)
    avancement_1, avancement_2 = 0, 0

    while i1 < taille1 and i2 < taille2:

        #Calcul différence des hauteurs
        h_split1.append(hauteurs1[i1])
        h_split2.append(hauteurs2[i2])

        #Si silence on interpole
        if hauteurs1[i1] == 0:
            h_split1[i_split] = interpolation_silence(hauteurs1, i1, taille1)
            i_silences1.append(i_split)
            if i1 != 0 and i1 != (len(hauteurs1) - 1):
                ajustement_pre1[i_split] = hauteurs1[i1 - 1]
                ajustement_post1[i_split] = hauteurs1[i1 + 1]
        if hauteurs2[i2] == 0:
            h_split2[i_split] = interpolation_silence(hauteurs2, i2, taille2)
            i_silences2.append(i_split)
            if i2 != 0 and i2 != (len(hauteurs2) - 1):
                ajustement_pre2[i_split] = hauteurs2[i2 - 1]
                ajustement_post2[i_split] = hauteurs2[i2 + 1]

        diffs.append(h_split1[i_split] - h_split2[i_split])

        #Calcul combien de temps la différence de hauteurs se poursuit
        if durees1[i1] - avancement_1 < durees2[i2] - avancement_2:
            poids.append(durees1[i1] - avancement_1)
            avancement_2 += durees1[i1] - avancement_1
            avancement_1 = 0
            i1 += 1
        elif durees1[i1] - avancement_1 > durees2[i2] - avancement_2:
            poids.append(durees2[i2] - avancement_2)
            avancement_1 += durees2[i2] - avancement_2
            avancement_2 = 0
            i2 += 1
        else: #durees
            poids.append(durees1[i1] - avancement_1)
            avancement_1, avancement_2 = 0, 0
            i1 += 1
            i2 += 1

        i_split += 1

    #Calcul de la transposition optimale
    transpo = 0
    for i in range(len(diffs)):
        transpo += poids[i] * diffs[i]

    #Ajustement des silences et calcul de la somme des aires des rectangles
    res = (abs(h_split1[0] - (h_split2[0] + transpo)) ** 2) * poids[0] +\
          (abs(h_split1[-1] - (h_split2[-1] + transpo)) ** 2) * poids[-1]

    if 0 in i_silences1: i_silences1.remove(0)
    if len(h_split1) - 1 in i_silences1: i_silences1.remove(len(h_split1) - 1)
    if 0 in i_silences2: i_silences2.remove(0)
    if len(h_split2) - 1 in i_silences2: i_silences2.remove(len(h_split2) - 1)

    is1, is2 = 0, 0
    for i in range(1, len(h_split1) - 1):

        if i == i_silences1[is1] and i == i_silences2[is2]:

            res += poids[i] * \
                   (min(abs(ajustement_pre1[i] - (ajustement_pre2[i] + transpo)),
                       abs(ajustement_post1[i] - (ajustement_post2[i] + transpo)),
                       abs(ajustement_pre1[i] - (ajustement_post2[i] + transpo)),
                       abs(ajustement_post1[i] - (ajustement_pre2[i] + transpo))) ** 2)
            if is1 < len(i_silences1) - 1: is1 += 1
            if is2 < len(i_silences2) - 1: is2 += 1

        elif i == i_silences1[is1] and i != i_silences2[is2]:

            res += poids[i] * \
                   (min(abs(ajustement_pre1[i] - (h_split2[i] + transpo)),
                       abs(ajustement_post1[i] - (h_split2[i] + transpo))) ** 2)
            if is1 < len(i_silences1) - 1: is1 += 1

        elif i != i_silences1[is1] and i == i_silences2[is2]:

            res += poids[i] * \
                   (min(abs(h_split1[i] - (ajustement_pre2[i] + transpo)),
                       abs(h_split1[i] - (ajustement_post2[i] + transpo))) ** 2)
            if is2 < len(i_silences2) - 1: is2 += 1
        else:
            res += (abs(h_split1[i] - (h_split2[i] + transpo)) ** 2) * poids[i]

    return math.sqrt(res)


def matrice_area(seq, frag):
    """
    A refaire, sequence_function à transformer en sequence_slicing

    frag contient obligatoirement 0 et |seq|
    ensuite il contient un élément en plus par point de coupe
    on coupe juste avant l'objet indicé par la valeur de frag

      seq =   s0 s1 s2 s3 s4 s5 s6
             |        |     |     |
      frag=  0        3     5     7
    """

    matrice = np.zeros([len(frag) - 1, len(frag) - 1])

    for i in range(1, len(frag)):

        x1, y1 = sequence_function(seq, frag[i - 1], frag[i])

        for j in range(i + 1, len(frag)):

            x2, y2 = sequence_function(seq, frag[j - 1], frag[j])
            diffs, weights = diff_of_seq_functions(x1, y1, x2, y2)
            y2_opt = pitch_transposition(y2, weighted_median(diffs, weights))
            diffs_opt, weights = diff_of_seq_functions(x1, y1, x2, y2_opt)

            area = area_seq_functions(diffs_opt, weights)
            matrice[i - 1][j - 1] = area
            matrice[j - 1][i - 1] = area

    pprint(matrice)
    return matrice

def main_1():

    melodie = music21.converter.parse("/home/sonny/Documents/Stage-AlgoMus/app/data/input/Au_clair_de_la_lune.mxl")
    sequence = melodie.parts[0].recurse().notes

    matrice_area(sequence, [0, 11, 22, 33, len(sequence)])

    x1, y1 = sequence_function(sequence, 0, 11)
    x2, y2 = sequence_function(sequence, 22, 33)

    diffs, weights = diff_of_seq_functions(x1, y1, x2, y2)
    y2_min = pitch_transposition(y2, weighted_median(diffs, weights))

    diffs_min, weights = diff_of_seq_functions(x1, y1, x2, y2_min)
    print(area_seq_functions(diffs, weights), area_seq_functions(diffs_min, weights))

    plot_2_subsequences(x1, y1, x2, y2)
    plot_2_subsequences(x1, y1, x2, y2_min)

if __name__ == '__main__':

    melodie = music21.converter.parse("/home/user/Bureau/Stage-AlgoMus/app/data/input/Au_clair_silences.mxl")
    hauteurs, durees, duree_tot = ioMelodie.sequence_notes_and_rests(melodie, 0)


    print(distance_L1(hauteurs[0:10], norm(durees[0:10], 16),
                      hauteurs[10:21], norm(durees[10:21], 16)))

    print(distance_L2(hauteurs[0:10], norm(durees[0:10], 16),
                      hauteurs[10:21], norm(durees[10:21], 16)))