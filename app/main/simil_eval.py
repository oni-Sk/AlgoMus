import os
import music21

import ioMelodie
import fragmentation


def eval_intra_inventions():
    """
    Evaluation de la distance L1, L2 des inventions 5, 6, 7, 8, 9, 11 entre la main droite et la main gauche.
    :return:
    """
    # Inventions de JS. Bach
    inventions_folder = "/home/user/Bureau/Stage-AlgoMus/app/data/input/simil_inv/"

    inventions_paths = [os.path.join(inventions_folder, f) for f in os.listdir(inventions_folder)]
    inventions_names = [f[:-4] for f in os.listdir(inventions_folder)]

    for i in range(len(inventions_paths)):

        partition = music21.converter.parse(inventions_paths[i])
        md_hauteurs, md_durees, md_duree_tot = ioMelodie.sequence_notes_and_rests(partition, 0)
        mg_hauteurs, mg_durees, mg_duree_tot = ioMelodie.sequence_notes_and_rests(partition, 1)

        print(inventions_names[i])
        print(
            fragmentation.distance_L1(md_hauteurs, fragmentation.norm(md_durees, md_duree_tot),
                                      mg_hauteurs, fragmentation.norm(mg_durees, mg_duree_tot)),
            fragmentation.distance_L2(md_hauteurs, fragmentation.norm(md_durees, md_duree_tot),
                                      mg_hauteurs, fragmentation.norm(mg_durees, mg_duree_tot))
        )

def eval_inter_inventions():
    """
    Evaluation de la distance L1, L2 des inventions 5, 6, 7, 8, 9, 11 entre elles, uniquement voix 1.
    :return:
    """
    # Inventions de JS. Bach
    inventions_folder = "/home/user/Bureau/Stage-AlgoMus/app/data/input/simil_inv/"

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
                fragmentation.distance_L1(p1_hauteurs, fragmentation.norm(p1_durees, p1_duree_tot),
                                          p2_hauteurs, fragmentation.norm(p2_durees, p2_duree_tot)),
                fragmentation.distance_L2(p1_hauteurs, fragmentation.norm(p1_durees, p1_duree_tot),
                                          p2_hauteurs, fragmentation.norm(p2_durees, p2_duree_tot))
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
        "v3": (0, 0),
        "v5": (0, 0),
        "v7": (0, 0),
        "v8": (0, 0)
    }
    fragment_B = {
        "theme": (16, 36),
        "v1": (109, 169),
        "v3": (0, 0),
        "v5": (0, 0),
        "v7": (0, 0),
        "v8": (0, 0)
    }

    # Thème et 12 Variations de Ah ! vous dirai-je maman. k265 Mozart
    k265_path = "/home/user/Bureau/Stage-AlgoMus/app/data/input/Mozart_12_Variations_on_Ah_vous_dirai-je_Maman_K.265.mxl"
    k265_name = "Mozart_12_Variations_on_Ah_vous_dirai-je_Maman_K.265"

    pass


def eval_1_mutation(data_folder, nb_exp):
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

    pass


def eval_2_mutation(data_folder, nb_exp):
    """
    Evaluation de la distance L1, L2 entre une séquence et des mutations progressives de celle-ci.
    Moyenne de la distance calculée pour l'expérience répétée plusieurs fois.

    Profil de mutation 2 :
        Possiblement changer les durées
        Possiblement ajouter ou supprimer des notes
        Possiblement permuter deux notes : changer la structure
    :return:
    """
    pass


if __name__ == '__main__':

    k265_path = "/home/user/Bureau/Stage-AlgoMus/app/data/input/Mozart_12_Variations_on_Ah_vous_dirai-je_Maman_K.265.mxl"

    partition = music21.converter.parse(k265_path)
    md_hauteurs, md_durees, md_duree_tot = ioMelodie.sequence_notes_and_rests(partition, 0)
    #mg_hauteurs, mg_durees, mg_duree_tot = ioMelodie.sequence_notes_and_rests(partition, 1)

    print(md_hauteurs[55:107])
    print(md_durees[55:107])
    print("#")
    print(md_hauteurs[109:169])
    print(md_durees[109:169])
    print("#")

    #eval_intra_inventions()
    #eval_inter_inventions()