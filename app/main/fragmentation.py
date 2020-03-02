import music21
import matplotlib.pyplot as plt
import numpy as np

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

# Abscisse normalisée à 1
def sequence_function(sequence, i_deb, i_fin):

    x, y = list(), list()
    sommeQL = 0

    for n in sequence[i_deb:i_fin]:
        sommeQL += n.duration.quarterLength
        x.append(sommeQL)
        y.append(n.pitch.midi)

    for i in range(len(x)):
        x[i] /= sommeQL

    return x, y


def diff_of_seq_functions(x1, y1, x2, y2):

    i1, i2 = 0, 0
    diffs, weights = list(), list()

    taille1, taille2 = len(x1), len(x2)
    tmp_w = 0

    while i1 < taille1 and i2 < taille2:

        diffs.append(y1[i1] - y2[i2])

        if x1[i1] < x2[i2]:
            weights.append(x1[i1] - tmp_w)
            tmp_w = x1[i1]
            i1 += 1
        elif x1[i1] > x2[i2]:
            weights.append(x2[i2] - tmp_w)
            tmp_w = x2[i2]
            i2 += 1
        else:
            weights.append(x1[i1] - tmp_w)
            tmp_w = x1[i1]
            i1 += 1
            i2 += 1

    return diffs, weights


def pitch_transposition(y, value):

    y_res = [y_i + value for y_i in y]

    return y_res


def area_seq_functions(diffs, weights):

    area = 0

    for i in range(len(diffs)):

        area += abs(diffs[i]) * weights[i]

    return area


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


def matrice_area(seq, frag):
    """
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

if __name__ == '__main__':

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
