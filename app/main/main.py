import os, shutil
import music21

import matplotlib.pyplot as plt
import json

import digraph
import ioMelodie
import resolution
import parcours
import frag

if __name__ == '__main__':


    input1 = "/home/sonny/Documents/Stage-AlgoMus/app/data/input/graphes/"
    input2 = "/home/sonny/Documents/Stage-AlgoMus/app/data/input/inventions/"
    output = "/home/sonny/Documents/Stage-AlgoMus/app/data/output/main/"

    if os.path.isdir(output):
        shutil.rmtree(output)

    graphes_paths = [os.path.join(input1, f) for f in os.listdir(input1)]
    graphes_names = [f for f in os.listdir(input1)]
    inventions_paths = [os.path.join(input2, f) for f in os.listdir(input2)]
    inventions_names = [f for f in os.listdir(input2)]

    nb_traites = 0
    #nb_total = len(graphes_paths) * 2 * len(inventions_paths)
    nb_total = len(graphes_paths) * len(inventions_paths)

    for i_graphe in range(len(graphes_paths)):

        graphe = digraph.Digraph()
        graphe.importer(graphes_paths[i_graphe])

        # Parcours du graphe
        sequence_sommets = parcours.marcheAleatoire(graphe, 2 * graphe.nbArcs)

        # Output : Visualisation du graphe, Parcours
        graphe_path = os.path.join(output, graphes_names[i_graphe])
        graphe.render(os.path.join(graphe_path, graphes_names[i_graphe]))
        parcours.export(os.path.join(graphe_path, "marcheAleatoire"), sequence_sommets)

        print(graphes_names[i_graphe])

        for i_invention in range(len(inventions_paths)):

            invention = music21.converter.parse(inventions_paths[i_invention])

            # Inventions Bach à deux voix piano => 2 mélodies
            # voix 0 = main droite, voix 1 = main gauche
            #for voix in range(2):
            for voix in range(1):

                # Avancement de l'algorithme
                print(str((nb_traites / nb_total) * 100)[0:4] + "%", inventions_names[i_invention][0:-4], "voix", voix + 1)

                # Critères que l'étiquetage doit respecter
                sequence = ioMelodie.sequence(invention, voix)
                proportions, transitions = ioMelodie.proportions_transitions(sequence)
                frontiere, etiquetages = resolution.descente2(100, graphe, proportions, transitions)

                # Écriture des fichiers de sortie
                # Output : frontière tableau et png
                voix_path = os.path.join(graphe_path, os.path.splitext(inventions_names[i_invention])[0], "voix" + str(voix + 1))
                etiquetages_path = os.path.join(voix_path, "etiquetages")
                fragmentations_path = os.path.join(voix_path, "fragmentations")
                marches_aleas_path = os.path.join(voix_path, "marches_aleatoires")

                if not os.path.isdir(voix_path):
                    os.makedirs(voix_path)
                    os.makedirs(etiquetages_path)
                    os.makedirs(fragmentations_path)
                    os.makedirs(marches_aleas_path)

                fig, ax = plt.subplots()
                ax.plot([couple[0] for couple in frontiere], [couple[1] / graphe.nbArcs for couple in frontiere])
                ax.set(xlabel='Proportion', ylabel='Transition')
                plt.xlim(0, 1)
                plt.ylim(0, 1)
                fig.savefig(os.path.join(voix_path, "frontiere.png"))
                plt.close(fig)

                # Output : ordre de parcours sommets
                #   Fichier musical pour chaque étiquetage correspondant
                rouge1, rouge2, avgs, frgs = [], [], [], []

                metadonnees = ioMelodie.get_metadonnees(invention, voix)
                metadonnees["nom"] = metadonnees["nom"] + "-" + graphes_names[i_graphe]
                for i_solution in range(len(etiquetages)):

                    nom_solution = "Proportion : " + str(frontiere[i_solution][0])[0:5] + ", Transition : " + str(frontiere[i_solution][1] / graphe.nbArcs)[0:5]
                    marche_alea_path = os.path.join(marches_aleas_path, "solution" + str(i_solution) + ".musicxml")
                    etiquetage_path = os.path.join(etiquetages_path, "solution" + str(i_solution))
                    fragmentation_path = os.path.join(fragmentations_path, "solution" + str(i_solution) + ".musicxml")

                    etiquetage_file = open(etiquetage_path, "w")
                    ioMelodie.generationMelodie(metadonnees, nom_solution, marche_alea_path, sequence_sommets, etiquetages[i_solution])
                    json.dump(etiquetages[i_solution], etiquetage_file)
                    etiquetage_file.close()
                    r1, r2, avg, frg = frag.fragmentation(fragmentation_path, nom_solution, metadonnees, sequence, graphe, etiquetages[i_solution])
                    rouge1.append(r1)
                    rouge2.append(r2)
                    avgs.append(avg)
                    frgs.append(frg)

                fig2, ax2 = plt.subplots(nrows=2, ncols=2)

                for i in range(2):
                    for j in range(2):
                        ax2[i][j].set(adjustable='box')
                        ax2[i][j].set_xticks([])

                ax2[0][0].plot(range(len(etiquetages)), rouge1)
                ax2[0][0].set_title("Notes rouges")
                ax2[0][1].plot(range(len(etiquetages)), rouge2)
                ax2[0][1].set_title("Carré suites rouges")
                ax2[1][0].plot(range(len(etiquetages)), avgs)
                ax2[1][0].set_title("Taille moy frag B/N")
                ax2[1][1].plot(range(len(etiquetages)), frgs)
                ax2[1][1].set_title("Mutualisation frag B/N")
                fig2.savefig(os.path.join(voix_path, "fragmentation.png"))
                plt.close(fig2)
                # Avancement de l'algorithme
                nb_traites += 1
