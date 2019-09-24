import QtQuick 2.0
import MuseScore 3.0
import FileIO 3.0

MuseScore {
      menuPath: "Plugins.Sequence"
      description: "Construction d'une pc séquence à partir d'une mélodie."
      version: "1.0"

      FileIO {
        id: sequenceFile
        source: "/home/sonny/Documents/Stage-AlgoMus/app/data/sequences/"
        onError: console.log("Erreur Fichier")
       }
       
      // Génère une liste d'objets
      function sequence() {
            
            var cursor = curScore.newCursor()
            var fichierNonFini = true
            var liste = []
            var i = 0

            cursor.voice    = 0;
            cursor.staffIdx = 0;
            cursor.rewind(Cursor.SCORE_START)
            
            //cursor.element === Element.CHORD donc on peut aller voir les notes
            //On veut 3 durées : < noire (court) / noire (standard) / > noire (long)
            while(cursor.segment) {
                  
                  var e = cursor.element
                  if(e.type === Ms.ElementType.CHORD) {
                        liste[i] = e.notes[0].pitch + "-" + e.duration.str
                        i++
                  }
                  cursor.next()
            }
            return liste;
      }
      
      function rapport(seq) {

            var nomFichierSequence = "Invention13"
            sequenceFile.setSource(sequenceFile.source + nomFichierSequence)

            sequenceFile.write(seq);
      }

      onRun: {
      
            var seq = sequence()
            rapport(seq)
            
            Qt.quit()
      }
} 
