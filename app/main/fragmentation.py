import music21
import matplotlib.pyplot as plt

def plot_subsequence(sequence, i_deb, i_fin):

    x, y = list(), list()
    sommeQL = 0

    for n in sequence[i_deb:i_fin]:
        sommeQL += n.duration.quarterLength
        x.append(sommeQL)
        y.append(n.pitch.midi / 127)

    plt.axhline(y[0], xmin=0, xmax=(x[0] / sommeQL))

    for i in range(1, i_fin - i_deb):

        plt.axhline(y[i], xmin=(x[i - 1] / sommeQL), xmax=(x[i] / sommeQL))
        plt.axvline(x[i - 1] / sommeQL, ymin=y[i - 1], ymax=y[i])

    plt.show()

def plot_2_subsequences(sequence1, i_deb1, i_fin1, sequence2, i_deb2, i_fin2):

    color1, color2 = 'b', 'r'
    x1, y1, x2, y2 = list(), list(), list(), list()
    sommeQL1, sommeQL2 = 0, 0

    for n1 in sequence1[i_deb1:i_fin1]:
        sommeQL1 += n1.duration.quarterLength
        x1.append(sommeQL1)
        y1.append(n1.pitch.midi / 127)

    for n2 in sequence2[i_deb2:i_fin2]:
        sommeQL2 += n2.duration.quarterLength
        x2.append(sommeQL2)
        y2.append(n2.pitch.midi / 127)

    plt.axhline(y1[0], xmin=0, xmax=(x1[0] / sommeQL1), color=color1)
    for i in range(1, i_fin1 - i_deb1):
        plt.axhline(y1[i], xmin=(x1[i - 1] / sommeQL1), xmax=(x1[i] / sommeQL1), color=color1)
        plt.axvline(x1[i - 1] / sommeQL1, ymin=y1[i - 1], ymax=y1[i], color=color1)

    plt.axhline(y2[0], xmin=0, xmax=(x2[0] / sommeQL2), color=color2)
    for i in range(1, i_fin2 - i_deb2):
        plt.axhline(y2[i], xmin=(x2[i - 1] / sommeQL2), xmax=(x2[i] / sommeQL2), color=color2)
        plt.axvline(x2[i - 1] / sommeQL2, ymin=y2[i - 1], ymax=y2[i], color=color2)

    plt.show()
if __name__ == '__main__':

    invention = music21.converter.parse("/home/user/Bureau/Stage-AlgoMus/app/data/input/inventions/J.S._Bach_Invention_No._13_in_A_Minor.mxl")
    sequence = invention.parts[0].recurse().notes

    plot_2_subsequences(sequence, 0, 4, sequence, 4, 8)
