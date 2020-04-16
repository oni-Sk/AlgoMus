import os
import random
import music21

from matplotlib import pyplot as plt
import matplotlib.ticker as mtick
import matplotlib.lines as mlines
import numpy as np

import ioMelodie
import distance


def eval_intra_inventions():
    """
    Evaluation de la distance L1, L2 des inventions 5, 6, 7, 8, 9, 11 entre la main droite et la main gauche.
    :return:
    """
    # Inventions de JS. Bach
    inventions_folder = "/home/user/Documents/Stage-AlgoMus/app/data/input/simil_inv/"

    inventions_paths = [os.path.join(inventions_folder, f) for f in os.listdir(inventions_folder)]
    inventions_names = [f[:-4] for f in os.listdir(inventions_folder)]

    for i in range(len(inventions_paths)):

        partition = music21.converter.parse(inventions_paths[i])
        md_hauteurs, md_durees, md_duree_tot = ioMelodie.sequence_notes_and_rests(partition, 0)
        mg_hauteurs, mg_durees, mg_duree_tot = ioMelodie.sequence_notes_and_rests(partition, 1)

        print(inventions_names[i])
        print(
            distance.distance_L1(md_hauteurs, distance.norm(md_durees, md_duree_tot),
                                      mg_hauteurs, distance.norm(mg_durees, mg_duree_tot)),
            distance.distance_L2(md_hauteurs, distance.norm(md_durees, md_duree_tot),
                                      mg_hauteurs, distance.norm(mg_durees, mg_duree_tot))
        )

def eval_inter_inventions():
    """
    Evaluation de la distance L1, L2 des inventions 5, 6, 7, 8, 9, 11 entre elles, uniquement voix 1.
    :return:
    """
    # Inventions de JS. Bach
    inventions_folder = "/home/user/Documents/Stage-AlgoMus/app/data/input/simil_inv/"

    inventions_paths = [os.path.join(inventions_folder, f) for f in os.listdir(inventions_folder)]
    inventions_names = [f[:-4] for f in os.listdir(inventions_folder)]

    for i in range(len(inventions_paths)):

        partition_1 = music21.converter.parse(inventions_paths[i])
        p1_hauteurs, p1_durees, p1_duree_tot = ioMelodie.sequence_notes_and_rests(partition_1, 0)

        print(inventions_names[i], "###")

        for j in range(i + 1, len(inventions_paths)):

            partition_2 = music21.converter.parse(inventions_paths[j])
            p2_hauteurs, p2_durees, p2_duree_tot = ioMelodie.sequence_notes_and_rests(partition_2, 0)

            print(
                inventions_names[j],
                distance.distance_L1(p1_hauteurs, distance.norm(p1_durees, p1_duree_tot),
                                          p2_hauteurs, distance.norm(p2_durees, p2_duree_tot)),
                distance.distance_L2(p1_hauteurs, distance.norm(p1_durees, p1_duree_tot),
                                          p2_hauteurs, distance.norm(p2_durees, p2_duree_tot))
            )


def eval_theme_variations_k265():
    """
    Evaluation de la distance L1, L2 du thème Ah ! vous dirai-je maman et le variations 1, 3, 5, 7 et 8 entre elles.
    Thème et variantes fragments A et B évalués distinctement, dans la fragmentation A - B - A
    :return:
    """
    #Deux indices par clé, l'indice de début de fragment et l'indice de fin de fragment
    fragment_A = {
        "theme": (0, 16),
        "v1": (55, 107),
        "v3": (275, 321),
        "v5": (531, 560),  # v5 : A1 (bug harmonie) - B - A2, on utilise A2
    }
    fragment_B = {
        "theme": (16, 36),
        "v1": (109, 169),
        "v3": (321, 368),
        "v5": (503, 531),
        "v7": (691, 739)
    }
    duree_frag = 16

    # Thème et 12 Variations de Ah ! vous dirai-je maman. k265 Mozart
    k265_path = "/home/user/Documents/Stage-AlgoMus/app/data/input/Mozart_12_Variations_on_Ah_vous_dirai-je_Maman_K.265.mxl"
    k265_name = "Mozart_12_Variations_on_Ah_vous_dirai-je_Maman_K.265"

    partition = music21.converter.parse(k265_path)
    hauteurs, durees, duree_tot = ioMelodie.sequence_notes_and_rests(partition, 0)

    print("Fragment A")
    cles = list(fragment_A.keys())
    for i_cle in range(len(cles)):

        print(cles[i_cle])
        for j_cle in range(i_cle + 1, len(cles)):

            print(
                cles[j_cle],
                distance.distance_L1(hauteurs[fragment_A[cles[i_cle]][0]:fragment_A[cles[i_cle]][1]],
                                          distance.norm(durees[fragment_A[cles[i_cle]][0]:fragment_A[cles[i_cle]][1]], 16),
                                          hauteurs[fragment_A[cles[j_cle]][0]:fragment_A[cles[j_cle]][1]],
                                          distance.norm(durees[fragment_A[cles[j_cle]][0]:fragment_A[cles[j_cle]][1]], 16)),
                distance.distance_L2(hauteurs[fragment_A[cles[i_cle]][0]:fragment_A[cles[i_cle]][1]],
                                          distance.norm(durees[fragment_A[cles[i_cle]][0]:fragment_A[cles[i_cle]][1]], 16),
                                          hauteurs[fragment_A[cles[j_cle]][0]:fragment_A[cles[j_cle]][1]],
                                          distance.norm(durees[fragment_A[cles[j_cle]][0]:fragment_A[cles[j_cle]][1]], 16))
            )

    print("Fragment B")
    cles = list(fragment_B.keys())
    for i_cle in range(len(cles)):

        print(cles[i_cle])
        for j_cle in range(i_cle + 1, len(cles)):

            print(
                cles[j_cle],
                distance.distance_L1(hauteurs[fragment_B[cles[i_cle]][0]:fragment_B[cles[i_cle]][1]],
                                          distance.norm(durees[fragment_B[cles[i_cle]][0]:fragment_B[cles[i_cle]][1]], 16),
                                          hauteurs[fragment_B[cles[j_cle]][0]:fragment_B[cles[j_cle]][1]],
                                          distance.norm(durees[fragment_B[cles[j_cle]][0]:fragment_B[cles[j_cle]][1]], 16)),
                distance.distance_L2(hauteurs[fragment_B[cles[i_cle]][0]:fragment_B[cles[i_cle]][1]],
                                          distance.norm(durees[fragment_B[cles[i_cle]][0]:fragment_B[cles[i_cle]][1]], 16),
                                          hauteurs[fragment_B[cles[j_cle]][0]:fragment_B[cles[j_cle]][1]],
                                          distance.norm(durees[fragment_B[cles[j_cle]][0]:fragment_B[cles[j_cle]][1]], 16))
            )

    print("Fragment A et B")
    cles_A = list(fragment_A.keys())
    for i_cle in range(len(cles_A)):

        print(cles_A[i_cle])
        cles_B = list(fragment_B.keys())
        for j_cle in range(len(cles_B)):

            print(
                    cles_B[j_cle],
                    distance.distance_L1(hauteurs[fragment_A[cles_A[i_cle]][0]:fragment_A[cles_A[i_cle]][1]],
                                              distance.norm(durees[fragment_A[cles_A[i_cle]][0]:fragment_A[cles_A[i_cle]][1]], 16),
                                              hauteurs[fragment_B[cles_B[j_cle]][0]:fragment_B[cles_B[j_cle]][1]],
                                              distance.norm(durees[fragment_B[cles_B[j_cle]][0]:fragment_B[cles_B[j_cle]][1]], 16)),
                    distance.distance_L2(hauteurs[fragment_A[cles_A[i_cle]][0]:fragment_A[cles_A[i_cle]][1]],
                                              distance.norm(durees[fragment_A[cles_A[i_cle]][0]:fragment_A[cles_B[i_cle]][1]], 16),
                                              hauteurs[fragment_B[cles_B[j_cle]][0]:fragment_B[cles_B[j_cle]][1]],
                                              distance.norm(durees[fragment_B[cles_B[j_cle]][0]:fragment_B[cles_B[j_cle]][1]], 16))
            )


def eval_mutation(nb_exp, hauteurs, durees, duree_tot):
    """
    Evaluation de la distance L1, L2 entre une séquence et des mutations progressives de celle-ci.
    Moyenne de la distance calculée pour l'expérience répétée plusieurs fois.

    Profil de mutation 1 :
        1/ Tirer aléatoirement une note non mutée
        2/ choisir une hauteur aléatoire uniformément dans le registre de la séquence d'origine
        3/ Recommencer jusqu'a muter toutes les notes
    :return:
    """
    # Calculer le registre de la séquence
    h_min = min(hauteurs)
    h_max = max(hauteurs)

    distances_L1_avg = [0] * len(hauteurs)
    distances_L2_avg = [0] * len(hauteurs)
    for i_exp in range(nb_exp):

        # Profil de mutation
        for i in range(1, len(hauteurs)):

            # On tire i positions aléatoire
            pos = random.sample(range(len(hauteurs)), i)

            # On mute aléatoirement les positions
            hauteurs_tmp = hauteurs.copy()
            for i_pos in pos:
                hauteurs_tmp[i_pos] = random.randint(h_min, h_max)

            # On calcule la distance
            distances_L1_avg[i] += distance.distance_L1(
                hauteurs, distance.norm(durees, duree_tot),
                hauteurs_tmp, distance.norm(durees, duree_tot)
            ) / nb_exp
            distances_L2_avg[i] += distance.distance_L2(
                hauteurs, distance.norm(durees, duree_tot),
                hauteurs_tmp, distance.norm(durees, duree_tot)
            ) / nb_exp


    return distances_L1_avg, distances_L2_avg


def main_inventions():
    """

    :return:
    """
    nb_exp_inv = 50
    output_path = "/home/user/Documents/Stage-AlgoMus/app/data/output/simil_eval/"

    # Inventions de Bach


    inventions_folder = "/home/user/Documents/Stage-AlgoMus/app/data/input/simil_inv/"

    inventions_paths = [os.path.join(inventions_folder, f) for f in os.listdir(inventions_folder)]
    inventions_names = [f[:-4] for f in os.listdir(inventions_folder)]

    for i in range(len(inventions_paths)):

        partition = music21.converter.parse(inventions_paths[i])

        for main in range(2):

            hauteurs, durees, duree_tot = ioMelodie.sequence_notes_and_rests(partition, main)
            name = "MD" if main == 0 else "MG"

            l1, l2 = eval_mutation(nb_exp_inv, hauteurs, durees, duree_tot)
            nb_notes = len(hauteurs)

            t = range(1, nb_notes + 1)

            fig, ax = plt.subplots()
            ax.xaxis.set_major_formatter(mtick.PercentFormatter(nb_notes))

            ax.plot(t, l1, 'r')
            ax.plot(t, l2, 'b')

            ax.set(xlabel='Pourcentage de notes mutées', ylabel='Distance', title=(name + "_" + inventions_names[i]))
            red_line = mlines.Line2D([], [], color='red', label='L1')
            blue_line = mlines.Line2D([], [], color='blue', label='L2')
            plt.legend(handles=[red_line, blue_line])

            fig.savefig(output_path + name + "_" + inventions_names[i] + ".png")
            plt.close(fig)


def main_mozart():
    """

    :return:
    """
    output_path = "/home/user/Documents/Stage-AlgoMus/app/data/output/simil_eval/"
    # Mozart : Thème et douze variations de "Ah ! vous dirai-je, maman"
    nb_exp_moz = 500
    k265_path = "/home/user/Documents/Stage-AlgoMus/app/data/input/Mozart_12_Variations_on_Ah_vous_dirai-je_Maman_K.265.mxl"

    partition = music21.converter.parse(k265_path)
    md_hauteurs, md_durees, md_duree_tot = ioMelodie.sequence_notes_and_rests(partition, 0)

    # Deux indices par clé, l'indice de début de fragment et l'indice de fin de fragment
    fragment_A = {
        "theme": (0, 16),
        "variation1": (55, 107),
        "variation3": (275, 321),
        "variation5": (531, 560),  # v5 : A1 (bug harmonie) - B - A2, on utilise A2
    }
    fragment_B = {
        "theme": (16, 36),
        "variation1": (109, 169),
        "variation3": (321, 368),
        "variation5": (503, 531),
        "variation7": (691, 739)
    }
    fragments = [fragment_A, fragment_B]
    name = "0"
    duree_frag = 16

    for fragment in fragments:

        name = "A" if name == "0" else "B"
        cles = list(fragment.keys())
        for i_cle in range(len(cles)):

            l1, l2 = eval_mutation(nb_exp_moz, md_hauteurs[fragment[cles[i_cle]][0]:fragment[cles[i_cle]][1]],
                                       md_durees[fragment[cles[i_cle]][0]:fragment[cles[i_cle]][1]],
                                   duree_frag)
            nb_notes = len(md_hauteurs[fragment[cles[i_cle]][0]:fragment[cles[i_cle]][1]])

            t = range(1, nb_notes + 1)

            fig, ax = plt.subplots()
            ax.xaxis.set_major_formatter(mtick.PercentFormatter(nb_notes))

            ax.plot(t, l1, 'r')
            ax.plot(t, l2, 'b')

            ax.set(xlabel='Pourcentage de notes mutées', ylabel='Distance', title=(name + "_" + cles[i_cle]))
            red_line = mlines.Line2D([], [], color='red', label='L1')
            blue_line = mlines.Line2D([], [], color='blue', label='L2')
            plt.legend(handles=[red_line, blue_line])

            fig.savefig(output_path + name + "_" + cles[i_cle] + ".png")
            plt.close(fig)


if __name__ == '__main__':

    eval_theme_variations_k265()