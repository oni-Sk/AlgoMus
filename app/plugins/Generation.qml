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
      source: "/home/sonny/Documents/Stage-AlgoMus/app/data/parcours/"
      onError: console.log("Erreur Fichier")
    }
      
    onRun: {
    
        var nomFichierGraphe = "DeBruijn-2-8"
        var nomFichierSequence = "Invention13-2"
        sequenceFile.setSource(sequenceFile.source + nomFichierGraphe + "-" + nomFichierSequence)
        //sequenceFile.setSource("/home/sonny/Documents/Stage-AlgoMus/app/data/sequences/Invention1")
        
        var sequenceText = sequenceFile.read()
        var sequence = sequenceText.split(',')
        
        var nbMesures = 50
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
            var elts = sequence[i].split('-');
            var duration = elts[1].split('/');
            console.log( elts[0] + "-" + duration[0] + "/" + duration[1])
            
            cursor.setDuration(duration[0], duration[1]);
            if(elts[0] == "s") {
                var silence = newElement(Ms.ElementType.REST)
                cursor.add(silence)
                console.log("silence : " + cursor.tick)
            }
            else {
                cursor.addNote(elts[0])
                console.log("note : " + cursor.tick)
            }
            //console.log(cursor.element.name)
        }

        Qt.quit();
    }
}
