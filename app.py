# SYSTEME DE DETECTION INTELLIGENTE - VERSION PYTHON AVEC ARDUINO
import time
import random
import serial
import threading
from serial.tools import list_ports

# CONFIGURATION
ARDUINO_PORT = None  # Sera détecté automatiquement
BAUDRATE = 9600
DELAI_MESURE = 0.1  # 100ms en secondes

# VARIABLES GLOBALES
mouvement_detecte = False
debut_mouvement = 0
arduino = None

# FONCTION P DÉTECTER LE PORT ARDUINO AUTOMATIQUEMENT
def detecter_port_arduino():
    ports = list_ports.comports()
    for port in ports:
        # Recherche des ports Arduino typiques
        if 'arduino' in port.description.lower() or 'USB Serial' in port.description or 'CH340' in port.description:
            return port.device
    return None

# FONCTION POUR ENVOYER DES COMMANDES À L'ARDUINO
def envoyer_commande(commande):
    global arduino
    if arduino and arduino.is_open:
        try:
            arduino.write(f"{commande}\n".encode())
            print(f"Commande envoyée: {commande}")
        except Exception as e:
            print(f"Erreur envoi commande: {e}")

# FONCTION POUR LIRE LES DONNÉES DE L'ARDUINO
def lire_donnees_arduino():
    global arduino
    if arduino and arduino.is_open:
        try:
            if arduino.in_waiting > 0:
                ligne = arduino.readline().decode().strip()
                return ligne
        except Exception as e:
            print(f"Erreur lecture Arduino: {e}")
    return None

# Génère une température corporelle réaliste
def generer_temperature_realiste():
    choix = random.randint(0, 99)
    
    if choix < 60:
        # Humain : 36.1°C à 37.2°C
        return 36.1 + random.randint(0, 11) / 10.0
    elif choix < 85:
        # Animal : 37.5°C à 39.5°C
        return 37.5 + random.randint(0, 20) / 10.0
    else:
        # Objet froid ou anomalie
        return 20.0 + random.randint(0, 29) / 10.0

# Classification basée sur la température
def classifier_par_temperature(temperature):
    if 36.0 <= temperature <= 37.5:
        return "HUMAIN"
    elif 37.5 < temperature <= 39.5:
        return "ANIMAL"
    elif temperature > 39.5:
        return "ANIMAL_FIEVRE"
    elif 20.0 <= temperature < 36.0:
        return "OBJET_FROID"
    else:
        return "ANOMALIE"

# CONFIGURATION INITIALE
def setup():
    global arduino, ARDUINO_PORT
    
    print("========================================")
    print("  SYSTEME DE DETECTION INTELLIGENTE")
    print("    PYTHON + ARDUINO - VERSION SERIE")
    print("========================================")
    
    # Détection automatique du port Arduino
    ARDUINO_PORT = detecter_port_arduino()
    
    if not ARDUINO_PORT:
        print(" Arduino non détecté automatiquement")
        print("Ports disponibles:")
        ports = list_ports.comports()
        for port in ports:
            print(f"  - {port.device}: {port.description}")
        ARDUINO_PORT = input("Entrez le port Arduino manuellement (ex: COM3, /dev/ttyUSB0): ")
    
    try:
        # Connexion à l'Arduino
        arduino = serial.Serial(ARDUINO_PORT, BAUDRATE, timeout=1)
        time.sleep(2)  # Attente pour l'initialisation
        print(f" Connecté à Arduino sur {ARDUINO_PORT}")
        
        # Initialisation des composants
        envoyer_commande("INIT:90")  # Servo à 90°
        envoyer_commande("LED:BLEUE")  # LED bleue
        envoyer_commande("BUZZER:OFF")  # Buzzer éteint
        
        print("Système initialisé et prêt!")
        print("========================================\n")
        
    except Exception as e:
        print(f" Erreur connexion Arduino: {e}")
        return False
    
    return True

# BOUCLE PRINCIPALE
def loop():
    global mouvement_detecte, debut_mouvement
    
    # Lire les données de l'Arduino
    donnees = lire_donnees_arduino()
    
    if donnees:
        print(f"ARDUINO: {donnees}")
        
        # Détection de mouvement depuis l'Arduino
        if "MOUVEMENT DETECTE" in donnees and not mouvement_detecte:
            mouvement_detecte = True
            debut_mouvement = time.time() * 1000
            
            # Simulation de la température corporelle
            temperature_corps = generer_temperature_realiste()
            type_objet = classifier_par_temperature(temperature_corps)
            
            print("=== ANALYSE THERMIQUE PYTHON ===")
            print(f"  Temperature corporelle: {temperature_corps:.1f} °C")
            print(f" Type detecte: {type_objet}")
            print(f" Distance: {random.randint(1, 7)} metres")
            print(f" Confiance: {random.randint(75, 97)} %")
            
            # Envoyer les commandes à l'Arduino selon le type d'objet
            if type_objet == "HUMAIN":
                print(" ACTION: Rotation du servomoteur pour HUMAIN")
                envoyer_commande("LED:ROUGE")
                envoyer_commande("BUZZER:ON")
                envoyer_commande("SERVO:0:180")
                
            elif type_objet in ["ANIMAL", "ANIMAL_FIEVRE"]:
                print(" ACTION: Alerte pour ANIMAL")
                envoyer_commande("LED:ROUGE")
                envoyer_commande("BUZZER:ON")
                # Pas de mouvement du servo pour les animaux
                
            else:
                print(" ACTION: Signalement pour OBJET/AUTRE")
                envoyer_commande("LED:ROUGE")
                envoyer_commande("BUZZER:OFF")
                # Pas de mouvement du servo pour les objets froids
            
            # Attendre un peu
            time.sleep(2)
            
        elif "Aucun mouvement" in donnees and mouvement_detecte:
            mouvement_detecte = False
            duree = (time.time() * 1000) - debut_mouvement
            
            print(f"⏱  Fin detection - Duree: {duree:.0f} ms")
            
            # Remise à zéro
            envoyer_commande("LED:BLEUE")
            envoyer_commande("BUZZER:OFF")
            envoyer_commande("SERVO:RETOUR")
            
            print("----------------------------------------\n")

# CODE ARDUINO À TÉLÉVERSER (à copier dans l'IDE Arduino)
def generer_code_arduino():
    code_arduino = """
// CODE ARDUINO POUR COMMUNICATION AVEC PYTHON
#include <Servo.h>

const int PIR_PIN = 9;
const int SERVO_PIN = 2;
const int LED_ROUGE = 3;
const int LED_BLEUE = 4;
const int BUZZER_PIN = 5;

Servo monServo;
int angleActuel = 90;
bool dernierEtatPIR = false;

void setup() {
  Serial.begin(9600);
  pinMode(PIR_PIN, INPUT);
  pinMode(LED_ROUGE, OUTPUT);
  pinMode(LED_BLEUE, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  
  monServo.attach(SERVO_PIN);
  monServo.write(90);
  
  digitalWrite(LED_ROUGE, LOW);
  digitalWrite(LED_BLEUE, HIGH);
  noTone(BUZZER_PIN);
  
  Serial.println("ARDUINO: Systeme pret");
}

void loop() {
  // Lecture PIR
  bool etatPIR = digitalRead(PIR_PIN);
  
  if (etatPIR && !dernierEtatPIR) {
    Serial.println("ARDUINO: MOUVEMENT DETECTE");
  } else if (!etatPIR && dernierEtatPIR) {
    Serial.println("ARDUINO: Aucun mouvement");
  }
  dernierEtatPIR = etatPIR;
  
  // Lecture commandes Python
  if (Serial.available() > 0) {
    String commande = Serial.readStringUntil('\\n');
    commande.trim();
    traiterCommande(commande);
  }
  
  delay(100);
}

void traiterCommande(String commande) {
  Serial.print("ARDUINO: Commande recue - ");
  Serial.println(commande);
  
  if (commande == "LED:ROUGE") {
    digitalWrite(LED_ROUGE, HIGH);
    digitalWrite(LED_BLEUE, LOW);
  } else if (commande == "LED:BLEUE") {
    digitalWrite(LED_ROUGE, LOW);
    digitalWrite(LED_BLEUE, HIGH);
  } else if (commande == "BUZZER:ON") {
    tone(BUZZER_PIN, 1000);
  } else if (commande == "BUZZER:OFF") {
    noTone(BUZZER_PIN);
  } else if (commande == "SERVO:0:180") {
    for (int angle = 0; angle <= 180; angle++) {
      monServo.write(angle);
      delay(15);
    }
    angleActuel = 180;
  } else if (commande == "SERVO:RETOUR") {
    for (int angle = angleActuel; angle >= 90; angle--) {
      monServo.write(angle);
      delay(15);
    }
    angleActuel = 90;
  } else if (commande == "INIT:90") {
    monServo.write(90);
    angleActuel = 90;
  }
}
"""
    return code_arduino

# PROGRAMME PRINCIPAL
if __name__ == "__main__":
    print("GENERATION DU CODE ARDUINO...")
    code = generer_code_arduino()
    
    # Sauvegarder le code Arduino dans un fichier
    with open("systeme_detection_arduino.ino", "w") as f:
        f.write(code)
    print(" Code Arduino sauvegardé dans 'systeme_detection_arduino.ino'")
    print("  Téléversez ce code sur votre Arduino avant de continuer")
    
    input("Appuyez sur Entrée après avoir téléversé le code sur l'Arduino...")
    
    if setup():
        try:
            while True:
                loop()
                time.sleep(DELAI_MESURE)
        except KeyboardInterrupt:
            print("\nArret du programme...")
            if arduino:
                arduino.close()
    else:
        print("Impossible de démarrer le système.")