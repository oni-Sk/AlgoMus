import QtQuick 2.0
import MuseScore 3.0
import FileIO 3.0



MuseScore {
    version:  "1.0"
    description: "Génération d'une partition à partir d'une séquence."
    menuPath: "Plugins.Generation"
    requiresScore: false

    FileIO {
      id: sequenceFile
      source: "/home/sonny/Documents/Stage-AlgoMus/app/data/circuitsEuleriens/"
      onError: console.log("Erreur Fichier")
    }
      
    onRun: {
    
        var nomFichierGraphe = "Hypercube4"
        var nomFichierSequence = "AuClairdelaLune"
        sequenceFile.setSource(sequenceFile.source + nomFichierGraphe + "-" + nomFichierSequence)
        
        var sequenceText = sequenceFile.read()
        var sequence = sequenceText.split(',')

        var nbMesures = sequence.length / 4
        var score = newScore(nomFichierGraphe + "-" + nomFichierSequence, "piano", nbMesures);
        var numerator = 4;
        var denominator = 4;

        score.addText("title", nomFichierGraphe + "-" + nomFichierSequence);

        var cursor = score.newCursor();
        cursor.track = 0;

        cursor.rewind(0);
        var ts = newElement(Element.TIMESIG);
        ts.timesig = fraction(numerator, denominator);
        cursor.add(ts);

        cursor.rewind(0);

        for(var i = 0; i < sequence.length; i++) {
        console.log(sequence[i])
            var elts = sequence[i].split('-');
            var duration = elts[1].split('/');
            cursor.setDuration(duration[0], duration[1]);
            cursor.addNote(elts[0], cursor);
        }

        Qt.quit();
    }
}
