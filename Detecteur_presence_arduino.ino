// BIBLIOTHEQUE POUR SERVOMOTEUR
#include <Servo.h>

// CONFIGURATION DES PINS
const int PIR_PIN = 9;        // Broche pour le capteur PIR
const int SERVO_PIN = 2;      // Broche pour le servomoteur
const int LED_ROUGE = 3;      // Broche pour la LED rouge
const int LED_BLEUE = 4;      // Broche pour la LED bleue
const int BUZZER_PIN = 5;     // Broche pour le buzzer

// CONSTANTES
const int DELAI_MESURE = 5;   // Délai entre mesures en ms
const int VITESSE_ROTATION = 10; // Délai entre chaque degré (ms)

// OBJETS 
Servo monServo;

// VARIABLES GLOBALES 
int angleActuel = 90;         // Position initiale du servo
bool mouvementDetecte = false;
unsigned long debutMouvement = 0;

// FONCTION DE DETECTION DE MOUVEMENT PIR
bool detectionMouvement() {
  return (digitalRead(PIR_PIN) == HIGH);
}

// FONCTION DE ROTATION PROGRESSIVE DU SERVO
void rotationProgressive(int angleDebut, int angleFin) {
  Serial.print("Rotation du servo de ");
  Serial.print(angleDebut);
  Serial.print("° à ");
  Serial.print(angleFin);
  Serial.println("°");
  
  if (angleDebut < angleFin) {
    // Rotation croissante
    for (int angle = angleDebut; angle <= angleFin; angle++) {
      monServo.write(angle);
      angleActuel = angle;
      delay(VITESSE_ROTATION);
    }
  } else {
    // Rotation décroissante
    for (int angle = angleDebut; angle >= angleFin; angle--) {
      monServo.write(angle);
      angleActuel = angle;
      delay(VITESSE_ROTATION);
    }
  }
}

// FONCTION DE CONTRÔLE DES LEDS
void controlerLEDs(bool objetProche) {
  if (objetProche) {
    digitalWrite(LED_ROUGE, HIGH);
    digitalWrite(LED_BLEUE, LOW);
    Serial.println(">>> LED ROUGE activee");
  } else {
    digitalWrite(LED_ROUGE, LOW);
    digitalWrite(LED_BLEUE, HIGH);
    Serial.println(">>> LED BLEUE activee");
  }
}

// FONCTION DE CONTRÔLE DU BUZZER 
void controlerBuzzer(bool actif) {
  if (actif) {
    tone(BUZZER_PIN, 1000); // Emettre un son à 1000 Hz
    Serial.println("Buzzer active");
  } else {
    noTone(BUZZER_PIN); // Arreter le son
    Serial.println("Buzzer desactive");
  }
}

// Génère une température corporelle réaliste
float genererTemperatureRealiste() {
  // Temperatures réalistes selon le type d'objet
  int choix = random(0, 100);
  
  if (choix < 60) {
    // Humain : 36.1°C à 37.2°C
    return 36.1 + random(0, 12) / 10.0;
  } else if (choix < 85) {
    // Animal : 37.5°C à 39.5°C
    return 37.5 + random(0, 21) / 10.0;
  } else {
    // Objet froid ou anomalie
    return 20.0 + random(0, 30) / 10.0;
  }
}

// Classification basée sur la température
String classifierParTemperature(float temperature) {
  if (temperature >= 36.0 && temperature <= 37.5) {
    return "HUMAIN";
  } else if (temperature > 37.5 && temperature <= 39.5) {
    return "ANIMAL";
  } else if (temperature > 39.5) {
    return "ANIMAL_FIEVRE";
  } else if (temperature >= 20.0 && temperature < 36.0) {
    return "OBJET_FROID";
  } else {
    return "ANOMALIE";
  }
}

// CONFIGURATION INITIALE
void setup() {
  // Initialisation du port série
  Serial.begin(9600);
  Serial.println("========================================");
  Serial.println("  Systeme de Detection Intelligente  ");
  Serial.println("    Classification Thermique + Servo  ");
  Serial.println("========================================");
  Serial.println("Initialisation...");
  
  // Configuration des pins
  pinMode(PIR_PIN, INPUT);        // Capteur PIR en entree
  pinMode(LED_ROUGE, OUTPUT);
  pinMode(LED_BLEUE, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  
  // Initialisation du servomoteur à 90°
  monServo.attach(SERVO_PIN);
  monServo.write(90);
  angleActuel = 90;
  
  // Etat initial des LEDs et du buzzer (eteints)
  digitalWrite(LED_ROUGE, LOW);
  digitalWrite(LED_BLEUE, LOW);
  noTone(BUZZER_PIN);
  
  // Calibration rapide du capteur PIR
  Serial.println("Calibration du capteur PIR...");
  for(int i = 3; i > 0; i--) {
    Serial.print(".");
    delay(1000);
  }
  Serial.println();
  Serial.println("Calibration terminee - Systeme pret !");
  Serial.println("========================================");
  Serial.println();
}

// BOUCLE PRINCIPALE
void loop() {
  int etatPIR = digitalRead(PIR_PIN);
  
  if (etatPIR == HIGH && !mouvementDetecte) {
    // ===== DEBUT DE DETECTION =====
    mouvementDetecte = true;
    debutMouvement = millis();
    
    // Simulation de la température corporelle
    float temperatureCorps = genererTemperatureRealiste();
    
    // Classification basée sur la température
    String typeObjet = classifierParTemperature(temperatureCorps);
    
    Serial.println("=== MOUVEMENT DETECTE ===");
    Serial.print("Temperature corporelle: ");
    Serial.print(temperatureCorps, 1);
    Serial.println(" °C");
    Serial.print("Type detecte: ");
    Serial.println(typeObjet);
    
    // Information supplementaire
    Serial.print("Distance: ");
    Serial.print(random(1, 8));
    Serial.println(" metres");
    Serial.print("Confiance: ");
    Serial.print(random(75, 98));
    Serial.println("%");
    
    // ===== ACTIONS SELON LE TYPE D'OBJET =====
    if (typeObjet == "HUMAIN") {
      Serial.println("ACTION: Rotation du servomoteur pour HUMAIN");
      
      // Allumer LED rouge et activer le buzzer
      controlerLEDs(true);
      controlerBuzzer(true);
      
      // Faire tourner le servomoteur de 0° à 180°
      rotationProgressive(90, 180);
      
    } else if (typeObjet == "ANIMAL" || typeObjet == "ANIMAL_FIEVRE") {
      Serial.println("ACTION: Alerte pour ANIMAL");
      
      // Allumer LED rouge et activer le buzzer
      controlerLEDs(true);
      controlerBuzzer(true);
      
      // Petit mouvement du servo pour les animaux
      Serial.println("Pas de mouvement du servo pour animal");
      // Allumer LED rouge mais pas de buzzer pour les animaux
      controlerLEDs(true);
      controlerBuzzer(false);
      
    } else {
      Serial.println("ACTION: Signalement pour OBJET/AUTRE");
      
      // Allumer LED rouge mais pas de buzzer pour les objets
      controlerLEDs(true);
      controlerBuzzer(false);
      
      // Pas de mouvement du servo pour les objets froids
      Serial.println("Aucun mouvement du servo pour objet froid");
    }
    
    // Attendre un peu pour laisser voir l'etat actif
    delay(1000);
    
  } else if (etatPIR == LOW && mouvementDetecte) {
    // ===== FIN DE DETECTION =====
    mouvementDetecte = false;
    unsigned long duree = millis() - debutMouvement;
    
    Serial.print("Fin detection - Duree: ");
    Serial.print(duree);
    Serial.println(" ms");
    
    // Eteindre les LEDs et le buzzer
    controlerLEDs(false);
    controlerBuzzer(false);
    
    // Retour du servo à la position initiale
    if (angleActuel != 90) {
      Serial.println("Retour du servo à la position initiale");
      rotationProgressive(angleActuel, 90);
    }
    
    Serial.println("----------------------------------------");
    Serial.println();
  }
  
  // Affichage de l'etat actuel (seulement si changement)
  static int dernierAngle = -1;
  if (angleActuel != dernierAngle) {
    Serial.print("Position servo: ");
    Serial.print(angleActuel);
    Serial.println("°");
    dernierAngle = angleActuel;
  }
  
  // Delai avant la prochaine mesure
  delay(DELAI_MESURE);
}
